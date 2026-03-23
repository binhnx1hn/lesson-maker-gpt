"""
Unit tests for lesson validators.

Tests all validators in isolation with sample data.
"""

import pytest
import json
from src.validators.structure_validator import CoreStructureValidator, ValidationReport
from src.validators.schema_validator import SchemaValidator
from src.validators.character_validator import CharacterValidator, CharacterThemeMatcher
from src.validators.step_independence_validator import StepIndependenceValidator
from src.validators.quality_validator import (
    LessonQualityValidator, validate_intro_quality, 
    validate_teach_quality, validate_completion_quality
)
from src.lesson_validator import LessonValidator


# =========================================================================
# TEST FIXTURES
# =========================================================================

@pytest.fixture
def valid_lesson():
    """Valid lesson that passes all gates."""
    return {
        "lesson": {
            "title": "Introduction to Growth",
            "description": "Learn about personal growth and development",
            "difficulty_level": "easy",
            "estimated_minutes": 20,
            "xp_reward": 110,
            "character": "aeris-greenbloom"
        },
        "steps": [
            {
                "title": "Welcome",
                "message": "[greeting]! I'm Aeris Greenbloom. Today we're learning about growth, which is central to the lesson.",
                "step_number": 0,
                "step_type": "intro",
                "difficulty_level": "easy",
                "content": {"correct_feedback": "Great start!"},
                "xp_reward": 0
            },
            {
                "title": "Teaching",
                "message": "Growth is important. For example, plants grow slowly and steadily. Another example: learning math. A final case: developing friendships.",
                "step_number": 1,
                "step_type": "teach",
                "difficulty_level": "easy",
                "content": {
                    "teaching_points": [
                        "Growth happens naturally over time",
                        "Different things grow at different rates",
                        "Growth requires patience and care"
                    ]
                },
                "xp_reward": 12
            },
            {
                "title": "Interactive 1",
                "message": "Let's explore growth!",
                "step_number": 2,
                "step_type": "choice",
                "difficulty_level": "easy",
                "content": {
                    "question": "What is growth?",
                    "options": [
                        {"id": "0", "text": "Getting bigger", "is_correct": True},
                        {"id": "1", "text": "Staying the same", "is_correct": False}
                    ],
                    "correct_feedback": "Exactly!"
                },
                "xp_reward": 15
            },
            {
                "title": "Interactive 2",
                "message": "Continue learning!",
                "step_number": 3,
                "step_type": "quiz",
                "difficulty_level": "easy",
                "content": {
                    "text": "Why is growth important?",
                    "options": [
                        {"id": "0", "text": "It helps us learn"},
                        {"id": "1", "text": "It's fun"}
                    ],
                    "answer": "0",
                    "correct_feedback": "That's right!"
                },
                "xp_reward": 12
            },
            {
                "title": "Interactive 3",
                "message": "More practice!",
                "step_number": 4,
                "step_type": "true_false",
                "difficulty_level": "medium",
                "content": {
                    "question": "Growth takes time",
                    "answer": True,
                    "correct_feedback": "Yes!",
                    "wrong_feedback": "Actually it does!"
                },
                "xp_reward": 14
            },
            {
                "title": "Interactive 4",
                "message": "Keep going!",
                "step_number": 5,
                "step_type": "poll",
                "difficulty_level": "medium",
                "content": {
                    "text": "What's your favorite way to grow?",
                    "options": [
                        {"id": "0", "text": "Learning"},
                        {"id": "1", "text": "Playing"}
                    ],
                    "correct_feedback": "Great choice!"
                },
                "xp_reward": 13
            },
            {
                "title": "Interactive 5",
                "message": "Almost done!",
                "step_number": 6,
                "step_type": "scenario",
                "difficulty_level": "medium",
                "content": {
                    "situation": "You're learning something hard",
                    "text": "What should you do?",
                    "options": [
                        {"id": "0", "text": "Give up", "is_correct": False},
                        {"id": "1", "text": "Keep trying", "is_correct": True}
                    ],
                    "correct_feedback": "Persist!"
                },
                "xp_reward": 15
            },
            {
                "title": "Interactive 6",
                "message": "Nearly there!",
                "step_number": 7,
                "step_type": "fill_blank",
                "difficulty_level": "hard",
                "content": {
                    "question": "Growth is a {{0}} process",
                    "answers": [{"id": "0", "text": "gradual"}],
                    "correct_feedback": "Right!"
                },
                "xp_reward": 15
            },
            {
                "title": "Interactive 7",
                "message": "Final challenge!",
                "step_number": 8,
                "step_type": "reflection",
                "difficulty_level": "hard",
                "content": {
                    "prompt": "How will you grow this week?",
                    "correct_feedback": "Wonderful reflection!"
                },
                "xp_reward": 14
            },
            {
                "title": "Completion",
                "message": "Amazing work! You've learned about growth. Today's lesson was incredible. Celebrate yourself! Reflect on how you can apply this in real life.",
                "step_number": 9,
                "step_type": "completion",
                "difficulty_level": "easy",
                "content": {"correct_feedback": "Congratulations on completing the lesson!"},
                "xp_reward": 0
            }
        ]
    }


