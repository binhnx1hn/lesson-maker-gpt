# Lesson Creation Rules

## Overview

This document defines the complete rules, schemas, and constraints for generating lesson content. Topics are **pre-defined** and not generated. Chapters and lessons within a topic are generated.

---

## Chapter Schema

```json
{
  "chapter": {
    "title": "string",
    "description": "string",
    "icon": "string (LucideIcon name)",
    "color": "string (tailwind color name)",
  }
}
```

---

## Lesson Schema (lesson JSON file)

```json
{
  "lesson": {
    "title": "string",
    "description": "string",
    "difficulty_level": "easy | medium | hard",
    "estimated_minutes": "number",
    "xp_reward": "number (total lesson XP, typically 100-150)",
    "character": "string (character slug)",
    "order": "number",
  },
  "steps": [ ... ]
}
```

---

## Step Base Schema

Every step object has these fields:

| Field | Type | Description |
|-------|------|-------------|
| `title` | string | Short title for the step |
| `message` | string | Character dialogue shown to the student. Supports `[greeting]` placeholder and **bold** markdown. |
| `step_number` | number | 0-indexed position. `intro` is always 0, `completion` is always last. |
| `step_type` | string | One of the step types listed below |
| `difficulty_level` | `"easy"` \| `"medium"` \| `"hard"` | Step difficulty |
| `content` | object | Step-type-specific content (see below) |
| `xp_reward` | number | XP awarded for this step (0 for intro/completion, 5-20 for others) |

---

## Step Categories

### No-Answer Steps (always "correct", no user answer required)

| Step Type | Feedback IDs |
|-----------|-------------|
| `intro` | `"correct"` only |
| `completion` | `"correct"` only |
| `teach` | `"correct"` only |
| `affirmation` | `"correct"` only |

### Option-Correct Steps (options with `is_correct`, select the correct one)

| Step Type | Feedback IDs |
|-----------|-------------|
| `choice` | `"correct"` or `"wrong-{option_id}"` |
| `scenario` | `"correct"` or `"wrong-{option_id}"` |
| `tap_targets` | `"correct"` or `"wrong-{option_id}"` |

### Option-Any-Valid Steps (any selection is valid)

| Step Type | Feedback IDs |
|-----------|-------------|
| `poll` | `option_id` from options |
| `power_move` | `option_id` from options |

### Category Placement Steps

| Step Type | Feedback IDs |
|-----------|-------------|
| `drag_drop` | `"correct"` or `"wrong"` |
| `sorting` | `"correct"` or `"wrong"` |

### Other Interactive Steps

| Step Type | Feedback IDs |
|-----------|-------------|
| `quiz` | `"correct"` or `"wrong"` |
| `true_false` | `"correct"` or `"wrong"` |
| `fill_blank` | `"correct"` or `"wrong"` |
| `match_pairs` | `"correct"` or `"wrong"` |
| `sequence` | `"correct"` or `"wrong"` |
| `word_builder` | `"correct"` or `"wrong"` |
| `slider` | `"correct"` or `"wrong"` |
| `reflection` | `"correct"` or `"wrong"` |

---

## Step Type Content Schemas

### `intro`

First step in every lesson (`step_number: 0`, `xp_reward: 0`).

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `correct_feedback` | ✅ | string | Encouraging message after intro |

```json
{
  "correct_feedback": "Being safe online is a superpower!"
}
```

### `completion`

Last step in every lesson (`xp_reward: 0`).

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `correct_feedback` | ✅ | string | Congratulatory summary message |

```json
{
  "correct_feedback": "AMAZING! You've completed the lesson!"
}
```

### `teach`

Non-interactive teaching step. Presents teaching points to the student.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `teaching_points` | ✅ | string[] | List of teaching points (min 1) |

```json
{
  "teaching_points": [
    "AI stands for Artificial Intelligence",
    "AI helps computers learn from data",
    "AI is used in voice assistants, games, and more"
  ]
}
```

### `affirmation`

Student reads and repeats an affirmation aloud.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `text` | ✅ | string | The affirmation text to repeat |
| `instruction` | ✅ | string | Physical action instruction |
| `correct_feedback` | ✅ | string | Encouraging response |

