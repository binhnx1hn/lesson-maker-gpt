"""
Lesson Deduplication Module
Detects duplicate/similar lessons by comparing questions against existing lessons.
Uses fuzzy string matching with >95% similarity threshold.
"""

import json
import logging
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)

# Ignore very short strings when comparing to the corpus. Single letters (e.g. from
# word_builder) match unrelated lessons (e.g. "C" for carbon) at 100% and cause false positives.
DEDUP_MIN_COMPARE_LENGTH = 4


def _text_from_content_item(item: Any) -> str:
    """Normalize step content list elements (string or {text|label|left|right})."""
    if item is None:
        return ""
    if isinstance(item, str):
        return item
    if isinstance(item, dict):
        return (
            item.get("text")
            or item.get("label")
            or item.get("left")
            or item.get("right")
            or ""
        )
    return str(item)


def _resolve_lessons_index_path(lessons_index_path: str) -> Path:
    """
    Find lessons-index.json: cwd first, then directory containing this module,
    then parent of that directory (supports running from a subfolder).
    """
    raw = Path(lessons_index_path)
    candidates: List[Path] = []
    if raw.is_absolute():
        candidates.append(raw)
    else:
        base = Path(__file__).resolve().parent
        candidates.extend(
            [
                Path.cwd() / raw,
                base / raw,
                base.parent / raw,
            ]
        )
    for c in candidates:
        if c.is_file():
            return c.resolve()
    # Prefer cwd-relative path in warnings when file is missing
    return (Path.cwd() / raw).resolve() if not raw.is_absolute() else raw