@pytest.fixture
def invalid_lesson_step_count():
    """Lesson with wrong number of steps."""
    return {
        "lesson": {
            "title": "Bad Lesson",
            "description": "This lesson has wrong step count",
            "difficulty_level": "easy",
            "estimated_minutes": 20,
            "xp_reward": 50,
            "character": "aeris-greenbloom"
        },
        "steps": [
            {"step_number": 0, "step_type": "intro", "difficulty_level": "easy", "content": {}, "xp_reward": 0}
        ]
    }


# =========================================================================
# CORE STRUCTURE VALIDATOR TESTS
# =========================================================================

class TestCoreStructureValidator:
    
    def test_validate_step_count_valid(self, valid_lesson):
        """Should pass with exactly 10 steps."""
        report = CoreStructureValidator.validate_step_count(valid_lesson)
        assert report.is_valid is True
    
    def test_validate_step_count_invalid(self, invalid_lesson_step_count):
        """Should fail with fewer than 10 steps."""
        report = CoreStructureValidator.validate_step_count(invalid_lesson_step_count)
        assert report.is_valid is False
        assert len(report.errors) > 0
    
    def test_validate_step_positions_valid(self, valid_lesson):
        """Should pass with correct step positions."""
        report = CoreStructureValidator.validate_step_positions(valid_lesson)
        assert report.is_valid is True
    
    def test_validate_step_types_valid(self, valid_lesson):
        """Should pass with unique step types 2-8."""
        report = CoreStructureValidator.validate_step_types(valid_lesson)
        assert report.is_valid is True
    
    def test_validate_xp_distribution_valid(self, valid_lesson):
        """Should pass with valid XP distribution."""
        report = CoreStructureValidator.validate_xp_distribution(valid_lesson)
        assert report.is_valid is True
    
    def test_validate_difficulty_progression_valid(self, valid_lesson):
        """Should pass with correct difficulty progression."""
        report = CoreStructureValidator.validate_difficulty_progression(valid_lesson)
        assert report.is_valid is True


# =========================================================================
# SCHEMA VALIDATOR TESTS
# =========================================================================

class TestSchemaValidator:
    
    def test_validate_lesson_schema_valid(self, valid_lesson):
        """Should pass with valid schema."""
        report = SchemaValidator.validate_lesson_schema(valid_lesson)
        assert report.is_valid is True
    
    def test_validate_lesson_schema_missing_fields(self):
        """Should fail with missing required fields."""
        lesson = {"lesson": {}, "steps": []}
        report = SchemaValidator.validate_lesson_schema(lesson)
        assert report.is_valid is False
        assert len(report.errors) > 0
    
    def test_validate_step_schema_valid(self, valid_lesson):
        """Should pass step schema validation."""
        report = SchemaValidator.validate_step_schema(valid_lesson)
        assert report.is_valid is True


# =========================================================================
# CHARACTER VALIDATOR TESTS
# =========================================================================

class TestCharacterValidator:
    
    def test_validate_character_exists_valid(self, valid_lesson):
        """Should pass when character exists."""
        report = CharacterValidator.validate_character_exists(valid_lesson)
        assert report.is_valid is True
    
    def test_validate_character_exists_invalid(self, valid_lesson):
        """Should fail when character doesn't exist."""
        valid_lesson["lesson"]["character"] = "nonexistent-character"
        report = CharacterValidator.validate_character_exists(valid_lesson)
        assert report.is_valid is False


