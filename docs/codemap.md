# 🗺️ CODEMAP - Lesson Maker GPT Backend Architecture

**Last Updated:** 2026-03-23 12:31 UTC  
**Backend Status:** ✅ IMPLEMENTED (Phase 2 Complete)  
**Test Coverage:** 25/25 tests passing (100%)

---

## 📁 Project Structure

```
lesson-maker-gpt/
├── config/
│   ├── __init__.py                 # Package init
│   ├── constants.py                # 🆕 ALL validation constants
│   └── settings.py                 # (existing settings)
├── src/
│   ├── __init__.py
│   ├── character_profiles.py        # (existing: 30 characters)
│   ├── lesson_maker.py              # 🆕 REFACTORED: 3 modes
│   ├── lesson_validator.py          # 🆕 ORCHESTRATOR: 13 gates
│   ├── validators/
│   │   ├── __init__.py              # 🆕 Package exports
│   │   ├── structure_validator.py   # 🆕 Core structure (5 validators)
│   │   ├── schema_validator.py      # 🆕 JSON schema validation
│   │   ├── character_validator.py   # 🆕 Character + theme matching
│   │   ├── step_independence_validator.py  # 🆕 Cross-ref detection
│   │   └── quality_validator.py     # 🆕 Intro/teach/completion quality
│   └── validators_advanced.py       # (existing: preserved)
├── tests/
│   ├── test_validators.py           # 🆕 25 comprehensive tests
│   ├── test_lesson_maker.py         # (existing)
│   └── conftest.py                  # (existing fixtures)
├── docs/
│   ├── project.md                   # 🆕 Phase 2 backend section
│   ├── codemap.md                   # 🆕 THIS FILE
│   └── SYSTEM-PROMPT-v2.md          # (existing: enhanced prompt)
└── output/                          # Generated lessons (mode 2, 3)
```

---

## 🏗️ BACKEND ARCHITECTURE

### Layer 1: Configuration

**File:** [`config/constants.py`](config/constants.py)

Centralized constants for all validators:
- Step types (13 types: intro, teach, completion, choice, quiz, scenario, tap_targets, poll, power_move, drag_drop, sorting, fill_blank, match_pairs, sequence, word_builder, slider, reflection, affirmation)
- Step positions (0=intro, 1=teach, 9=completion, 2-8=interactive)
- XP ranges (0 for intro/completion, 10-15 for teach, 10-25 for interactive, 80-120 total)
- Content fields by type
- Forbidden/allowed patterns
- Quality gate definitions (13 gates)

### Layer 2: Validators (Structural)

**Files:**
- [`src/validators/structure_validator.py`](src/validators/structure_validator.py) - Core structure checks
- [`src/validators/schema_validator.py`](src/validators/schema_validator.py) - JSON schema validation

**CoreStructureValidator**
- `validate_step_count()` → Exactly 10 steps
- `validate_step_positions()` → Correct types at positions
- `validate_step_types()` → Unique types 2-8, no consecutive repeats
- `validate_xp_distribution()` → XP ranges and totals
- `validate_difficulty_progression()` → Difficulty scaling

**SchemaValidator**
- `validate_lesson_schema()` → Top-level structure
- `validate_step_schema()` → Per-step structure
- Type-specific content validation

**ValidationReport**
- Standard report format for all validators
- Fields: is_valid, validator_name, gate_id, errors, warnings, details

### Layer 3: Validators (Content Quality)

**Files:**
- [`src/validators/quality_validator.py`](src/validators/quality_validator.py) - Content quality
- [`src/validators/step_independence_validator.py`](src/validators/step_independence_validator.py) - Independence

**LessonQualityValidator**
- `validate_intro_step_quality()` → Character, [greeting], theme
- `validate_teach_step_quality()` → 3+ points, examples
- `validate_completion_step_quality()` → Summary, celebration

**StepIndependenceValidator**
- `validate_step_independence()` → No cross-step references
- Forbidden patterns: "previous step", "step X", "remember from", etc.

### Layer 4: Validators (Character & Theme)

