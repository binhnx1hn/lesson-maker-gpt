"""
OpenAI API client wrapper for Lesson Maker.
Handles API communication with GPT-4o for lesson generation.
"""

import json
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
from collections import Counter
from functools import lru_cache
import random
import logging

from openai import OpenAI, RateLimitError, APIError

from src import config

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _rebalance_interactive_xp(steps: list, idxs: list, lo: int, hi: int) -> None:
    """Redistribute XP across interactive steps so total lands in [lo, hi]."""
    from math import floor

    cur = sum(int(steps[i].get("xp_reward") or 0) for i in idxs)
    target = max(lo, min(hi, cur))
    n = len(idxs)
    if n == 0:
        return
    if cur == 0:
        base, rem = divmod(target, n)
        for j, i in enumerate(idxs):
            steps[i]["xp_reward"] = base + (1 if j < rem else 0)
        return
    weights = [max(1, int(steps[i].get("xp_reward") or 0)) for i in idxs]
    wsum = sum(weights)
    floats = [target * w / wsum for w in weights]
    floors = [floor(x) for x in floats]
    remainder = target - sum(floors)
    order = sorted(
        range(n),
        key=lambda k: floats[k] - floors[k],
        reverse=True,
    )
    for r in range(remainder):
        floors[order[r % n]] += 1
    for j, i in enumerate(idxs):
        steps[i]["xp_reward"] = max(0, floors[j])


def apply_xp_consistency(lesson_json: Dict[str, Any]) -> None:
    """
    Align lesson.xp_reward with step XP sums and keep total in config range.
    Mutates lesson_json in place.
    """
    lesson = lesson_json.get("lesson")
    steps = lesson_json.get("steps")
    if not isinstance(lesson, dict) or not isinstance(steps, list) or len(steps) < 2:
        return

    idxs = list(range(1, len(steps) - 1))
    cur = sum(int(steps[i].get("xp_reward") or 0) for i in idxs)
    lo, hi = config.MIN_XP_REWARD, config.MAX_XP_REWARD
    if cur < lo or cur > hi:
        _rebalance_interactive_xp(steps, idxs, lo, hi)

    total = sum(int(s.get("xp_reward") or 0) for s in steps)
    lesson["xp_reward"] = total


class _LessonMakerBaseClient:
    """OpenAI client for generating lessons with retry logic."""

    def __init__(self):
        """Initialize OpenAI client with API key from config."""
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.model = config.OPENAI_MODEL
        self.max_retries = 3
        self.retry_delay = 5  # seconds

    def load_system_prompt(self) -> str:
        """
        Load the system prompt from system-prompt.md file.
        
        Returns:
            str: The system prompt content
        """
        # Resolve next to this module first, then cwd (works regardless of repo folder name)
        candidates = [
            Path(__file__).resolve().parent.parent / "docs" / "SYSTEM-PROMPT-v2.md",
            Path(__file__).resolve().parent.parent / "system-prompt.md",
            Path.cwd() / "docs" / "SYSTEM-PROMPT-v2.md",
            Path.cwd() / "system-prompt.md",
        ]
        for prompt_path in candidates:
            if prompt_path.is_file():
                with open(prompt_path, "r", encoding="utf-8") as f:
                    content = f.read()
                logger.info("System prompt loaded from %s", prompt_path)
                return content
        logger.error("system-prompt.md not found (tried: %s)", candidates)
        raise FileNotFoundError("system-prompt.md not found in docs/ or cwd")


@lru_cache(maxsize=1)
def _load_lessons_index(index_path: str = "lessons-index.json") -> Dict[str, Any]:
    """
    Load lessons-index.json once per process.
    Used for character selection that better matches the topic.
    """
    raw = Path(index_path)
    candidates: List[Path] = []
    if raw.is_absolute():
        candidates.append(raw)
    else:
        candidates.extend(
            [
                Path.cwd() / raw,
                Path(__file__).resolve().parent / raw,
                Path(__file__).resolve().parent.parent / raw,
            ]
        )
    for c in candidates:
        if c.is_file():
            with open(c, "r", encoding="utf-8") as f:
                return json.load(f)
    # If we can't find it, raise to surface the issue early.
    raise FileNotFoundError(f"lessons index not found. Tried: {candidates}")


