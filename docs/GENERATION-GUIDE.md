# Lesson Generation Guide — Elysian Minds Lesson Maker v1.0

**For:** Client Manual Review & Best Practices
**Last Updated:** 2026-03-22
**MVP Status:** Text Input Only  
**Project root:** `lesson-maker-gpt/` — run CLI commands from this directory.

---

## Overview

The Lesson Maker generates gamified JSON lessons from **text input only**. You describe what you want to teach, and GPT-4o generates a complete 10-step lesson with:
- ✅ Fixed intro (step 0) and completion (step 9) steps
- ✅ 8 randomized interactive steps, each a distinct type from the **17-type** interactive pool (no repeats)
- ✅ One of 30 confirmed characters (auto-selected or specified)
- ✅ Valid JSON output ready for database import
- ✅ Full schema compliance (19 client step types; no video generation)

---

## Quick Start: Generate Your First Lesson

### 1. Basic Command
```bash
python lesson_maker.py generate-single \
    --topic "mind-mastery/confidence" \
    --title "Building Confidence" \
    --output output/building-confidence.json \
    --validate
```

### 2. With All Options
```bash
python lesson_maker.py generate-single \
    --topic "life-skills/goal-setting" \
    --title "Setting SMART Goals" \
    --description "Learn how to set achievable goals and track progress" \
    --difficulty medium \
    --character gearfell \
    --order 1 \
    --output output/setting-smart-goals.json \
    --validate
```

### 3. Align `--topic` with `topics/` (recommended)

Mirror the folder path under [`topics/`](./topics/) (see **[`TOPICS.md`](./TOPICS.md)**):

```bash
python lesson_maker.py generate-single \
  --topic "mind-mastery/en/01-mindset-confidence" \
  --title "Practising the Power of Yet" \
  --description "Outcomes: use 'yet' language; connect to prior unit lessons." \
  --order 10 \
  --output output/new-lesson.json \
  --validate
```

---

## Input Parameters

| Parameter | Type | Required | Default | Notes |
|-----------|------|----------|---------|-------|
| `--topic` | string | ✅ Yes | - | Logical path; prefer matching `topics/` (e.g. `mind-mastery/en/01-mindset-confidence`) — see `TOPICS.md` |
| `--title` | string | ✅ Yes | - | Lesson title (2-6 words) |
| `--description` | string | ❌ Optional | Auto-generated | Hook for kids (1-2 sentences) |
| `--difficulty` | easy\|medium\|hard | ❌ Optional | medium | Overall lesson difficulty |
| `--character` | slug | ❌ Optional | Auto-selected | From 30-character pool |
| `--order` | integer | ❌ Optional | 1 | Position in topic sequence |
| `--output` | filepath | ❌ Optional | stdout | Output JSON file path |
| `--validate` | flag | ❌ Optional | false | Validate output before saving |
| `--verbose` | flag | ❌ Optional | false | Enable detailed logging |

---

## Output Format (JSON Schema)

### Lesson Structure
```json
{
  "lesson": {
    "title": "Building Confidence",
    "short_title": "Confidence",
    "description": "Learn powerful techniques to boost your confidence",
    "difficulty_level": "easy",
    "estimated_minutes": 10,
    "xp_reward": 100,
    "character": "nyra-moonveil",
    "order": 1,
    "lesson_type": "lesson",
    "badge_reward": "1-confidence-builder",
    "items_reward": []
  },
  "steps": [
    { /* step 0 - intro */ },
    { /* step 1 - interactive */ },
    { /* ... 6 more interactive steps ... */ },
    { /* step 9 - completion */ }
  ]
}
```

### Step structure (19 client types — see `STEP-TYPES-REFERENCE.md`)

**intro** (step 0, xp=0):
```json
{
  "title": "Welcome!",
  "message": "[greeting] I'm [character], let's begin!",
  "step_number": 0,
  "step_type": "intro",
  "difficulty_level": "easy",
  "content": {
    "correct_feedback": "Let's start this journey together!"
  },
  "xp_reward": 0
}
```