**File:** [`src/validators/character_validator.py`](src/validators/character_validator.py)

**CharacterValidator**
- `validate_character_exists()` → Character in profiles (30 available)

**CharacterThemeMatcher**
- `extract_theme_keywords()` → Extract keywords from title+description
- `match_character_to_theme()` → Direct, partial, semantic match
- `_theme_matches_keywords()` → Synonym mapping (growth→development, etc.)
- `select_best_character()` → Auto-select best fit
- `validate_character_fit()` → Complete fit report

### Layer 5: Orchestrator

**File:** [`src/lesson_validator.py`](src/lesson_validator.py)

**LessonValidator**
- Executes all 13 gates in sequence
- `validate_lesson()` → Returns comprehensive report
- `validate_and_summarize()` → Human-readable summary
- Module-level: `validate_lesson()`, `get_approval_status()`

**Gate Execution Order:**
1. json-schema (valid JSON?)
2. 10-step-structure (10 steps?)
3. step-positions (correct types?)
4. unique-types (unique 2-8?)
5. xp-range (80-120 XP?)
6. difficulty-progression (scaling?)
7. intro-quality (character, greeting?)
8. teach-quality (3+ points?)
9. completion-quality (summary, celebrate?)
10. step-independence (no cross-refs?)
11. character-exists (valid character?)
12. character-theme-match (themes match?)
13. step-schemas (type-specific content?)

### Layer 6: CLI Interface & OpenAI Integration

**File:** [`src/lesson_maker.py`](src/lesson_maker.py)

**LessonMaker Class**
- Orchestrates 3 modes with OpenAI API integration
- Uses character matching (CharacterThemeMatcher)
- Uses lesson validation (LessonValidator)
- Integrates with OpenAI client (LessonMakerClient)

**Mode 1: Fix Lesson** (lines 55-96)
- **Input:** lesson_path (str), fix_instructions (str)
- **Process:**
  1. Load existing lesson JSON
  2. Call [`LessonMakerClient.fix_existing_lesson()`](src/openai_client.py:258) with instructions
  3. Validate fixed lesson against all 13 gates
  4. Save to output/ if APPROVED
- **Output:** `{"status": "APPROVED|FAILED", "lesson": {...}, "errors": [...], "output_file": "path", "validation_report": {...}}`

**Mode 2: Generate Single Lesson** (lines 99-186)
- **Input:** topic, chapter, title, description, difficulty, [character]
- **Process:**
  1. Auto-select character via [`CharacterThemeMatcher.select_best_character()`](src/validators/character_validator.py:55)
  2. Call [`LessonMakerClient.generate_lesson()`](src/openai_client.py:353) (OpenAI GPT-4o)
  3. Validate against all 13 gates
  4. Retry up to 3 times if validation fails
  5. Save to output/ if APPROVED
- **Output:** `{"status": "APPROVED|FAILED", "lesson": {...}, "character": "slug", "attempts": N, "output_file": "path", "validation_report": {...}}`

**Mode 3: Generate Batch (5 Lessons)** (lines 189-276)
- **Input:** topic, chapter_title, chapter_description, [num_lessons=5]
- **Process:**
  1. Call [`LessonMakerClient.propose_lesson_titles()`](src/openai_client.py:207) to generate N distinct titles
  2. For each title: call `generate_single()` to create lesson
  3. Track used characters to ensure variety (different character per lesson)
  4. Save all to output/batch_<timestamp>/ directory
- **Output:** `{"status": "APPROVED|PARTIAL|FAILED", "lessons": [...], "successful": N, "failed": N, "character_variety": [...], "output_dir": "..."}`

**Helper Methods** (lines 279-331)
- `_load_system_prompt()` → Load enhanced SYSTEM-PROMPT-v2.md from docs/
- `_save_lesson()` → Save lesson to output/ with timestamp
- `_create_batch_output_dir()` → Create output/batch_YYYYMMDD_HHMMSS directory
- `_save_lesson_to_batch()` → Save lesson to batch directory

