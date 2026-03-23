# Lesson Maker GPT — Technical Specification
**Version:** 3.0  
**Date:** 2026-03-23  
**Status:** READY FOR BACKEND IMPLEMENTATION  
**Audience:** Backend Developer (Python Implementation)

---

## EXECUTIVE SUMMARY

This document specifies the complete technical implementation for the Lesson Maker GPT backend. It covers:
- **10-step lesson structure contract** with mandatory positions and constraints
- **Character-theme matching algorithm** with keyword extraction
- **Step independence validation** rules preventing cross-references
- **3-mode operation** (Fix/Single/Batch) with I/O contracts
- **Code organization** with folder structure and module responsibilities
- **Validators suite** enforcing all Lesson Creation Rules
- **Quality gates** before lesson approval

**Key Client Requirements:**
- NO AI-generated generic code — all code must be intentional and business-logic driven
- Lessons MUST follow "Lesson Creation Rules.md" EXACTLY
- 3 modes MUST be documented and verified
- Files MUST be organized (src/, docs/, config/, output/, tests/)

---

## 1. LESSON STRUCTURE CONTRACT

### 1.1 10-Step Mandatory Architecture

Every lesson MUST have exactly 10 steps (step_number: 0-9):

| Step Position | Type | Mandatory | XP | Rules | Purpose |
|---|---|---|---|---|---|
| **0** | `intro` | ✅ YES | 0 | Character name + theme mention + narrative | Set stage, introduce character |
| **1** | `teach` | ✅ YES | 10-15 | 3+ teaching points + examples + anecdotes | Deep explanation with character voice |
| **2-8** | Interactive (7 unique) | ✅ YES (7 steps) | 10-25 each | Each type appears once only; no consecutive repeats | Reinforce learning through varied activities |
| **9** | `completion` | ✅ YES | 0 | Summary + celebration + reflection prompt | Celebrate achievement, encourage application |

**Total XP:** 80-120 (sum of all step rewards must equal lesson.xp_reward)

### 1.2 Step Position Mapping

```python
# PSEUDOCODE: Step Position Contract
class StepPositionContract:
    STEP_0_INTRO = {
        "step_number": 0,
        "step_type": "intro",
        "xp_reward": 0,
        "required_content": ["correct_feedback"],
        "message_requirements": [
            "Must start with [greeting] placeholder",
            "Must mention character name/slug",
            "Must describe lesson theme",
            "Must explain how character embodies theme",
            "Must set expectations for student"
        ]
    }
    
    STEP_1_TEACH = {
        "step_number": 1,
        "step_type": "teach",
        "xp_reward": "10-15",  # Difficulty-based
        "required_content": ["teaching_points"],
        "teaching_points_min": 3,
        "content_requirements": [
            "teaching_points must be substantive (5+ words each)",
            "message must include character anecdotes/examples",
            "must reference character's personality/themes",
            "must connect to lesson topic specifically"
        ]
    }
    
    STEPS_2_TO_8_INTERACTIVE = {
        "count": 7,
        "step_numbers": [2, 3, 4, 5, 6, 7, 8],
        "xp_reward_range": "10-25 per step",
        "constraints": [
            "Each step must be UNIQUE step_type",
            "No same type can appear twice",
            "No consecutive steps with same type",
            "Difficulty progression: 2-3(easy), 4-6(medium), 7-8(hard)",
            "Total XP 2-8: between 80-120 minus teach XP"
        ]
    }
    
    STEP_9_COMPLETION = {
        "step_number": 9,
        "step_type": "completion",
        "xp_reward": 0,
        "required_content": ["correct_feedback"],
        "message_requirements": [
            "Must summarize 2-3 key takeaways",
            "Must celebrate student achievement",
            "Must encourage reflection",
            "Must show how to apply in real life",
            "Must reference lesson theme"
        ]
    }
```

### 1.3 XP Reward Structure

```python
# XP Distribution Rules (STRICT)
XP_INTRO_COMPLETION = 0  # Always 0
XP_TEACH = 10_15         # Depends on difficulty
XP_INTERACTIVE_MIN = 10  # Per interactive step
XP_INTERACTIVE_MAX = 25  # Per interactive step
XP_LESSON_MIN_TOTAL = 80
XP_LESSON_MAX_TOTAL = 120

# Difficulty Mapping (for teach step)
XP_BY_DIFFICULTY = {
    "easy": 10,
    "medium": 12,
    "hard": 15
}

# Interactive steps should balance remaining XP
# Example: teach=12, interactive steps 2-8 should sum to 68-108
def validate_xp_distribution(lesson):
    intro_xp = 0
    teach_xp = lesson.steps[1].xp_reward
    completion_xp = 0
    interactive_xp = sum(lesson.steps[i].xp_reward for i in range(2, 9))
    
    total = intro_xp + teach_xp + interactive_xp + completion_xp
    
    assert total == lesson.xp_reward, "Total XP mismatch"
    assert 80 <= total <= 120, "Total XP out of range"
    assert teach_xp in [10, 15], "Teach XP invalid"
    return True
```

### 1.4 Difficulty Level Progression

```python
DIFFICULTY_PROGRESSION = {
    "steps_2_3": "easy",      # Should be marked "easy"
    "steps_4_6": "medium",    # Should be marked "medium"
    "steps_7_8": "hard"       # Should be marked "hard"
}

# Validation: steps should generally follow progression
def validate_difficulty_progression(steps):
    for i in [2, 3]:
        assert steps[i].difficulty_level == "easy", f"Step {i} should be easy"
    for i in [4, 5, 6]:
        assert steps[i].difficulty_level in ["easy", "medium"], f"Step {i} should be easy-medium"
    for i in [7, 8]:
        assert steps[i].difficulty_level in ["medium", "hard"], f"Step {i} should be medium-hard"
```

---

## 2. CHARACTER-THEME MATCHING SPECIFICATION

