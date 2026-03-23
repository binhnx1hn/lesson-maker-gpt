"""
Validators module - Step-by-step content validators
"""

import re
from django.core.exceptions import ValidationError

# Steps with options containing is_correct (select correct option)
OPTION_CORRECT_STEPS = frozenset({"choice", "scenario", "tap_targets"})

# Steps with options but any valid selection is correct
OPTION_ANY_VALID_STEPS = frozenset({"poll", "power_move"})

# Steps with category-based placements
CATEGORY_PLACEMENT_STEPS = frozenset({"drag_drop", "sorting"})

# Steps that don't require answers (always "correct")
NO_ANSWER_STEPS = frozenset({"intro", "completion", "teach", "video", "affirmation"})


# ============================================================
# Feedback ID Validator
# ============================================================


def validate_feedback_id(step, feedback_id: str):
    """Validate that feedback_id is valid for the given step type.

    Valid feedback_ids by step type:
    - OPTION_ANY_VALID_STEPS (poll, power_move): option_id from content["options"]
    - OPTION_CORRECT_STEPS (choice, scenario, tap_targets): "correct" or "wrong-{option_id}"
    - NO_ANSWER_STEPS: "correct" only
    - All other steps: "correct" or "wrong"

    Raises:
        ValidationError: If feedback_id is invalid for the step type.
    """
    step_type = step.step_type
    content = step.content

    valid_ids = _get_valid_feedback_ids(step_type, content)

    if feedback_id not in valid_ids:
        raise ValidationError(
            {
                "feedback_id": f"Invalid feedback_id '{feedback_id}' for step type '{step_type}'. "
                f"Valid options: {sorted(valid_ids)}",
            },
        )


def _get_valid_feedback_ids(step_type: str, content: dict) -> set[str]:
    """Return the set of valid feedback_ids for a step type and content."""
    # Steps without answers only have "correct" feedback
    if step_type in NO_ANSWER_STEPS:
        return {"correct"}

    # OPTION_ANY_VALID_STEPS: feedback is per-option (option_id as feedback_id)
    if step_type in OPTION_ANY_VALID_STEPS:
        options = content.get("options", [])
        return {str(option.get("id", "")) for option in options if option.get("id")}

    # OPTION_CORRECT_STEPS: "correct" and "wrong-{option_id}" for each option
    if step_type in OPTION_CORRECT_STEPS:
        options = content.get("options", [])
        valid_ids = {"correct"}
        for option in options:
            option_id = option.get("id")
            if option_id:
                valid_ids.add(f"wrong-{option_id}")
        return valid_ids

    # All other interactive steps: "correct" and "wrong"
    return {"correct", "wrong"}


# ============================================================
# Main Validator Entry Point
# ============================================================


def validate_lesson_step_content(step_type: str, content: dict) -> bool:
    """Validate the content of a lesson step based on its type."""
    validator = globals().get(f"validate_{step_type}_content")
    if callable(validator):
        step_fields = validator(content)
        content_fields = list(content.keys())
        for field in content_fields:
            if field not in step_fields:  # pragma: no cover
                content.pop(field)


# ============================================================
# Validation Helpers
# ============================================================


def _extract_option_feedback(
    options: list,
    content: dict,
    correct_key: str = "is_correct",
) -> tuple[bool, dict]:
    """Extract feedback from options into correct_feedback and wrong_feedback.

    Returns (has_correct, wrong_feedback_dict).
    """
    wrong_feedback = {}
    has_correct = False

    for option in options:
        if "feedback" in option:
            if option[correct_key]:
                has_correct = True
                content["correct_feedback"] = option["feedback"]
            else:
                wrong_feedback[str(option["id"])] = option["feedback"]
            del option["feedback"]
        elif option[correct_key]:
            has_correct = True

    return has_correct, wrong_feedback


def _validate_options_have_required_fields(options: list, option_fields: tuple, step_name: str):
    """Validate that all options have required fields and unique IDs."""
    seen_ids = set()
    for option in options:
        if not all(k in option for k in option_fields):  # pragma: no cover
            raise ValidationError(f"Each option must include {', '.join(repr(f) for f in option_fields)} fields.")

        option_id = str(option["id"])
        if option_id in seen_ids:
            raise ValidationError(f"{step_name}: Duplicate option id '{option_id}' found.")
        seen_ids.add(option_id)


