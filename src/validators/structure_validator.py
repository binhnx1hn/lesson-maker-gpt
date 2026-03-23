"""
Core structure validation for lessons.

Validates:
- Exactly 10 steps
- Correct step positions (0=intro, 1=teach, 9=completion)
- Unique step types in positions 2-8
- XP distribution (0 intro/completion, 10-15 teach, 10-25 interactive, 80-120 total)
- Difficulty progression (2-3 easy, 4-6 medium, 7-8 hard)
"""

import re
from config.constants import (
    TOTAL_STEPS, STEP_POSITION_INTRO, STEP_POSITION_TEACH, STEP_POSITION_COMPLETION,
    STEP_POSITIONS_INTERACTIVE, XP_INTRO_COMPLETION, XP_TEACH_BY_DIFFICULTY,
    XP_INTERACTIVE_MIN, XP_INTERACTIVE_MAX, XP_LESSON_MIN, XP_LESSON_MAX,
    ALL_STEP_TYPES, DIFFICULTY_EASY, DIFFICULTY_MEDIUM, DIFFICULTY_HARD,
    SEVERITY_CRITICAL, SEVERITY_WARNING
)


class ValidationReport:
    """Standard validation report structure."""
    
    def __init__(self, is_valid, validator_name, gate_id=None, errors=None, 
                 warnings=None, details=None):
        self.is_valid = is_valid
        self.validator_name = validator_name
        self.gate_id = gate_id
        self.errors = errors or []
        self.warnings = warnings or []
        self.details = details or {}
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            "is_valid": self.is_valid,
            "validator_name": self.validator_name,
            "gate_id": self.gate_id,
            "errors": self.errors,
            "warnings": self.warnings,
            "details": self.details
        }