### 2.1 Character Profile Data Structure

```python
# From src/character_profiles.py — 30 characters available
CHARACTER_PROFILES = {
    "character_slug": {
        "name": "Human Name",
        "themes": ["theme1", "theme2", "theme3", ...],  # Min 3 keywords
        "backstory": "string (100-200 chars)",
        "personality_traits": ["trait1", "trait2", ...],
        "speaking_style": "string (description)",
        "example_lesson_fit": "string (topic area)"
    }
}

# Example: aeris-greenbloom
CHARACTER_PROFILES["aeris-greenbloom"] = {
    "name": "Aeris Greenbloom",
    "themes": ["growth", "nature", "balance", "patience", "development"],
    "backstory": "A guardian of natural growth and seasonal change who understands that all things take time to flourish",
    "personality_traits": ["nurturing", "patient", "wise", "connected to nature"],
    "speaking_style": "warm, encouraging, uses natural metaphors and growth analogies",
    "example_lesson_fit": "Personal growth, patience, learning progression"
}
```

### 2.2 Character-Theme Matching Algorithm

**Goal:** Validate that selected character matches lesson theme.

```python
class CharacterThemeMatcher:
    """
    Validates character-theme alignment using keyword extraction and fuzzy matching.
    """
    
    def __init__(self, character_profiles: dict):
        self.character_profiles = character_profiles
    
    def extract_theme_keywords(self, lesson_title: str, lesson_description: str) -> list:
        """
        Extract theme keywords from lesson metadata.
        
        Process:
        1. Combine title + description into corpus
        2. Lowercase and split into tokens
        3. Remove stopwords (the, a, is, are, of, in, to, for, etc.)
        4. Keep words with length > 3
        5. Return list of meaningful keywords
        """
        corpus = f"{lesson_title} {lesson_description}".lower()
        
        # Remove punctuation
        corpus = re.sub(r"[^\w\s]", " ", corpus)
        
        # Split and filter
        stopwords = {
            "the", "a", "an", "and", "or", "is", "are", "be", "been",
            "of", "in", "to", "for", "with", "from", "by", "at", "as"
        }
        
        tokens = corpus.split()
        keywords = [
            token for token in tokens 
            if len(token) > 3 and token not in stopwords
        ]
        
        return keywords
    
    def match_character_to_theme(self, character_slug: str, theme_keywords: list) -> tuple:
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
    
    def _theme_matches_keywords(self, theme: str, keywords: list) -> bool:
        """
        Check if theme appears in keywords (direct or partial match).
        
        Examples:
        - theme="resilience", keywords=["bounce", "back", "setback", "resilience"]
          → True (direct match)
        
        - theme="growth", keywords=["personal", "development", "progress", "learn"]
          → True (partial: "growth" ≈ "development")
        
        - theme="strength", keywords=["courage", "brave", "bold"]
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
            "growth": ["development", "progress", "learn", "improve"],
            "strength": ["power", "courage", "brave", "resilient"],
            "creativity": ["create", "imagine", "art", "design"],
            "empathy": ["understand", "compassion", "care", "connect"],
            "wisdom": ["knowledge", "learn", "understand", "think"],
        }
        
        if theme in synonyms_map:
            for synonym in synonyms_map[theme]:
                if synonym in keywords:
                    return True
        
        return False
    
    def validate_character_fit(self, character_slug: str, lesson_title: str, 
                               lesson_description: str) -> dict:
        """
        Complete validation: returns detailed report.
        """
        keywords = self.extract_theme_keywords(lesson_title, lesson_description)
        is_match, overlap, explanation = self.match_character_to_theme(character_slug, keywords)
        
        return {
            "character": character_slug,
            "is_match": is_match,
            "overlap_themes": overlap,
            "lesson_keywords": keywords,
            "character_themes": self.character_profiles[character_slug].get("themes", []),
            "explanation": explanation,
            "fit_score": len(overlap) / max(len(self.character_profiles[character_slug].get("themes", [])), 1)
        }
```

### 2.3 Character Selection When Not Specified

```python
def select_best_character(lesson_title: str, lesson_description: str, 
                         character_profiles: dict) -> str:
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
    matcher = CharacterThemeMatcher(character_profiles)
    keywords = matcher.extract_theme_keywords(lesson_title, lesson_description)
    
    scores = {}
    for slug, profile in character_profiles.items():
        _, overlap, _ = matcher.match_character_to_theme(slug, keywords)
        fit_score = len(overlap) / len(profile.get("themes", []))
        scores[slug] = fit_score
    
    # Return highest scoring character
    best_character = max(scores, key=scores.get)
    return best_character
```

---

## 3. STEP INDEPENDENCE VALIDATION

### 3.1 Step Independence Rules

**Definition:** A step is "self-contained" if a student can understand and complete it WITHOUT referencing any previous step.

```python
# FORBIDDEN patterns (cross-step references)
CROSS_STEP_FORBIDDEN_PATTERNS = [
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
    r"as we learned",
    r"like you did",
    r"back in"
]

# ALLOWED: Lesson theme references (for intro/completion only)
ALLOWED_LESSON_REFERENCES = [
    r"lesson theme",
    r"lesson topic",
    r"this lesson",
    r"today's lesson"
]
```

### 3.2 Step Independence Validator Implementation