class DeduplicationEngine:
    """Handles deduplication checks against existing lessons."""

    def __init__(self, lessons_index_path: str = "lessons-index.json"):
        """
        Initialize deduplication engine with lessons index.
        
        Args:
            lessons_index_path: Path to lessons-index.json file
        """
        self.lessons_index_path = _resolve_lessons_index_path(lessons_index_path)
        self.existing_questions: List[Dict[str, Any]] = []
        self.existing_lessons_count = 0
        self.loaded = False
        self.load_existing_lessons()

    def load_existing_lessons(self) -> bool:
        """
        Load existing lessons from lessons-index.json.
        
        Returns:
            bool: True if loaded successfully, False otherwise
        """
        if not self.lessons_index_path.exists():
            logger.warning(
                f"Lessons index not found at {self.lessons_index_path}. "
                "Deduplication will be skipped."
            )
            return False

        try:
            with open(self.lessons_index_path, "r", encoding="utf-8") as f:
                index_data = json.load(f)

            # Extract all questions from all lessons
            # lessons-index.json structure: { "topic/subtopic": { "lessons": [...] } }
            question_id = 0
            for topic_key, topic_data in index_data.items():
                if not isinstance(topic_data, dict) or "lessons" not in topic_data:
                    continue

                lessons = topic_data.get("lessons", [])
                for lesson in lessons:
                    lesson_id = lesson.get("id", "unknown")
                    lesson_title = lesson.get("title", "Untitled")
                    character = lesson.get("character", "unknown")
                    difficulty = lesson.get("difficulty_level", "unknown")
                    questions = lesson.get("questions", [])

                    for question in questions:
                        self.existing_questions.append({
                            "id": question_id,
                            "text": question,
                            "lesson_id": lesson_id,
                            "lesson_title": lesson_title,
                            "character": character,
                            "difficulty": difficulty,
                            "topic": topic_key,
                        })
                        question_id += 1

            self.existing_lessons_count = sum(
                len(topic_data.get("lessons", []))
                for topic_data in index_data.values()
                if isinstance(topic_data, dict)
            )
            self.loaded = True
            logger.info(
                f"Loaded {self.existing_lessons_count} existing lessons with "
                f"{len(self.existing_questions)} questions"
            )
            return True

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in {self.lessons_index_path}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error loading lessons index: {e}")
            return False

    def extract_questions_from_lesson(self, lesson_json: Dict[str, Any]) -> List[str]:
        """
        Extract all questions/text content from lesson steps.
        
        Args:
            lesson_json: The lesson JSON structure
            
        Returns:
            List of question/content strings
        """
        questions = []
        steps = lesson_json.get("steps", [])

        for step in steps:
            # Extract from step content based on step type
            step_type = step.get("step_type", "")
            content = step.get("content", {})
            message = step.get("message", "")

            # Add message (common to all steps)
            if message:
                questions.append(message)

            # Extract questions/prompts based on step type
            if step_type == "quiz":
                # Quiz: text (schema) or legacy question + options
                if "text" in content:
                    questions.append(content["text"])
                if "question" in content:
                    questions.append(content["question"])
                for option in content.get("options", []):
                    questions.append(_text_from_content_item(option))

            elif step_type == "true_false":
                # True/False: question
                if "question" in content:
                    questions.append(content["question"])

            elif step_type == "choice":
                # Multiple choice: question + options or legacy choices
                if "question" in content:
                    questions.append(content["question"])
                for choice in content.get("options", []) or content.get("choices", []):
                    questions.append(_text_from_content_item(choice))

            elif step_type == "fill_blank":
                # Fill in blank: question (schema) or legacy prompt
                if "question" in content:
                    questions.append(content["question"])
                if "prompt" in content:
                    questions.append(content["prompt"])

            elif step_type == "match_pairs":
                # Match pairs: pairs[{left,right}] or legacy items
                pair_list = content.get("pairs") or content.get("items", [])
                for item in pair_list:
                    if isinstance(item, dict):
                        questions.append(item.get("left", ""))
                        questions.append(item.get("right", ""))
                    else:
                        t = _text_from_content_item(item)
                        if t:
                            questions.append(t)

            elif step_type == "drag_drop":
                # Drag & drop: instruction/prompt + items (often list of strings)
                if "instruction" in content:
                    questions.append(content["instruction"])
                if "prompt" in content:
                    questions.append(content["prompt"])
                for item in content.get("items", []):
                    t = _text_from_content_item(item)
                    if t:
                        questions.append(t)
                cats = content.get("categories") or {}
                if isinstance(cats, dict):
                    for _bucket, vals in cats.items():
                        if isinstance(vals, list):
                            for v in vals:
                                t = _text_from_content_item(v)
                                if t:
                                    questions.append(t)

            elif step_type == "sorting":
                # Sorting: same content shape as drag_drop
                if "instruction" in content:
                    questions.append(content["instruction"])
                if "prompt" in content:
                    questions.append(content["prompt"])
                for item in content.get("items", []):
                    t = _text_from_content_item(item)
                    if t:
                        questions.append(t)
                cats = content.get("categories") or {}
                if isinstance(cats, dict):
                    for _bucket, vals in cats.items():
                        if isinstance(vals, list):
                            for v in vals:
                                t = _text_from_content_item(v)
                                if t:
                                    questions.append(t)

            elif step_type == "sequence":
                # Sequence: steps to arrange
                for item in content.get("items", []):
                    t = _text_from_content_item(item)
                    if t:
                        questions.append(t)

            elif step_type == "poll":
                # Poll: text (schema) or legacy question + options
                if "text" in content:
                    questions.append(content["text"])
                if "question" in content:
                    questions.append(content["question"])
                for option in content.get("options", []):
                    questions.append(_text_from_content_item(option))

            elif step_type == "scenario":
                # Scenario: situation/text + options
                if "situation" in content:
                    questions.append(content["situation"])
                if "text" in content:
                    questions.append(content["text"])
                if "scenario" in content:
                    questions.append(content["scenario"])
                for option in content.get("options", []):
                    questions.append(_text_from_content_item(option))

            elif step_type == "reflection":
                # Reflection: prompt
                if "prompt" in content:
                    questions.append(content["prompt"])

            elif step_type == "teach":
                # Teaching: teaching_points (schema) or legacy title/content
                for pt in content.get("teaching_points", []) or []:
                    if isinstance(pt, str) and pt.strip():
                        questions.append(pt)
                if "title" in content:
                    questions.append(content["title"])
                if "content" in content and isinstance(content["content"], str):
                    questions.append(content["content"])

            elif step_type == "affirmation":
                # Affirmation: text + instruction (schema) or legacy affirmation
                if "text" in content:
                    questions.append(content["text"])
                if "instruction" in content:
                    questions.append(content["instruction"])
                if "affirmation" in content:
                    questions.append(content["affirmation"])

            elif step_type == "power_move":
                # Power move: options[{name, description}] or legacy instructions
                if "instructions" in content:
                    questions.append(content["instructions"])
                for opt in content.get("options", []):
                    if isinstance(opt, dict):
                        for k in ("name", "description", "text"):
                            v = opt.get(k)
                            if v:
                                questions.append(str(v))
                    else:
                        t = _text_from_content_item(opt)
                        if t:
                            questions.append(t)

            elif step_type == "tap_targets":
                # Tap targets: text + options (schema) or legacy items
                if "text" in content:
                    questions.append(content["text"])
                for item in content.get("options", []) or content.get("items", []):
                    t = _text_from_content_item(item)
                    if t:
                        questions.append(t)

            elif step_type == "slider":
                # Slider: question
                if "question" in content:
                    questions.append(content["question"])

            elif step_type == "word_builder":
                # Word builder: compare instruction / full word / hint only — not per-letter
                # (letters would match unrelated corpus entries like "C", "N", "O").
                if "instruction" in content:
                    questions.append(content["instruction"])
                if "prompt" in content:
                    questions.append(content["prompt"])
                if "hint" in content and content["hint"]:
                    questions.append(str(content["hint"]))
                if "word" in content and content["word"]:
                    questions.append(str(content["word"]))
                for word in content.get("words", []):
                    if word:
                        questions.append(str(word))

        # Filter out empty strings and normalize
        questions = [q.strip() for q in questions if q and q.strip()]
        return questions

    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two strings using SequenceMatcher.
        Handles variations: capitalization, punctuation, whitespace.
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Similarity score 0-100 (percentage)
        """
        # Normalize text: lowercase, strip whitespace
        t1 = text1.lower().strip()
        t2 = text2.lower().strip()

        # Return 100 if identical
        if t1 == t2:
            return 100.0

        # Use SequenceMatcher for similarity
        matcher = SequenceMatcher(None, t1, t2)
        ratio = matcher.ratio() * 100
        return ratio

    def find_similar_questions(
        self, question: str, threshold: float = 95.0, top_n: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Find similar questions in existing lessons.
        
        Args:
            question: Question text to search for
            threshold: Similarity threshold (0-100)
            top_n: Return top N most similar questions
            
        Returns:
            List of similar questions with similarity scores
        """
        if not self.loaded or not self.existing_questions:
            return []

        qnorm = question.strip()
        if len(qnorm) < DEDUP_MIN_COMPARE_LENGTH:
            return []

        similarities = []
        for existing_q in self.existing_questions:
            score = self.calculate_similarity(question, existing_q["text"])
            if score >= threshold:
                similarities.append({
                    "existing_question": existing_q["text"],
                    "lesson_id": existing_q["lesson_id"],
                    "lesson_title": existing_q["lesson_title"],
                    "character": existing_q["character"],
                    "difficulty": existing_q["difficulty"],
                    "topic": existing_q["topic"],
                    "similarity": score,
                })

        # Sort by similarity (descending) and return top N
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        return similarities[:top_n]

    def check_deduplication(
        self, lesson_json: Dict[str, Any], threshold: float = 95.0
    ) -> Dict[str, Any]:
        """
        Check lesson for duplicates against existing lessons.
        
        Args:
            lesson_json: The lesson JSON to check
            threshold: Similarity threshold (default 95%)
            
        Returns:
            Deduplication report with similar lessons found
        """
        start_time = time.time()
        report = {
            "similar_lessons_found": False,
            "threshold": threshold,
            "similar_lessons": [],
            "total_questions_checked": 0,
            "processing_time": 0.0,
        }

        if not self.loaded:
            report["status"] = "SKIPPED"
            report["message"] = (
                "Lessons index not loaded. Deduplication check skipped."
            )
            return report

        # Extract questions from new lesson
        questions = self.extract_questions_from_lesson(lesson_json)
        report["total_questions_checked"] = len(questions)

        # Check each question against existing questions
        similar_by_lesson = {}
        for question in questions:
            matches = self.find_similar_questions(question, threshold=threshold)
            for match in matches:
                lesson_id = match["lesson_id"]
                if lesson_id not in similar_by_lesson:
                    similar_by_lesson[lesson_id] = {
                        "lesson_id": lesson_id,
                        "lesson_title": match["lesson_title"],
                        "character": match["character"],
                        "difficulty": match["difficulty"],
                        "topic": match["topic"],
                        "similar_questions": [],
                        "max_similarity": 0.0,
                    }
                
                similar_by_lesson[lesson_id]["similar_questions"].append({
                    "new_question": question,
                    "existing_question": match["existing_question"],
                    "similarity": match["similarity"],
                })
                
                # Track max similarity for this lesson
                if match["similarity"] > similar_by_lesson[lesson_id]["max_similarity"]:
                    similar_by_lesson[lesson_id]["max_similarity"] = match["similarity"]

        # Build final report
        if similar_by_lesson:
            report["similar_lessons_found"] = True
            report["similar_lessons"] = list(similar_by_lesson.values())
            report["status"] = "SIMILAR_LESSONS_FOUND"
        else:
            report["status"] = "PASS"

        report["processing_time"] = time.time() - start_time
        return report

    def format_dedup_report(self, report: Dict[str, Any]) -> str:
        """
        Format deduplication report for display.
        
        Args:
            report: Deduplication report from check_deduplication
            
        Returns:
            Formatted report string
        """
        lines = []

        if report.get("status") == "SKIPPED":
            lines.append("⚠️  Deduplication: SKIPPED")
            lines.append(f"    {report.get('message', 'Unknown reason')}")
            return "\n".join(lines)

        if not report.get("similar_lessons_found"):
            lines.append("✅ Deduplication: PASS")
            lines.append(f"    No similar lessons found (checked {report.get('total_questions_checked', 0)} questions)")
            return "\n".join(lines)

        # Similar lessons found
        similar_count = len(report.get("similar_lessons", []))
        lines.append(f"⚠️  Deduplication: {similar_count} SIMILAR LESSON(S) FOUND")
        
        for lesson in report.get("similar_lessons", []):
            lines.append(f"\n    Existing Lesson: {lesson['lesson_id']}")
            lines.append(f"    Title: {lesson['lesson_title']}")
            lines.append(f"    Max Similarity: {lesson['max_similarity']:.1f}%")
            lines.append(f"    Topic: {lesson['topic']}")
            lines.append(f"    Similar Questions ({len(lesson['similar_questions'])} found):")
            
            for q in lesson['similar_questions'][:3]:  # Show top 3
                lines.append(f"      - New: {q['new_question'][:60]}...")
                lines.append(f"        Existing: {q['existing_question'][:60]}...")
                lines.append(f"        Similarity: {q['similarity']:.1f}%")

        lines.append(f"\n    Processing Time: {report.get('processing_time', 0):.2f}s")
        return "\n".join(lines)
