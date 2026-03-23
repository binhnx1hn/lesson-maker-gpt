"""
Lesson validator orchestrator.

Runs all 13 quality gates in sequence and returns approval status.
Coordinates all validators to produce final lesson approval report.
"""

from src.validators.structure_validator import CoreStructureValidator
from src.validators.schema_validator import SchemaValidator
from src.validators.character_validator import (
    CharacterValidator, validate_character_theme_match
)
from src.validators.step_independence_validator import StepIndependenceValidator
from src.validators.quality_validator import (
    validate_intro_quality, validate_teach_quality, validate_completion_quality
)
from config.constants import (
    APPROVAL_APPROVED, APPROVAL_FAILED, APPROVAL_REVIEW_REQUIRED,
    QUALITY_GATES
)


class LessonValidator:
    """Orchestrates all lesson validators."""
    
    def __init__(self):
        self.gates = [
            # Structural Gates
            ("10-step-structure", CoreStructureValidator.validate_step_count),
            ("step-positions", CoreStructureValidator.validate_step_positions),
            ("unique-types", CoreStructureValidator.validate_step_types),
            ("xp-range", CoreStructureValidator.validate_xp_distribution),
            ("difficulty-progression", CoreStructureValidator.validate_difficulty_progression),
            
            # Quality Gates
            ("intro-quality", validate_intro_quality),
            ("teach-quality", validate_teach_quality),
            ("completion-quality", validate_completion_quality),
            ("step-independence", self._validate_step_independence),
            
            # Character Gates
            ("character-exists", CharacterValidator.validate_character_exists),
            ("character-theme-match", validate_character_theme_match),
            
            # Schema Gates
            ("json-schema", SchemaValidator.validate_lesson_schema),
            ("step-schemas", SchemaValidator.validate_step_schema),
        ]
    
    def _validate_step_independence(self, lesson_json):
        """Wrapper for step independence validator."""
        validator = StepIndependenceValidator()
        return validator.validate_step_independence(lesson_json)
    
    def validate_lesson(self, lesson_json):
        """
        Run all gates and return comprehensive approval report.
        
        Returns:
            {
                "lesson_approved": bool,
                "approval_status": "APPROVED" | "FAILED" | "REVIEW_REQUIRED",
                "total_gates": int,
                "passed": int,
                "failed": int,
                "gate_results": [
                    {
                        "gate_id": str,
                        "name": str,
                        "passed": bool,
                        "errors": [str],
                        "warnings": [str]
                    },
                    ...
                ],
                "failed_gates": [str],
                "critical_errors": [str],
                "all_errors": [str]
            }
        """
        results = []
        passed = 0
        failed = 0
        critical_errors = []
        all_errors = []
        
        for gate_id, validator_func in self.gates:
            try:
                report = validator_func(lesson_json)
                
                # Extract is_valid from report
                is_valid = report.is_valid if hasattr(report, 'is_valid') else report.get('is_valid', False)
                
                # Extract errors
                errors = report.errors if hasattr(report, 'errors') else report.get('errors', [])
                
                # Extract warnings
                warnings = report.warnings if hasattr(report, 'warnings') else report.get('warnings', [])
                
                # Find gate name
                gate_name = next(
                    (name for gid, name in QUALITY_GATES if gid == gate_id),
                    gate_id
                )
                
                results.append({
                    "gate_id": gate_id,
                    "name": gate_name,
                    "passed": is_valid,
                    "errors": errors,
                    "warnings": warnings
                })
                
                if is_valid:
                    passed += 1
                else:
                    failed += 1
                    critical_errors.extend(errors)
                
                all_errors.extend(errors)
            
            except Exception as e:
                results.append({
                    "gate_id": gate_id,
                    "name": gate_id,
                    "passed": False,
                    "errors": [f"Exception during validation: {str(e)}"],
                    "warnings": []
                })
                failed += 1
                critical_errors.append(f"Gate {gate_id} crashed: {str(e)}")
        
        # Determine approval status
        approval_status = APPROVAL_APPROVED if failed == 0 else APPROVAL_FAILED
        
        # Compile report
        report = {
            "lesson_approved": failed == 0,
            "approval_status": approval_status,
            "total_gates": len(self.gates),
            "passed": passed,
            "failed": failed,
            "gate_results": results,
            "failed_gates": [r["gate_id"] for r in results if not r["passed"]],
            "critical_errors": critical_errors,
            "all_errors": all_errors
        }
        
        return report
    
    def validate_and_summarize(self, lesson_json):
        """
        Validate and return human-readable summary.
        
        Returns:
            {
                "status": "APPROVED" | "FAILED",
                "summary": str,
                "details": dict (full report)
            }
        """
        report = self.validate_lesson(lesson_json)
        
        if report["lesson_approved"]:
            summary = f"✓ APPROVED: Lesson passed all {report['total_gates']} quality gates"
        else:
            failed_gates_str = ", ".join(report["failed_gates"])
            summary = (
                f"✗ FAILED: Lesson did not pass {report['failed']} gate(s): {failed_gates_str}\n"
                f"Errors:\n"
            )
            for error in report["all_errors"][:5]:  # First 5 errors
                summary += f"  - {error}\n"
            if len(report["all_errors"]) > 5:
                summary += f"  ... and {len(report['all_errors']) - 5} more errors"
        
        return {
            "status": report["approval_status"],
            "summary": summary,
            "details": report
        }


# Module-level convenience function
_default_validator = None

def validate_lesson(lesson_json):
    """
    Validate lesson using default validator instance.
    
    Args:
        lesson_json: dict with "lesson" and "steps" keys
    
    Returns:
        dict with approval status and gate results
    """
    global _default_validator
    if _default_validator is None:
        _default_validator = LessonValidator()
    
    return _default_validator.validate_lesson(lesson_json)


def get_approval_status(lesson_json):
    """
    Get just the approval status string.
    
    Returns: "APPROVED" | "FAILED" | "REVIEW_REQUIRED"
    """
    report = validate_lesson(lesson_json)
    return report.get("approval_status", APPROVAL_FAILED)