```python
class StepIndependenceValidator:
    """
    Ensures each step is completely self-contained.
    """
    
    def __init__(self):
        self.cross_step_patterns = [
            r"previous step", r"last step", r"earlier", r"before you",
            r"you just", r"step \d+", r"in step", r"like in", r"remember from",
            r"from the step", r"as we learned", r"like you did", r"back in"
        ]
        self.allowed_patterns = [r"lesson", r"today", r"this topic"]
    
    def validate_step_independence(self, steps: list) -> dict:
        """
        Validate all steps are independent.
        
        Returns:
            {
                "is_valid": bool,
                "errors": [list of error strings],
                "violations": [
                    {
                        "step_number": int,
                        "step_type": str,
                        "field": str,
                        "pattern": str,
                        "text_sample": str
                    }
                ]
            }
        """
        errors = []
        violations = []
        
        for i, step in enumerate(steps):
            # Skip intro/completion (they reference lesson theme, which is OK)
            step_type = step.get("step_type", "")
            if step_type in ["intro", "completion"]:
                continue
            
            # Check message field
            message = step.get("message", "").lower()
            for pattern in self.cross_step_patterns:
                if re.search(pattern, message, re.IGNORECASE):
                    violations.append({
                        "step_number": i,
                        "step_type": step_type,
                        "field": "message",
                        "pattern": pattern,
                        "text_sample": message[:100]
                    })
                    errors.append(
                        f"Step {i} ({step_type}): message references previous step "
                        f"(pattern: '{pattern}')"
                    )
                    break
            
            # Check content fields
            content = step.get("content", {})
            for field, value in content.items():
                if not isinstance(value, str):
                    continue
                
                value_lower = value.lower()
                for pattern in self.cross_step_patterns:
                    if re.search(pattern, value_lower, re.IGNORECASE):
                        violations.append({
                            "step_number": i,
                            "step_type": step_type,
                            "field": field,
                            "pattern": pattern,
                            "text_sample": value_lower[:100]
                        })
                        errors.append(
                            f"Step {i} ({step_type}): content.{field} references "
                            f"previous step (pattern: '{pattern}')"
                        )
                        break
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "violations": violations
        }
    
    def check_step_has_full_context(self, step: dict, lesson_context: dict) -> list:
        """
        Verify step explains concepts fully (not assuming prior knowledge).
        
        Checks:
        - Does the step define its key terms?
        - Are examples provided (not just "like before")?
        - Is the scenario/question fully explained?
        """
        errors = []
        step_type = step.get("step_type", "")
        
        # For choice/scenario/quiz: check question is complete
        if step_type in ["choice", "scenario", "quiz"]:
            content = step.get("content", {})
            question = content.get("question") or content.get("text") or ""
            
            if len(question.split()) < 10:
                errors.append(f"Step question too brief for independent understanding")
        
        # For teaching/reflection: check message is substantive
        message = step.get("message", "")
        if len(message.split()) < 15:
            errors.append(f"Step message too brief to be self-contained")
        
        return errors
```

---

## 4. THREE-MODE SPECIFICATION

### 4.1 Mode 1: FIX (Input → Fix → Output)

**Purpose:** Take an existing lesson JSON and apply fix instructions.

**I/O Contract:**

```python
class ModeFixContract:
    INPUT = {
        "input_file": "path/to/lesson.json",
        "instructions": "string (e.g., 'Make step 1 more character-specific')",
        "topic": "optional: string (for context)"
    }
    
    PROCESS = {
        "1_load": "Read and parse existing lesson JSON",
        "2_validate": "Validate current lesson structure",
        "3_apply_fix": "Send to OpenAI with fix instructions + system prompt",
        "4_validate_fixed": "Validate fixed lesson against all Lesson Creation Rules",
        "5_return": "Return fixed JSON"
    }
    
    OUTPUT = {
        "lesson": { /* fixed lesson metadata */ },
        "steps": [ /* fixed steps */ ]
    }
    
    QUALITY_GATES = [
        "Fixed lesson has exactly 10 steps",
        "Step types follow rules (0=intro, 1=teach, 2-8=unique, 9=completion)",
        "XP total is 80-120",
        "All steps pass independence check",
        "Character exists in CHARACTER_PROFILES",
        "Character theme matches lesson title"
    ]
```

**CLI Usage:**
```bash
python lesson_maker.py fix \
  --input output/lesson.json \
  --instructions "Make step 1 more character-specific" \
  --output output/lesson-fixed.json \
  --validate
```

### 4.2 Mode 2: SINGLE (Topic + Title → Generate 1 Lesson)

**Purpose:** Generate a single lesson with specific title and topic.

**I/O Contract:**

```python
class ModeSingleContract:
    INPUT = {
        "topic": "string (e.g., 'mind-mastery/confidence')",
        "title": "string (e.g., 'Building Confidence')",
        "description": "optional: string (lesson hook)",
        "difficulty": "optional: 'easy' | 'medium' | 'hard'",
        "character": "optional: character_slug (must exist in CHARACTER_PROFILES)",
        "order": "optional: int (position in topic, default 1)"
    }
    
    PROCESS = {
        "1_validate_input": "Check topic/title provided, character exists if specified",
        "2_select_character": "If not specified, auto-select best match for theme",
        "3_generate": "Call OpenAI with system prompt + lesson parameters",
        "4_validate": "Run full validator suite",
        "5_return_or_save": "Output to file or stdout"
    }
    
    OUTPUT = {
        "lesson": { /* single lesson metadata */ },
        "steps": [ /* 10 steps */ ]
    }
```

**CLI Usage:**
```bash
# Generate with specific character
python lesson_maker.py generate-single \
  --topic "mind-mastery/confidence" \
  --title "Building Confidence" \
  --difficulty medium \
  --character ironclad \
  --output output/lesson.json \
  --validate

# Generate with auto-selected character
python lesson_maker.py generate-single \
  --topic "life-skills/goal-setting" \
  --title "SMART Goals" \
  --output output/lesson.json
```

### 4.3 Mode 3: BATCH (Topic + Chapter → Generate 5 Lessons)

**Purpose:** Generate multiple lessons under the same topic/chapter.

**I/O Contract:**