def _validate_option_correct_content(
    content: dict,
    step_name: str,
    required_fields: list[str],
    option_fields: tuple = ("id", "text", "is_correct"),
) -> list[str]:
    """Centralized validation for steps with options containing is_correct.

    Used by: choice, scenario, tap_targets
    """
    step_fields = [*required_fields, "options", "correct_feedback", "wrong_feedback"]

    for field in [*required_fields, "options"]:
        if field not in content:
            raise ValidationError(f"{step_name} content must include '{field}' field.")

    options = content["options"]
    if not isinstance(options, list) or len(options) < 2:
        raise ValidationError(f"{step_name} 'options' field must be a list with at least two options.")

    _validate_options_have_required_fields(options, option_fields, step_name)

    has_correct, wrong_feedback = _extract_option_feedback(options, content)

    if not has_correct:
        raise ValidationError("At least one option must be marked as correct.")

    if wrong_feedback:
        content["wrong_feedback"] = wrong_feedback
    elif "wrong_feedback" not in content:
        content["wrong_feedback"] = {}

    if "correct_feedback" not in content:
        content["correct_feedback"] = ""

    return step_fields


def _validate_category_placement_content(
    content: dict,
    step_name: str,
) -> list[str]:
    """Centralized validation for category placement steps.

    Used by: drag_drop, sorting
    """
    step_fields = ["instruction", "categories", "items", "correct_feedback", "wrong_feedback"]

    for field in ["instruction", "categories", "items", "correct_feedback"]:
        if field not in content:
            raise ValidationError(f"{step_name} content must include '{field}' field.")

    items = content["items"]
    if not isinstance(items, list) or len(items) < 2:
        raise ValidationError(f"{step_name} 'items' field must be a list with at least two items.")

    categories = content["categories"]
    if not isinstance(categories, dict) or not (2 <= len(categories) <= 4):
        raise ValidationError(f"{step_name} 'categories' field must be a dict with 2 to 4 categories.")

    _validate_categories_items_match(categories, items)

    # Ensure wrong_feedback exists
    if "wrong_feedback" not in content:
        content["wrong_feedback"] = "Not quite! Give it another try."

    return step_fields


def _validate_categories_items_match(categories: dict, items: list):
    """Validate that all items in categories exist in items list.

    Items are allowed to exist without belonging to any category (distractors).

    Raises ValidationError if validation fails.
    """
    items_set = set(items)

    for cat_label, cat_items in categories.items():
        if not isinstance(cat_items, list):  # pragma: no cover
            raise ValidationError(f"Category '{cat_label}' items must be a list.")
        for item in cat_items:
            if item not in items_set:
                raise ValidationError(f"Item '{item}' in category '{cat_label}' does not exist in items list.")


def _validate_unique_ids_and_positions(items: list, step_name: str):
    """Validate that item IDs are unique and positions are sequential starting from 1.

    Raises ValidationError if validation fails.
    """
    seen_ids = set()
    seen_positions = set()

    for item in items:
        # Check for duplicate IDs
        item_id = str(item["id"])
        if item_id in seen_ids:
            raise ValidationError(f"{step_name}: Duplicate item id '{item_id}' found.")
        seen_ids.add(item_id)

        # Check for duplicate positions
        position = item["position"]
        if position in seen_positions:
            raise ValidationError(f"{step_name}: Duplicate position '{position}' found.")
        seen_positions.add(position)

    # Ensure positions are sequential starting from 1
    expected_positions = set(range(1, len(items) + 1))
    if seen_positions != expected_positions:
        raise ValidationError(
            f"{step_name}: Positions must be sequential from 1 to {len(items)}. Found: {sorted(seen_positions)}",
        )


def validate_affirmation_content(content: dict) -> list:
    """Validate content for affirmation step."""
    step_fields = ["text", "instruction", "correct_feedback"]
    for field in step_fields:
        if field not in content:
            raise ValidationError(f"Affirmation content must include '{field}' field.")

    return step_fields


