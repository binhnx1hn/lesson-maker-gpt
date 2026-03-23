# Lesson Maker GPT v1.0 — Testing & Verification Guide

**For:** Client Testing & Quality Assurance  
**Date:** 2026-03-22  
**Version:** v1.0

Run tests from the **`lesson-maker-gpt`** project root unless noted otherwise.

---

## 🎯 Quick Testing (5 Minutes)

### Test 1: Verify Installation

```bash
# Check Python version (need 3.11+)
python --version

# Install dependencies
pip install -r requirements.txt

# Verify installation succeeded
python -c "import openai; print('✅ OpenAI library installed')"
```

**Expected output:**
```
Python 3.11.x or higher
✅ OpenAI library installed
```

---

### Test 2: Verify API Key Setup

```bash
# Create .env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# (Instructions in .env.example file)

# Verify API key is readable
cat .env | grep OPENAI_API_KEY
```

**Expected output:**
```
OPENAI_API_KEY=sk-proj-your-actual-key-here
```

---

### Test 3: Generate Your First Lesson (2 Minutes)

```bash
python lesson_maker.py generate-single \
    --topic "mind-mastery/confidence" \
    --title "Building Confidence" \
    --difficulty easy \
    --output output/building-confidence.json
```

**Expected output:**
```
🎯 Generating lesson: Test Lesson
📝 Topic: test/basic
🤖 Using GPT-4o...
✅ Lesson generated successfully!

{
  "lesson": {
    "title": "Building Confidence",
    ...
  },
  "steps": [...]
}
```

---

### Test 4: Validate the Generated Lesson

```bash
# Validate the output
python validate.py output/building-confidence.json
```

**Expected output:**
```
✅ VALIDATION REPORT
Status: PASS
Processing Time: 1.23s

✅ Schema: PASS
✅ Step Sequence: PASS
✅ XP Total: PASS (105/120 valid)
✅ Character: PASS (zappico valid)
✅ Step Types: PASS (no duplicates)
✅ Messages: PASS (all present)
✅ Difficulty: PASS (easy valid)
```

---

## 🧪 Run Full Test Suite

### Test 5: Generate 3 Sample Lessons

```bash
# Run the test script (generates 3 different lessons)
python test_lesson_generation.py
```

**Expected output:**
```
🧪 Test: Lesson Generation
═══════════════════════════════════════

Test 1: Easy Lesson (Confidence)
  Topic: mind-mastery/confidence
  Output: test_lesson_1_easy.json
  ✅ Generated successfully
  ✅ Validation PASSED

Test 2: Medium Lesson (Goals)
  Topic: life-skills/goals
  Output: test_lesson_2_medium.json
  ✅ Generated successfully
  ✅ Validation PASSED

Test 3: Hard Lesson (Digital)
  Topic: digital-future/citizenship
  Output: test_lesson_3_hard.json
  ✅ Generated successfully
  ✅ Validation PASSED

═══════════════════════════════════════
✅ All 3 tests PASSED
```

---

## 📊 Verify Generated Lesson Structure

### Test 6: Check Lesson JSON Structure

```bash
# Review your generated lesson
cat output/building-confidence.json | python -m json.tool

# Check specific fields
python -c "import json; \
    lesson = json.load(open('output/building-confidence.json')); \
    print(f\"Title: {lesson['lesson']['title']}\"); \
    print(f\"Steps: {len(lesson['steps'])}\"); \
    print(f\"XP Total: {lesson['lesson']['xp_reward']}\"); \
    print(f\"Character: {lesson['lesson']['character']}\")"
```

**Expected output:**
```
Title: Building Confidence
Steps: 10
XP Total: 105
Character: zappico
```

---

## ✅ Validation Checklist

After each test, verify:

- [ ] **Lesson has 10 steps**
  ```bash
  python -c "import json; lesson = json.load(open('output/building-confidence.json')); print(f'Steps: {len(lesson[\"steps\"])}')"
  ```

- [ ] **Step 0 is intro with XP=0**
  ```bash
  python -c "import json; lesson = json.load(open('output/building-confidence.json')); s0 = lesson['steps'][0]; print(f'Step 0 type: {s0[\"step_type\"]}, XP: {s0[\"xp_reward\"]}')"
  ```

- [ ] **Step 9 is completion with XP=0**
  ```bash
  python -c "import json; lesson = json.load(open('output/building-confidence.json')); s9 = lesson['steps'][9]; print(f'Step 9 type: {s9[\"step_type\"]}, XP: {s9[\"xp_reward\"]}')"
  ```

- [ ] **All steps have message field**
  ```bash
  python -c "import json; lesson = json.load(open('output/building-confidence.json')); msgs = [s.get('message') for s in lesson['steps']]; print(f'All have messages: {all(msgs)}')"
  ```

