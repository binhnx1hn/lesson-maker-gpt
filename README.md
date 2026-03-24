# Lesson Maker GPT v1.0

**Automated lesson generation tool with AI-powered content creation and quality validation**

---

## 🚀 Quick Start (5 Minutes)

### 1. Install
```bash
pip install -r requirements.txt
```

### 2. Setup
Create `.env` file with your OpenAI API key:
```
OPENAI_API_KEY=sk-your-key-here
```

### 3. Test
```bash
python run_lesson_maker.py --help
```

### 4. Generate Your First Lesson
```bash
python run_lesson_maker.py generate-single --topic "mind-mastery" --chapter "04-focus-attention-skills" --title "The Pomodoro Technique" --description "A focus lesson that uses practical Pomodoro examples and a celebratory wrap-up." --difficulty medium --character "aeris-greenbloom"
```

Done! Check `output/` folder for your lesson.

---

## 📚 Full Documentation

| Document | Purpose |
|----------|---------|
| **[`CLIENT-HANDOFF.md`](CLIENT-HANDOFF.md)** | Setup guide, FAQ, troubleshooting |
| **[`TESTING-GUIDE.md`](TESTING-GUIDE.md)** | How to test all 3 modes (5-min quick test) |
| **[`docs/CLI-USAGE.md`](docs/CLI-USAGE.md)** | Complete command reference |
| **[`docs/QUICK-SETUP.md`](docs/QUICK-SETUP.md)** | Detailed installation |
| **[`docs/NAVIGATION.md`](docs/NAVIGATION.md)** | Project structure explained |
| **[`RELEASE-NOTES.md`](RELEASE-NOTES.md)** | What's included in v1.0 |

---

## 🎯 What It Does

**3 Modes:**
1. **Fix** - Improve existing lessons with AI
2. **Generate Single** - Create 1 lesson with quality validation
3. **Generate Batch** - Create 5 related lessons at once

**Features:**
- ✅ 13 automated quality gates
- ✅ 30 character profiles with theme matching
- ✅ 10-step lesson structure (enforced)
- ✅ Character-theme matching algorithm
- ✅ Batch generation with character variety

---

## 💡 Examples

### Generate Single Lesson
```bash
python run_lesson_maker.py generate-single --topic "relationships" --chapter "02-friendship-social-skills" --title "Making New Friends" --description "A friendship lesson with concrete examples, character voice, and clear completion reflection." --difficulty easy --character "aeris-greenbloom"
```

### Generate 5 Lessons (Batch)
```bash
python run_lesson_maker.py generate-batch --topic "health-energy" --chapter "03-brain-mood" --description "Brain and mood strategies with character-driven lesson ideas for kids."
```

### Fix Existing Lesson
```bash
python run_lesson_maker.py fix sample-generated-lessons/confidence_easy.json --instructions "Fix all validation gates: intro must include literal [greeting] and character name, teach must include example/story, completion feedback must be celebratory, and preserve schema."
```

---

## ✨ Quality Metrics

- **Tests:** 25/25 passing ✅
- **Lesson Quality:** 8.4/10 average ✅
- **All Client Complaints:** Resolved ✅
- **Production Ready:** YES ✅

---

## 📁 Project Structure

```
lesson-maker-gpt/
├── src/              # Python code (validators, lesson maker, CLI)
├── config/           # Configuration (constants, settings, paths)
├── docs/             # Documentation (guides, rules, prompts)
├── tests/            # Test suite (25 tests)
├── output/           # Generated lessons (created when you run)
├── topics/           # Pre-defined topics and chapters
├── sample-generated-lessons/  # Example lessons
├── _archive/         # Old/archived files (reference only)
└── run_lesson_maker.py  # Main CLI entry point
```

---

## 🆘 Need Help?

1. **Quick questions?** → [`CLIENT-HANDOFF.md`](CLIENT-HANDOFF.md) FAQ section
2. **Want to test?** → [`TESTING-GUIDE.md`](TESTING-GUIDE.md)
3. **All commands?** → [`docs/CLI-USAGE.md`](docs/CLI-USAGE.md)
4. **How to set up?** → [`docs/QUICK-SETUP.md`](docs/QUICK-SETUP.md)

---

**Start here:** [`CLIENT-HANDOFF.md`](CLIENT-HANDOFF.md)

Built with quality in mind. Ready for production. 🎉