**CLI Entry Point** (lines 334-361)
- Subcommand: `python run_lesson_maker.py fix|generate-single|generate-batch`
- Arguments: `--topic`, `--chapter`, `--title`, `--difficulty`, etc.
- Output: JSON result object (status, lesson, errors, validation_report)

### Layer 7: OpenAI Client Integration

**File:** [`src/openai_client.py`](src/openai_client.py)

**LessonMakerClient Methods Used:**

1. **`generate_lesson()`** (line 353)
   - Generates new lesson with 10 steps
   - Auto-selects character if not provided
   - Applies XP consistency normalization
   - Returns: `{lesson: {...}, steps: [...]}`

2. **`fix_existing_lesson()`** (line 258)
   - Fixes existing lesson based on instructions
   - Preserves character and structure
   - Applies XP consistency
   - Returns: `{lesson: {...}, steps: [...]}`

3. **`propose_lesson_titles()`** (line 207)
   - Generates N distinct lesson titles for a chapter
   - Returns: `[{"title": "...", "description": "..."}, ...]`

4. **`_parse_json_response()`** (line 316)
   - Parses JSON from GPT response
   - Handles markdown code fences
   - Raises JSONDecodeError if parsing fails

5. **`apply_xp_consistency()`** (line 54)
   - Normalizes XP rewards across steps
   - Ensures total XP stays in 80-120 range
   - Called after every AI generation


---

## 🔄 DATA FLOW

```
┌─────────────────────────────────────────┐
│         CLI: lesson_maker.py            │
│  (fix / generate-single / generate-batch)│
└──────────────────┬──────────────────────┘
                   │
       ┌───────────┴───────────┐
       │                       │
  Mode 1: Fix        Mode 2: Single       Mode 3: Batch
  Load Lesson        Auto-Select Char     Generate Titles
  Apply Fixes        Generate (AI)        For Each Title:
  Validate           Validate (retry)     - Auto-Select Char
                     Save                 - Generate
                                          - Validate
                     │                    - Save
       ┌─────────────┴─────────────┐
       │                           │
   ┌─────────────────────────────────────────────┐
   │    LessonValidator (Orchestrator)           │
   │  (Runs all 13 gates in sequence)            │
   └─────┬──────────────────────────┬────────────┘
         │                          │
    ┌────▼─────┐          ┌─────────▼──────┐
    │Structural│          │Quality/Content │
    │Validators│          │Validators      │
    ├─────────┤│          ├────────────────┤
    │- 10 step│ │          │- Intro quality │
    │- Positions          │- Teach quality │
    │- Types  │ │          │- Completion   │
    │- XP     │ │          │- Independence │
    │- Difficulty        │- Character fit│
    └─────────┘ │          └────────────────┘
                 │
         ┌───────▼──────────┐
         │ All Gates Pass?  │
         └───────┬──────────┘
         ┌───────┴──────────┐
         │                  │
       YES               NO
         │                  │
    APPROVED            FAILED
         │                  │
    Save File         Return Errors
```

---

## ✅ QUALITY GATES (13 Total)

| # | Gate ID | Gate Name | Validator | Status |
|---|---------|-----------|-----------|--------|
| 1 | json-schema | Valid JSON structure | SchemaValidator | ✅ |
| 2 | 10-step-structure | Exactly 10 steps | CoreStructureValidator | ✅ |
| 3 | step-positions | 0=intro, 1=teach, 9=completion | CoreStructureValidator | ✅ |
| 4 | unique-types | Steps 2-8 have unique types | CoreStructureValidator | ✅ |
| 5 | xp-range | Total XP 80-120 | CoreStructureValidator | ✅ |
| 6 | difficulty-progression | Easy→Medium→Hard | CoreStructureValidator | ✅ |
| 7 | intro-quality | Character, [greeting], theme | LessonQualityValidator | ✅ |
| 8 | teach-quality | 3+ points, examples | LessonQualityValidator | ✅ |
| 9 | completion-quality | Summary, celebration | LessonQualityValidator | ✅ |
| 10 | step-independence | No cross-step references | StepIndependenceValidator | ✅ |
| 11 | character-exists | Character in profiles | CharacterValidator | ✅ |
| 12 | character-theme-match | Themes match keywords | CharacterThemeMatcher | ✅ |
| 13 | step-schemas | Each step valid for type | SchemaValidator | ✅ |

