# 🎮 CLI Usage Guide

## Quick Start

```bash
# Show all commands
python run_lesson_maker.py --help

# Generate a single lesson
python run_lesson_maker.py generate-single \
  --topic "mind-mastery/confidence" \
  --title "Building Confidence" \
  --difficulty easy

# Generate 5 lessons in a batch
python run_lesson_maker.py generate-batch \
  --topic "mind-mastery/confidence"

# Fix an existing lesson
python run_lesson_maker.py fix \
  --input output/my-lesson.json \
  --instructions "Make step 1 more character-specific"
```

## Commands

### 1. Generate Single Lesson

**Purpose:** Generate one lesson for a specific topic.

```bash
python run_lesson_maker.py generate-single \
  --topic "mind-mastery/confidence" \
  --title "Building Confidence" \
  [--description "Optional hook/description"] \
  [--difficulty easy|medium|hard] \
  [--character ironclad] \
  [--output output/my-lesson.json]
```

**Parameters:**
- `--topic` (required): Topic path (e.g., `"mind-mastery/confidence"`)
- `--title` (required): Lesson title (2-6 words)
- `--description` (optional): Hook/description for the lesson
- `--difficulty` (optional): `easy`, `medium`, or `hard` (default: `medium`)
- `--character` (optional): Character slug (randomly selected if not provided)
- `--output` (optional): Output file path (default: `output/lesson_TIMESTAMP.json`)

**Output:**
```
✓ Lesson generated successfully
  XP Reward: 100
  Character: ironclad
  Steps: 10
  Saved to: output/lesson_20260323_123456.json
```

### 2. Generate Batch (5 Lessons)

**Purpose:** Generate 5 distinct lessons for the same chapter.

```bash
python run_lesson_maker.py generate-batch \
  --topic "mind-mastery/confidence" \
  [--description "Confidence unit chapter"] \
  [--difficulty easy|medium|hard] \
  [--count 5] \
  [--output-dir output/]
```

**Parameters:**
- `--topic` (required): Topic path
- `--description` (optional): Chapter description/hook
- `--difficulty` (optional): `easy`, `medium`, or `hard`
- `--count` (optional): Number of lessons (default: 5)
- `--output-dir` (optional): Output directory (default: `output/`)

**Output:**
```
Generating 5 lessons for: mind-mastery/confidence
Generating lesson 1/5: Building Confidence...
Generating lesson 2/5: Overcoming Self-Doubt...
...
✓ All 5 lessons generated successfully
  Saved to: output/batch_20260323_123456/
```

### 3. Fix Existing Lesson

**Purpose:** Apply fixes to an existing lesson JSON file.

```bash
python run_lesson_maker.py fix \
  --input output/my-lesson.json \
  --instructions "Make step 1 more engaging, add more character voice" \
  [--output output/my-lesson-fixed.json]
```

**Parameters:**
- `--input` (required): Path to existing lesson JSON
- `--instructions` (required): Describe what needs to be fixed
- `--output` (optional): Output file path (default: appends `-fixed` to input)

**Output:**
```
Fixing lesson: My Lesson Title
  Instructions: Make step 1 more engaging...
  
✓ Lesson fixed successfully
  Validation: PASS (10 steps, all constraints met)
  Saved to: output/my-lesson-fixed.json
```

## Examples

### Example 1: Generate an Easy Confidence Lesson

```bash
python run_lesson_maker.py generate-single \
  --topic "mind-mastery/confidence" \
  --title "My First Steps to Confidence" \
  --difficulty easy \
  --description "Learn how small steps build big confidence"
```

**Output Location:** `output/lesson_*.json`

### Example 2: Generate 3 Medium-Difficulty Resilience Lessons

```bash
python run_lesson_maker.py generate-batch \
  --topic "mind-mastery/resilience" \
  --difficulty medium \
  --count 3 \
  --description "Building bounce-back skills"
```

**Output Location:** `output/batch_*/`

### Example 3: Fix Character Voice in a Lesson

```bash
python run_lesson_maker.py fix \
  --input output/lesson_12345.json \
  --instructions "Make the character's voice more consistent throughout. Use ironclad's confident, direct style in all messages"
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
      "message": "[Hello! I'm ironclad...]",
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