def validate_choice_content(content: dict) -> list:
    """Validate content for choice step."""
    return _validate_option_correct_content(
        content=content,
        step_name="Choice",
        required_fields=["question"],
    )


def validate_drag_drop_content(content: dict) -> list:
    """Validate content for drag and drop step."""
    return _validate_category_placement_content(content, "Drag and Drop")


def validate_fill_blank_content(content: dict) -> list:  # noqa: C901
    """Validate content for fill-in-the-blank step."""
    step_fields = ["question", "answers", "correct_feedback", "wrong_feedback"]
    for field in ["question", "answers", "correct_feedback"]:
        if field not in content:
            raise ValidationError(f"Fill-in-the-blank content must include '{field}' field.")

    answers = content["answers"]
    if not isinstance(answers, list) or len(answers) == 0:
        raise ValidationError("Fill-in-the-blank 'answers' field must be a non-empty list.")

    seen_ids = set()
    for answer in answers:
        if not all(k in answer for k in ("id", "text")):  # pragma: no cover
            raise ValidationError("Each answer must include 'id' and 'text' fields.")

        # Check for duplicate IDs
        answer_id = str(answer["id"])
        if answer_id in seen_ids:
            raise ValidationError(f"Duplicate answer id '{answer_id}' found.")
        seen_ids.add(answer_id)

    # Validate placeholder format: must be {{id}}
    question = content["question"]
    placeholders = set(re.findall(r"\{\{(\d+)\}\}", question))
    if placeholders != seen_ids:
        missing = seen_ids - placeholders
        extra = placeholders - seen_ids
        errors = []
        if missing:
            errors.append(f"Missing placeholders for answer ids: {missing}")
        if extra:
            errors.append(f"Unknown placeholder ids: {extra}")
        raise ValidationError(f"Fill-in-the-blank placeholder mismatch. {' '.join(errors)}")

    # Ensure wrong_feedback exists
    if "wrong_feedback" not in content:
        content["wrong_feedback"] = "That's not quite right. Try again!"

    return step_fields


def validate_intro_content(content: dict) -> list:
    """Validate content for intro step."""
    step_fields = ["correct_feedback"]
    for field in step_fields:
        if field not in content:
            raise ValidationError(f"Intro content must include '{field}' field.")

    return step_fields


def validate_match_pairs_content(content: dict) -> list:
    """Validate content for match pairs step."""
    step_fields = ["instruction", "pairs", "correct_feedback", "wrong_feedback"]
    for field in ["instruction", "pairs", "correct_feedback"]:
        if field not in content:
            raise ValidationError(f"Match Pairs content must include '{field}' field.")

    pairs = content["pairs"]
    if not isinstance(pairs, list) or len(pairs) < 2:
        raise ValidationError("Match Pairs 'pairs' field must be a list with at least two pairs.")

    seen_ids = set()
    seen_lefts = set()
    seen_rights = set()
    for pair in pairs:
        if not all(k in pair for k in ("id", "left", "right")):  # pragma: no cover
            raise ValidationError("Each pair must include 'id', 'left', and 'right' fields.")

        # Check for duplicate IDs
        pair_id = str(pair["id"])
        if pair_id in seen_ids:
            raise ValidationError(f"Duplicate pair id '{pair_id}' found.")
        seen_ids.add(pair_id)

        # Check for duplicate left/right values
        if pair["left"] in seen_lefts:
            raise ValidationError(f"Duplicate left value '{pair['left']}' found.")
        seen_lefts.add(pair["left"])

        if pair["right"] in seen_rights:  # pragma: no cover
            raise ValidationError(f"Duplicate right value '{pair['right']}' found.")
        seen_rights.add(pair["right"])

    # Ensure wrong_feedback exists
    if "wrong_feedback" not in content:
        content["wrong_feedback"] = "You were close! Give it another try."

    return step_fields


