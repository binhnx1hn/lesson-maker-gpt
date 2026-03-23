# Lesson Maker GPT v1.0 — Step Types Reference (client list)

Quick reference for the **19** step types in `requirement_client.md` (intro + completion + **17** interactive). **Video** is not supported for generation. Optional `video` handling may exist only for legacy JSON elsewhere — never generate it with this tool.

---

## Fixed Position Steps

### 1. **intro** (Step 0 - ALWAYS FIRST)
Opening with character introduction

**Structure:**
```json
{
    "correct_feedback": "Let's learn together!"
}
```
**XP:** 0  
**Example:** Character greets student, sets lesson tone

---

### 2. **completion** (Step 9 - ALWAYS LAST)
Celebration and lesson summary

**Structure:**
```json
{
    "correct_feedback": "You've earned 100 XP! Great job!"
}
```
**XP:** 0  
**Example:** Congratulations message, badges earned

---

## Interactive Steps (Steps 1-8)

### 3. **choice** (Multiple Choice - 3 options)
Pick the correct answer from 3 options

**Structure:**
```json
{
    "question": "What's the capital of France?",
    "options": [
        {"id": "1", "text": "Paris", "is_correct": true},
        {"id": "2", "text": "London", "is_correct": false},
        {"id": "3", "text": "Berlin", "is_correct": false}
    ],
    "correct_feedback": "Correct! Paris is the capital.",
    "wrong_feedback": {
        "2": "Not quite, Paris is the capital.",
        "3": "No, Paris is correct."
    }
}
```
**XP:** 10-25

---

### 4. **quiz** (Multiple Choice - 4 options)
Pick the correct answer from 4 options

**Structure:**
```json
{
    "text": "Which planet is closest to the sun?",
    "options": [
        {"id": "0", "text": "Venus"},
        {"id": "1", "text": "Mercury"},
        {"id": "2", "text": "Earth"},
        {"id": "3", "text": "Mars"}
    ],
    "answer": "1",
    "correct_feedback": "Right! Mercury is closest."
}
```
**XP:** 10-25

---

### 5. **true_false**
True or false statement

**Structure:**
```json
{
    "question": "Paris is the capital of France.",
    "answer": true,
    "correct_feedback": "Correct!",
    "wrong_feedback": "Try again. Think about Europe's capitals."
}
```
**XP:** 10-25

---

### 6. **scenario** (Real-world choice)
Situation with multiple responses

**Structure:**
```json
{
    "situation": "You have $10 and want to buy lunch.",
    "text": "What do you do?",
    "options": [
        {"id": "1", "text": "Save it for later", "is_correct": true},
        {"id": "2", "text": "Spend it all today", "is_correct": false}
    ],
    "correct_feedback": "Good choice! Saving helps.",
    "wrong_feedback": {
        "2": "Spending it all won't help your goals."
    }
}
```
**XP:** 15-25

---

### 7. **fill_blank**
Complete the sentence

**Structure:**
```json
{
    "question": "The capital of France is {{0}}.",
    "answers": [
        {"id": "0", "text": "Paris"}
    ],
    "correct_feedback": "Correct!",
    "wrong_feedback": "Try again."
}
```
**XP:** 10-25

---

### 8. **match_pairs**
Connect two related items

**Structure:**
```json
{
    "instruction": "Match each animal with its sound",
    "pairs": [
        {"id": "1", "left": "Dog", "right": "Bark"},
        {"id": "2", "left": "Cat", "right": "Meow"},
        {"id": "3", "left": "Cow", "right": "Moo"}
    ],
    "correct_feedback": "Perfect matching!",
    "wrong_feedback": "Check your connections."
}
```
**XP:** 15-25

---

### 9. **sorting** or **drag_drop**
Sort items into categories

**Structure:**
```json
{
    "instruction": "Sort fruits vs vegetables",
    "categories": {
        "Fruits": ["Apple", "Banana", "Orange"],
        "Vegetables": ["Carrot", "Lettuce", "Broccoli"]
    },
    "items": [
        "Apple", "Banana", "Orange", "Carrot", "Lettuce", 
        "Broccoli", "Pizza"
    ],
    "correct_feedback": "Great sorting!",
    "wrong_feedback": "Check the categories."
}
```
**Rules:**
- Must have 2-4 categories
- Items can include distractors (e.g., "Pizza")
- Only correct items in `categories`
- Distractors only in `items`

**XP:** 15-25

---

### 10. **sequence**
Arrange items in order