def _normalize_character_slug(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip().lstrip("-").lower()


def _topic_prefix_score(topic_parts: List[str], key_parts: List[str]) -> int:
    """
    Score based on common prefix length.
    Example: topic_parts=['uk-year_7-science-lab','en','20-space-physics']
             key_parts=['uk-year_7-science-lab','en']
    """
    score = 0
    for i in range(min(len(topic_parts), len(key_parts))):
        if topic_parts[i] == key_parts[i]:
            score += 1
        else:
            break
    return score


def _select_character_for_topic(topic: str) -> str:
    """
    Select a character slug based on existing corpus distribution for the closest topic bucket.
    Falls back to random if index isn't available or doesn't contain usable data.
    """
    valid_set = set(config.VALID_CHARACTERS)
    try:
        index_data = _load_lessons_index()
    except Exception:
        return random.choice(config.VALID_CHARACTERS)

    topic_parts = [p for p in str(topic).strip().strip("/").split("/") if p]
    if not topic_parts:
        return random.choice(config.VALID_CHARACTERS)

    best_key = None
    best_score = -1
    for key in index_data.keys():
        key_parts = [p for p in str(key).strip().strip("/").split("/") if p]
        score = _topic_prefix_score(topic_parts, key_parts)
        if score > best_score:
            best_score = score
            best_key = key

    if not best_key:
        return random.choice(config.VALID_CHARACTERS)

    lessons = index_data.get(best_key, {}).get("lessons", []) if isinstance(index_data.get(best_key), dict) else []
    characters: List[str] = []
    for lesson in lessons:
        if not isinstance(lesson, dict):
            continue
        slug = _normalize_character_slug(lesson.get("character"))
        if slug in valid_set:
            characters.append(slug)

    if not characters:
        return random.choice(config.VALID_CHARACTERS)

    counts = Counter(characters)
    top = counts.most_common(5)
    # Pick among the top to keep variety while staying corpus-aligned.
    chosen_pool = [slug for slug, _ in top[:3]] if top else list(valid_set)
    return random.choice(chosen_pool)


class LessonMakerClient(_LessonMakerBaseClient):
    """
    Backwards-compatible extension of LessonMakerClient with better character selection,
    plus extra generation modes (fix, batch helpers).
    """

    def propose_lesson_titles(
        self,
        topic: str,
        chapter_description: Optional[str],
        difficulty: str,
        num_lessons: int,
    ) -> List[Dict[str, str]]:
        """
        Propose distinct lesson titles + short descriptions for a chapter.
        """
        system_prompt = (
            "You are an expert curriculum author for Elysian Minds. "
            "Return ONLY valid JSON (no markdown). "
            "Output format: "
            "{\"lessons\":[{\"title\":\"...\",\"description\":\"...\"}, ...]} "
            f"The array length MUST be exactly {num_lessons}."
        )
        user_prompt = (
            f"Topic chapter: {topic}\n"
            f"Chapter description / hook: {chapter_description or 'Generate based on the topic.'}\n"
            f"Difficulty: {difficulty}\n\n"
            "Create lesson concepts that are distinct from each other but share the same chapter theme. "
            "Titles should be 2-6 words suitable for kids (7-12). "
            "Descriptions should be exactly 1 exciting sentence hook. "
            "Avoid repeating the same wording or phrase between lessons."
        )

        for attempt in range(self.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.7,
                    max_tokens=1500,
                )
                response_text = response.choices[0].message.content
                parsed = self._parse_json_response(response_text)
                lessons = parsed.get("lessons", []) if isinstance(parsed, dict) else []
                if not isinstance(lessons, list) or len(lessons) != num_lessons:
                    raise ValueError("Invalid lesson list size returned by model")
                return lessons
            except Exception as e:
                if attempt >= self.max_retries - 1:
                    raise
                time.sleep(self.retry_delay)

        raise APIError("Failed to propose titles after maximum retries")

    def fix_existing_lesson(
        self,
        existing_lesson_json: Dict[str, Any],
        fix_instructions: str,
        topic: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Fix an existing lesson by applying instructions while preserving required structure.
        """
        system_prompt = self.load_system_prompt()
        lesson = existing_lesson_json.get("lesson", {}) if isinstance(existing_lesson_json, dict) else {}
        character = lesson.get("character")
        title = lesson.get("title") or "Untitled Lesson"
        description = lesson.get("description")
        difficulty = lesson.get("difficulty_level") or "medium"
        order = lesson.get("order") or 1

        user_prompt = (
            f"Fix the following existing lesson JSON.\n\n"
            f"Topic (if known): {topic or 'not provided'}\n"
            f"Lesson title: {title}\n"
            f"Lesson description: {description or 'not provided'}\n"
            f"Difficulty: {difficulty}\n"
            f"Order: {order}\n"
            f"Character (MUST remain the same): {character}\n\n"
            f"Fix instructions:\n{fix_instructions}\n\n"
            "Rules you MUST satisfy:\n"
            "- Output ONLY the updated lesson JSON object (same schema).\n"
            "- Keep lesson.character unchanged.\n"
            "- Step 0 must be intro (step_number 0, xp_reward 0), message must start with a bracketed greeting and include the character slug.\n"
            "- Step 1 must be teach (step_number 1), teach narration + teaching_points must reference the character.\n"
            "- Step 9 must be completion (last step, xp_reward 0).\n"
            "- Total steps must be exactly 10 and steps 1-8 must have unique step_type values.\n\n"
            f"Existing lesson JSON:\n{json.dumps(existing_lesson_json, ensure_ascii=False)}"
        )

        for attempt in range(self.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.6,
                    max_tokens=4500,
                )
                response_text = response.choices[0].message.content
                lesson_json = self._parse_json_response(response_text)
                apply_xp_consistency(lesson_json)
                return lesson_json
            except Exception:
                if attempt >= self.max_retries - 1:
                    raise
                time.sleep(self.retry_delay)

        raise APIError("Failed to fix lesson after maximum retries")

    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """
        Parse JSON from GPT response.
        GPT should output raw JSON, but handle potential formatting issues.
        
        Args:
            response_text: Raw response from GPT-4o
            
        Returns:
            Dict containing parsed lesson JSON
            
        Raises:
            json.JSONDecodeError: If response is not valid JSON
        """
        # Try direct parsing first
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            pass

        # Try removing markdown code fences if present
        if response_text.startswith("```"):
            lines = response_text.split("\n")
            # Remove first line (```json) and last line (```)
            json_content = "\n".join(lines[1:-1])
            if json_content.startswith("```"):
                json_content = "\n".join(lines[2:-1])
            return json.loads(json_content)

        # If all parsing attempts fail, raise error with context
        logger.error(f"Failed to parse JSON response: {response_text[:200]}")
        raise json.JSONDecodeError(
            "Could not parse GPT response as JSON",
            response_text,
            0,
        )

    def generate_lesson(
        self,
        topic: str,
        title: str,
        description: Optional[str] = None,
        difficulty: str = "medium",
        character: Optional[str] = None,
        order: int = 1,
    ) -> Dict[str, Any]:
        """
        Generate a lesson using GPT-4o with retry logic.
        
        Args:
            topic: Topic path (e.g., "mind-mastery/mindset-confidence")
            title: Lesson title
            description: Optional lesson description/hook
            difficulty: Difficulty level (easy, medium, hard)
            character: Optional character slug (randomly selected if not provided)
            order: Position in topic sequence
            
        Returns:
            Dict containing the generated lesson JSON
            
        Raises:
            APIError: If OpenAI API fails after retries
        """
        system_prompt = self.load_system_prompt()

        chosen_character = character
        if not chosen_character:
            chosen_character = _select_character_for_topic(topic)

        # Build user prompt
        user_prompt = f"""Generate a lesson with these parameters:
- Topic: {topic}
- Title: {title}
- Description: {description or 'Generate an engaging hook'}
- Difficulty: {difficulty}
- Character (FIXED): {chosen_character}
- Order: {order}

Follow the system prompt section "UNIQUENESS VS EXISTING LESSONS": every learner-facing string must be specific to this topic, title, and character voice. Avoid generic stock lines that could match other lessons word-for-word when extracted for deduplication (messages, questions, options, sorting/drag_drop items, teaching_points, reflection prompts, etc.).

Output ONLY valid JSON (no markdown, no explanations)."""

        logger.info(f"Generating lesson: {title}")
        logger.info(f"  Topic: {topic}")
        logger.info(f"  Difficulty: {difficulty}")
        logger.info(f"  Character: {chosen_character}")

        user_prompt += (
            "\n\nHard writing constraints (must follow exactly):\n"
            "- Step 0 intro message MUST start with a bracketed greeting like [Hello!...].\n"
            "- Step 0 intro message MUST include the character slug EXACTLY as provided: "
            f"{chosen_character}\n"
            "- Step 1 teach step MUST be teach (step_number=1) and the teaching narration (step.message)\n"
            "  MUST include the character slug EXACTLY as provided.\n"
            "- teach.teaching_points must have at least 3 non-empty bullet items and reference the character.\n"
        )

        # Retry logic for API calls
        for attempt in range(self.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.7,
                    max_tokens=4000,
                )

                response_text = response.choices[0].message.content
                lesson_json = self._parse_json_response(response_text)
                apply_xp_consistency(lesson_json)

                logger.info(f"✓ Lesson generated successfully")
                logger.info(
                    f"  XP Reward: {lesson_json.get('lesson', {}).get('xp_reward')}"
                )
                logger.info(
                    f"  Character: {lesson_json.get('lesson', {}).get('character')}"
                )
                logger.info(
                    f"  Steps: {len(lesson_json.get('steps', []))}"
                )

                return lesson_json

            except RateLimitError as e:
                if attempt < self.max_retries - 1:
                    wait_time = self.retry_delay * (2 ** attempt)
                    logger.warning(
                        f"Rate limited. Retrying in {wait_time} seconds... "
                        f"(attempt {attempt + 1}/{self.max_retries})"
                    )
                    time.sleep(wait_time)
                else:
                    logger.error(f"Rate limit exceeded after {self.max_retries} attempts")
                    raise

            except APIError as e:
                if attempt < self.max_retries - 1:
                    logger.warning(
                        f"API error: {str(e)}. Retrying... "
                        f"(attempt {attempt + 1}/{self.max_retries})"
                    )
                    time.sleep(self.retry_delay)
                else:
                    logger.error(f"API error after {self.max_retries} attempts: {str(e)}")
                    raise

        raise APIError("Failed to generate lesson after maximum retries")