def validate_poll_content(content: dict) -> list:
    """Validate content for poll step."""
    step_fields = ["text", "options", "correct_feedback"]
    for field in step_fields:
        if field not in content:
            raise ValidationError(f"Poll content must include '{field}' field.")

    options = content["options"]
    if not isinstance(options, list) or len(options) < 2:  # pragma: no cover
        raise ValidationError("Poll 'options' field must be a list with at least two options.")

    seen_ids = set()
    for option in options:
        if not all(k in option for k in ("id", "text")):  # pragma: no cover
            raise ValidationError("Each option must include 'id' and 'text' fields.")

        # Check for duplicate IDs
        option_id = str(option["id"])
        if option_id in seen_ids:
            raise ValidationError(f"Poll: Duplicate option id '{option_id}' found.")
        seen_ids.add(option_id)

    return step_fields


def validate_power_move_content(content: dict) -> list:
    """Validate content for power move step.

    Normalizes options to extract feedback into correct_feedback dict.
    """
    step_fields = ["options", "correct_feedback"]
    if "options" not in content:
        raise ValidationError("Power Move content must include 'options' field.")

    options = content["options"]
    if not isinstance(options, list) or len(options) < 1:
        raise ValidationError("Power Move 'options' field must be a list with at least one option.")

    correct_feedback = {}
    seen_ids = set()
    for option in options:
        if not all(k in option for k in ("id", "name", "description", "icon")):
            raise ValidationError("Each option must include 'id', 'name', 'description', and 'icon' fields.")

        # Check for duplicate IDs
        option_id = str(option["id"])
        if option_id in seen_ids:  # pragma: no cover
            raise ValidationError(f"Power Move: Duplicate option id '{option_id}' found.")
        seen_ids.add(option_id)

        # Extract feedback if present
        if "feedback" in option:
            correct_feedback[option_id] = option["feedback"]
            del option["feedback"]

    # Set correct_feedback if we extracted any
    if correct_feedback:
        content["correct_feedback"] = correct_feedback
    elif "correct_feedback" not in content:
        content["correct_feedback"] = {}

    return step_fields


def validate_quiz_content(content: dict) -> list:
    """Validate content for quiz step."""
    step_fields = ["text", "options", "answer", "correct_feedback"]
    for field in ["text", "options", "answer", "correct_feedback"]:
        if field not in content:
            raise ValidationError(f"Quiz content must include '{field}' field.")

    options = content["options"]
    if not isinstance(options, list) or len(options) < 2:  # pragma: no cover
        raise ValidationError("Quiz 'options' field must be a list with at least two options.")

    # Validate option structure (id, text)
    seen_ids = set()
    for option in options:
        if not isinstance(option, dict) or "id" not in option or "text" not in option:  # pragma: no cover
            raise ValidationError("Quiz options must have 'id' and 'text' fields.")
        option_id = str(option["id"])
        if option_id in seen_ids:  # pragma: no cover
            raise ValidationError(f"Duplicate option id: {option_id}")
        seen_ids.add(option_id)

    # Answer must be a valid option id
    if str(content["answer"]) not in seen_ids:
        raise ValidationError("Quiz 'answer' must be a valid option id.")

    return step_fields


def validate_reflection_content(content: dict) -> list:
    """Validate content for reflection step."""
    step_fields = ["prompt", "correct_feedback"]
    for field in step_fields:
        if field not in content:
            raise ValidationError(f"Reflection content must include '{field}' field.")

    return step_fields


def validate_scenario_content(content: dict) -> list:
    """Validate content for scenario step."""
    return _validate_option_correct_content(
        content=content,
        step_name="Scenario",
        required_fields=["situation", "text"],
    )


def validate_sequence_content(content: dict) -> list:
    """Validate content for sequence step."""
    step_fields = ["instruction", "items", "hint", "correct_feedback", "wrong_feedback"]
    for field in ["instruction", "items", "correct_feedback"]:
        if field not in content:
            raise ValidationError(f"Sequence content must include '{field}' field.")

    items = content["items"]
    if not isinstance(items, list) or len(items) < 2:
        raise ValidationError("Sequence 'items' field must be a list with at least two items.")

    for item in items:
        if not all(k in item for k in ("id", "text", "position")):  # pragma: no cover
            raise ValidationError("Each item must include 'id', 'text', and 'position' fields.")

    _validate_unique_ids_and_positions(items, "Sequence")

    # Ensure optional fields exist
    if "hint" not in content:
        content["hint"] = ""
    if "wrong_feedback" not in content:
        content["wrong_feedback"] = "Almost there! Try again."

    return step_fields