class CoreStructureValidator:
    """Validates the core structure of lessons."""
    
    @staticmethod
    def validate_step_count(lesson_json):
        """
        Gate: 10-step-structure
        Validates that lesson has exactly 10 steps (0-9).
        """
        steps = lesson_json.get("steps", [])
        step_count = len(steps)
        
        if step_count != TOTAL_STEPS:
            return ValidationReport(
                is_valid=False,
                validator_name="StepCountValidator",
                gate_id="10-step-structure",
                errors=[
                    f"Lesson must have exactly {TOTAL_STEPS} steps. "
                    f"Found: {step_count}"
                ]
            )
        
        return ValidationReport(
            is_valid=True,
            validator_name="StepCountValidator",
            gate_id="10-step-structure"
        )
    
    @staticmethod
    def validate_step_positions(lesson_json):
        """
        Gate: step-positions
        Validates step positions:
        - Step 0 must be type 'intro'
        - Step 1 must be type 'teach'
        - Step 9 must be type 'completion'
        - All steps 0-9 must be sequential
        """
        steps = lesson_json.get("steps", [])
        errors = []
        
        # Check step 0 (intro)
        if not steps:
            errors.append("Lesson has no steps")
        else:
            if steps[STEP_POSITION_INTRO].get("step_type") != "intro":
                errors.append(
                    f"Step 0 must be type 'intro'. "
                    f"Found: '{steps[STEP_POSITION_INTRO].get('step_type')}'"
                )
        
        # Check step 1 (teach)
        if len(steps) > 1:
            if steps[STEP_POSITION_TEACH].get("step_type") != "teach":
                errors.append(
                    f"Step 1 must be type 'teach'. "
                    f"Found: '{steps[STEP_POSITION_TEACH].get('step_type')}'"
                )
        
        # Check step 9 (completion)
        if len(steps) > 9:
            if steps[STEP_POSITION_COMPLETION].get("step_type") != "completion":
                errors.append(
                    f"Step 9 must be type 'completion'. "
                    f"Found: '{steps[STEP_POSITION_COMPLETION].get('step_type')}'"
                )
        
        # Check sequential step_number values
        for i, step in enumerate(steps):
            if step.get("step_number") != i:
                errors.append(
                    f"Step at position {i} has step_number={step.get('step_number')}. "
                    f"Must be {i}"
                )
        
        is_valid = len(errors) == 0
        return ValidationReport(
            is_valid=is_valid,
            validator_name="StepPositionValidator",
            gate_id="step-positions",
            errors=errors
        )
    
    @staticmethod
    def validate_step_types(lesson_json):
        """
        Gate: unique-types
        Validates that steps 2-8 have unique types (no duplicates).
        """
        steps = lesson_json.get("steps", [])
        errors = []
        
        # Extract types for interactive steps (2-8)
        interactive_steps = [steps[i] for i in STEP_POSITIONS_INTERACTIVE if i < len(steps)]
        step_types = [step.get("step_type") for step in interactive_steps]
        
        # Check for duplicates
        seen = {}
        for i, step_type in enumerate(step_types):
            if step_type in seen:
                errors.append(
                    f"Step type '{step_type}' appears at positions "
                    f"{seen[step_type]} and {STEP_POSITIONS_INTERACTIVE[i]}"
                )
            else:
                seen[step_type] = STEP_POSITIONS_INTERACTIVE[i]
        
        # Check for consecutive same types
        for i in range(len(step_types) - 1):
            if step_types[i] == step_types[i + 1]:
                errors.append(
                    f"Consecutive steps {STEP_POSITIONS_INTERACTIVE[i]} and "
                    f"{STEP_POSITIONS_INTERACTIVE[i+1]} have the same type: '{step_types[i]}'"
                )
        
        is_valid = len(errors) == 0
        return ValidationReport(
            is_valid=is_valid,
            validator_name="StepTypeValidator",
            gate_id="unique-types",
            errors=errors
        )
    
    @staticmethod
    def validate_xp_distribution(lesson_json):
        """
        Gate: xp-range
        Validates XP distribution:
        - Intro (step 0): must be 0
        - Teach (step 1): must be 10 or 15
        - Completion (step 9): must be 0
        - Interactive (steps 2-8): must be 10-25 each
        - Total lesson XP: must be 80-120
        """
        steps = lesson_json.get("steps", [])
        lesson_xp = lesson_json.get("lesson", {}).get("xp_reward", 0)
        errors = []
        
        if not steps or len(steps) < TOTAL_STEPS:
            return ValidationReport(
                is_valid=False,
                validator_name="XPDistributionValidator",
                gate_id="xp-range",
                errors=["Cannot validate XP: lesson incomplete"]
            )
        
        # Check intro XP
        intro_xp = steps[STEP_POSITION_INTRO].get("xp_reward", 0)
        if intro_xp != XP_INTRO_COMPLETION:
            errors.append(
                f"Intro step (0) must award {XP_INTRO_COMPLETION} XP. "
                f"Found: {intro_xp}"
            )
        
        # Check teach XP
        teach_xp = steps[STEP_POSITION_TEACH].get("xp_reward", 0)
        valid_teach_xp = list(XP_TEACH_BY_DIFFICULTY.values())
        if teach_xp not in valid_teach_xp:
            errors.append(
                f"Teach step (1) must award {valid_teach_xp[0]}-{valid_teach_xp[-1]} XP. "
                f"Found: {teach_xp}"
            )
        
        # Check completion XP
        completion_xp = steps[STEP_POSITION_COMPLETION].get("xp_reward", 0)
        if completion_xp != XP_INTRO_COMPLETION:
            errors.append(
                f"Completion step (9) must award {XP_INTRO_COMPLETION} XP. "
                f"Found: {completion_xp}"
            )
        
        # Check interactive XP
        for i in STEP_POSITIONS_INTERACTIVE:
            if i < len(steps):
                xp = steps[i].get("xp_reward", 0)
                if not (XP_INTERACTIVE_MIN <= xp <= XP_INTERACTIVE_MAX):
                    errors.append(
                        f"Interactive step {i} must award {XP_INTERACTIVE_MIN}-{XP_INTERACTIVE_MAX} XP. "
                        f"Found: {xp}"
                    )
        
        # Check total XP
        total_xp = sum(step.get("xp_reward", 0) for step in steps)
        if not (XP_LESSON_MIN <= total_xp <= XP_LESSON_MAX):
            errors.append(
                f"Total lesson XP must be {XP_LESSON_MIN}-{XP_LESSON_MAX}. "
                f"Found: {total_xp}"
            )
        
        # Verify lesson.xp_reward matches sum
        if lesson_xp != total_xp:
            errors.append(
                f"lesson.xp_reward ({lesson_xp}) does not match sum of steps ({total_xp})"
            )
        
        is_valid = len(errors) == 0
        return ValidationReport(
            is_valid=is_valid,
            validator_name="XPDistributionValidator",
            gate_id="xp-range",
            errors=errors,
            details={
                "intro_xp": intro_xp,
                "teach_xp": teach_xp,
                "completion_xp": completion_xp,
                "total_xp": total_xp,
                "expected_range": f"{XP_LESSON_MIN}-{XP_LESSON_MAX}"
            }
        )
    
    @staticmethod
    def validate_difficulty_progression(lesson_json):
        """
        Gate: difficulty-progression
        Validates difficulty progression:
        - Steps 2-3: should be 'easy'
        - Steps 4-6: should be 'medium'
        - Steps 7-8: should be 'hard' or 'medium'
        """
        steps = lesson_json.get("steps", [])
        warnings = []
        
        if len(steps) < TOTAL_STEPS:
            return ValidationReport(
                is_valid=False,
                validator_name="DifficultyProgressionValidator",
                gate_id="difficulty-progression",
                errors=["Cannot validate difficulty: lesson incomplete"]
            )
        
        # Check steps 2-3 (should be easy)
        for i in [2, 3]:
            difficulty = steps[i].get("difficulty_level", "").lower()
            if difficulty != DIFFICULTY_EASY:
                warnings.append(
                    f"Step {i} should be 'easy' but is '{difficulty}'"
                )
        
        # Check steps 4-6 (should be medium or easy->medium transition)
        for i in [4, 5, 6]:
            difficulty = steps[i].get("difficulty_level", "").lower()
            if difficulty not in [DIFFICULTY_EASY, DIFFICULTY_MEDIUM]:
                warnings.append(
                    f"Step {i} should be 'easy' or 'medium' but is '{difficulty}'"
                )
        
        # Check steps 7-8 (should be hard or medium->hard transition)
        for i in [7, 8]:
            difficulty = steps[i].get("difficulty_level", "").lower()
            if difficulty not in [DIFFICULTY_MEDIUM, DIFFICULTY_HARD]:
                warnings.append(
                    f"Step {i} should be 'medium' or 'hard' but is '{difficulty}'"
                )
        
        # This is a WARNING gate, not CRITICAL
        is_valid = len(warnings) == 0
        return ValidationReport(
            is_valid=is_valid,
            validator_name="DifficultyProgressionValidator",
            gate_id="difficulty-progression",
            warnings=warnings,
            details={
                "severity": SEVERITY_WARNING if warnings else SEVERITY_WARNING
            }
        )