---

## 📊 Test Coverage

**File:** [`tests/test_validators.py`](tests/test_validators.py)

**Test Results:** ✅ 25/25 PASSING

**Test Categories:**
- CoreStructureValidator: 6 tests
- SchemaValidator: 3 tests
- CharacterValidator: 2 tests
- CharacterThemeMatcher: 3 tests
- StepIndependenceValidator: 2 tests
- LessonQualityValidator: 5 tests
- LessonValidator (Orchestrator): 3 tests
- Integration: 1 test

**Test Fixtures:**
- `valid_lesson` - 10-step valid lesson for positive tests
- `invalid_lesson_step_count` - Wrong step count for negative tests

---

## 🔗 Module Dependencies

```
config/constants.py
├─ Imported by: All validators
└─ Exports: Step types, XP ranges, patterns, gate definitions

src/validators/structure_validator.py
├─ Imports: config.constants, ValidationReport
├─ Exported by: src/validators/__init__.py
└─ Used by: LessonValidator

src/validators/schema_validator.py
├─ Imports: config.constants, ValidationReport
├─ Exported by: src/validators/__init__.py
└─ Used by: LessonValidator

src/validators/character_validator.py
├─ Imports: src.character_profiles, config.constants, ValidationReport
├─ Exports: CharacterValidator, CharacterThemeMatcher, validate_character_theme_match()
└─ Used by: LessonValidator

src/validators/step_independence_validator.py
├─ Imports: config.constants, ValidationReport
├─ Exported by: src/validators/__init__.py
└─ Used by: LessonValidator

src/validators/quality_validator.py
├─ Imports: config.constants, src.character_profiles, ValidationReport
├─ Exports: LessonQualityValidator, validate_*_quality()
└─ Used by: LessonValidator

src/lesson_validator.py
├─ Imports: All validators from src/validators/
├─ Exports: LessonValidator, validate_lesson(), get_approval_status()
└─ Used by: src/lesson_maker.py

src/lesson_maker.py
├─ Imports: src.lesson_validator, src.validators.character_validator
├─ Exports: LessonMaker (3 modes)
└─ Entry point: python -m src.lesson_maker
```

---

## 🎯 API Contracts

### CoreStructureValidator

```python
validate_step_count(lesson_json: dict) → ValidationReport
validate_step_positions(lesson_json: dict) → ValidationReport
validate_step_types(lesson_json: dict) → ValidationReport
validate_xp_distribution(lesson_json: dict) → ValidationReport
validate_difficulty_progression(lesson_json: dict) → ValidationReport
```

### CharacterThemeMatcher

```python
extract_theme_keywords(title: str, description: str) → list[str]
match_character_to_theme(character_slug: str, keywords: list) → (bool, list, str)
select_best_character(title: str, description: str) → str
validate_character_fit(character_slug: str, title: str, desc: str) → dict
```

### LessonValidator

```python
validate_lesson(lesson_json: dict) → dict {
    "lesson_approved": bool,
    "approval_status": "APPROVED" | "FAILED",
    "total_gates": int,
    "passed": int,
    "failed": int,
    "gate_results": [{gate_id, name, passed, errors, warnings}, ...],
    "failed_gates": [str],
    "critical_errors": [str],
    "all_errors": [str]
}
```

### LessonMaker

```python
fix_lesson(lesson_path: str, instructions: str) → dict
generate_single(topic, chapter, title, description, difficulty, character=None) → dict
generate_batch(topic, chapter_title, chapter_description, num_lessons=5) → dict
validate_and_save(lesson_json: dict, output_filename=None) → dict
```

---

## 🚀 Ready for Integration Testing

All backend validators implemented and tested. Ready for:
1. Integration test suite (all 3 modes)
2. Sample lesson generation
3. End-to-end validation
4. Frontend/CLI finalization
