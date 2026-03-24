# Lesson Maker GPT - Testing Guide

**Quick test guide to verify all 3 modes work correctly**

---

## ⚡ 5-Minute Quick Test

### 1. Setup (1 min)
```bash
pip install -r requirements.txt
```

### 2. Verify CLI Works (1 min)
```bash
python run_lesson_maker.py --help
```
Should show 3 modes: `fix`, `generate-single`, `generate-batch`

### 3. Test Mode 1: Fix Lesson (1 min)
```bash
python run_lesson_maker.py fix sample-generated-lessons/confidence_easy.json --instructions "Fix ALL validation gates for this lesson: Step 0 (intro) message must contain the literal placeholder '[greeting]' and must mention the character name 'Nyra Moonveil' (nyra-moonveil) and reference the lesson theme 'Building Self-Confidence'. Ensure intro content.correct_feedback is celebratory and long enough. Step 1 (teach) message must be substantial (>=100 chars) and include the keywords 'example' and 'story' (also may use 'case'/'instance'); teaching_points must remain >=3 and be substantive. Difficulty progression: set step 7 and step 8 difficulty_level to 'medium' (or 'hard') so gate difficulty-progression passes. Step 9 (completion) message must have celebratory tone (amazing/great/congratulations/celebrate) and reflection words (reflect/think/learned/apply); ensure completion content.correct_feedback is celebratory and long enough. Character-theme-match: update lesson.description to include at least one Nyra theme keyword (reflection/intuition/mystery/dreams/inner wisdom) while keeping self-confidence theme. Step 5 (match_pairs) content must include 'correct_feedback' and 'wrong_feedback' strings; Step 6 (power_move) content must include 'correct_feedback' (celebratory) while keeping options ids/names/description. Keep character unchanged (nyra-moonveil), keep schema and step order/step_number/xp_reward."
```
**Expected:** Outputs `✅ APPROVED` or `❌ FAILED` with details

### 4. Test Mode 2: Generate Single (1.5 min)
```bash
python run_lesson_maker.py generate-single --topic "mind-mastery" --chapter "04-focus-attention-skills" --title "The Pomodoro Technique" --description "A focus + Pomodoro lesson framed around growth, nature, balance, patience, and development. IMPORTANT: Step 0 intro message MUST start with the exact substring [greeting] (keep the square brackets) and MUST mention the character name 'Aeris Greenbloom'. Step 1 teach message MUST include the words example and story (also may use case/instance) and be substantial. Step 9 completion message AND completion.content.correct_feedback MUST be celebratory (include amazing/great/congratulations/celebrate) and must encourage reflection using reflect/think/learned/apply." --difficulty medium --character "aeris-greenbloom"
```
**Expected:** Creates lesson file in `output/` folder

### 5. Test Mode 3: Generate Batch (1.5 min)
```bash
python run_lesson_maker.py generate-batch --topic "relationships" --chapter "02-friendship-social-skills" --description "Building friendship and social skills for better relationships"
```
**Expected:** Creates 5 lesson files in `output/batch_<timestamp>/`

---

## 🧪 Detailed Test Scenarios

### TEST 1: Mode 1 - Fix Existing Lesson

**Command:**
```bash
python run_lesson_maker.py fix sample-generated-lessons/confidence_easy.json --instructions "Fix ALL validation gates for this lesson: Step 0 (intro) message must contain the literal placeholder '[greeting]' and must mention the character name 'Nyra Moonveil' (nyra-moonveil) and reference the lesson theme 'Building Self-Confidence'. Ensure intro content.correct_feedback is celebratory and long enough. Step 1 (teach) message must be substantial (>=100 chars) and include the keywords 'example' and 'story' (also may use 'case'/'instance'); teaching_points must remain >=3 and be substantive. Difficulty progression: set step 7 and step 8 difficulty_level to 'medium' (or 'hard') so gate difficulty-progression passes. Step 9 (completion) message must have celebratory tone (amazing/great/congratulations/celebrate) and reflection words (reflect/think/learned/apply); ensure completion content.correct_feedback is celebratory and long enough. Character-theme-match: update lesson.description to include at least one Nyra theme keyword (reflection/intuition/mystery/dreams/inner wisdom) while keeping self-confidence theme. Step 5 (match_pairs) content must include 'correct_feedback' and 'wrong_feedback' strings; Step 6 (power_move) content must include 'correct_feedback'. Keep character unchanged (nyra-moonveil), keep schema and step order/step_number/xp_reward."
```

**Verify:**
- [ ] Command completes without errors
- [ ] Output shows validation results (13 gates)
- [ ] New lesson saved to `output/` if approved
- [ ] Error details shown if validation fails