```json
{
  "text": "I am safe online! I protect my personal information.",
  "instruction": "Cross your arms in front of you like a shield and say these words!",
  "correct_feedback": "You're a Digital Protector!"
}
```

### `choice`

Multiple-choice question with one correct answer. Uses `is_correct` on options.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `question` | ✅ | string | The question text |
| `options` | ✅ | Option[] | Min 2 options with `id`, `text`, `is_correct` |
| `correct_feedback` | ✅* | string | Auto-extracted from option feedback or set directly |
| `wrong_feedback` | optional | object | Map of `option_id → feedback string` for wrong options |

**Option object:** `{ "id": "string", "text": "string", "is_correct": boolean }`

```json
{
  "question": "Why is online safety important?",
  "options": [
    { "id": "0", "text": "It's not important", "is_correct": false },
    { "id": "1", "text": "It keeps you safe from real dangers", "is_correct": true },
    { "id": "2", "text": "Only adults need to worry", "is_correct": false }
  ],
  "correct_feedback": "Online safety keeps you protected!",
  "wrong_feedback": {
    "0": "The internet IS fun, but there are real risks too!",
    "2": "Everyone needs to be safe online, especially kids!"
  }
}
```

### `quiz`

Multiple-choice question where the correct answer is specified separately (not via `is_correct`).

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `text` | ✅ | string | The question text |
| `options` | ✅ | Option[] | Min 2 options with `id` and `text` |
| `answer` | ✅ | string | The `id` of the correct option |
| `correct_feedback` | ✅ | string | Feedback for correct answer |

**Option object:** `{ "id": "string", "text": "string" }`

```json
{
  "text": "What does AI stand for?",
  "options": [
    { "id": "0", "text": "Automatic Internet" },
    { "id": "1", "text": "Artificial Intelligence" },
    { "id": "2", "text": "Amazing Invention" }
  ],
  "answer": "1",
  "correct_feedback": "Artificial Intelligence — computers that can learn!"
}
```

### `scenario`

Situational question with a story context. Uses `is_correct` on options.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `situation` | ✅ | string | The scenario/story context |
| `text` | ✅ | string | The question to answer |
| `options` | ✅ | Option[] | Min 2 options with `id`, `text`, `is_correct` |
| `correct_feedback` | ✅* | string | Feedback for correct choice |
| `wrong_feedback` | optional | object | Map of `option_id → feedback string` |

**Option object:** `{ "id": "string", "text": "string", "is_correct": boolean }`

```json
{
  "situation": "You're playing an online game and a stranger asks for your address.",
  "text": "What should you do?",
  "options": [
    { "id": "0", "text": "Give them your address", "is_correct": false },
    { "id": "1", "text": "Say no and tell a parent", "is_correct": true },
    { "id": "2", "text": "Ignore them", "is_correct": false }
  ],
  "correct_feedback": "Never share personal info with strangers!",
  "wrong_feedback": {
    "0": "NEVER give your address to strangers online!",
    "2": "Ignoring is better, but you should also tell an adult!"
  }
}
```

### `tap_targets`

Tap/select all correct options from a list. Uses `is_correct` on options.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `text` | ✅ | string | Instruction text |
| `options` | ✅ | Option[] | Min 2 options with `id`, `text`, `is_correct` |
| `correct_feedback` | ✅* | string | Feedback for correct selection |
| `wrong_feedback` | optional | object | Map of `option_id → feedback string` (for wrong taps) |

**Option object:** `{ "id": "string", "text": "string", "is_correct": boolean }`

```json
{
  "text": "Tap information to keep private",
  "options": [
    { "id": "0", "text": "Your full name", "is_correct": true },
    { "id": "1", "text": "Your favorite color", "is_correct": false },
    { "id": "2", "text": "Your home address", "is_correct": true },
    { "id": "3", "text": "Your phone number", "is_correct": true }
  ],
  "correct_feedback": "You know what to keep private!",
  "wrong_feedback": {
    "1": "Your favorite color is generally okay to share!"
  }
}
```

### `true_false`