- [ ] **XP total between 80-120**
  ```bash
  python -c "import json; lesson = json.load(open('output/building-confidence.json')); xp = lesson['lesson']['xp_reward']; print(f'XP: {xp}, Valid: {80 <= xp <= 120}')"
  ```

- [ ] **No duplicate step types in steps 1-8**
  ```bash
  python -c "import json; lesson = json.load(open('output/building-confidence.json')); types = [s['step_type'] for s in lesson['steps'][1:9]]; print(f'Types: {types}'); print(f'Unique: {len(types) == len(set(types))}')"
  ```

---

## 🔍 Troubleshooting Tests

### If API key is invalid:
```bash
# Re-create .env file
rm .env
cp .env.example .env
# Edit .env again with correct key
```

### If Python version is wrong:
```bash
# Check version
python --version
# Install Python 3.11+ from python.org
```

### If dependencies fail to install:
```bash
# Try updating pip first
python -m pip install --upgrade pip
# Then reinstall
pip install -r requirements.txt
```

### If validation fails:
```bash
# Check file exists (use your --output path)
ls -la output/building-confidence.json

# View validation details
python validate.py output/building-confidence.json --verbose

# Check for errors
python validate.py output/building-confidence.json 2>&1 | grep -i error
```

---

## 📈 Performance Benchmarks

| Operation | Expected Time | Your Time |
|-----------|---|---|
| Install dependencies | ~30 sec | _____ |
| Generate 1 lesson | ~15-20 sec | _____ |
| Validate 1 lesson | <2 sec | _____ |
| **Total per lesson** | **~20-25 sec** | _____ |

---

## 🎓 Test Scenarios

### Scenario 1: Easy Lesson (5 minutes)
```bash
python lesson_maker.py generate-single \
    --topic "mind-mastery/confidence" \
    --title "Building Confidence" \
    --difficulty easy \
    --output output/building-confidence-easy.json && \
python validate.py output/building-confidence-easy.json
```

### Scenario 2: Medium Lesson with Character (5 minutes)
```bash
python lesson_maker.py generate-single \
    --topic "life-skills/goals" \
    --title "Setting SMART Goals" \
    --difficulty medium \
    --character gearfell \
    --output output/setting-smart-goals.json && \
python validate.py output/setting-smart-goals.json
```

### Scenario 3: Hard Lesson with Description (5 minutes)
```bash
python lesson_maker.py generate-single \
    --topic "digital-future/digital-citizenship" \
    --title "Digital Citizenship" \
    --description "Learn to be safe, responsible, and respectful online" \
    --difficulty hard \
    --output output/digital-citizenship.json && \
python validate.py output/digital-citizenship.json
```

### Scenario 4: Batch Test (3 lessons, 2 minutes)
```bash
python test_lesson_generation.py
```

---

## ✨ Sample Lessons for Reference

Three reference lessons are included in `sample-generated-lessons/`:

1. **confidence_easy.json** — Easy lesson about building confidence
2. **goals_medium.json** — Medium lesson about goal-setting
3. **digital_hard.json** — Hard lesson about digital citizenship

Use these to:
- Compare your generated lessons
- Understand expected output format
- Verify validation rules
- Check quality standards

**View a sample:**
```bash
cat sample-generated-lessons/confidence_easy.json | python -m json.tool | head -100
```

---

## 📋 Pre-Delivery Checklist

Before sending generated lessons to production:

- [ ] Test 1: Installation ✅
- [ ] Test 2: API key setup ✅
- [ ] Test 3: First lesson generation ✅
- [ ] Test 4: Validation passes ✅
- [ ] Test 5: 3-lesson batch test passes ✅
- [ ] Test 6: Lesson structure verified ✅
- [ ] Spot-checked 3+ lessons manually ✅
- [ ] All XP values between 80-120 ✅
- [ ] All step types from allowed list ✅
- [ ] All characters from 30-char list ✅
- [ ] Content quality acceptable ✅
- [ ] No validation errors ✅

---

## 🚀 Next Steps

After testing:

1. **Generate more lessons** — Test with your own curriculum topics
2. **Review quality** — Are the lessons appropriate for your students?
3. **Validate structure** — Does JSON match your database schema?
4. **Send feedback** — Any adjustments to prompts or content?
5. **Bulk generation** — Ready to generate hundreds of lessons?

---

## 💡 Tips for Success

✅ **Always validate** — Run `validate.py` on every lesson  
✅ **Start simple** — Use easy difficulty first  
✅ **Test with your topics** — Use your actual curriculum  
✅ **Review output carefully** — Check content quality  
✅ **Keep samples** — Save reference lessons for comparison  

---

**Ready to test?** Start with Test 1 above! 🎯