```python
class ModeBatchContract:
    INPUT = {
        "topic": "string (e.g., 'mind-mastery/confidence')",
        "description": "optional: string (chapter description, guides lesson generation)",
        "difficulty": "optional: 'easy' | 'medium' | 'hard'",
        "num_lessons": "optional: int (default 5)",
        "order_start": "optional: int (starting position, default 1)",
        "output_dir": "string (directory to save all lesson JSONs)"
    }
    
    PROCESS = {
        "1_validate_input": "Check topic provided, output_dir writable",
        "2_propose_titles": "Call OpenAI to suggest lesson titles for chapter",
        "3_generate_each": "For each proposed lesson: generate and validate",
        "4_save_all": "Save each to numbered file (01-title.json, 02-title.json, ...)",
        "5_return_summary": "List of saved file paths"
    }
    
    OUTPUT = {
        "total_lessons": 5,
        "saved_files": [
            "output/01-lesson-one.json",
            "output/02-lesson-two.json",
            ...
        ],
        "validation_summary": {
            "passed": 5,
            "failed": 0
        }
    }
```

**CLI Usage:**
```bash
python lesson_maker.py generate-batch \
  --topic "mind-mastery/confidence" \
  --description "Building self-belief and resilience" \
  --num-lessons 5 \
  --difficulty medium \
  --output-dir output/ \
  --validate
```

---

## 5. CODE ORGANIZATION SPECIFICATION

### 5.1 Folder Structure

```
lesson-maker-gpt/
├── src/
│   ├── __init__.py
│   ├── character_profiles.py          # 30 character definitions + getters
│   ├── validators_advanced.py         # Quality validators (intro, teach, completion, independence)
│   ├── validators_core.py             # NEW: Core step structure + XP validators
│   ├── validators_schema.py           # NEW: JSON schema validation
│   ├── character_matcher.py           # NEW: Theme matching algorithm
│   ├── lesson_builder.py              # NEW: Step/lesson assembly logic
│   └── step_types.py                  # NEW: Step type definitions + factories
│
├── config/
│   ├── settings.py                    # Config: API keys, limits, paths
│   ├── step_types_config.py          # NEW: Step type configurations
│   └── constants.py                   # NEW: Magic numbers, enums
│
├── output/
│   └── *.json                         # Generated lessons
│
├── tests/
│   ├── test_validators_core.py        # NEW: Test 10-step structure
│   ├── test_validators_schema.py      # NEW: Test JSON schema
│   ├── test_character_matcher.py      # NEW: Test theme matching
│   ├── test_step_independence.py      # NEW: Test independence rules
│   └── test_quality_gates.py          # NEW: Test full validation
│
├── docs/
│   ├── project.md                     # Project pipeline
│   ├── codemap.md                     # (if exists)
│   └── SYSTEM-PROMPT-v2.md           # GPT system prompt
│
├── lesson_maker.py                    # CLI entry point (3 modes)
├── openai_client.py                   # OpenAI integration
├── Lesson Creation Rules.md           # Client requirements
└── research.md                        # THIS FILE
```

### 5.2 Module Responsibilities

#### [`src/character_profiles.py`](src/character_profiles.py:1)
**Responsibility:** Provide all 30 character definitions and helper functions.

```python
# Exports:
CHARACTER_PROFILES: dict  # All 30 characters

def get_character_profile(character_slug: str) -> dict
def get_character_themes(character_slug: str) -> list
def get_all_character_names() -> list
def validate_character_exists(character_slug: str) -> bool
```

#### [`src/character_matcher.py`](src/character_matcher.py) **(NEW)**
**Responsibility:** Match characters to lesson themes using keyword extraction.

```python
class CharacterThemeMatcher:
    def extract_theme_keywords(lesson_title, lesson_description) -> list
    def match_character_to_theme(character_slug, theme_keywords) -> tuple
    def validate_character_fit(character_slug, lesson_title, lesson_description) -> dict
    def select_best_character(lesson_title, lesson_description) -> str
```

#### [`src/validators_core.py`](src/validators_core.py) **(NEW)**
**Responsibility:** Validate core 10-step structure, XP distribution, position rules.

```python
class CoreStructureValidator:
    def validate_step_count(steps) -> dict
    def validate_step_positions(steps) -> dict  # 0=intro, 1=teach, 9=completion
    def validate_step_types(steps) -> dict      # Unique types 2-8
    def validate_xp_distribution(lesson) -> dict
    def validate_difficulty_progression(steps) -> dict
```

#### [`src/validators_schema.py`](src/validators_schema.py) **(NEW)**
**Responsibility:** Validate JSON schema compliance (Lesson Creation Rules.md).

```python
class SchemaValidator:
    def validate_lesson_schema(lesson_json) -> dict
    def validate_step_schema(step, step_number) -> dict
    def validate_content_fields(step) -> dict
    def get_allowed_fields_for_type(step_type) -> list
```

#### [`src/validators_advanced.py`](src/validators_advanced.py) **(ENHANCED)**
**Responsibility:** Validate quality of intro/teach/completion, independence, duplication.

```python
class LessonQualityValidator:
    # Existing methods (from current file)
    def validate_intro_step_quality(intro_step, character, lesson_title) -> list
    def validate_teach_step_quality(teach_step, lesson_title) -> list
    def validate_completion_step_quality(completion_step, intro_step, lesson_title) -> list
    def validate_step_independence(steps) -> list
    def check_step_type_duplication(steps) -> list
    def validate_character_theme_match(character, lesson_title, lesson_description) -> tuple
```

#### [`src/step_types.py`](src/step_types.py) **(NEW)**
**Responsibility:** Define all 19 step types and their schemas.

```python
class StepType:
    """Base class for step types."""
    name: str
    required_fields: list
    optional_fields: list
    xp_range: tuple

class IntroStep(StepType)
class CompletionStep(StepType)
class TeachStep(StepType)
class ChoiceStep(StepType)
class QuizStep(StepType)
# ... 14 more step types

STEP_TYPE_REGISTRY: dict  # Mapping: name → class
```

#### [`src/lesson_builder.py`](src/lesson_builder.py) **(NEW)**
**Responsibility:** Assemble lesson and steps with business logic (not AI-generated).