True or false question.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `question` | ✅ | string | The statement to evaluate |
| `answer` | ✅ | boolean | `true` or `false` |
| `correct_feedback` | ✅ | string | Feedback for correct answer |
| `wrong_feedback` | ✅ | string | Feedback for wrong answer |

```json
{
  "question": "You should tell a trusted adult if someone online makes you uncomfortable.",
  "answer": true,
  "correct_feedback": "YES! Always tell a trusted adult!",
  "wrong_feedback": "This IS true! You should ALWAYS tell a trusted adult."
}
```

### `poll`

Opinion poll — any answer is valid. No correct/wrong distinction.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `text` | ✅ | string | The poll question |
| `options` | ✅ | Option[] | Min 2 options with `id` and `text` |
| `correct_feedback` | ✅ | string | Generic positive feedback (shown for any answer) |

**Option object:** `{ "id": "string", "text": "string" }`

```json
{
  "text": "Are you more of a Consumer or Creator right now?",
  "options": [
    { "id": "0", "text": "Mostly a Consumer — I watch more than I make" },
    { "id": "1", "text": "A bit of both" },
    { "id": "2", "text": "Mostly a Creator — I love making things!" }
  ],
  "correct_feedback": "Whatever you answered is PERFECT!"
}
```

### `power_move`

Student picks a strategy/action. Any choice is valid.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `options` | ✅ | Option[] | Min 1 option with `id`, `name`, `description`, `icon` |
| `correct_feedback` | ✅* | object | Map of `option_id → feedback string` (auto-extracted from option `feedback` fields if present) |

**Option object:** `{ "id": "string", "name": "string", "description": "string", "icon": "string (emoji)" }`

```json
{
  "options": [
    {
      "id": "0",
      "name": "The Password Fortress",
      "description": "Use strong, unique passwords",
      "icon": "🛡️"
    },
    {
      "id": "1",
      "name": "The Stranger Radar",
      "description": "Treat online strangers like real-life strangers",
      "icon": "👁️"
    }
  ],
  "correct_feedback": {
    "0": "Strong passwords are like locks on your digital doors!",
    "1": "Don't give your address to a stranger online!"
  }
}
```

### `drag_drop`

Drag items into categories. Supports distractors (items not in any category).

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `instruction` | ✅ | string | What to sort |
| `categories` | ✅ | object | Map of `category_label → string[]` (2-4 categories) |
| `items` | ✅ | string[] | All items to sort (min 2). Items in categories must exist here. Extra items are distractors. |
| `correct_feedback` | ✅ | string | Feedback for correct sorting |
| `wrong_feedback` | optional | string | Feedback for wrong sorting (defaults to `"Not quite! Give it another try."`) |

```json
{
  "instruction": "Sort into Safe or Unsafe",
  "categories": {
    "Safe Actions": ["Keeping passwords secret", "Telling a parent"],
    "Unsafe Actions": ["Sharing your address", "Meeting strangers alone"]
  },
  "items": [
    "Keeping passwords secret",
    "Sharing your address",
    "Telling a parent",
    "Meeting strangers alone"
  ],
  "correct_feedback": "You know safe vs unsafe!",
  "wrong_feedback": "Not quite right! Think about which actions protect you."
}
```

### `sorting`

Identical to `drag_drop` — sort items into categories.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `instruction` | ✅ | string | What to sort |
| `categories` | ✅ | object | Map of `category_label → string[]` (2-4 categories) |
| `items` | ✅ | string[] | All items (min 2) |
| `correct_feedback` | ✅ | string | Feedback for correct sorting |
| `wrong_feedback` | optional | string | Defaults to `"Not quite! Give it another try."` |

```json
{
  "instruction": "Is this a weak or strong password?",
  "categories": {
    "🔓 Weak Password": ["password123", "myname2010"],
    "🔐 Strong Password": ["T!ger_R0cks_2024!", "Book!Moon*Star99"]
  },
  "items": ["password123", "T!ger_R0cks_2024!", "myname2010", "Book!Moon*Star99"],
  "correct_feedback": "You can spot strong passwords!",
  "wrong_feedback": "Look closer! Weak passwords use common words or simple patterns."
}
```

### `fill_blank`

