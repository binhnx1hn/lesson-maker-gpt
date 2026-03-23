# Lesson Maker GPT v1.0 — Quick Setup Guide

**Time to first lesson: 5 minutes**

Open your terminal in the **`lesson-maker-gpt`** folder (repository root) for all commands below.

---

## Prerequisites

- Python 3.11 or higher
- OpenAI API key (you already have this)
- Git (to clone the repo)

---

## Step 1: Install

```bash
pip install -r requirements.txt
```

**Expected output:** No errors, all dependencies installed

---

## Step 2: Configure

```bash
# Copy the template
cp .env.example .env

# Edit .env and add your OpenAI API key
OPENAI_API_KEY=sk-proj-your-key-here
```

---

## Step 3: Generate Your First Lesson

```bash
python lesson_maker.py generate-single \
    --topic "mind-mastery/confidence" \
    --title "Building Confidence" \
    --difficulty medium \
    --output output/building-confidence.json
```

**Expected output:** `output/building-confidence.json` created with 10 steps

---

## Step 4: Review the Output

```bash
type output/building-confidence.json
```

You should see:
- ✅ 10 steps exactly
- ✅ Step 0 = intro, Step 9 = completion
- ✅ Steps 1-8 = eight distinct types from the **17 interactive** pool (19 client types = intro + completion + 17 interactive; **video** not generated)
- ✅ All steps have message field
- ✅ XP total between 80-120
- ✅ Character from 30-list

---

## Try Another Lesson

```bash
python lesson_maker.py generate-single \
    --topic "life-skills/financial-literacy" \
    --title "Understanding Money" \
    --difficulty easy \
    --output output/understanding-money.json
```

---

## Validation

To validate a lesson file (use the path you passed to `--output`):

```bash
python validate.py output/building-confidence.json
```

---

## Full Documentation

See: `GENERATION-GUIDE.md` for:
- All 19 client step types (see `STEP-TYPES-REFERENCE.md`)
- Advanced features
- Best practices
- Troubleshooting

---

## Common Questions

**Q: How long does it take to generate a lesson?**  
A: 10-30 seconds depending on content length

**Q: Can I use different topics?**  
A: Yes! Any topic works. Examples: "uk-year_7-maths", "digital-future/creator-vs-consumer", etc.

**Q: What if XP doesn't validate?**  
A: GPT estimates XP. You can manually adjust before importing to database.

**Q: How many lessons can I generate?**  
A: As many as you want! Each costs ~$0.01-0.05 per lesson (GPT-4o pricing)

---

## Next: Bulk Generation

Once you approve quality, contact us to:
1. Generate many lessons at once
2. Batch validation
3. Direct database import options

---

**Ready? Start with Step 1!**
