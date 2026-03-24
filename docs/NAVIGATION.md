# 📂 Project Navigation Guide

## Folder Structure

```
lesson-maker-gpt/
├── src/                          # All Python source code
│   ├── lesson_maker.py           # Main CLI entry point
│   ├── config.py                 # Configuration & constants
│   ├── openai_client.py          # OpenAI API wrapper
│   ├── validator.py              # Main validation logic
│   ├── validators.py             # Step validators
│   ├── deduplication.py          # Deduplication engine
│   ├── character_profiles.py     # Character metadata
│   ├── lesson_validator.py       # Lesson validation
│   ├── validators_advanced.py    # Advanced validators
│   └── validators/               # Validator modules
│       ├── __init__.py
│       ├── character_validator.py
│       ├── quality_validator.py
│       ├── schema_validator.py
│       ├── step_independence_validator.py
│       └── structure_validator.py
│
├── config/                       # Configuration files
│   ├── __init__.py
│   ├── constants.py              # Shared constants
│   ├── settings.py               # Settings
│   └── paths.py                  # Path management
│
├── docs/                         # All documentation
│   ├── README.md                 # Main documentation entry
│   ├── NAVIGATION.md             # This file
│   ├── QUICK-SETUP.md            # Getting started
│   ├── GENERATION-GUIDE.md       # Generation instructions
│   ├── CLI-USAGE.md              # How to use CLI
│   ├── TESTING-GUIDE.md          # Testing
│   ├── STEP-TYPES-REFERENCE.md   # Step type reference
│   ├── TOPICS.md                 # Topic structure
│   ├── SYSTEM-PROMPT-v2.md       # System prompt
│   └── ... (other docs)
│
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_lesson_maker.py
│   ├── test_validators.py
│   └── test_deduplication.py
│
├── output/                       # Generated lessons (OUTPUT)
│   └── [generated .json files]
│
├── topics/                       # Curriculum reference
│   └── [topic hierarchies]
│
├── _archive/                     # Deprecated files
│   ├── README.md                 # What's archived and why
│   ├── pdfs/                     # Old PDF files
│   ├── delivery-v1/              # Old delivery reports
│   └── ... (other old files)
│
├── sample-generated-lessons/     # Example valid lessons
│
├── plans/                        # Planning documents
│   └── IMPROVEMENT-PLAN.md
│
├── .env                          # Environment variables (LOCAL)
├── .env.example                  # Example env file
├── .gitignore
├── requirements.txt              # Python dependencies
├── pyproject.toml                # Project metadata
├── pytest.ini                    # Pytest config
├── README.md                     # Root README (links to docs/)
├── research.md                   # BA research notes
└── run_lesson_maker.py           # CLI entry point (convenience wrapper)
```

## Finding Things

### 🐍 Python Code
**Location:** `src/` directory
- Main lesson generation: [`src/lesson_maker.py`](../src/lesson_maker.py)
- Validation logic: [`src/validator.py`](../src/validator.py) + `src/validators/`
- Configuration: [`src/config.py`](../src/config.py)
- Deduplication: [`src/deduplication.py`](../src/deduplication.py)

### 📖 Documentation
**Location:** `docs/` directory
- Get started: [`docs/QUICK-SETUP.md`](../docs/QUICK-SETUP.md)
- How to use: [`docs/CLI-USAGE.md`](../docs/CLI-USAGE.md)
- Learn step types: [`docs/STEP-TYPES-REFERENCE.md`](../docs/STEP-TYPES-REFERENCE.md)

### 🧪 Tests
**Location:** `tests/` directory
- Run: `pytest`
- Specific test: `pytest tests/test_validators.py -v`

### 📤 Output
**Location:** `output/` directory
- Generated lessons are saved here
- Check `output/*.json` for generated files

### 📦 Archive
**Location:** `_archive/` directory
- Old PDFs, deprecated files, old delivery reports
- See [`_archive/README.md`](_archive/README.md) for details

## Running the CLI

From root directory:

```bash
# Show help
python run_lesson_maker.py --help

# Generate single lesson
python run_lesson_maker.py generate-single --topic "mind-mastery" --chapter "04-focus-attention-skills" --title "Building Confidence" --description "A confidence lesson with examples and reflective completion." --difficulty easy --character "aeris-greenbloom"

# Generate batch (5 lessons)
python run_lesson_maker.py generate-batch --topic "mind-mastery" --chapter "04-focus-attention-skills" --description "Focus and attention improvement strategies for kids."

# Fix existing lesson
python run_lesson_maker.py fix output/lesson.json --instructions "Make step 1 more engaging"
```

See [`docs/CLI-USAGE.md`](../docs/CLI-USAGE.md) for detailed examples.

## Key Files

| File | Purpose |
|------|---------|
| [`src/config.py`](../src/config.py) | Constants: step types, characters, XP ranges |
| [`config/paths.py`](../config/paths.py) | Path management for all directories |
| [`src/lesson_maker.py`](../src/lesson_maker.py) | Main lesson generation orchestrator |
| [`src/validator.py`](../src/validator.py) | Full lesson validation |
| [`docs/SYSTEM-PROMPT-v2.md`](../docs/SYSTEM-PROMPT-v2.md) | GPT system prompt |
| [`requirements.txt`](../requirements.txt) | Python dependencies |
| [`.env.example`](../.env.example) | Example environment setup |

## Import Conventions

All imports from src/ use the full path:

```python
# ✅ CORRECT
from src.config import VALID_CHARACTERS
from src.lesson_maker import LessonMaker
from src.validators.character_validator import CharacterThemeMatcher

# ❌ INCORRECT
from config import VALID_CHARACTERS  # Wrong - uses root config/
from lesson_maker import LessonMaker  # Wrong - not in path
```

## Adding New Files

1. **Python code** → `src/` directory
2. **Tests** → `tests/` directory
3. **Documentation** → `docs/` directory
4. **Configuration** → `config/` directory
5. **Old/deprecated** → `_archive/` directory

Update imports when adding new modules. All paths resolve relative to project root.

## Next Steps

- **Getting Started?** → Read [`docs/QUICK-SETUP.md`](../docs/QUICK-SETUP.md)
- **Using the CLI?** → Read [`docs/CLI-USAGE.md`](../docs/CLI-USAGE.md)
- **Understanding structure?** → Read [`docs/STEP-TYPES-REFERENCE.md`](../docs/STEP-TYPES-REFERENCE.md)
- **Running tests?** → See [`docs/TESTING-GUIDE.md`](../docs/TESTING-GUIDE.md)