**teach** (interactive, xp=10-15):
```json
{
  "title": "Key Concepts",
  "message": "Here's what you need to know...",
  "step_number": 1,
  "step_type": "teach",
  "difficulty_level": "easy",
  "content": {
    "teaching_points": [
      "Point 1",
      "Point 2",
      "Point 3"
    ]
  },
  "xp_reward": 12
}
```

**true_false** (interactive, xp=10-20):
```json
{
  "title": "True or False?",
  "message": "Is this statement correct?",
  "step_number": 2,
  "step_type": "true_false",
  "difficulty_level": "easy",
  "content": {
    "question": "Confidence comes from trying new things.",
    "answer": true,
    "correct_feedback": "Exactly!",
    "wrong_feedback": "Not quite. Confidence grows through experience."
  },
  "xp_reward": 15
}
```

**choice** (interactive, xp=10-25):
```json
{
  "title": "Multiple Choice",
  "message": "Which option is best?",
  "step_number": 3,
  "step_type": "choice",
  "difficulty_level": "easy",
  "content": {
    "question": "What builds confidence?",
    "options": [
      {"id": "a", "text": "😊 Trying new things", "is_correct": true},
      {"id": "b", "text": "😬 Avoiding challenges", "is_correct": false},
      {"id": "c", "text": "🎯 Setting goals", "is_correct": false}
    ],
    "correct_feedback": "Great choice!",
    "wrong_feedback": {
      "b": "Avoiding challenges won't help.",
      "c": "While true, that's not the best answer."
    }
  },
  "xp_reward": 15
}
```

**scenario** (interactive, xp=10-25):
```json
{
  "title": "Real-World Scenario",
  "message": "What would you do?",
  "step_number": 4,
  "step_type": "scenario",
  "difficulty_level": "medium",
  "content": {
    "situation": "You're presenting in front of the class for the first time.",
    "text": "How do you stay confident?",
    "options": [
      {"id": "a", "text": "Take deep breaths", "is_correct": true},
      {"id": "b", "text": "Avoid eye contact", "is_correct": false},
      {"id": "c", "text": "Rush through it", "is_correct": false}
    ],
    "correct_feedback": "Perfect strategy!",
    "wrong_feedback": {
      "b": "Eye contact shows confidence.",
      "c": "Rushing increases anxiety."
    }
  },
  "xp_reward": 20
}
```

**fill_blank** (interactive, xp=10-20):
```json
{
  "title": "Fill the Blanks",
  "message": "Complete the sentence.",
  "step_number": 5,
  "step_type": "fill_blank",
  "difficulty_level": "medium",
  "content": {
    "question": "Confidence is {{0}} in your abilities.",
    "answers": [{"id": "0", "text": "belief"}],
    "correct_feedback": "Exactly right!",
    "wrong_feedback": "Try again. Think about what confidence is."
  },
  "xp_reward": 15
}
```

**sorting/drag_drop** (interactive, xp=15-20):
```json
{
  "title": "Sort Items",
  "message": "Categorize these actions.",
  "step_number": 6,
  "step_type": "sorting",
  "difficulty_level": "medium",
  "content": {
    "instruction": "Drag items into correct categories.",
    "categories": {
      "Builds Confidence": ["Trying new things", "Practice"],
      "Doesn't Help": ["Procrastinating", "Avoiding"]
    },
    "items": ["Trying new things", "Practice", "Procrastinating", "Avoiding"],
    "correct_feedback": "Perfect sorting!",
    "wrong_feedback": "Check your categories and try again."
  },
  "xp_reward": 18
}
```

**match_pairs** (interactive, xp=15-20):
```json
{
  "title": "Match Pairs",
  "message": "Connect related items.",
  "step_number": 7,
  "step_type": "match_pairs",
  "difficulty_level": "medium",
  "content": {
    "instruction": "Match traits with examples.",
    "pairs": [
      {"id": "1", "left": "Self-belief", "right": "Trusting yourself"},
      {"id": "2", "left": "Resilience", "right": "Bouncing back"}
    ],
    "correct_feedback": "Great matches!",
    "wrong_feedback": "Try again."
  },
  "xp_reward": 17
}
```