class TestCharacterThemeMatcher:
    
    def test_extract_theme_keywords(self):
        """Should extract meaningful keywords."""
        matcher = CharacterThemeMatcher()
        keywords = matcher.extract_theme_keywords(
            "Introduction to Growth",
            "Learn about personal growth and development"
        )
        assert "growth" in keywords
        assert "personal" in keywords or "development" in keywords
    
    def test_match_character_to_theme(self):
        """Should match character to lesson keywords."""
        matcher = CharacterThemeMatcher()
        is_match, overlap, explanation = matcher.match_character_to_theme(
            "aeris-greenbloom",
            ["growth", "nature", "development"]
        )
        assert is_match is True
        assert len(overlap) > 0
    
    def test_select_best_character(self):
        """Should select best character for theme."""
        matcher = CharacterThemeMatcher()
        selected = matcher.select_best_character(
            "Learning and Growth",
            "Personal development through education"
        )
        assert selected is not None
        assert len(selected) > 0


# =========================================================================
# STEP INDEPENDENCE VALIDATOR TESTS
# =========================================================================

class TestStepIndependenceValidator:
    
    def test_validate_step_independence_valid(self, valid_lesson):
        """Should pass when steps don't reference previous steps."""
        validator = StepIndependenceValidator()
        report = validator.validate_step_independence(valid_lesson)
        assert report.is_valid is True
    
    def test_validate_step_independence_invalid(self, valid_lesson):
        """Should fail when steps reference previous steps."""
        # Add forbidden pattern to a step
        valid_lesson["steps"][2]["message"] = "Like in the previous step, we learn."
        validator = StepIndependenceValidator()
        report = validator.validate_step_independence(valid_lesson)
        assert report.is_valid is False


# =========================================================================
# QUALITY VALIDATOR TESTS
# =========================================================================

class TestLessonQualityValidator:
    
    def test_validate_intro_quality_valid(self, valid_lesson):
        """Should pass intro quality check."""
        report = validate_intro_quality(valid_lesson)
        assert report.is_valid is True
    
    def test_validate_intro_quality_missing_greeting(self, valid_lesson):
        """Should fail when [greeting] placeholder missing."""
        valid_lesson["steps"][0]["message"] = "Hello without greeting placeholder"
        report = validate_intro_quality(valid_lesson)
        assert report.is_valid is False
    
    def test_validate_teach_quality_valid(self, valid_lesson):
        """Should pass teach quality check."""
        report = validate_teach_quality(valid_lesson)
        assert report.is_valid is True
    
    def test_validate_teach_quality_insufficient_points(self, valid_lesson):
        """Should fail with fewer than 3 teaching points."""
        valid_lesson["steps"][1]["content"]["teaching_points"] = ["Point 1"]
        report = validate_teach_quality(valid_lesson)
        assert report.is_valid is False
    
    def test_validate_completion_quality_valid(self, valid_lesson):
        """Should pass completion quality check."""
        report = validate_completion_quality(valid_lesson)
        assert report.is_valid is True


# =========================================================================
# LESSON VALIDATOR ORCHESTRATOR TESTS
# =========================================================================

class TestLessonValidator:
    
    def test_validate_lesson_all_gates_pass(self, valid_lesson):
        """Should pass all gates with valid lesson."""
        validator = LessonValidator()
        report = validator.validate_lesson(valid_lesson)
        assert report["lesson_approved"] is True
        assert report["approval_status"] == "APPROVED"
        assert report["passed"] == 13
        assert report["failed"] == 0
    
    def test_validate_lesson_with_errors(self, invalid_lesson_step_count):
        """Should fail with invalid lesson."""
        validator = LessonValidator()
        report = validator.validate_lesson(invalid_lesson_step_count)
        assert report["lesson_approved"] is False
        assert report["approval_status"] == "FAILED"
        assert report["failed"] > 0
    
    def test_validate_and_summarize(self, valid_lesson):
        """Should return human-readable summary."""
        validator = LessonValidator()
        result = validator.validate_and_summarize(valid_lesson)
        assert result["status"] == "APPROVED"
        assert "APPROVED" in result["summary"]


# =========================================================================
# INTEGRATION TESTS
# =========================================================================

class TestValidationIntegration:
    
    def test_full_validation_pipeline(self, valid_lesson):
        """Test complete validation pipeline."""
        from src.lesson_validator import validate_lesson, get_approval_status
        
        # Validate
        report = validate_lesson(valid_lesson)
        assert report["lesson_approved"] is True
        
        # Get status
        status = get_approval_status(valid_lesson)
        assert status == "APPROVED"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