Fill in the blank(s). Placeholders in the question use `{{id}}` format matching answer IDs.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `question` | ✅ | string | Text with `{{id}}` placeholders |
| `answers` | ✅ | Answer[] | Non-empty list of answers |
| `correct_feedback` | ✅ | string | Feedback for correct answer |
| `wrong_feedback` | optional | string | Defaults to `"That's not quite right. Try again!"` |

**Answer object:** `{ "id": "string", "text": "string" }`

Validation: every `{{id}}` in the question must match an answer ID, and every answer ID must have a placeholder.

```json
{
  "question": "AI stands for Artificial {{0}}.",
  "answers": [
    { "id": "0", "text": "Intelligence" }
  ],
  "correct_feedback": "Perfect! Artificial Intelligence!",
  "wrong_feedback": "Try again! Think about what word describes how smart something is."
}
```

### `match_pairs`

Match left items to right items.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `instruction` | ✅ | string | What to match |
| `pairs` | ✅ | Pair[] | Min 2 pairs |
| `correct_feedback` | ✅ | string | Feedback for correct matching |
| `wrong_feedback` | optional | string | Defaults to `"You were close! Give it another try."` |

**Pair object:** `{ "id": "string", "left": "string", "right": "string" }`

IDs must be unique. Left values must be unique (right values may be duplicated for interchangeable matching).

```json
{
  "instruction": "Match each AI example with what it does!",
  "pairs": [
    { "id": "0", "left": "Voice Assistant", "right": "Answers your questions" },
    { "id": "1", "left": "Spelling Checker", "right": "Fixes your writing mistakes" },
    { "id": "2", "left": "Recommendation Engine", "right": "Suggests videos you might like" }
  ],
  "correct_feedback": "Great matching!",
  "wrong_feedback": "Not quite! Think about what each tool does."
}
```

### `sequence`

Put items in the correct order.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `instruction` | ✅ | string | What to arrange |
| `items` | ✅ | Item[] | Min 2 items with sequential positions starting from 1 |
| `correct_feedback` | ✅ | string | Feedback for correct order |
| `hint` | optional | string | Hint text (defaults to `""`) |
| `wrong_feedback` | optional | string | Defaults to `"Almost there! Try again."` |

**Item object:** `{ "id": "string", "text": "string", "position": number }`

IDs must be unique. Positions must be sequential from 1 to N.

```json
{
  "instruction": "Arrange the STOP method",
  "items": [
    { "id": "0", "text": "STOP: Don't respond", "position": 1 },
    { "id": "1", "text": "TELL: Tell a trusted adult", "position": 2 },
    { "id": "2", "text": "OBSERVE: Save evidence", "position": 3 },
    { "id": "3", "text": "PROTECT: Block the person", "position": 4 }
  ],
  "hint": "What's the first thing you should do?",
  "correct_feedback": "Perfect! STOP → TELL → OBSERVE → PROTECT!",
  "wrong_feedback": "Not quite the right order!"
}
```

### `word_builder`

Unscramble letters to build a word. Letters may include distractors (extra letters not needed for the word).

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `instruction` | ✅ | string | What to build |
| `letters` | ✅ | string[] | Available letters (may include distractors). Must contain all letters needed for `word`. |
| `word` | ✅ | string | The correct word |
| `correct_feedback` | ✅ | string | Feedback for correct word |
| `hint` | optional | string | Defaults to `""` |
| `wrong_feedback` | optional | string | Defaults to `"Maybe try a different combination?"` |

Validation: all letters in `word` must be available in `letters` (case-insensitive, respecting letter frequency).

```json
{
  "instruction": "Unscramble these letters to find what AI can be for you!",
  "letters": ["R", "E", "P", "L", "E", "H"],
  "word": "HELPER",
  "hint": "It's someone who helps you!",
  "correct_feedback": "HELPER! That's exactly what AI is!",
  "wrong_feedback": "Keep trying! Think of someone who assists you!"
}
```

### `slider`

Rate on a scale. No correct/wrong — feedback varies by range.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `question` | ✅ | string | What to rate |
| `min` | ✅ | number | Minimum value |
| `max` | ✅ | number | Maximum value |
| `default` | ✅ | number | Default slider position |
| `labels` | ✅ | Label[] | Min 2 labels (single-key objects) |
| `correct_feedback` | ✅ | object | Feedback by range: `{ "low": "string", "mid": "string", "high": "string", "default": "string" }` |