**sequence** (interactive, xp=15-20):
```json
{
  "title": "Arrange in Order",
  "message": "Put these steps in the correct sequence.",
  "step_number": 8,
  "step_type": "sequence",
  "difficulty_level": "medium",
  "content": {
    "instruction": "Order these confidence-building steps.",
    "items": [
      {"id": "1", "text": "Set a goal", "position": 1},
      {"id": "2", "text": "Take action", "position": 2},
      {"id": "3", "text": "Celebrate wins", "position": 3}
    ],
    "hint": "Think about the logical flow.",
    "correct_feedback": "Perfect sequence!",
    "wrong_feedback": "Try a different order."
  },
  "xp_reward": 18
}
```

**completion** (step 9, xp=0):
```json
{
  "title": "Congratulations!",
  "message": "You did it! You're now more confident.",
  "step_number": 9,
  "step_type": "completion",
  "difficulty_level": "easy",
  "content": {
    "correct_feedback": "You've completed this lesson and earned 100 XP!"
  },
  "xp_reward": 0
}
```

**Additional Step Types** (10 more):
- `word_builder`: Unscramble letters
- `slider`: Self-assessment scale
- `poll`: Opinion poll (no correct answer)
- `reflection`: Open-ended prompt
- `affirmation`: Read aloud power statement
- `power_move`: Physical activity (3 options, all correct)
- `tap_targets`: Select all correct items
- `quiz`: Multiple choice with answer ID
- `video`: (Not used in MVP)

---

## Validation

### Automatic Validation (Built-in)
When you use `--validate` flag:
```bash
python lesson_maker.py generate-single --topic "mind-mastery/confidence" --title "Building Confidence" --output output/building-confidence.json --validate
```

The system checks:
- ✅ All 10 steps present (0-9)
- ✅ Step 0 is `intro` (xp=0)
- ✅ Step 9 is `completion` (xp=0)
- ✅ Steps 1-8 are randomized, no duplicates
- ✅ Message field NEVER null (all steps)
- ✅ XP sum = lesson.xp_reward (80-120 total)
- ✅ Character from 30-list only
- ✅ Step types from **19-type** client list (`config.VALID_STEP_TYPES`; **video** not generated)
- ✅ Difficulty level ∈ {easy, medium, hard}
- ✅ All step content schemas validated

This does **not** run deduplication. Use **`validate.py`** on the saved file for the full gate (including similarity vs `lessons-index.json`).

### Manual Validation
```bash
python validate.py output/building-confidence.json
```

### Fix Issues Before Publishing
If validation fails, review:
1. **XP Mismatch**: Ensure sum of step rewards = lesson.xp_reward (80-120)
2. **Character Not Found**: Use only from 30-character pool
3. **Duplicate Step Types**: Steps 1-8 must have different types
4. **Missing Message**: All steps must have a message field

---

## 30-Character Pool (Locked List)

Use ONLY these character slugs:

```
1. aeris-greenbloom        11. glacerion              21. solaria
2. aerowraith              12. ignistor               22. sparkwright
3. astrokid                13. ironbloom              23. terravore
4. auralune                14. ironclad               24. tidelorn
5. blazedrake              15. kora-flameheart        25. tidelyn
6. bramblek                16. mindraith              26. vexxin
7. eliya-starweaver        17. nyra-moonveil          27. volt-vortex
8. emberpix                18. obsidian-wrath         28. zappico
9. fleevie                 19. pyraxa                 29. zara-sunspark
10. gearfell               20. shadowflux             30. zephra
```

---

## 19 Client Step Types (17 interactive + intro + completion)

**Fixed positions (not chosen as “random” slots):**
- `intro` (step 0 only)
- `completion` (step 9 only)

**Interactive pool — pick 8 of 17 per lesson (no repeats):**
- `teach`, `true_false`, `choice`, `scenario`, `fill_blank`
- `match_pairs`, `sorting`, `drag_drop`, `sequence`
- `word_builder`, `slider`, `poll`, `reflection`
- `affirmation`, `power_move`, `tap_targets`, `quiz`

**Not generated by this tool:**
- `video` — listed in legacy schemas only; do not emit in new lessons

---

## Best Practices for Text Input

