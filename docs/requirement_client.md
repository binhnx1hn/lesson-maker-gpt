1. **Django Admin Access**
As i mentioned, this will be a standalone tool for now. No need for django admin access

2. **Curriculum Input (MVP)**
For the first version, should we support:

* Text input only

3. **Where to Store Generated Lessons**
Which approach do you prefer:

this is not going to be a pipeline, but a standalone tool. Just generate the lesson in a json file and i will handle it from there.

4. **Admin Interface Location**
Where should the lesson generator live?

* Just get a script running, i want to see the output then we will decide how to integrate it into the admin interface

5. **Characters & Step Types Confirmation**

characters = [
    "aeris-greenbloom",
    "aerowraith",
    "astrokid",
    "auralune",
    "blazedrake",
    "bramblek",
    "eliya-starweaver",
    "emberpix",
    "fleevie",
    "gearfell",
    "glacerion",
    "ignistor",
    "ironbloom",
    "ironclad",
    "kora-flameheart",
    "mindraith",
    "nyra-moonveil",
    "obsidian-wrath",
    "pyraxa",
    "shadowflux",
    "solaria",
    "sparkwright",
    "terravore",
    "tidelorn",
    "tidelyn",
    "vexxin",
    "volt-vortex",
    "zappico",
    "zara-sunspark",
    "zephra",
]

types = [
    "affirmation",
    "choice",
    "completion",
    "drag_drop",
    "fill_blank",
    "intro",
    "match_pairs",
    "poll",
    "power_move",
    "quiz",
    "reflection",
    "scenario",
    "sequence",
    "slider",
    "sorting",
    "tap_targets",
    "teach",
    "true_false",
    "word_builder"
]

6. **Validation Requirements**

* Should lessons require manual review before publishing? Yes

7. **Critical Notes**

* **Video Step Type:** Removed from generation (client feedback: "we don't support video step anymore. just ignore it")
  - 19 active step types for generation
  - Video reserved for manual curriculum mapping only
  - Do NOT generate video steps via GPT
  
* **Character Correction:** Use `nyra-moonveil` (NOT `nyra-moonevil`)

* **Lesson Structure Rule:** Each lesson MUST follow this pattern:
  - Step 0: `intro` (xp_reward = 0)
  - Steps 1-8: Randomized interactive steps (no duplicates, from 19 types excluding video)
  - Step 9: `completion` (xp_reward = 0)
  - Total: Always 10 steps

* **Curriculum Generation Context:** Agent must:
  - Accept curriculum generation instructions (topic, difficulty, learning outcomes)
  - Be aware of existing ~1600 lessons to build upon (future enhancement)
  - Generate lessons with hard validation (structure, schema compliance, content quality)

8. **OpenAI Model Preference**

Highest quality output is the priority, so let's go with newest models (GPT-4o).



Lessons schema:
    chapter: foreign key to chapter
    title: string
    description: string
    slug: string (auto-generated from title)
    lesson_type: string (lesson, experiment, story, test) currently we will only use "lesson"
    estimated_minutes: integer
    character: string (must be one of the characters in the list)
    total_steps: integer (auto-calculated based on the number of steps)
    difficulty_level: string (easy, medium, hard)
    xp_reward: integer
    order: integer (to determine the sequence of lessons within a chapter)

    some other metadata fields


Steps schema:
    lesson: foreign key to lesson
    title: string
    message: string (main content of the step)
    content: json field (to store any additional structured data needed for the step, such as choices for a quiz)
    step_type: string (must be one of the types in the list)
    difficulty_level: string (easy, medium, hard)
    xp_reward: integer


* all steps must have a message
* content is step-type specific. (list of structures will be provided for each step type)


## STEP CONTENT STRUCTURES

**intro** (step_number: 0): `{"correct_feedback": "..."}` (xp_reward = 0)
**completion** (last step): `{"correct_feedback": "..."}` (xp_reward = 0)
**teach**: `{"teaching_points": ["..."]}`
**true_false**: `{"question": "...", "answer": true|false, "correct_feedback": "...", "wrong_feedback": "..."}`
**choice**: `{"question": "...", "options": [{"id": "1", "text": "...", "is_correct": bool}], "correct_feedback": "...", "wrong_feedback": {"<id>": "..."}}`
**scenario**: `{"situation": "...", "text": "...", "options": [{"id": "1", "text": "...", "is_correct": bool}], "correct_feedback": "...", "wrong_feedback": {"<id>": "..."}}`
**fill_blank**: `{"question": "this word {{<id>}} is correct", "answers": [{"id": "0", "text": "..."}], "correct_feedback": "...", "wrong_feedback": "..."}`
**match_pairs**: `{"instruction": "...", "pairs": [{"id": "1", "left": "...", "right": "..."}], "correct_feedback": "...", "wrong_feedback": "..."}`
**sorting/drag_drop**: `{"instruction": "...", "categories": {"Cat": ["item"]}, "items": ["item", "distractor"], "correct_feedback": "...", "wrong_feedback": "..."}` — NOTE: `categories` must have 2 to 4 buckets. `items` may include distractor items that do NOT belong in any category. Only items that belong in a bucket should appear in `categories`. Distractor items should only be in `items`. Keep any existing distractors as-is.
**sequence**: `{"instruction": "...", "items": [{"id": "1", "text": "...", "position": 1}], "hint": "", "correct_feedback": "...", "wrong_feedback": "..."}`
**word_builder**: `{"instruction": "...", "letters": ["A","B"], "word": "AB", "hint": "", "correct_feedback": "...", "wrong_feedback": "..."}`
**slider**: `{"question": "...", "min": 1, "max": 10, "default": 5, "labels": [{"1": "..."}, {"10": "..."}], "correct_feedback": {"low": "...", "mid": "...", "high": "...", "default": "..."}}`
**poll**: `{"text": "...", "options": [{"id": "1", "text": "..."}], "correct_feedback": "..."}`
**reflection**: `{"prompt": "...", "correct_feedback": "..."}`
**affirmation**: `{"text": "...", "instruction": "...", "correct_feedback": "..."}`
**power_move**: `{"options": [{"id": "1", "name": "...", "description": "...", "icon": "⚡"}], "correct_feedback": {"<id>": "..."}}`
**tap_targets**: `{"text": "...", "options": [{"id": "1", "text": "...", "is_correct": bool}], "correct_feedback": "...", "wrong_feedback": {"<id>": "..."}}`
**quiz**: `{"text": "...", "options": [{"id": "0", "text": "A"}, {"id": "1", "text": "B"}], "answer": "0", "correct_feedback": "..."}`