```python
class LessonBuilder:
    def build_lesson_metadata(title, description, difficulty, character, order) -> dict
    def validate_and_assemble_steps(steps_list, lesson_metadata) -> dict
    def calculate_xp_totals(steps) -> int
    def create_full_lesson(metadata, steps) -> dict
```

#### [`config/constants.py`](config/constants.py) **(NEW)**
**Responsibility:** All magic numbers and enums.

```python
# Lesson structure
STEPS_TOTAL = 10
STEP_INTRO = 0
STEP_TEACH = 1
STEP_COMPLETION = 9
INTERACTIVE_COUNT = 7
INTERACTIVE_RANGE = range(2, 9)

# XP
XP_INTRO_COMPLETION = 0
XP_TEACH = 10  # or 15
XP_INTERACTIVE_MIN = 10
XP_INTERACTIVE_MAX = 25
XP_LESSON_MIN = 80
XP_LESSON_MAX = 120

# Difficulty
DIFFICULTIES = ("easy", "medium", "hard")
DIFFICULTY_XP_MAP = {
    "easy": 10,
    "medium": 12,
    "hard": 15
}

# Step types (19 total)
STEP_TYPES = [
    "intro", "completion", "teach",
    "choice", "true_false", "fill_blank", "quiz",
    "drag_drop", "sorting", "tap_targets", "sequence", "match_pairs", "word_builder",
    "power_move", "affirmation", "slider", "reflection", "poll", "scenario"
]

# NOT ALLOWED
STEP_TYPES_FORBIDDEN = ["video"]
```

### 5.3 Import Paths (Internal)

```python
# In lesson_maker.py (CLI)
from src.character_profiles import CHARACTER_PROFILES, validate_character_exists
from src.character_matcher import CharacterThemeMatcher
from src.validators_core import CoreStructureValidator
from src.validators_advanced import LessonQualityValidator
from src.lesson_builder import LessonBuilder
from config.constants import *

# In openai_client.py
from src.character_profiles import CHARACTER_PROFILES
from config.settings import OPENAI_API_KEY, MODEL_NAME

# In tests
from src.validators_core import CoreStructureValidator
from src.validators_advanced import LessonQualityValidator
# ... etc
```

---

## 6. VALIDATORS SPECIFICATION (Complete Suite)

### 6.1 Validator Registry

All validators must run in sequence. Each produces a report.

```python
class ValidationReport:
    """Standardized validation result."""
    is_valid: bool
    validator_name: str
    errors: list[str]
    warnings: list[str]
    details: dict

class FullLessonValidator:
    """Orchestrates all validators."""
    
    def run_all_validations(lesson_json: dict) -> dict:
        """
        Returns:
        {
            "is_valid": bool,
            "total_validators_run": int,
            "passed": int,
            "failed": int,
            "reports": [ValidationReport, ...],
            "failed_validators": [str, ...],
            "summary": str
        }
        """
        reports = []
        
        # 1. Schema Validation
        reports.append(SchemaValidator().validate_lesson_schema(lesson_json))
        
        # 2. Core Structure Validation
        reports.append(CoreStructureValidator().validate_step_positions(lesson_json['steps']))
        reports.append(CoreStructureValidator().validate_step_types(lesson_json['steps']))
        reports.append(CoreStructureValidator().validate_xp_distribution(lesson_json))
        reports.append(CoreStructureValidator().validate_difficulty_progression(lesson_json['steps']))
        
        # 3. Quality Validation
        quality_validator = LessonQualityValidator()
        reports.append(quality_validator.validate_intro_step_quality(...))
        reports.append(quality_validator.validate_teach_step_quality(...))
        reports.append(quality_validator.validate_completion_step_quality(...))
        reports.append(quality_validator.validate_step_independence(...))
        reports.append(quality_validator.check_step_type_duplication(...))
        
        # 4. Character Validation
        reports.append(quality_validator.validate_character_theme_match(...))
        
        # Aggregate results
        return aggregate_reports(reports)
```

### 6.2 Individual Validators

#### Validator: 10-Step Structure

```python
def validate_step_count(steps: list) -> ValidationReport:
    """MUST have exactly 10 steps."""
    is_valid = len(steps) == 10
    return ValidationReport(
        is_valid=is_valid,
        validator_name="StepCountValidator",
        errors=[] if is_valid else [f"Expected 10 steps, got {len(steps)}"]
    )
```

#### Validator: Step Positions

```python
def validate_step_positions(steps: list) -> ValidationReport:
    """
    - steps[0].step_type MUST be "intro"
    - steps[1].step_type MUST be "teach"
    - steps[9].step_type MUST be "completion"
    - steps[0].step_number MUST be 0
    - ... all step_numbers 0-9 sequential
    """
    errors = []
    
    if steps[0].get("step_type") != "intro":
        errors.append("Step 0 must be type 'intro'")
    if steps[0].get("step_number") != 0:
        errors.append("Step 0 must have step_number=0")
    
    if steps[1].get("step_type") != "teach":
        errors.append("Step 1 must be type 'teach'")
    if steps[1].get("step_number") != 1:
        errors.append("Step 1 must have step_number=1")
    
    if steps[9].get("step_type") != "completion":
        errors.append("Step 9 must be type 'completion'")
    if steps[9].get("step_number") != 9:
        errors.append("Step 9 must have step_number=9")
    
    for i, step in enumerate(steps):
        if step.get("step_number") != i:
            errors.append(f"Step indices must be sequential: step[{i}].step_number should be {i}")
    
    return ValidationReport(
        is_valid=len(errors) == 0,
        validator_name="StepPositionValidator",
        errors=errors
    )
```

#### Validator: Step Type Uniqueness (2-8)

