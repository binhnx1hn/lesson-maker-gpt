"""
Character validation and theme matching.

Validates:
- Character exists in CHARACTER_PROFILES
- Character themes match lesson keywords
- Confidence scoring for theme alignment
"""

import re
from src.character_profiles import CHARACTER_PROFILES
from config.constants import STOPWORDS, MIN_LESSON_KEYWORDS


class CharacterValidator:
    """Validates character fit for lessons."""
    
    @staticmethod
    def validate_character_exists(lesson_json):
        """
        Gate: character-exists
        Checks if character exists in CHARACTER_PROFILES.
        """
        from src.validators.structure_validator import ValidationReport
        
        character_slug = lesson_json.get("lesson", {}).get("character", "")
        
        if not character_slug:
            return ValidationReport(
                is_valid=False,
                validator_name="CharacterExistsValidator",
                gate_id="character-exists",
                errors=["lesson.character is missing"]
            )
        
        if character_slug not in CHARACTER_PROFILES:
            available = list(CHARACTER_PROFILES.keys())
            return ValidationReport(
                is_valid=False,
                validator_name="CharacterExistsValidator",
                gate_id="character-exists",
                errors=[
                    f"Character '{character_slug}' not found in CHARACTER_PROFILES. "
                    f"Available: {available[:5]}... ({len(available)} total)"
                ]
            )
        
        return ValidationReport(
            is_valid=True,
            validator_name="CharacterExistsValidator",
            gate_id="character-exists"
        )


