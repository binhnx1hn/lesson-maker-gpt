"""
Quality validation for intro, teach, and completion steps.

Validates:
- Intro step quality (character mention, theme, greeting placeholder)
- Teach step quality (3+ teaching points, examples, character voice)
- Completion step quality (summary, celebration, reflection)
"""

import re
from config.constants import MIN_TEACHING_POINTS, MIN_TEACHING_POINT_WORDS


class LessonQualityValidator:
    """Validates quality of specific step types."""
    
    @staticmethod
    def validate_intro_step_quality(lesson_json):
        """
        Gate: intro-quality
        Checks intro step contains:
        - Brief overview of theme
        - Character name mentioned
        - How character embodies theme
        - [greeting] placeholder present
        - Narrative style appropriate to character
        """
        from src.validators.structure_validator import ValidationReport
        
        steps = lesson_json.get("steps", [])
        if not steps:
            return ValidationReport(
                is_valid=False,
                validator_name="IntroStepQualityValidator",
                gate_id="intro-quality",
                errors=["No steps in lesson"]
            )
        
        intro_step = steps[0]
        character_slug = lesson_json.get("lesson", {}).get("character", "")
        lesson_title = lesson_json.get("lesson", {}).get("title", "")
        
        errors = []
        
        # Check [greeting] placeholder
        message = intro_step.get("message", "")
        if "[greeting]" not in message:
            errors.append("Intro step: missing [greeting] placeholder in message")
        
        # Check message length (should be substantial)
        if len(message) < 50:
            errors.append("Intro step: message is too short (should be at least 50 characters)")
        
        # Check character name mentioned
        from src.character_profiles import CHARACTER_PROFILES
        if character_slug in CHARACTER_PROFILES:
            char_name = CHARACTER_PROFILES[character_slug].get("name", "").lower()
            if char_name and char_name not in message.lower():
                errors.append(
                    f"Intro step: character name '{char_name}' not mentioned in message"
                )
        
        # Check for theme/lesson reference
        message_lower = message.lower()
        theme_keywords = [lesson_title.lower(), "today's lesson", "lesson", "theme", "topic"]
        has_theme_ref = any(kw in message_lower for kw in theme_keywords)
        if not has_theme_ref:
            errors.append("Intro step: should reference the lesson theme or topic")
        
        # Check correct_feedback exists
        correct_feedback = intro_step.get("content", {}).get("correct_feedback", "")
        if not correct_feedback or len(correct_feedback) < 10:
            errors.append("Intro step: correct_feedback is missing or too short")
        
        is_valid = len(errors) == 0
        return ValidationReport(
            is_valid=is_valid,
            validator_name="IntroStepQualityValidator",
            gate_id="intro-quality",
            errors=errors
        )
    
    @staticmethod
    def validate_teach_step_quality(lesson_json):
        """
        Gate: teach-quality
        Checks teach step contains:
        - 3+ teaching points
        - Teaching points are substantive (5+ words each)
        - Examples & anecdotes in message
        - Character-related voice
        - Key concepts explained
        """
        from src.validators.structure_validator import ValidationReport
        
        steps = lesson_json.get("steps", [])
        if len(steps) < 2:
            return ValidationReport(
                is_valid=False,
                validator_name="TeachStepQualityValidator",
                gate_id="teach-quality",
                errors=["Lesson missing teach step"]
            )
        
        teach_step = steps[1]
        errors = []
        
        # Check teaching_points count
        teaching_points = teach_step.get("content", {}).get("teaching_points", [])
        if not isinstance(teaching_points, list):
            errors.append("Teach step: teaching_points must be an array")
            return ValidationReport(
                is_valid=False,
                validator_name="TeachStepQualityValidator",
                gate_id="teach-quality",
                errors=errors
            )
        
        if len(teaching_points) < MIN_TEACHING_POINTS:
            errors.append(
                f"Teach step: must have at least {MIN_TEACHING_POINTS} teaching points. "
                f"Found: {len(teaching_points)}"
            )
        
        # Check teaching point substantiveness
        for i, point in enumerate(teaching_points):
            if not isinstance(point, str):
                errors.append(f"Teach step: teaching_point {i} is not a string")
                continue
            
            word_count = len(point.split())
            if word_count < MIN_TEACHING_POINT_WORDS:
                errors.append(
                    f"Teach step: teaching_point {i} is too short ({word_count} words). "
                    f"Must be at least {MIN_TEACHING_POINT_WORDS} words"
                )
        
        # Check message for examples/anecdotes
        message = teach_step.get("message", "").lower()
        example_keywords = ["example", "anecdote", "story", "case", "instance", "for instance", "such as"]
        has_examples = any(kw in message for kw in example_keywords)
        if not has_examples:
            errors.append(
                "Teach step: message should include examples or anecdotes "
                "(keywords: example, story, case, instance, etc.)"
            )
        
        # Check message length
        if len(message) < 100:
            errors.append("Teach step: message is too short (should be substantial with examples)")
        
        # Check for character voice (subjective - just check message exists)
        if not message or len(message) < 20:
            errors.append("Teach step: missing character voice in message")
        
        is_valid = len(errors) == 0
        return ValidationReport(
            is_valid=is_valid,
            validator_name="TeachStepQualityValidator",
            gate_id="teach-quality",
            errors=errors
        )
    
    @staticmethod
    def validate_completion_step_quality(lesson_json):
        """
        Gate: completion-quality
        Checks completion step contains:
        - Summary of key takeaways (2-3 main points)
        - Encouragement for reflection
        - Celebration tone
        - Connection to lesson theme
        """
        from src.validators.structure_validator import ValidationReport
        
        steps = lesson_json.get("steps", [])
        if not steps or len(steps) < 10:
            return ValidationReport(
                is_valid=False,
                validator_name="CompletionStepQualityValidator",
                gate_id="completion-quality",
                errors=["Lesson missing completion step"]
            )
        
        completion_step = steps[9]
        lesson_title = lesson_json.get("lesson", {}).get("title", "")
        errors = []
        
        # Check message (should summarize and celebrate)
        message = completion_step.get("message", "").lower()
        
        # Check for celebration words
        celebration_keywords = ["amazing", "great", "awesome", "excellent", "congratulations", 
                               "celebrate", "celebrate", "incredible", "fantastic", "wonderful"]
        has_celebration = any(kw in message for kw in celebration_keywords)
        if not has_celebration:
            errors.append(
                "Completion step: message should have celebratory tone "
                "(keywords: amazing, great, congratulations, celebrate, etc.)"
            )
        
        # Check for reflection prompts
        reflection_keywords = ["reflect", "think", "remember", "learned", "apply", "use", "real"]
        has_reflection = any(kw in message for kw in reflection_keywords)
        if not has_reflection:
            errors.append(
                "Completion step: message should encourage reflection or application "
                "(keywords: reflect, think, learned, apply, real world, etc.)"
            )
        
        # Check message length
        if len(message) < 50:
            errors.append("Completion step: message is too short")
        
        # Check correct_feedback exists
        correct_feedback = completion_step.get("content", {}).get("correct_feedback", "")
        if not correct_feedback or len(correct_feedback) < 20:
            errors.append("Completion step: correct_feedback is missing or too short")
        else:
            # Check if correct_feedback also celebrates
            cf_lower = correct_feedback.lower()
            if not any(kw in cf_lower for kw in celebration_keywords):
                errors.append(
                    "Completion step: correct_feedback should be celebratory"
                )
        
        # Check for theme reference
        theme_keywords = [lesson_title.lower(), "lesson", "topic", "learned", "today"]
        has_theme_ref = any(kw in message for kw in theme_keywords if len(kw) > 3)
        if not has_theme_ref:
            errors.append("Completion step: should reference the lesson theme or what was learned")
        
        is_valid = len(errors) == 0
        return ValidationReport(
            is_valid=is_valid,
            validator_name="CompletionStepQualityValidator",
            gate_id="completion-quality",
            errors=errors
        )


def validate_intro_quality(lesson_json):
    """Wrapper for intro quality validation."""
    return LessonQualityValidator.validate_intro_step_quality(lesson_json)


def validate_teach_quality(lesson_json):
    """Wrapper for teach quality validation."""
    return LessonQualityValidator.validate_teach_step_quality(lesson_json)


def validate_completion_quality(lesson_json):
    """Wrapper for completion quality validation."""
    return LessonQualityValidator.validate_completion_step_quality(lesson_json)