```python
def validate_step_types(steps: list) -> ValidationReport:
    """Steps 2-8 must each have UNIQUE step_type."""
    errors = []
    
    interactive_steps = steps[2:9]  # 7 steps
    types_seen = [s.get("step_type") for s in interactive_steps]
    
    if len(types_seen) != len(set(types_seen)):
        duplicates = [t for t in types_seen if types_seen.count(t) > 1]
        errors.append(f"Duplicate step types in 2-8: {set(duplicates)}")
    
    # Check all types are valid
    valid_interactive_types = [
        "choice", "true_false", "fill_blank", "quiz",
        "drag_drop", "sorting", "tap_targets", "sequence", "match_pairs", "word_builder",
        "power_move", "affirmation", "slider", "reflection", "poll", "scenario"
    ]
    
    for i, step_type in enumerate(types_seen, start=2):
        if step_type not in valid_interactive_types:
            errors.append(f"Step {i}: invalid type '{step_type}'")
    
    return ValidationReport(
        is_valid=len(errors) == 0,
        validator_name="StepTypeUniquenessValidator",
        errors=errors
    )
```

#### Validator: XP Distribution

```python
def validate_xp_distribution(lesson: dict) -> ValidationReport:
    """
    - steps[0].xp_reward MUST be 0
    - steps[9].xp_reward MUST be 0
    - steps[1].xp_reward MUST be 10 or 15
    - sum(all xp) MUST equal lesson.xp_reward
    - 80 <= total <= 120
    """
    errors = []
    steps = lesson.get("steps", [])
    
    if steps[0].get("xp_reward") != 0:
        errors.append(f"Intro step XP should be 0, got {steps[0].get('xp_reward')}")
    if steps[9].get("xp_reward") != 0:
        errors.append(f"Completion step XP should be 0, got {steps[9].get('xp_reward')}")
    if steps[1].get("xp_reward") not in [10, 15]:
        errors.append(f"Teach step XP should be 10 or 15, got {steps[1].get('xp_reward')}")
    
    total_xp = sum(s.get("xp_reward", 0) for s in steps)
    lesson_xp = lesson.get("xp_reward", 0)
    
    if total_xp != lesson_xp:
        errors.append(f"Step XP sum ({total_xp}) != lesson.xp_reward ({lesson_xp})")
    
    if not (80 <= total_xp <= 120):
        errors.append(f"Total XP {total_xp} outside range [80, 120]")
    
    return ValidationReport(
        is_valid=len(errors) == 0,
        validator_name="XPDistributionValidator",
        errors=errors
    )
```

#### Validator: Step Independence

```python
def validate_step_independence(steps: list) -> ValidationReport:
    """
    Delegate to StepIndependenceValidator.check_all_steps().
    
    Return errors if ANY step references previous steps.
    """
    validator = StepIndependenceValidator()
    result = validator.validate_step_independence(steps)
    
    return ValidationReport(
        is_valid=result["is_valid"],
        validator_name="StepIndependenceValidator",
        errors=result["errors"],
        details={"violations": result.get("violations", [])}
    )
```

#### Validator: Character Theme Match

```python
def validate_character_theme_match(character: str, lesson_title: str, 
                                   lesson_description: str, 
                                   character_profiles: dict) -> ValidationReport:
    """Validate character matches lesson theme."""
    matcher = CharacterThemeMatcher(character_profiles)
    report = matcher.validate_character_fit(character, lesson_title, lesson_description)
    
    return ValidationReport(
        is_valid=report["is_match"],
        validator_name="CharacterThemeMatchValidator",
        errors=[] if report["is_match"] else [report["explanation"]],
        details=report
    )
```

#### Validator: Intro Step Quality

```python
def validate_intro_step_quality(intro_step: dict, character: str, 
                                lesson_title: str) -> ValidationReport:
    """
    Delegate to LessonQualityValidator.validate_intro_step_quality().
    
    Checks:
    - Character name mentioned
    - [greeting] placeholder present
    - Theme described
    - Character's relevance to theme explained
    """
    validator = LessonQualityValidator()
    errors = validator.validate_intro_step_quality(intro_step, character, lesson_title)
    
    return ValidationReport(
        is_valid=len(errors) == 0,
        validator_name="IntroStepQualityValidator",
        errors=errors
    )
```

#### Validator: Teach Step Quality

```python
def validate_teach_step_quality(teach_step: dict, lesson_title: str) -> ValidationReport:
    """
    Delegate to LessonQualityValidator.validate_teach_step_quality().
    
    Checks:
    - 3+ teaching points
    - Teaching points are substantive (5+ words)
    - Examples/anecdotes present
    - Character voice consistent
    """
    validator = LessonQualityValidator()
    errors = validator.validate_teach_step_quality(teach_step, lesson_title)
    
    return ValidationReport(
        is_valid=len(errors) == 0,
        validator_name="TeachStepQualityValidator",
        errors=errors
    )
```

#### Validator: Completion Step Quality

```python
def validate_completion_step_quality(completion_step: dict, intro_step: dict, 
                                     lesson_title: str) -> ValidationReport:
    """
    Delegate to LessonQualityValidator.validate_completion_step_quality().
    
    Checks:
    - Summarizes 2-3 key takeaways
    - Celebrates achievement
    - Encourages reflection
    - Connects to lesson theme
    """
    validator = LessonQualityValidator()
    errors = validator.validate_completion_step_quality(completion_step, intro_step, lesson_title)
    
    return ValidationReport(
        is_valid=len(errors) == 0,
        validator_name="CompletionStepQualityValidator",
        errors=errors
    )
```

---

## 7. QUALITY GATES & APPROVAL WORKFLOW

### 7.1 Quality Gates (Pre-Approval Checks)