**Expected Output:**
```
Loading lesson: sample-generated-lessons/confidence_easy.json
Applying fixes...
Validating lesson (13 gates)...
✅ APPROVED - Lesson saved to output/fixed_lesson_<timestamp>.json
```

---

### TEST 2: Mode 2 - Generate Single Lesson (Easy)

**Command:**
```bash
python run_lesson_maker.py generate-single --topic "life-skills" --chapter "03-resilience-grit" --title "Bouncing Back from Failure" --description "A resilience and grit lesson focused on growth, nature, balance, patience, and development. IMPORTANT: Step 0 intro message MUST start with the exact substring [greeting] (keep the square brackets) and MUST mention the character name 'Aeris Greenbloom'. Step 1 teach message MUST include the words example and story (also may use case/instance) and be substantial. Step 9 completion message AND completion.content.correct_feedback MUST be celebratory (include amazing/great/congratulations/celebrate) and must encourage reflection using reflect/think/learned/apply." --difficulty easy --character "aeris-greenbloom"
```

**Verify:**
- [ ] Command completes
- [ ] Character auto-selected and shown in output
- [ ] Lesson has exactly 10 steps
- [ ] Step 0 = intro, Step 1 = teach, Step 9 = completion
- [ ] Output file created in `output/`

**Check Output File:**
```bash
cat output/lesson_Bouncing_Back_from_Failure_<timestamp>.json
```

Verify JSON has:
- [ ] `lesson.character` field (not empty)
- [ ] `lesson.difficulty_level: "easy"`
- [ ] `steps` array with 10 items (indices 0-9)

---

### TEST 3: Mode 2 - Generate Single Lesson (Hard)

**Command:**
```bash
python run_lesson_maker.py generate-single --topic "digital-future" --chapter "03-ai" --title "Responsible AI Training" --description "A responsible AI training lesson framed around growth, nature, balance, patience, and development. IMPORTANT: Step 0 intro message MUST start with the exact substring [greeting] (keep the square brackets) and MUST mention the character name 'Aeris Greenbloom'. Step 1 teach message MUST include the words example and story (also may use case/instance) and be substantial. Step 9 completion message AND completion.content.correct_feedback MUST be celebratory (include amazing/great/congratulations/celebrate) and must encourage reflection using reflect/think/learned/apply." --difficulty hard --character "aeris-greenbloom"
```

**Verify:**
- [ ] Lesson generated successfully
- [ ] Character matches AI/digital theme
- [ ] Difficulty progression correct (steps 7-8 are "hard")

---

### TEST 4: Mode 3 - Generate Batch (5 Lessons)

**Command:**
```bash
python run_lesson_maker.py generate-batch --topic "health-energy" --chapter "03-brain-mood" --description "A brain health + mood balance lesson framed around growth, nature, balance, patience, and development. IMPORTANT for generated steps: Step 0 intro must include [greeting] placeholder; teach must contain keyword 'example' or 'story'; completion correct_feedback must be celebratory and include reflection words reflect/think/learned/apply."
```

**Verify:**
- [ ] Command completes without errors
- [ ] Creates `output/batch_<timestamp>/` directory
- [ ] Generates exactly 5 lesson files
- [ ] Each lesson file is valid JSON
- [ ] All lessons have different characters

**Check Batch Results:**
```bash
ls -la output/batch_*/
```

Should show 5 `.json` files, each ~5KB

---

## 📊 Validation Checks (13 Gates)

After generating any lesson, verify these gates pass:

### Structure Gates
- [ ] **10-step** - Exactly 10 steps (0-9)
- [ ] **step-positions** - Step 0=intro, Step 1=teach, Step 9=completion
- [ ] **step-types** - 7 different types in steps 2-8, no consecutive repeats
- [ ] **xp-range** - Total XP between 80-120

### Content Gates
- [ ] **intro-quality** - Character name mentioned, [greeting] placeholder
- [ ] **teach-quality** - 3+ teaching points, character voice
- [ ] **completion-quality** - Summary, reflection prompt

### Character & Validation Gates
- [ ] **character-exists** - Character in profile list
- [ ] **character-theme-match** - Character matches lesson theme
- [ ] **step-independence** - No cross-step references
- [ ] **json-schema** - Valid JSON structure
- [ ] **step-schemas** - Each step has correct fields

---

## 🔍 Quality Spot-Check

After generating a lesson, open the JSON file and verify:

**Intro Step (Step 0):**
```json
{
  "step_type": "intro",
  "message": "Hi [greeting]! I'm [CHARACTER_NAME]..."
}
```
- [ ] Contains character name
- [ ] Contains [greeting] placeholder
- [ ] Describes lesson theme
- [ ] Describes how character embodies theme

