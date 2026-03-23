"""
Schema validation for lesson JSON structure.

Validates:
- Valid JSON structure
- Required fields present
- Field types correct
- Content fields match step_type requirements
"""

from config.constants import (
    ALL_STEP_TYPES, STEP_CONTENT_FIELDS, DIFFICULTY_LEVELS
)


class SchemaValidator:
    """Validates JSON schema and field requirements."""
    
    @staticmethod
    def validate_lesson_schema(lesson_json):
        """
        Gate: json-schema
        Validates top-level lesson schema and required fields.
        """
        from src.validators.structure_validator import ValidationReport
        
        errors = []
        
        # Check required top-level fields
        if "lesson" not in lesson_json:
            errors.append("Missing required field: 'lesson'")
        else:
            lesson_obj = lesson_json["lesson"]
            required_lesson_fields = [
                "title", "description", "difficulty_level", 
                "estimated_minutes", "xp_reward", "character"
            ]
            for field in required_lesson_fields:
                if field not in lesson_obj:
                    errors.append(f"lesson.{field} is required but missing")
                elif field == "difficulty_level" and lesson_obj[field] not in DIFFICULTY_LEVELS:
                    errors.append(
                        f"lesson.difficulty_level must be one of {DIFFICULTY_LEVELS}. "
                        f"Found: '{lesson_obj[field]}'"
                    )
        
        # Check steps array
        if "steps" not in lesson_json:
            errors.append("Missing required field: 'steps'")
        elif not isinstance(lesson_json["steps"], list):
            errors.append("'steps' must be an array")
        else:
            if len(lesson_json["steps"]) != 10:
                errors.append(f"'steps' array must have exactly 10 elements. Found: {len(lesson_json['steps'])}")
        
        is_valid = len(errors) == 0
        return ValidationReport(
            is_valid=is_valid,
            validator_name="LessonSchemaValidator",
            gate_id="json-schema",
            errors=errors
        )
    
    @staticmethod
    def validate_step_schema(lesson_json):
        """
        Gate: step-schemas
        Validates that each step has correct schema for its type.
        """
        from src.validators.structure_validator import ValidationReport
        
        steps = lesson_json.get("steps", [])
        errors = []
        
        for i, step in enumerate(steps):
            step_errors = SchemaValidator._validate_single_step(step, i)
            errors.extend(step_errors)
        
        is_valid = len(errors) == 0
        return ValidationReport(
            is_valid=is_valid,
            validator_name="StepSchemaValidator",
            gate_id="step-schemas",
            errors=errors
        )
    
    @staticmethod
    def _validate_single_step(step, step_index):
        """Validate a single step against its schema."""
        errors = []
        
        # Check required step fields
        required_step_fields = ["title", "message", "step_number", "step_type", "difficulty_level", "content", "xp_reward"]
        for field in required_step_fields:
            if field not in step:
                errors.append(f"Step {step_index}: missing required field '{field}'")
        
        # Check step_type is valid
        step_type = step.get("step_type", "")
        if step_type not in ALL_STEP_TYPES:
            errors.append(
                f"Step {step_index}: invalid step_type '{step_type}'. "
                f"Must be one of {ALL_STEP_TYPES}"
            )
        
        # Check difficulty_level
        difficulty = step.get("difficulty_level", "")
        if difficulty not in DIFFICULTY_LEVELS:
            errors.append(
                f"Step {step_index}: invalid difficulty_level '{difficulty}'. "
                f"Must be one of {DIFFICULTY_LEVELS}"
            )
        
        # Check content has required fields for step_type
        content = step.get("content", {})
        if not isinstance(content, dict):
            errors.append(f"Step {step_index}: 'content' must be a dictionary")
        else:
            required_fields = STEP_CONTENT_FIELDS.get(step_type, [])
            for field in required_fields:
                if field not in content:
                    errors.append(
                        f"Step {step_index} ({step_type}): "
                        f"missing required content field '{field}'"
                    )
        
        # Type-specific content validation
        errors.extend(SchemaValidator._validate_step_type_content(step, step_index))
        
        return errors
    
    @staticmethod
    def _validate_step_type_content(step, step_index):
        """Validate content structure for specific step types."""
        errors = []
        step_type = step.get("step_type", "")
        content = step.get("content", {})
        
        # Validate teaching_points for teach steps
        if step_type == "teach":
            teaching_points = content.get("teaching_points", [])
            if not isinstance(teaching_points, list):
                errors.append(f"Step {step_index}: teaching_points must be an array")
            elif len(teaching_points) < 3:
                errors.append(f"Step {step_index}: teaching_points must have at least 3 items")
        
        # Validate options structure for choice/scenario/tap_targets
        if step_type in ["choice", "scenario", "tap_targets"]:
            options = content.get("options", [])
            if not isinstance(options, list):
                errors.append(f"Step {step_index}: options must be an array")
            elif len(options) < 2:
                errors.append(f"Step {step_index}: options must have at least 2 items")
            else:
                for opt_idx, opt in enumerate(options):
                    if not isinstance(opt, dict):
                        errors.append(f"Step {step_index}: option {opt_idx} must be a dictionary")
                    else:
                        if "id" not in opt or "text" not in opt:
                            errors.append(
                                f"Step {step_index} option {opt_idx}: "
                                f"missing required fields 'id' and/or 'text'"
                            )
        
        # Validate pairs for match_pairs
        if step_type == "match_pairs":
            pairs = content.get("pairs", [])
            if not isinstance(pairs, list):
                errors.append(f"Step {step_index}: pairs must be an array")
            elif len(pairs) < 2:
                errors.append(f"Step {step_index}: pairs must have at least 2 items")
            else:
                for pair_idx, pair in enumerate(pairs):
                    if not isinstance(pair, dict):
                        errors.append(f"Step {step_index}: pair {pair_idx} must be a dictionary")
                    else:
                        required_pair_fields = ["id", "left", "right"]
                        for field in required_pair_fields:
                            if field not in pair:
                                errors.append(
                                    f"Step {step_index} pair {pair_idx}: "
                                    f"missing required field '{field}'"
                                )
        
        # Validate categories for drag_drop/sorting
        if step_type in ["drag_drop", "sorting"]:
            categories = content.get("categories", {})
            items = content.get("items", [])
            if not isinstance(categories, dict):
                errors.append(f"Step {step_index}: categories must be a dictionary")
            if not isinstance(items, list):
                errors.append(f"Step {step_index}: items must be an array")
        
        # Validate answers for fill_blank
        if step_type == "fill_blank":
            answers = content.get("answers", [])
            if not isinstance(answers, list):
                errors.append(f"Step {step_index}: answers must be an array")
            elif len(answers) < 1:
                errors.append(f"Step {step_index}: answers must have at least 1 item")
            question = content.get("question", "")
            # Check for {{id}} placeholders
            import re
            placeholders = re.findall(r'\{\{(\d+)\}\}', question)
            answer_ids = [str(ans.get("id", "")) for ans in answers if isinstance(ans, dict)]
            for placeholder in set(placeholders):
                if placeholder not in answer_ids:
                    errors.append(
                        f"Step {step_index}: question references placeholder '{placeholder}' "
                        f"but no answer with id='{placeholder}' exists"
                    )
        
        # Validate sequence items
        if step_type == "sequence":
            items = content.get("items", [])
            if not isinstance(items, list):
                errors.append(f"Step {step_index}: items must be an array")
            elif len(items) < 2:
                errors.append(f"Step {step_index}: items must have at least 2 items")
            else:
                positions = [item.get("position", -1) for item in items if isinstance(item, dict)]
                expected_positions = list(range(1, len(items) + 1))
                if sorted(positions) != expected_positions:
                    errors.append(
                        f"Step {step_index}: sequence positions must be sequential from 1. "
                        f"Found: {sorted(positions)}"
                    )
        
        # Validate slider
        if step_type == "slider":
            if "min" not in content or "max" not in content:
                errors.append(f"Step {step_index}: slider must have 'min' and 'max'")
            elif content.get("min", 0) >= content.get("max", 0):
                errors.append(f"Step {step_index}: slider min must be less than max")
        
        return errors