def validate_slider_content(content: dict) -> list:
    """Validate content for slider step.

    Normalizes feedback fields into correct_feedback dict with low/mid/high/default keys.
    """
    step_fields = ["question", "min", "max", "default", "labels", "correct_feedback"]
    for field in ["question", "min", "max", "default", "labels"]:
        if field not in content:
            raise ValidationError(f"Slider content must include '{field}' field.")

    labels = content["labels"]
    if not isinstance(labels, list) or len(labels) < 2:
        raise ValidationError("Slider 'labels' field must be a list with at least two labels.")

    for label in labels:
        if not isinstance(label, dict) or len(label) != 1:  # pragma: no cover
            raise ValidationError("Each slider label must be a dictionary with a single key and value.")

    # Normalize feedback into correct_feedback dict if not already done
    if "correct_feedback" not in content or not isinstance(content["correct_feedback"], dict):
        content["correct_feedback"] = {
            "low": content.pop("feedbackLow", ""),
            "mid": content.pop("feedbackMid", ""),
            "high": content.pop("feedbackHigh", ""),
            "default": content.pop("feedback", ""),
        }

    return step_fields


def validate_sorting_content(content: dict) -> list:
    """Validate content for sorting step."""
    return _validate_category_placement_content(content, "Sorting")


def validate_tap_targets_content(content: dict) -> list:
    """Validate content for tap targets step."""
    return _validate_option_correct_content(
        content=content,
        step_name="Tap Targets",
        required_fields=["text"],
    )


def validate_teach_content(content: dict) -> list:
    """Validate content for teach step."""
    step_fields = ["teaching_points"]
    for field in step_fields:
        if field not in content:
            raise ValidationError(f"Teach content must include '{field}' field.")

    teaching_points = content["teaching_points"]
    if not isinstance(teaching_points, list) or len(teaching_points) < 1:
        raise ValidationError("Teach 'teaching_points' field must be a list with at least one point.")

    return step_fields


def validate_true_false_content(content: dict) -> list:
    """Validate content for true/false step."""
    step_fields = ["question", "answer", "correct_feedback", "wrong_feedback"]
    for field in step_fields:
        if field not in content:  # pragma: no cover
            raise ValidationError(f"True/False content must include '{field}' field.")

    if not isinstance(content["answer"], bool):
        raise ValidationError("True/False 'answer' field must be a boolean.")

    return step_fields


def validate_video_content(content: dict) -> list:
    """Validate content for video step."""
    step_fields = ["video_url"]
    for field in step_fields:
        if field not in content:
            raise ValidationError(f"Video content must include '{field}' field.")

    return step_fields


def validate_word_builder_content(content: dict) -> list:
    """Validate content for word builder step."""
    step_fields = ["instruction", "letters", "word", "hint", "correct_feedback", "wrong_feedback"]
    for field in ["instruction", "letters", "word", "correct_feedback"]:
        if field not in content:
            raise ValidationError(f"Word Builder content must include '{field}' field.")

    # Validate that all letters needed for the word are present
    from collections import Counter

    word = content["word"].upper()
    letters = [letter.upper() for letter in content["letters"]]
    word_counts = Counter(word)
    letter_counts = Counter(letters)

    missing = []
    for char, count in word_counts.items():
        available = letter_counts.get(char, 0)
        if available < count:
            missing.extend([char] * (count - available))

    if missing:
        raise ValidationError(
            f"Word Builder letters missing characters for word '{word}': {missing}",
        )

    # Ensure optional fields exist
    if "hint" not in content:
        content["hint"] = ""
    if "wrong_feedback" not in content:
        content["wrong_feedback"] = "Maybe try a different combination?"

    return step_fields