**Structure:**
```json
{
    "instruction": "Put these steps in order",
    "items": [
        {"id": "1", "text": "Wake up", "position": 1},
        {"id": "2", "text": "Eat breakfast", "position": 2},
        {"id": "3", "text": "Go to school", "position": 3}
    ],
    "hint": "Think about your morning routine",
    "correct_feedback": "Perfect order!",
    "wrong_feedback": "Try rearranging."
}
```
**XP:** 15-25

---

### 11. **word_builder**
Unscramble letters into a word

**Structure:**
```json
{
    "instruction": "Unscramble the word",
    "letters": ["P", "A", "R", "I", "S"],
    "word": "PARIS",
    "hint": "Capital of France",
    "correct_feedback": "Great job!",
    "wrong_feedback": "Try again."
}
```
**XP:** 15-25

---

### 12. **slider** (Self-Assessment)
Rate yourself on a scale

**Structure:**
```json
{
    "question": "How confident are you?",
    "min": 1,
    "max": 10,
    "default": 5,
    "labels": [
        {"1": "Not confident"},
        {"10": "Very confident"}
    ],
    "correct_feedback": {
        "low": "Keep practicing!",
        "mid": "Good effort!",
        "high": "Excellent confidence!",
        "default": "Thanks for rating!"
    }
}
```
**XP:** 10-20

---

### 13. **poll** (Opinion poll)
No right/wrong answer

**Structure:**
```json
{
    "text": "What's your favorite subject?",
    "options": [
        {"id": "1", "text": "Math"},
        {"id": "2", "text": "Science"},
        {"id": "3", "text": "History"}
    ],
    "correct_feedback": "Thanks for sharing!"
}
```
**XP:** 10-15

---

### 14. **reflection** (Open-ended)
Personal thinking prompt

**Structure:**
```json
{
    "prompt": "What did you learn today?",
    "correct_feedback": "Great reflection! Remember these points..."
}
```
**XP:** 10-15

---

### 15. **affirmation** (Read aloud)
Positive declaration

**Structure:**
```json
{
    "text": "I am smart and capable!",
    "instruction": "Read this aloud 3 times",
    "correct_feedback": "You've got this spirit!"
}
```
**XP:** 10-20

---

### 16. **teach** (Teaching/Explanation)
Learning content

**Structure:**
```json
{
    "teaching_points": [
        "Point 1: France is in Europe",
        "Point 2: Paris is the largest city",
        "Point 3: The Eiffel Tower is there"
    ]
}
```
**XP:** 10-15

---

### 17. **power_move** (Physical Activity)
Activity-based learning

**Structure:**
```json
{
    "options": [
        {
            "id": "1",
            "name": "Jump",
            "description": "Jump up and down 10 times",
            "icon": "⬆️"
        },
        {
            "id": "2",
            "name": "Stretch",
            "description": "Stretch your arms up",
            "icon": "🤸"
        }
    ],
    "correct_feedback": {
        "1": "Great jumping!",
        "2": "Nice stretch!"
    }
}
```
**XP:** 15-25

---

### 18. **tap_targets** (Multi-select)
Select ALL correct statements

**Structure:**
```json
{
    "text": "Select all correct statements",
    "options": [
        {"id": "1", "text": "Paris is in France", "is_correct": true},
        {"id": "2", "text": "Paris is in Germany", "is_correct": false},
        {"id": "3", "text": "Paris has the Eiffel Tower", "is_correct": true}
    ],
    "correct_feedback": "Perfect selection!",
    "wrong_feedback": {
        "2": "Paris is NOT in Germany"
    }
}
```
**XP:** 15-25

---

### 19. **video** — do not generate

Not in the client type list. Do not emit this step type from Lesson Maker.

---

## Summary Table (aligned with `requirement_client.md`)

| Type | Position | XP (typical) | Notes |
|------|----------|--------------|--------|
| intro | Step 0 | 0 | Fixed |
| completion | Step 9 | 0 | Fixed |
| affirmation, choice, drag_drop, fill_blank, match_pairs, poll, power_move, quiz, reflection, scenario, sequence, slider, sorting, tap_targets, teach, true_false, word_builder | Steps 1-8 (8 distinct types) | 10-25 each | Pick **8** unique types from these **17** |

---

**Each lesson uses:**
- Step 0: intro
- Steps 1-8: 8 different types (randomized, no repeats)
- Step 9: completion
- **Total: Always 10 steps**

---

Ready to generate lessons! See `QUICK-SETUP.md` to get started.