```python
class QualityGates:
    """
    Lesson must pass ALL gates before "APPROVED" status.
    """
    
    GATES = [
        # STRUCTURAL GATES
        ("10-step-structure", "Exactly 10 steps with correct positions", CoreStructureValidator.validate_step_count),
        ("step-positions", "Steps 0=intro, 1=teach, 9=completion", CoreStructureValidator.validate_step_positions),
        ("unique-types", "Steps 2-8 have unique types", CoreStructureValidator.validate_step_types),
        ("xp-range", "XP total between 80-120", CoreStructureValidator.validate_xp_distribution),
        ("difficulty-progression", "Difficulty increases 2-3→4-6→7-8", CoreStructureValidator.validate_difficulty_progression),
        
        # QUALITY GATES
        ("intro-quality", "Intro mentions character, theme, [greeting]", LessonQualityValidator.validate_intro_step_quality),
        ("teach-quality", "Teach has 3+ points with examples", LessonQualityValidator.validate_teach_step_quality),
        ("completion-quality", "Completion summarizes and reflects", LessonQualityValidator.validate_completion_step_quality),
        ("step-independence", "No cross-step references", LessonQualityValidator.validate_step_independence),
        
        # CHARACTER GATES
        ("character-exists", "Character in CHARACTER_PROFILES", CharacterValidator.validate_character_exists),
        ("character-theme-match", "Character themes match lesson", CharacterThemeMatcher.validate_character_fit),
        
        # SCHEMA GATES
        ("json-schema", "Valid JSON structure", SchemaValidator.validate_lesson_schema),
        ("step-schemas", "Each step valid per type", SchemaValidator.validate_step_schema),
    ]
    
    @staticmethod
    def check_all_gates(lesson_json: dict) -> dict:
        """
        Run all gates, return pass/fail report.
        
        Returns:
        {
            "lesson_approved": bool,
            "total_gates": int,
            "passed": int,
            "failed": int,
            "gate_results": [
                {"gate_id": str, "name": str, "passed": bool, "errors": [...]},
                ...
            ],
            "failed_gates": [str, ...],
            "approval_status": "APPROVED" | "FAILED" | "REVIEW_REQUIRED"
        }
        """
        results = []
        passed = 0
        failed = 0
        
        for gate_id, gate_name, gate_validator in QualityGates.GATES:
            try:
                # Run gate
                report = gate_validator(lesson_json)
                
                gate_passed = report.is_valid if hasattr(report, 'is_valid') else report.get('is_valid')
                
                results.append({
                    "gate_id": gate_id,
                    "name": gate_name,
                    "passed": gate_passed,
                    "errors": report.errors if hasattr(report, 'errors') else report.get('errors', [])
                })
                
                if gate_passed:
                    passed += 1
                else:
                    failed += 1
            
            except Exception as e:
                results.append({
                    "gate_id": gate_id,
                    "name": gate_name,
                    "passed": False,
                    "errors": [f"Exception: {str(e)}"]
                })
                failed += 1
        
        # Determine approval status
        approval_status = "APPROVED" if failed == 0 else "FAILED"
        
        return {
            "lesson_approved": failed == 0,
            "total_gates": len(QualityGates.GATES),
            "passed": passed,
            "failed": failed,
            "gate_results": results,
            "failed_gates": [r["gate_id"] for r in results if not r["passed"]],
            "approval_status": approval_status
        }
```

### 7.2 Approval Workflow

```
1. USER submits lesson (generate-single / generate-batch / fix)
                ↓
2. SYSTEM runs quality_gates.check_all_gates(lesson_json)
                ↓
   ┌─────────────┴─────────────┐
   ↓                           ↓
APPROVED                    FAILED
(all gates pass)       (≥1 gate fails)
   ↓                           ↓
3. Return to user         3. Return errors to user
   with status              with failed gates list
   
   4. User can:
      - Accept and save
      - Send to fix mode
      - Regenerate
```

### 7.3 Error Messages for Rule Violations

```python
ERROR_MESSAGES = {
    "10-step-structure": "Lesson must have exactly 10 steps (step_number 0-9). Current: {count}",
    
    "step-positions": """
        Invalid step structure:
        - Step 0 must be type 'intro' (current: {step_0_type})
        - Step 1 must be type 'teach' (current: {step_1_type})
        - Step 9 must be type 'completion' (current: {step_9_type})
        - All steps must be sequential 0-9
    """,
    
    "unique-types": "Steps 2-8 must have unique types. Duplicates: {duplicates}",
    
    "xp-range": """
        XP distribution invalid:
        - Intro (step 0): expected 0, got {intro_xp}
        - Teach (step 1): expected 10 or 15, got {teach_xp}
        - Completion (step 9): expected 0, got {completion_xp}
        - Total: expected 80-120, got {total_xp}
    """,
    
    "step-independence": """
        Steps must be self-contained. Cross-step references found:
        {violations}
        
        Forbidden patterns: "previous step", "last step", "step X", "remember from", etc.
    """,
    
    "character-exists": "Character '{character}' not found in CHARACTER_PROFILES",
    
    "character-theme-match": """
        Character '{character}' doesn't match lesson theme '{title}'.
        - Character themes: {char_themes}
        - Lesson keywords: {keywords}
        - Overlap: {overlap}
    """,
    
    "intro-quality": """
        Intro step quality issues:
        {errors}
        
        Must include:
        - Character name mention
        - [greeting] placeholder
        - Lesson theme description
        - How character embodies theme
    """,
    
    "teach-quality": """
        Teach step quality issues:
        {errors}
        
        Must include:
        - 3+ teaching points
        - Substantive content (5+ words per point)
        - Examples and anecdotes
        - Character-specific voice
    """
}
```

---

## 8. DATA FLOW ARCHITECTURE

