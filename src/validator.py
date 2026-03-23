"""
Lesson validation module.
Validates generated lessons against client schema requirements.
"""

import logging
from typing import Dict, Any, List, Tuple, Optional

from src import config
from src.deduplication import DeduplicationEngine

logger = logging.getLogger(__name__)


class LessonValidator:
    """Validates lessons against client schema and business rules."""

    def __init__(self, dedup_engine: Optional[DeduplicationEngine] = None):
        """
        Initialize validator with valid enums from config.
        
        Args:
            dedup_engine: Optional deduplication engine for checking duplicates
        """
        self.valid_characters = set(config.VALID_CHARACTERS)
        self.valid_step_types = set(config.VALID_STEP_TYPES)
        self.valid_difficulties = set(config.VALID_DIFFICULTIES)
        self.dedup_engine = dedup_engine

    def validate_lesson(self, lesson_json: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate a complete lesson against all requirements.
        
        Args:
            lesson_json: The lesson JSON to validate
            
        Returns:
            Tuple of (is_valid: bool, errors: List[str])
        """
        errors = []

        # Validate structure
        if "lesson" not in lesson_json:
            errors.append("Missing 'lesson' key in root object")
            return False, errors

        if "steps" not in lesson_json:
            errors.append("Missing 'steps' key in root object")
            return False, errors

        lesson = lesson_json["lesson"]
        steps = lesson_json["steps"]

        # Validate lesson metadata
        errors.extend(self._validate_lesson_metadata(lesson))

        # Validate steps array
        errors.extend(self._validate_steps_array(steps))

        # Validate step relationships
        errors.extend(self._validate_step_relationships(steps))

        # Validate XP sum
        errors.extend(self._validate_xp_total(lesson, steps))

        # Validate character consistency
        errors.extend(self._validate_character_consistency(lesson, steps))

        return len(errors) == 0, errors

    def check_deduplication(
        self, lesson_json: Dict[str, Any], threshold: float = 95.0
    ) -> Dict[str, Any]:
        """
        Check for duplicate/similar lessons.
        
        Args:
            lesson_json: The lesson JSON to check
            threshold: Similarity threshold (default 95%)
            
        Returns:
            Deduplication report
        """
        if not self.dedup_engine:
            return {
                "status": "SKIPPED",
                "message": "Deduplication engine not initialized",
                "similar_lessons_found": False,
            }

        return self.dedup_engine.check_deduplication(lesson_json, threshold)

    def _validate_lesson_metadata(self, lesson: Dict[str, Any]) -> List[str]:
        """Validate lesson metadata fields."""
        errors = []

        # Check required fields
        required_fields = [
            "title",
            "short_title",
            "description",
            "difficulty_level",
            "estimated_minutes",
            "xp_reward",
            "character",
            "order",
            "lesson_type",
            "badge_reward",
            "items_reward",
        ]

        for field in required_fields:
            if field not in lesson:
                errors.append(f"Missing required lesson field: {field}")

        if errors:
            return errors

        # Validate types and values
        if not isinstance(lesson.get("title"), str):
            errors.append("lesson.title must be string")

        if not isinstance(lesson.get("short_title"), str):
            errors.append("lesson.short_title must be string")

        if not isinstance(lesson.get("description"), str):
            errors.append("lesson.description must be string")

        if lesson.get("difficulty_level") not in self.valid_difficulties:
            errors.append(
                f"lesson.difficulty_level must be one of {self.valid_difficulties}, "
                f"got '{lesson.get('difficulty_level')}'"
            )

        minutes = lesson.get("estimated_minutes")
        if not isinstance(minutes, int) or not (
            config.MIN_ESTIMATED_MINUTES
            <= minutes
            <= config.MAX_ESTIMATED_MINUTES
        ):
            errors.append(
                f"lesson.estimated_minutes must be {config.MIN_ESTIMATED_MINUTES}-"
                f"{config.MAX_ESTIMATED_MINUTES}, got {minutes}"
            )

        xp = lesson.get("xp_reward")
        if not isinstance(xp, int) or not (
            config.MIN_XP_REWARD <= xp <= config.MAX_XP_REWARD
        ):
            errors.append(
                f"lesson.xp_reward must be {config.MIN_XP_REWARD}-"
                f"{config.MAX_XP_REWARD}, got {xp}"
            )

        if lesson.get("character") not in self.valid_characters:
            errors.append(
                f"lesson.character '{lesson.get('character')}' not in valid "
                f"character pool of {len(self.valid_characters)} characters"
            )

        if not isinstance(lesson.get("order"), int) or lesson.get("order") < 1:
            errors.append("lesson.order must be positive integer")

        if lesson.get("lesson_type") != "lesson":
            errors.append(
                f"lesson.lesson_type must be 'lesson', got '{lesson.get('lesson_type')}'"
            )

        if not isinstance(lesson.get("badge_reward"), str):
            errors.append("lesson.badge_reward must be string")

        if not isinstance(lesson.get("items_reward"), list):
            errors.append("lesson.items_reward must be array")

        return errors

    def _validate_steps_array(self, steps: List[Dict[str, Any]]) -> List[str]:
        """Validate steps array structure."""
        errors = []

        if not isinstance(steps, list):
            errors.append("steps must be an array")
            return errors

        num_steps = len(steps)
        if num_steps != config.TOTAL_STEPS_MIN:
            errors.append(
                f"Must have exactly {config.TOTAL_STEPS_MIN} steps "
                f"(per requirement_client.md), got {num_steps}"
            )

        # Validate each step
        for idx, step in enumerate(steps):
            step_errors = self._validate_single_step(step, idx)
            errors.extend(step_errors)

        return errors

    def _validate_single_step(
        self, step: Dict[str, Any], index: int
    ) -> List[str]:
        """Validate a single step."""
        errors = []
        step_num = step.get("step_number", -1)

        # Check required fields
        required_fields = [
            "title",
            "message",
            "step_number",
            "step_type",
            "difficulty_level",
            "content",
            "xp_reward",
        ]

        for field in required_fields:
            if field not in step:
                errors.append(
                    f"Step {index}: Missing required field '{field}'"
                )

        if errors:
            return errors

        # Validate types
        if not isinstance(step.get("title"), str):
            errors.append(f"Step {step_num}: title must be string")

        if not isinstance(step.get("message"), str):
            errors.append(f"Step {step_num}: message must be string (CRITICAL)")

        if not isinstance(step.get("step_number"), int):
            errors.append(f"Step {step_num}: step_number must be integer")

        if step.get("step_type") not in self.valid_step_types:
            errors.append(
                f"Step {step_num}: step_type '{step.get('step_type')}' not in "
                f"valid types: {self.valid_step_types}"
            )

        if step.get("difficulty_level") not in self.valid_difficulties:
            errors.append(
                f"Step {step_num}: difficulty_level must be one of "
                f"{self.valid_difficulties}"
            )

        if not isinstance(step.get("xp_reward"), int) or step.get("xp_reward") < 0:
            errors.append(f"Step {step_num}: xp_reward must be non-negative integer")

        if not isinstance(step.get("content"), dict):
            errors.append(f"Step {step_num}: content must be object")
        else:
            # Validate step-type-specific content schema
            content_errors = self._validate_step_content(
                step.get("step_type"),
                step.get("content"),
                step_num
            )
            errors.extend(content_errors)

        return errors

    def _validate_step_content(
        self, step_type: str, content: Dict[str, Any], step_num: int
    ) -> List[str]:
        """Validate step content matches the schema for its type."""
        errors = []

        if step_type not in config.STEP_CONTENT_SCHEMAS:
            # Unknown step type (but this should be caught earlier)
            return errors

        schema_def = config.STEP_CONTENT_SCHEMAS[step_type]
        required_fields = schema_def.get("required", [])

        # Check required fields
        for field in required_fields:
            if field not in content:
                errors.append(
                    f"Step {step_num} ({step_type}): Missing required field '{field}'"
                )

        # Type-specific validations
        if step_type in ["intro", "completion"]:
            if "correct_feedback" in content:
                if not isinstance(content["correct_feedback"], str):
                    errors.append(
                        f"Step {step_num} ({step_type}): correct_feedback must be string"
                    )

        elif step_type == "teach":
            if "teaching_points" in content:
                if not isinstance(content["teaching_points"], list):
                    errors.append(
                        f"Step {step_num} (teach): teaching_points must be array"
                    )
                elif not all(isinstance(p, str) for p in content["teaching_points"]):
                    errors.append(
                        f"Step {step_num} (teach): all teaching_points must be strings"
                    )

        elif step_type == "true_false":
            if "question" in content and not isinstance(content["question"], str):
                errors.append(f"Step {step_num} (true_false): question must be string")
            if "answer" in content and not isinstance(content["answer"], bool):
                errors.append(f"Step {step_num} (true_false): answer must be boolean")
            if "correct_feedback" in content and not isinstance(content["correct_feedback"], str):
                errors.append(
                    f"Step {step_num} (true_false): correct_feedback must be string"
                )
            if "wrong_feedback" in content and not isinstance(content["wrong_feedback"], str):
                errors.append(
                    f"Step {step_num} (true_false): wrong_feedback must be string"
                )

        elif step_type in ["choice", "scenario", "tap_targets"]:
            if "question" in content and not isinstance(content["question"], str):
                errors.append(
                    f"Step {step_num} ({step_type}): question must be string"
                )
            if "situation" in content and not isinstance(content["situation"], str):
                errors.append(
                    f"Step {step_num} ({step_type}): situation must be string"
                )
            if "text" in content and not isinstance(content["text"], str):
                errors.append(f"Step {step_num} ({step_type}): text must be string")
            if "options" in content:
                if not isinstance(content["options"], list):
                    errors.append(
                        f"Step {step_num} ({step_type}): options must be array"
                    )
                else:
                    for idx, opt in enumerate(content["options"]):
                        if not isinstance(opt, dict):
                            errors.append(
                                f"Step {step_num} ({step_type}): option {idx} must be object"
                            )
                        else:
                            if "id" not in opt:
                                errors.append(
                                    f"Step {step_num} ({step_type}): option {idx} missing id"
                                )
                            if "text" not in opt:
                                errors.append(
                                    f"Step {step_num} ({step_type}): option {idx} missing text"
                                )
                            if "is_correct" in opt and not isinstance(opt["is_correct"], bool):
                                errors.append(
                                    f"Step {step_num} ({step_type}): option {idx} is_correct must be boolean"
                                )

        elif step_type == "fill_blank":
            if "question" in content and not isinstance(content["question"], str):
                errors.append(f"Step {step_num} (fill_blank): question must be string")
            if "answers" in content:
                if not isinstance(content["answers"], list):
                    errors.append(f"Step {step_num} (fill_blank): answers must be array")
                else:
                    for idx, ans in enumerate(content["answers"]):
                        if not isinstance(ans, dict):
                            errors.append(
                                f"Step {step_num} (fill_blank): answer {idx} must be object"
                            )

        elif step_type == "match_pairs":
            if "instruction" in content and not isinstance(content["instruction"], str):
                errors.append(
                    f"Step {step_num} (match_pairs): instruction must be string"
                )
            if "pairs" in content:
                if not isinstance(content["pairs"], list):
                    errors.append(f"Step {step_num} (match_pairs): pairs must be array")
                else:
                    for idx, pair in enumerate(content["pairs"]):
                        if not isinstance(pair, dict):
                            errors.append(
                                f"Step {step_num} (match_pairs): pair {idx} must be object"
                            )
                        else:
                            if "id" not in pair:
                                errors.append(
                                    f"Step {step_num} (match_pairs): pair {idx} missing id"
                                )
                            if "left" not in pair:
                                errors.append(
                                    f"Step {step_num} (match_pairs): pair {idx} missing left"
                                )
                            if "right" not in pair:
                                errors.append(
                                    f"Step {step_num} (match_pairs): pair {idx} missing right"
                                )

        elif step_type in ["sorting", "drag_drop"]:
            if "instruction" in content and not isinstance(content["instruction"], str):
                errors.append(
                    f"Step {step_num} ({step_type}): instruction must be string"
                )
            if "categories" in content:
                if not isinstance(content["categories"], dict):
                    errors.append(
                        f"Step {step_num} ({step_type}): categories must be object"
                    )
                else:
                    if len(content["categories"]) < 2 or len(content["categories"]) > 4:
                        errors.append(
                            f"Step {step_num} ({step_type}): categories must have 2-4 buckets"
                        )
            if "items" in content:
                if not isinstance(content["items"], list):
                    errors.append(
                        f"Step {step_num} ({step_type}): items must be array"
                    )

        elif step_type == "sequence":
            if "instruction" in content and not isinstance(content["instruction"], str):
                errors.append(f"Step {step_num} (sequence): instruction must be string")
            if "items" in content:
                if not isinstance(content["items"], list):
                    errors.append(f"Step {step_num} (sequence): items must be array")

        elif step_type == "word_builder":
            if "instruction" in content and not isinstance(content["instruction"], str):
                errors.append(
                    f"Step {step_num} (word_builder): instruction must be string"
                )
            if "letters" in content:
                if not isinstance(content["letters"], list):
                    errors.append(f"Step {step_num} (word_builder): letters must be array")
            if "word" in content and not isinstance(content["word"], str):
                errors.append(f"Step {step_num} (word_builder): word must be string")

        elif step_type == "slider":
            if "question" in content and not isinstance(content["question"], str):
                errors.append(f"Step {step_num} (slider): question must be string")
            if "min" in content and not isinstance(content["min"], int):
                errors.append(f"Step {step_num} (slider): min must be integer")
            if "max" in content and not isinstance(content["max"], int):
                errors.append(f"Step {step_num} (slider): max must be integer")
            if "default" in content and not isinstance(content["default"], int):
                errors.append(f"Step {step_num} (slider): default must be integer")

        elif step_type == "poll":
            if "text" in content and not isinstance(content["text"], str):
                errors.append(f"Step {step_num} (poll): text must be string")
            if "options" in content:
                if not isinstance(content["options"], list):
                    errors.append(f"Step {step_num} (poll): options must be array")

        elif step_type == "reflection":
            if "prompt" in content and not isinstance(content["prompt"], str):
                errors.append(f"Step {step_num} (reflection): prompt must be string")

        elif step_type == "affirmation":
            if "text" in content and not isinstance(content["text"], str):
                errors.append(f"Step {step_num} (affirmation): text must be string")
            if "instruction" in content and not isinstance(content["instruction"], str):
                errors.append(
                    f"Step {step_num} (affirmation): instruction must be string"
                )

        elif step_type == "power_move":
            if "options" in content:
                if not isinstance(content["options"], list):
                    errors.append(f"Step {step_num} (power_move): options must be array")

        elif step_type == "quiz":
            if "text" in content and not isinstance(content["text"], str):
                errors.append(f"Step {step_num} (quiz): text must be string")
            if "options" in content:
                if not isinstance(content["options"], list):
                    errors.append(f"Step {step_num} (quiz): options must be array")
            if "answer" in content and not isinstance(content["answer"], str):
                errors.append(f"Step {step_num} (quiz): answer must be string")

        elif step_type == "video":
            if "video_url" in content and not isinstance(content["video_url"], str):
                errors.append(f"Step {step_num} (video): video_url must be string")

        return errors

    def _validate_step_relationships(
        self, steps: List[Dict[str, Any]]
    ) -> List[str]:
        """Validate relationships between steps."""
        errors = []

        if not steps:
            return errors

        # Verify step 0 is intro
        if steps[0].get("step_type") != "intro":
            errors.append(
                f"Step 0 must be type 'intro', got '{steps[0].get('step_type')}'"
            )

        if steps[0].get("step_number") != 0:
            errors.append("Step 0 must have step_number=0")

        if steps[0].get("xp_reward") != 0:
            errors.append("Step 0 (intro) must have xp_reward=0")

        # Verify step 1 is teach
        if len(steps) > 1:
            step_1 = steps[1]
            if step_1.get("step_type") != "teach":
                errors.append(
                    f"Step 1 must be type 'teach', got '{step_1.get('step_type')}'"
                )
            if step_1.get("step_number") != 1:
                errors.append("Step 1 must have step_number=1")

        # Verify last step is completion
        last_idx = len(steps) - 1
        last_step = steps[last_idx]
        expected_step_num = last_idx

        if last_step.get("step_type") != "completion":
            errors.append(
                f"Step {last_idx} must be type 'completion', "
                f"got '{last_step.get('step_type')}'"
            )

        if last_step.get("step_number") != expected_step_num:
            errors.append(
                f"Last step should have step_number={expected_step_num}, "
                f"got {last_step.get('step_number')}"
            )

        if last_step.get("xp_reward") != 0:
            errors.append(f"Step {last_idx} (completion) must have xp_reward=0")

        # Check for duplicate step types in steps 1-8
        if len(steps) > 1:
            interactive_steps = steps[1 : min(9, len(steps) - 1)]
            step_types = [s.get("step_type") for s in interactive_steps]
            duplicates = [t for t in step_types if step_types.count(t) > 1]

            if duplicates:
                unique_dups = list(set(duplicates))
                errors.append(
                    f"Duplicate step types in steps 1-8: {unique_dups}"
                )

        return errors

    def _validate_xp_total(
        self, lesson: Dict[str, Any], steps: List[Dict[str, Any]]
    ) -> List[str]:
        """Validate XP total matches sum of step rewards."""
        errors = []

        step_xp_sum = sum(s.get("xp_reward", 0) for s in steps)
        lesson_xp = lesson.get("xp_reward", 0)

        if step_xp_sum != lesson_xp:
            errors.append(
                f"XP mismatch: lesson.xp_reward={lesson_xp} but "
                f"sum of step rewards={step_xp_sum}"
            )

        if not (config.MIN_XP_REWARD <= step_xp_sum <= config.MAX_XP_REWARD):
            errors.append(
                f"Total XP ({step_xp_sum}) must be {config.MIN_XP_REWARD}-"
                f"{config.MAX_XP_REWARD}"
            )

        return errors

    def _validate_character_consistency(
        self, lesson: Dict[str, Any], steps: List[Dict[str, Any]]
    ) -> List[str]:
        """Validate character is consistent across all steps."""
        errors: List[str] = []

        def normalize_char_slug(value: Any) -> str:
            if value is None:
                return ""
            return str(value).strip().lstrip("-").lower()

        def normalize_for_compare(text: str) -> str:
            # Compare in a punctuation/space-insensitive way.
            # This lets "aeris-greenbloom" match "Aeris Greenbloom".
            return "".join(ch for ch in str(text).lower() if ch.isalnum())

        lesson_character = normalize_char_slug(lesson.get("character"))
        if not lesson_character:
            return errors
        lesson_character_norm = normalize_for_compare(lesson_character)

        intro = steps[0] if steps else {}
        if not isinstance(intro.get("message"), str):
            errors.append("Step 0 (intro): message must be string for character checks")
        else:
            # Intro greeting must be bracketed (system prompt requirement).
            # We intentionally keep this check lightweight to avoid false negatives.
            msg = intro["message"].strip()
            if not msg.startswith("["):
                errors.append("Step 0 (intro): message must start with a bracketed greeting")
            if lesson_character_norm not in normalize_for_compare(msg):
                errors.append(
                    "Step 0 (intro): message must reference the selected character"
                )

        # Teach step must mention the character slug in its narration.
        if len(steps) > 1:
            teach_step = steps[1]
            teach_msg = teach_step.get("message", "")
            content = teach_step.get("content") or {}
            teaching_points = content.get("teaching_points") if isinstance(content, dict) else None
            if isinstance(teaching_points, list):
                # Client expects an in-depth teach step; enforce a minimum.
                if len([p for p in teaching_points if isinstance(p, str) and p.strip()]) < 3:
                    errors.append("Step 1 (teach): teaching_points must have at least 3 non-empty items")

                # Character reference can appear either in the narration message
                # or inside teaching_points (both are acceptable).
                joined = " ".join([p for p in teaching_points if isinstance(p, str)])
                teach_ref_in_points = lesson_character_norm in normalize_for_compare(joined)
            else:
                teach_ref_in_points = False

            teach_ref_in_msg = (
                isinstance(teach_msg, str)
                and lesson_character_norm in normalize_for_compare(teach_msg)
            )

            if not (teach_ref_in_msg or teach_ref_in_points):
                errors.append(
                    "Step 1 (teach): teach step must reference the selected character"
                )
        return errors
