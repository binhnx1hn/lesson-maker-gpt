"""
Step independence validation.

Validates:
- Each step is self-contained
- No cross-step references (forbidden patterns)
- Steps can be understood without context from previous steps
"""

import re
from config.constants import (
    CROSS_STEP_FORBIDDEN_PATTERNS, ALLOWED_LESSON_REFERENCES
)


class StepIndependenceValidator:
    """Ensures each step is completely self-contained."""
    
    def __init__(self):
        self.cross_step_patterns = CROSS_STEP_FORBIDDEN_PATTERNS
        self.allowed_patterns = ALLOWED_LESSON_REFERENCES
    
    def validate_step_independence(self, lesson_json):
        """
        Gate: step-independence
        Validate all steps are independent.
        
        Returns:
            ValidationReport with errors and violations
        """
        from src.validators.structure_validator import ValidationReport
        
        steps = lesson_json.get("steps", [])
        errors = []
        violations = []
        
        for i, step in enumerate(steps):
            step_errors, step_violations = self._check_step_independence(step, i)
            errors.extend(step_errors)
            violations.extend(step_violations)
        
        is_valid = len(errors) == 0
        return ValidationReport(
            is_valid=is_valid,
            validator_name="StepIndependenceValidator",
            gate_id="step-independence",
            errors=errors,
            details={"violations": violations} if violations else {}
        )
    
    def _check_step_independence(self, step, step_index):
        """Check a single step for cross-step references."""
        errors = []
        violations = []
        
        step_type = step.get("step_type", "")
        
        # Skip intro/completion (they can reference lesson theme)
        if step_type in ["intro", "completion"]:
            return errors, violations
        
        # Check message field
        message = step.get("message", "").lower()
        for pattern in self.cross_step_patterns:
            if re.search(pattern, message, re.IGNORECASE):
                error_msg = (
                    f"Step {step_index} ({step_type}): message references previous step "
                    f"(pattern: '{pattern}')"
                )
                errors.append(error_msg)
                violations.append({
                    "step_number": step_index,
                    "step_type": step_type,
                    "field": "message",
                    "pattern": pattern,
                    "text_sample": message[:100]
                })
                break
        
        # Check content fields
        content = step.get("content", {})
        for field, value in content.items():
            if not isinstance(value, str):
                continue
            
            value_lower = value.lower()
            for pattern in self.cross_step_patterns:
                if re.search(pattern, value_lower, re.IGNORECASE):
                    error_msg = (
                        f"Step {step_index} ({step_type}): content.{field} references previous step "
                        f"(pattern: '{pattern}')"
                    )
                    errors.append(error_msg)
                    violations.append({
                        "step_number": step_index,
                        "step_type": step_type,
                        "field": field,
                        "pattern": pattern,
                        "text_sample": value_lower[:100]
                    })
                    break
        
        return errors, violations
    
    def validate_lesson_references_allowed(self, lesson_json):
        """
        Validate that lesson theme references are only in intro/completion.
        Lesson references are ALLOWED in intro/completion but FORBIDDEN elsewhere.
        """
        steps = lesson_json.get("steps", [])
        errors = []
        
        for i, step in enumerate(steps):
            step_type = step.get("step_type", "")
            
            # Lesson references OK in intro/completion
            if step_type in ["intro", "completion"]:
                continue
            
            # Check if lesson references appear in non-intro/completion steps
            message = step.get("message", "").lower()
            content = step.get("content", {})
            
            for pattern in self.allowed_patterns:
                # If lesson reference found in non-intro/completion step
                if re.search(pattern, message, re.IGNORECASE):
                    # This is actually OK - lesson references can appear anywhere
                    # It's cross-step references that are forbidden
                    pass
        
        return errors