### 8.1 High-Level Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLI ENTRY POINT                          │
│                     lesson_maker.py main()                      │
└─────────────────────────────────────────────────────────────────┘
                              ↓
            ┌─────────────────┼─────────────────┐
            ↓                 ↓                 ↓
       MODE: FIX         MODE: SINGLE      MODE: BATCH
       Input: JSON       Input: topic      Input: topic
                         title, etc        description
            ↓                 ↓                 ↓
    Load & Parse         Validate Input    Propose Titles
            ↓                 ↓
    Apply Fix            Select Character  For Each Title:
    Instructions         Generate Lesson   ├─ Generate
            ↓                 ↓            ├─ Validate
            │                 │            └─ Save
            └─────────────────┼─────────────────┘
                              ↓
            ┌─────────────────────────────────────┐
            │  OpenAI Client                      │
            │  (System Prompt + Params)           │
            │  → Returns lesson JSON              │
            └─────────────────────────────────────┘
                              ↓
            ┌─────────────────────────────────────┐
            │  Quality Gates (13 validators)      │
            │  ├─ CoreStructureValidator          │
            │  ├─ LessonQualityValidator          │
            │  ├─ CharacterThemeMatcher           │
            │  ├─ StepIndependenceValidator       │
            │  └─ SchemaValidator                 │
            └─────────────────────────────────────┘
                              ↓
                    ┌─────────┴─────────┐
                    ↓                   ↓
              APPROVED              FAILED
              ├─ Save JSON     └─ Return errors
              └─ Return path       to user
```

### 8.2 Character Matching Flow

```
Lesson Title + Description
          ↓
    CharacterThemeMatcher
          ↓
    extract_theme_keywords()
          ↓
    For each character:
    ├─ match_character_to_theme()
    ├─ Calculate fit_score
    └─ Store score
          ↓
    Select character with
    highest fit_score
          ↓
    Return selected
    character_slug
```

### 8.3 Validation Flow

```
Lesson JSON
    ↓
Schema Validation
    ├─ Valid JSON?
    └─ All required fields?
    ↓
Core Structure
    ├─ 10 steps?
    ├─ Positions: 0=intro, 1=teach, 9=completion?
    ├─ Types unique 2-8?
    └─ XP 80-120?
    ↓
Quality Validation
    ├─ Intro quality (character, theme, greeting)
    ├─ Teach quality (3+ points, examples)
    ├─ Completion quality (summary, reflection)
    ├─ Step independence (no cross-refs)
    └─ Character theme match
    ↓
Result: APPROVED or FAILED
```

---

## 9. IMPLEMENTATION PRIORITIES (For Backend Dev)

### Priority 1: Core Validators (MUST DO FIRST)
1. [`src/validators_core.py`](src/validators_core.py) — 10-step structure checks
2. [`src/validators_schema.py`](src/validators_schema.py) — JSON schema validation
3. [`config/constants.py`](config/constants.py) — Magic numbers

### Priority 2: Character & Theme Matching
4. [`src/character_matcher.py`](src/character_matcher.py) — Theme matching algorithm
5. Update [`src/validators_advanced.py`](src/validators_advanced.py) — Use character_matcher

### Priority 3: Step Independence
6. Enhance [`src/validators_advanced.py`](src/validators_advanced.py) — Add detailed cross-ref checks

### Priority 4: Integration
7. [`src/lesson_builder.py`](src/lesson_builder.py) — Assemble lessons from components
8. Update [`lesson_maker.py`](lesson_maker.py) — Add mode validation + quality gates
9. Update [`openai_client.py`](openai_client.py) — Use system prompt v2

### Priority 5: Testing
10. [`tests/`](tests/) — Unit tests for each validator

---

## 10. TESTING STRATEGY

### 10.1 Test Categories

```python
# tests/test_validators_core.py
def test_validate_step_count():
    """10 steps required"""
    
def test_validate_step_positions():
    """0=intro, 1=teach, 9=completion"""
    
def test_validate_step_types():
    """Types 2-8 unique"""
    
def test_validate_xp_distribution():
    """80-120 total, 0 for intro/completion"""

# tests/test_character_matcher.py
def test_extract_theme_keywords():
    """Extract keywords from title+description"""
    
def test_match_character_to_theme():
    """Character themes match lesson keywords"""
    
def test_select_best_character():
    """Auto-select best character for theme"""

# tests/test_step_independence.py
def test_no_cross_step_references():
    """Steps don't reference previous steps"""
    
def test_allowed_lesson_theme_references():
    """Steps CAN reference lesson theme"""

# tests/test_quality_gates.py
def test_quality_gates_all_pass():
    """Lesson passes all 13 gates"""
    
def test_quality_gates_intro_fails():
    """Gate correctly fails if intro missing character"""
    
def test_approval_workflow():
    """APPROVED status when all gates pass"""
```

### 10.2 Test Data

Use provided sample lessons in `sample-generated-lessons/` and `topics/` directories.

---

## 11. SUMMARY: READY FOR IMPLEMENTATION

| Component | File | Status | Priority |
|-----------|------|--------|----------|
| **Constants** | `config/constants.py` | NEW | 1 |
| **Core Validators** | `src/validators_core.py` | NEW | 1 |
| **Schema Validator** | `src/validators_schema.py` | NEW | 1 |
| **Character Matcher** | `src/character_matcher.py` | NEW | 2 |
| **Advanced Validators** | `src/validators_advanced.py` | ENHANCE | 2 |
| **Step Independence** | `src/validators_advanced.py` | ENHANCE | 3 |
| **Lesson Builder** | `src/lesson_builder.py` | NEW | 4 |
| **CLI Modes** | `lesson_maker.py` | ENHANCE | 4 |
| **Tests** | `tests/` | NEW | 5 |

**Estimated Implementation Time:** 40-60 hours (backend dev)

**Deliverables for Client:**
1. ✅ Organized code structure (src/, config/, tests/, docs/, output/)
2. ✅ 3 modes documented with I/O contracts
3. ✅ 13 quality gates enforcing Lesson Creation Rules EXACTLY
4. ✅ Character-theme validation with algorithm
5. ✅ Step independence validator preventing cross-references
6. ✅ All business logic intentional (not AI-generated templates)
7. ✅ Unit tests covering all validators

---

**Version:** 3.0  
**Ready:** YES — Backend developer can implement directly from this spec  
**Compliance:** ✅ All Lesson Creation Rules.md requirements covered