class CharacterThemeMatcher:
    """Matches characters to lesson themes using keyword extraction."""
    
    def __init__(self):
        self.character_profiles = CHARACTER_PROFILES
        self.stopwords = STOPWORDS
    
    def extract_theme_keywords(self, lesson_title, lesson_description):
        """
        Extract meaningful keywords from lesson metadata.
        
        Process:
        1. Combine title + description into corpus
        2. Lowercase and remove punctuation
        3. Split into tokens
        4. Filter stopwords and short words (<4 chars)
        5. Return keywords
        """
        corpus = f"{lesson_title} {lesson_description}".lower()
        
        # Remove punctuation
        corpus = re.sub(r"[^\w\s]", " ", corpus)
        
        # Split and filter
        tokens = corpus.split()
        keywords = [
            token for token in tokens
            if len(token) > 3 and token not in self.stopwords
        ]
        
        return keywords
    
    def match_character_to_theme(self, character_slug, theme_keywords):
        """
        Match character themes to lesson keywords.
        
        Returns:
            (is_match: bool, overlap_themes: list, explanation: str)
        """
        if character_slug not in self.character_profiles:
            return False, [], f"Character '{character_slug}' not found"
        
        char_profile = self.character_profiles[character_slug]
        char_themes = char_profile.get("themes", [])
        
        # Find overlap: which character themes appear in lesson keywords
        overlap = [
            theme for theme in char_themes
            if self._theme_matches_keywords(theme, theme_keywords)
        ]
        
        # Match if at least 1 theme overlaps
        is_match = len(overlap) > 0
        
        explanation = (
            f"✓ Character '{character_slug}' matches themes: {', '.join(overlap)}"
            if is_match
            else f"✗ Character '{character_slug}' themes don't clearly match lesson"
        )
        
        return is_match, overlap, explanation
    
    def _theme_matches_keywords(self, theme, keywords):
        """
        Check if theme appears in keywords (direct, partial, or semantic match).
        
        Examples:
        - theme="resilience", keywords=["bounce", "back", "setback", "resilience"]
          → True (direct match)
        - theme="growth", keywords=["personal", "development", "progress"]
          → True (semantic: "growth" ≈ "development")
        - theme="strength", keywords=["courage", "brave"]
          → False (no match)
        """
        theme_words = theme.lower().split()
        keyword_str = " ".join(keywords).lower()
        
        # Direct match
        if theme in keyword_str:
            return True
        
        # Partial match (check each word of theme)
        for word in theme_words:
            if word in keywords:
                return True
        
        # Semantic partial (common synonyms)
        synonyms_map = {
            "growth": ["development", "progress", "learn", "improve", "learning"],
            "strength": ["power", "courage", "brave", "resilient", "strong"],
            "creativity": ["create", "imagine", "art", "design", "creative"],
            "empathy": ["understand", "compassion", "care", "connect", "caring"],
            "wisdom": ["knowledge", "learn", "understand", "think", "thought"],
            "courage": ["brave", "fear", "overcome", "challenge", "confident"],
            "balance": ["equilibrium", "harmony", "manage", "stable", "steady"],
            "communication": ["talk", "speak", "share", "discuss", "listening"],
            "leadership": ["leader", "guide", "lead", "direct", "team"],
            "responsibility": ["responsible", "accountable", "duty", "own"],
            "resilience": ["bounce", "back", "recover", "persist", "overcome"],
            "kindness": ["kind", "nice", "gentle", "compassion", "care"],
            "confidence": ["confident", "believe", "trust", "faith", "assured"],
            "curiosity": ["curious", "explore", "discover", "wonder", "question"],
            "independence": ["independent", "self-reliant", "autonomous", "freedom"],
            "innovation": ["innovate", "novel", "new", "creative", "invent"],
        }
        
        if theme in synonyms_map:
            for synonym in synonyms_map[theme]:
                if synonym in keywords:
                    return True
        
        return False
    
    def validate_character_fit(self, character_slug, lesson_title, lesson_description):
        """
        Complete validation: returns detailed report.
        """
        keywords = self.extract_theme_keywords(lesson_title, lesson_description)
        is_match, overlap, explanation = self.match_character_to_theme(character_slug, keywords)
        
        if character_slug not in self.character_profiles:
            char_themes = []
        else:
            char_themes = self.character_profiles[character_slug].get("themes", [])
        
        fit_score = (
            len(overlap) / max(len(char_themes), 1) 
            if is_match else 0.0
        )
        
        return {
            "character": character_slug,
            "is_match": is_match,
            "overlap_themes": overlap,
            "lesson_keywords": keywords,
            "character_themes": char_themes,
            "explanation": explanation,
            "fit_score": fit_score
        }
    
    def select_best_character(self, lesson_title, lesson_description):
        """
        Auto-select best character when user doesn't specify one.
        
        Algorithm:
        1. Extract theme keywords from lesson
        2. For each character, calculate match score (overlap ÷ char_themes)
        3. Return character with highest fit score
        4. Tie-break: prefer characters with more diverse themes
        
        Returns:
            character_slug (string)
        """
        keywords = self.extract_theme_keywords(lesson_title, lesson_description)
        
        if not keywords or len(keywords) < MIN_LESSON_KEYWORDS:
            # Default to first character if can't extract keywords
            return list(self.character_profiles.keys())[0]
        
        scores = {}
        for slug, profile in self.character_profiles.items():
            _, overlap, _ = self.match_character_to_theme(slug, keywords)
            themes_count = len(profile.get("themes", []))
            fit_score = len(overlap) / max(themes_count, 1)
            # Tie-break: prefer more diverse characters (more themes)
            scores[slug] = (fit_score, themes_count)
        
        # Return highest scoring character (tuple comparison: first by fit_score, then by themes_count)
        best_character = max(scores, key=scores.get)
        return best_character


def validate_character_theme_match(lesson_json):
    """
    Gate: character-theme-match
    Validates character-theme alignment using keyword extraction.
    """
    from src.validators.structure_validator import ValidationReport
    
    character_slug = lesson_json.get("lesson", {}).get("character", "")
    lesson_title = lesson_json.get("lesson", {}).get("title", "")
    lesson_description = lesson_json.get("lesson", {}).get("description", "")
    
    if not character_slug:
        return ValidationReport(
            is_valid=False,
            validator_name="CharacterThemeMatchValidator",
            gate_id="character-theme-match",
            errors=["lesson.character is missing"]
        )
    
    matcher = CharacterThemeMatcher()
    report = matcher.validate_character_fit(character_slug, lesson_title, lesson_description)
    
    errors = [] if report["is_match"] else [report["explanation"]]
    
    return ValidationReport(
        is_valid=report["is_match"],
        validator_name="CharacterThemeMatchValidator",
        gate_id="character-theme-match",
        errors=errors,
        details=report
    )
