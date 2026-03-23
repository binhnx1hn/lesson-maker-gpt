"""
Advanced Validators for Lesson Quality.

Implements specialized validation for:
- Intro step quality (character mention, theme, narrative)
- Teach step quality (depth, examples, character anecdotes)
- Completion step quality (summary, reflection, celebration)
- Step independence (no cross-step references)
- Step type duplication check
"""

import re
import logging
from typing import Dict, Any, List, Tuple

logger = logging.getLogger(__name__)


class LessonQualityValidator:
    """Advanced quality validation for lesson content."""

    def __init__(self, character_profiles: Dict[str, Dict[str, Any]] = None):
        """
        Initialize quality validator.
        
        Args:
            character_profiles: Optional character profiles for character-specific validation
        """
        self.character_profiles = character_profiles or {}
        # Patterns for detecting cross-step references
        self.cross_step_patterns = [
            r"previous step",
            r"last step",
            r"earlier",
            r"before you",
            r"you just",
            r"step \d+",
            r"in step",
            r"like in",
            r"remember from",
            r"from the step",
        ]

    def validate_intro_step_quality(self, intro_step: Dict[str, Any], character: str, lesson_title: str) -> List[str]:
        """
        Validate intro step meets Lesson Creation Rules.
        
        Checks:
        - Character name mentioned
        - Theme is described
        - Character's relevance to theme explained
        - Narrative wrapping (character voice)
        - Sets student expectations
        
        Args:
            intro_step: The intro step object
            character: Character slug
            lesson_title: Lesson title (for theme context)
            
        Returns:
            List of error messages (empty if valid)
        """
        errors = []
        
        # Extract message and content
        message = intro_step.get("message", "").lower()
        content = intro_step.get("content", {})
        feedback = content.get("correct_feedback", "").lower()
        full_text = message + " " + feedback
        
        # Must have message
        if not message:
            errors.append("Intro step message is empty")
            return errors
        
        # Check for character name mention (use character slug as proxy)
        char_name_pattern = character.replace("-", "").replace("_", "")
        if char_name_pattern not in message.replace(" ", "").replace("-", "").replace("_", ""):
            errors.append(f"Intro step should mention character '{character}' by name")
        
        # Check for greeting pattern (typical in intro)
        if not re.search(r"\[.*greeting.*\]", message, re.IGNORECASE):
            errors.append("Intro step should include [greeting] placeholder or greeting structure")
        
        # Check message length (should be substantive, not too short)
        if len(message.split()) < 20:
            errors.append("Intro step message is too brief - should set expectations and introduce character")
        
        # Check for theme-related keywords in title
        theme_keywords = self._extract_theme_keywords(lesson_title)
        found_theme_keyword = any(keyword in full_text for keyword in theme_keywords)
        
        if not found_theme_keyword and len(theme_keywords) > 0:
            errors.append(f"Intro step doesn't clearly connect to lesson theme ('{lesson_title}')")
        
        return errors

    def validate_teach_step_quality(self, teach_step: Dict[str, Any], lesson_title: str) -> List[str]:
        """
        Validate teach step has depth and substance.
        
        Checks:
        - 3+ teaching points
        - Teaching points are substantive
        - Example or anecdote present
        - Content depth
        
        Args:
            teach_step: The teach step object
            lesson_title: Lesson title
            
        Returns:
            List of error messages
        """
        errors = []
        
        content = teach_step.get("content", {})
        teaching_points = content.get("teaching_points", [])
        message = teach_step.get("message", "")
        
        # Check for teaching points
        if not teaching_points or len(teaching_points) < 3:
            errors.append(f"Teach step should have 3+ teaching points (found {len(teaching_points)})")
        
        # Check teaching point substance
        for i, point in enumerate(teaching_points):
            point_str = str(point).lower()
            # Points should be meaningful sentences, not single words
            if len(point_str.split()) < 5:
                errors.append(f"Teaching point {i+1} is too brief: '{point}' - should be a complete concept")
        
        # Check for examples or anecdotes
        example_keywords = ["example", "for instance", "like", "such as", "imagine", "picture", "think of", "story"]
        has_example = any(keyword in message.lower() for keyword in example_keywords)
        
        if not has_example:
            errors.append("Teach step should include example(s) or anecdote(s) to illustrate concepts")
        
        # Check overall message length
        if len(message.split()) < 50:
            errors.append("Teach step message is too brief - should provide in-depth explanation with examples")
        
        return errors

    def validate_completion_step_quality(self, completion_step: Dict[str, Any], intro_step: Dict[str, Any], lesson_title: str) -> List[str]:
        """
        Validate completion step summarizes and encourages reflection.
        
        Checks:
        - Summarizes key takeaways
        - Celebrates achievement
        - Encourages reflection
        - Connects back to lesson theme
        
        Args:
            completion_step: The completion step object
            intro_step: The intro step (for reference)
            lesson_title: Lesson title
            
        Returns:
            List of error messages
        """
        errors = []
        
        message = completion_step.get("message", "").lower()
        content = completion_step.get("content", {})
        feedback = content.get("correct_feedback", "").lower()
        full_text = message + " " + feedback
        
        if not message:
            errors.append("Completion step message is empty")
            return errors
        
        # Check for celebration/achievement language
        celebration_keywords = ["congratulations", "amazing", "awesome", "great", "proud", "excellent", "well done", "incredible"]
        has_celebration = any(keyword in full_text for keyword in celebration_keywords)
        
        if not has_celebration:
            errors.append("Completion step should celebrate achievement or express pride in student")
        
        # Check for reflection encouragement
        reflection_keywords = ["reflect", "think about", "consider", "how will you", "in your life", "apply", "practice", "remember"]
        has_reflection = any(keyword in full_text for keyword in reflection_keywords)
        
        if not has_reflection:
            errors.append("Completion step should encourage reflection on how to apply learning")
        
        # Check message length
        if len(message.split()) < 30:
            errors.append("Completion step message is too brief - should summarize and encourage reflection")
        
        return errors

    def validate_step_independence(self, steps: List[Dict[str, Any]]) -> List[str]:
        """
        Validate that each step is self-contained and doesn't reference others.
        
        Checks:
        - No "previous step" or "last step" references
        - No "remember from step X" patterns
        - Each step has complete context
        
        Args:
            steps: List of step objects
            
        Returns:
            List of error messages
        """
        errors = []
        
        for i, step in enumerate(steps):
            # Skip intro and completion (they're allowed to reference lesson theme)
            step_type = step.get("step_type", "")
            if step_type in ["intro", "completion"]:
                continue
            
            message = step.get("message", "").lower()
            content = step.get("content", {})
            
            # Check message for cross-step references
            for pattern in self.cross_step_patterns:
                if re.search(pattern, message, re.IGNORECASE):
                    errors.append(f"Step {i} ({step_type}) references a previous step: '{pattern}'. Steps should be independent and self-contained.")
                    break
            
            # Check content fields for common cross-references
            for field, value in content.items():
                if isinstance(value, str):
                    value_lower = value.lower()
                    for pattern in self.cross_step_patterns:
                        if re.search(pattern, value_lower, re.IGNORECASE):
                            errors.append(f"Step {i} ({step_type}) field '{field}' references another step. Each step must be self-contained.")
                            break
        
        return errors

    def check_step_type_duplication(self, steps: List[Dict[str, Any]]) -> List[str]:
        """
        Verify no duplicate step types in interactive steps (1-8).
        
        Args:
            steps: List of step objects
            
        Returns:
            List of error messages
        """
        errors = []
        
        # Extract step types from interactive steps (1-8, not intro/completion)
        interactive_steps = steps[1:-1] if len(steps) > 2 else []
        step_types = [s.get("step_type", "") for s in interactive_steps]
        
        # Find duplicates
        seen = set()
        duplicates = set()
        for step_type in step_types:
            if step_type in seen:
                duplicates.add(step_type)
            seen.add(step_type)
        
        if duplicates:
            dup_str = ", ".join(sorted(duplicates))
            errors.append(f"Duplicate step types found in interactive steps: {dup_str}. Each type should appear only once.")
        
        return errors

    def validate_character_theme_match(self, character: str, lesson_title: str, lesson_description: str, character_profiles: Dict[str, Dict[str, Any]] = None) -> Tuple[bool, str]:
        """
        Validate that character matches lesson theme.
        
        Args:
            character: Character slug
            lesson_title: Lesson title
            lesson_description: Lesson description
            character_profiles: Optional character profiles dict
            
        Returns:
            Tuple of (is_match: bool, explanation: str)
        """
        if not character_profiles and not self.character_profiles:
            return True, "Character profile not available for validation"
        
        profiles = character_profiles or self.character_profiles
        
        if character not in profiles:
            return False, f"Character '{character}' not found in profiles"
        
        char_profile = profiles[character]
        char_themes = char_profile.get("themes", [])
        
        # Extract theme keywords from lesson
        lesson_text = f"{lesson_title} {lesson_description}".lower()
        lesson_keywords = self._extract_keywords(lesson_text)
        
        # Check for theme overlap
        theme_overlap = [t for t in char_themes if self._keyword_match(t, lesson_keywords)]
        
        if theme_overlap:
            return True, f"✓ Character '{character}' matches lesson theme (matches: {', '.join(theme_overlap)})"
        else:
            return False, f"✗ Character '{character}' themes ({', '.join(char_themes)}) don't clearly match lesson theme"

    def _extract_theme_keywords(self, text: str) -> List[str]:
        """Extract potential theme keywords from text."""
        # Simple extraction of meaningful words
        words = text.lower().split()
        # Filter out common words
        stop_words = {"the", "a", "an", "and", "or", "is", "are", "be", "been", "of", "in", "to", "for"}
        return [w for w in words if w not in stop_words and len(w) > 3]

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text for matching."""
        # Remove punctuation and split
        text = re.sub(r"[^\w\s]", " ", text)
        words = text.split()
        return [w.lower() for w in words if len(w) > 3]

    def _keyword_match(self, theme: str, keywords: List[str]) -> bool:
        """Check if theme matches any keywords."""
        theme_words = theme.lower().split()
        for theme_word in theme_words:
            if theme_word in keywords:
                return True
        return False