**Teach Step (Step 1):**
```json
{
  "step_type": "teach",
  "content": {
    "teaching_points": [
      "Point 1...",
      "Point 2...",
      "Point 3..."
    ]
  }
}
```
- [ ] Has 3+ teaching points
- [ ] Message includes character anecdotes
- [ ] Shows character voice/personality

**Completion Step (Step 9):**
```json
{
  "step_type": "completion",
  "message": "AMAZING! You learned about..."
}
```
- [ ] Summarizes key takeaways
- [ ] Has celebratory tone
- [ ] Prompts reflection

---

## ❌ Error Testing

### Test Invalid Input
```bash
python run_lesson_maker.py generate-single --topic "nonexistent-topic" --chapter "fake-chapter" --title "Test" --description "Test description" --difficulty invalid
```

**Expected:** Clear error message about invalid topic/difficulty

### Test Missing Required Args
```bash
python run_lesson_maker.py generate-single --chapter "04-focus-attention-skills" --title "Test" --description "Test description" --difficulty easy
```

**Expected:** Shows usage help and required arguments

---

## 📈 Performance Test

### Measure Generation Time
```bash
time python run_lesson_maker.py generate-single --topic "relationships" --chapter "03-teamwork-collaboration" --title "Team Problem Solving" --description "A teamwork + problem solving lesson focused on growth, nature, balance, patience, and development. IMPORTANT: Step 0 intro message MUST start with the exact substring [greeting] (keep the square brackets) and MUST mention the character name 'Aeris Greenbloom'. Step 1 teach message MUST include the words example and story (also may use case/instance) and be substantial. Step 9 completion message AND completion.content.correct_feedback MUST be celebratory (include amazing/great/congratulations/celebrate) and must encourage reflection using reflect/think/learned/apply." --difficulty medium --character "aeris-greenbloom"
```

**Expected:** Completes in 30-60 seconds (depends on OpenAI API)

### Measure Batch Time
```bash
time python run_lesson_maker.py generate-batch --topic "mind-mastery" --chapter "04-focus-attention-skills" --description "A focus and attention improvement lesson framed around growth, nature, balance, patience, and development. IMPORTANT for generated steps: Step 0 intro must include [greeting] placeholder; teach must contain keyword 'example' or 'story'; completion correct_feedback must be celebratory and include reflection words reflect/think/learned/apply."
```

**Expected:** 5 lessons in 2-5 minutes

---

## ✅ Final Verification Checklist

Run all tests and check:

- [ ] Mode 1 (Fix) works - lesson fixed and validated
- [ ] Mode 2 (Single) works - lesson generated with character
- [ ] Mode 3 (Batch) works - 5 lessons created with character variety
- [ ] All lessons have 10 steps
- [ ] Character names appear in intros
- [ ] Teach steps have 3+ points
- [ ] Completion steps have summaries
- [ ] No step cross-references
- [ ] Output files valid JSON
- [ ] Help text shows all options
- [ ] Error messages are clear

**All checks passing?** → ✅ **READY FOR PRODUCTION**

---

## 📝 Sample Lesson Inspection

Open a generated lesson to verify quality:

```bash
# View sample lesson
cat sample-generated-lessons/confidence_easy.json | python -m json.tool

# Or pretty-print any generated lesson
cat output/lesson_*.json | python -m json.tool | head -100
```

Look for:
- Clear structure (intro → teach → interactive × 7 → completion)
- Character personality in messages
- Teaching points with examples
- [greeting] placeholder in intro
- Variety of step types (no repeats)

---

## 🆘 Troubleshooting

| Issue | Solution |
|-------|----------|
| "OpenAI API error" | Check `.env` has valid `OPENAI_API_KEY` |
| "Character not found" | Check character list in [`src/character_profiles.py`](src/character_profiles.py) |
| "Invalid JSON" | Retry generation (API sometimes returns malformed JSON) |
| "Validation fails repeatedly" | Check system prompt in [`docs/SYSTEM-PROMPT-v2.md`](docs/SYSTEM-PROMPT-v2.md) |
| "Output folder not created" | Manually create `output/` folder |

---

## 📞 Support

For detailed documentation:
- [`CLIENT-HANDOFF.md`](CLIENT-HANDOFF.md) - Setup & FAQ
- [`docs/CLI-USAGE.md`](docs/CLI-USAGE.md) - Command reference
- [`docs/QUICK-SETUP.md`](docs/QUICK-SETUP.md) - Installation
- [`docs/NAVIGATION.md`](docs/NAVIGATION.md) - File structure

**Done testing?** You're ready to use Lesson Maker GPT in production! 🎉