### 1. Clear Topic + Title
❌ Bad: `--topic "test" --title "lesson"`
✅ Good: `--topic "mind-mastery/confidence" --title "Building Confidence"`

### 2. Add Optional Description
This improves lesson quality significantly:
```bash
--description "Learn techniques to feel more confident in social situations"
```

### 3. Choose Appropriate Difficulty
- **easy**: Ages 7-8, foundational concepts
- **medium**: Ages 9-10, intermediate challenges
- **hard**: Ages 11-12, advanced reasoning

### 4. Specify Character (Optional)
```bash
--character zappico
```
GPT will weave character personality into messages.

### 5. Use Output Validation
```bash
--validate
```
`--validate` runs **`LessonValidator` only** (no dedup). Before production import, run **`python validate.py your-output.json`** (includes dedup vs `lessons-index.json` by default).

### 6. Reduce deduplication collisions (long-term)

`validate.py` compares **extracted strings** from your lesson (messages, questions, options, sorting items, etc.) against `lessons-index.json`. Generic wording repeats across the corpus and triggers **FAIL** unless you use `--allow-similar`.

**Built-in mitigation (keep in sync with Custom GPT):**

- **`system-prompt.md`** — section **"UNIQUENESS VS EXISTING LESSONS"** tells the model to anchor copy to **topic + title + character** and avoid stock one-liners.
- **`lesson_maker.py` / OpenAI** — each request repeats that requirement in the user message.

**Your part when calling the CLI:**

- Use a **specific** `--topic` (see `TOPICS.md`) and a **rich** `--description` (learning outcomes, setting, vocabulary to use, what *not* to repeat from typical templates).
- After generation, if dedup fails, **edit** the noisiest steps (often `sorting`/`drag_drop` items, short scenario lines, quiz stems) and re-run `validate.py`.

---

## Sample / reference JSON

- **`sample-generated-lessons/`** — hand-picked examples for review
- **`tests/test-lesson-sample.json`** — passes `validate.py` (with `--skip-dedup` if needed)
- **`topics/`** — full shipped curriculum; use for tone and `--topic` alignment (**many legacy files differ from the strict 10-step contract** — see `TOPICS.md`)

---

## Known limitations & manual review

The generator **normalises XP** after each API response (`lesson.xp_reward` = sum of steps; interactive totals clamped into 80–120). If validation still fails (schema, dedup, etc.), fix JSON and re-run `validate.py`. **Manual review** before publish remains required per client.

---

## Output Directory Structure

```
./ (lesson-maker-gpt)   ← project root / clone folder
├── topics/                  ← shipped curriculum (see TOPICS.md)
├── sample-generated-lessons/
├── tests/
├── output/                  ← recommended for --output
├── config.py
├── validator.py
├── deduplication.py
├── lessons-index.json       ← dedup corpus
├── system-prompt.md
├── lesson_maker.py
├── openai_client.py
├── validate.py
├── TOPICS.md
└── README.md
```

---

## Integration Checklist (Before Database Import)

- [ ] JSON is valid (`python validate.py output/building-confidence.json`)
- [ ] All 10 steps present
- [ ] Message field never null
- [ ] XP matches (lesson.xp_reward = sum of steps)
- [ ] XP total is 80-120
- [ ] Character from 30-list
- [ ] Step types from 19-type client list (no video)
- [ ] Intro step (0) is correct type
- [ ] Completion step (9) is correct type
- [ ] Steps 1-8 have no duplicates
- [ ] Content matches step_type schema
- [ ] All feedback strings are encouraging

---

## Support

**For Issues:**
1. Check validation output: `python validate.py output/building-confidence.json`
2. Review step content schemas (see Output Format section)
3. Verify character slug from 30-list
4. Check XP math (intro=0, completion=0, steps 1-8 sum to lesson.xp)

**For Questions:**
- See [`README.md`](./README.md) for quick start
- See [`system-prompt.md`](./system-prompt.md) for GPT instructions
- See [`TESTING-GUIDE.md`](./TESTING-GUIDE.md) for validation details

---

**Ready to generate?** Run `lesson_maker.py` with a `--topic` aligned to `topics/` (see `TOPICS.md`), then `validate.py`.