**Label object:** `{ "value": "label text" }` — single key-value dict where key is the numeric value.

```json
{
  "question": "How well do you understand what AI is?",
  "min": 1,
  "max": 10,
  "default": 5,
  "labels": [
    { "1": "Still learning" },
    { "10": "I totally get it!" }
  ],
  "correct_feedback": {
    "low": "That's okay! Keep learning!",
    "mid": "Great! You're getting there!",
    "high": "Awesome! You really understand!",
    "default": "Great self-reflection!"
  }
}
```

### `reflection`

Open-ended reflection prompt. Always marked correct.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `prompt` | ✅ | string | The reflection question(s) |
| `correct_feedback` | ✅ | string | Encouraging response |

```json
{
  "prompt": "Who are 2-3 trusted adults you can tell if something makes you uncomfortable online?",
  "correct_feedback": "Great thinking! Having a safety plan makes you prepared."
}
```

---

## Lesson Structure Rules

1. Every lesson **must** start with an `intro` step (`step_number: 0`, `xp_reward: 0`)
2. Step 1 **must** be a `teach` step
3. Every lesson **must** end with a `completion` step (last `step_number`, `xp_reward: 0`)
4. `step_number` values are 0-indexed and sequential
4. A lesson has 10 steps (including intro and completion)
5. Step types should be varied — avoid repeating the same type consecutively
6. XP rewards per step: 0 for intro/completion, 5-20 for interactive steps

---

## Content Validation Summary

The backend strips any fields not in the step's `step_fields` list. Only the fields documented above are retained.

| Step Type | Allowed Fields |
|-----------|---------------|
| `intro` | `correct_feedback` |
| `completion` | `correct_feedback` |
| `teach` | `teaching_points` |
| `affirmation` | `text`, `instruction`, `correct_feedback` |
| `choice` | `question`, `options`, `correct_feedback`, `wrong_feedback` |
| `quiz` | `text`, `options`, `answer`, `correct_feedback` |
| `scenario` | `situation`, `text`, `options`, `correct_feedback`, `wrong_feedback` |
| `tap_targets` | `text`, `options`, `correct_feedback`, `wrong_feedback` |
| `true_false` | `question`, `answer`, `correct_feedback`, `wrong_feedback` |
| `poll` | `text`, `options`, `correct_feedback` |
| `power_move` | `options`, `correct_feedback` |
| `drag_drop` | `instruction`, `categories`, `items`, `correct_feedback`, `wrong_feedback` |
| `sorting` | `instruction`, `categories`, `items`, `correct_feedback`, `wrong_feedback` |
| `fill_blank` | `question`, `answers`, `correct_feedback`, `wrong_feedback` |
| `match_pairs` | `instruction`, `pairs`, `correct_feedback`, `wrong_feedback` |
| `sequence` | `instruction`, `items`, `hint`, `correct_feedback`, `wrong_feedback` |
| `word_builder` | `instruction`, `letters`, `word`, `hint`, `correct_feedback`, `wrong_feedback` |
| `slider` | `question`, `min`, `max`, `default`, `labels`, `correct_feedback` |
| `reflection` | `prompt`, `correct_feedback` |

---

## Final Output Schema

The complete generated output for a chapter (with all its lessons) should match this structure:

```json
{
  "chapter": {
    "title": "string",
    "description": "string",
    "icon": "string",
    "color": "string",
    "order": "number"
  },
  "lessons": [
    {
      "lesson": {
        "title": "string",
        "description": "string",
        "difficulty_level": "easy | medium | hard",
        "estimated_minutes": "number",
        "xp_reward": "number",
        "character": "string",
        "order": "number",
        "lesson_type": "lesson",
        "badge_reward": "string | null",
        "items_reward": "string[]"
      },
      "steps": [
        {
          "title": "string",
          "message": "string",
          "step_number": "number",
          "step_type": "string",
          "difficulty_level": "easy | medium | hard",
          "content": { },
          "xp_reward": "number"
        }
      ]
    }
  ]
}
```