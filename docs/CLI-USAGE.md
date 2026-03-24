# 🎮 CLI Usage Guide

## Quick Start

```bash
# Show all commands
python run_lesson_maker.py --help

# Generate a single lesson
python run_lesson_maker.py generate-single --topic "mind-mastery" --chapter "04-focus-attention-skills" --title "Building Confidence" --description "A confidence lesson with examples and reflective completion." --difficulty easy --character "aeris-greenbloom"

# Generate 5 lessons in a batch
python run_lesson_maker.py generate-batch --topic "mind-mastery" --chapter "04-focus-attention-skills" --description "Focus and attention improvement strategies for kids."

# Fix an existing lesson
python run_lesson_maker.py fix output/my-lesson.json --instructions "Make step 1 more character-specific"
```

## Commands

### 1. Generate Single Lesson

**Purpose:** Generate one lesson for a specific topic.

```bash
python run_lesson_maker.py generate-single --topic "mind-mastery" --chapter "04-focus-attention-skills" --title "Building Confidence" --description "A confidence lesson with examples and reflective completion." --difficulty easy [--character ironclad]
```

**Parameters:**
- `--topic` (required): Topic slug (e.g., `"mind-mastery"`)
- `--chapter` (required): Chapter slug/title (e.g., `"04-focus-attention-skills"`)
- `--title` (required): Lesson title (2-6 words)
- `--description` (required): Hook/description for the lesson
- `--difficulty` (required): `easy`, `medium`, or `hard`
- `--character` (optional): Character slug (randomly selected if not provided)

**Output:**
```
{
  "mode": "generate-single",
  "status": "APPROVED",
  "output_file": "output/lesson_<timestamp>.json"
}
```

### 2. Generate Batch (5 Lessons)

**Purpose:** Generate 5 distinct lessons for the same chapter.

```bash
python run_lesson_maker.py generate-batch --topic "mind-mastery" --chapter "04-focus-attention-skills" --description "Focus and attention improvement strategies for kids." [--count 5]
```

**Parameters:**
- `--topic` (required): Topic path
- `--chapter` (required): Chapter slug/title
- `--description` (required): Chapter description/hook
- `--count` (optional): Number of lessons (default: 5)

**Output:**
```
{
  "mode": "generate-batch",
  "status": "APPROVED",
  "output_dir": "output/batch_<timestamp>/"
}
```

### 3. Fix Existing Lesson

**Purpose:** Apply fixes to an existing lesson JSON file.

```bash
python run_lesson_maker.py fix output/my-lesson.json --instructions "Make step 1 more engaging, add more character voice"
```

**Parameters:**
- `lesson_path` (required): Path to existing lesson JSON
- `--instructions` (required): Describe what needs to be fixed

**Output:**
```
{
  "mode": "fix",
  "status": "APPROVED",
  "output_file": "output/fixed_lesson_<timestamp>.json"
}
```

## Examples

### Example 1: Generate an Easy Confidence Lesson

```bash
python run_lesson_maker.py generate-single --topic "mind-mastery" --chapter "04-focus-attention-skills" --title "My First Steps to Confidence" --description "Learn how small steps build big confidence with practical examples." --difficulty easy --character "aeris-greenbloom"
```

**Output Location:** `output/lesson_*.json`

### Example 2: Generate 3 Medium-Difficulty Resilience Lessons

```bash
python run_lesson_maker.py generate-batch --topic "mind-mastery" --chapter "03-resilience-grit" --description "Building bounce-back skills for kids." --count 3
```

**Output Location:** `output/batch_*/`

### Example 3: Fix Character Voice in a Lesson

```bash
python run_lesson_maker.py fix output/lesson_12345.json --instructions "Make the character's voice more consistent throughout. Use ironclad's confident, direct style in all messages"
```

## Output Files

All generated lessons are JSON files in the `output/` directory with this structure:

```json
{
  "lesson": {
    "id": "...",
    "title": "...",
    "character": "ironclad",
    "difficulty_level": "easy",
    "estimated_minutes": 10,
    "xp_reward": 100,
    "steps": [...]
  },
  "steps": [
    {
      "step_number": 0,
      "step_type": "intro",
      "message": "[greeting] I'm ironclad...",
      "content": {...},
      "xp_reward": 0
    },
    ...
  ]
}
```

## Validation

All generated lessons are automatically validated:

```
Validation Results:
  ✓ Structure: PASS
  ✓ Steps: 10 steps, all unique types 1-8
  ✓ Character: ironclad references consistent
  ✓ XP Distribution: 100 total (80-120 range)
  ✓ Deduplication: PASS (checked 47 questions)
```

## Troubleshooting

### "API Key not found"
Set your OpenAI API key:
```bash
export OPENAI_API_KEY="sk-..."
# or
set OPENAI_API_KEY=sk-...  # Windows
```

### "Topic not found"
Check the topic path in `topics/` directory structure.

### "Rate limited"
The CLI will automatically retry with exponential backoff (up to 3 attempts).

### "Validation failed"
Read the error messages—they indicate:
- Missing required fields
- Invalid character references
- XP distribution issues
- Step type conflicts

## Environment Setup

Create `.env` file in root:

```
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o
```

Or set environment variables:

```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4o"
```

## Next Steps

- **Learn step types?** → [`docs/STEP-TYPES-REFERENCE.md`](STEP-TYPES-REFERENCE.md)
- **Understand generation rules?** → [`docs/GENERATION-GUIDE.md`](GENERATION-GUIDE.md)
- **Running tests?** → [`docs/TESTING-GUIDE.md`](TESTING-GUIDE.md)
- **Project structure?** → [`docs/NAVIGATION.md`](NAVIGATION.md)
