# 🎯 Lesson Maker GPT - Cải Tiến Toàn Diện

**Ngày tạo:** 2026-03-23  
**Trạng thái:** Planning Phase  
**Mục tiêu:** Đáp ứng yêu cầu của client về chất lượng lesson, tổ chức code, và áp dụng Lesson Creation Rules

---

## 📊 Tóm Tắt Vấn Đề

### Client Feedback
1. **"This code is 100% AI generated without any review"** → Cần thêm logic custom, validation, character-theme matching
2. **"All files in one place. It's a mess"** → Folder structure lộn xộn, khó navigate
3. **"Output lessons didn't meet expectations"** → Cần áp dụng "Lesson Creation Rules.md" chi tiết
4. **"Tool should have 3 modes"** → Đã có (fix, generate-single, generate-batch) nhưng cần cải thiện

### Lesson Creation Rules - Yêu Cầu Mới
- ✅ Mỗi lesson **PHẢI có 10 steps** (intro + teach + 7 mixed + completion)
- ✅ **Intro step**: Brief overview của lesson's theme + character mention + cách character thể hiện theme
- ✅ **Teach step**: In-depth explanation + key concepts + character-related examples & anecdotes
- ✅ **Completion step**: Summary + encourage reflection
- ✅ **7 remaining steps**: Mixed types, logic flow, progressive difficulty
- ✅ **Character matching**: Character phải match với lesson theme
- ✅ **Step independence**: Mỗi step tự-contained, không phụ thuộc vào previous steps

---

## 🏗️ PHASE 1: Tổ Chức Lại Folder Structure

### Hiện Trạng (Messy)
```
lesson-maker-gpt/
├── .env, .env.example, .gitignore
├── lesson_maker.py
├── config.py
├── openai_client.py
├── validator.py, validators.py, validate.py
├── deduplication.py
├── system-prompt.md
├── README.md, QUICK-SETUP.md, GENERATION-GUIDE.md, ...
├── test_lesson_generation.py
├── TOPICS.md, STEP-TYPES-REFERENCE.md, etc.
├── requirements.txt, pyproject.toml, pytest.ini
├── Lesson Creation Rules.md
├── sample-generated-lessons/, tests/, topics/, output/
└── Còn rất nhiều markdown files khác
```

### Target Structure (Organized)
```
lesson-maker-gpt/
│
├── 📂 src/
│   ├── lesson_maker.py          [Main CLI entry point]
│   ├── config.py                [Configuration & constants]
│   ├── openai_client.py          [OpenAI API wrapper]
│   ├── validator.py             [Validation logic]
│   ├── validators.py            [Additional validators]
│   └── character_profiles.py    [NEW: Character metadata & theme matching]
│
├── 📂 docs/
│   ├── README.md                [Main guide]
│   ├── QUICK-SETUP.md
│   ├── GENERATION-GUIDE.md
│   ├── TESTING-GUIDE.md
│   ├── STEP-TYPES-REFERENCE.md
│   ├── TOPICS.md
│   ├── INSTRUCTIONS.md
│   ├── system-prompt.md
│   ├── LESSONS-RULES.md         [Lesson Creation Rules]
│   ├── CHARACTER-PROFILES.md    [NEW: Character descriptions]
│   └── ARCHITECTURE.md          [NEW: Code architecture & design decisions]
│
├── 📂 output/
│   └── [Generated lessons go here]
│
├── 📂 sample-generated-lessons/
│   └── [Examples of valid lessons]
│
├── 📂 tests/
│   ├── conftest.py
│   ├── test_lesson_maker.py
│   ├── test_validator.py        [NEW]
│   ├── test_character_profiles.py [NEW]
│   └── test-lesson-sample.json
│
├── 📂 topics/
│   └── [Curriculum reference]
│
├── 📄 .env
├── 📄 .env.example
├── 📄 .gitignore
├── 📄 requirements.txt
├── 📄 pyproject.toml
├── 📄 pytest.ini
│
└── 📄 CLI Entry Points (Root)
    └── [Scripts to run CLI from any location]
```

**Actions:**
- ✅ Move `lesson_maker.py`, `config.py`, `openai_client.py`, `validator.py` → `src/`
- ✅ Move docs to `docs/` folder
- ✅ Create `src/character_profiles.py` for character metadata
- ✅ Create `docs/CHARACTER-PROFILES.md` for human-readable character descriptions
- ✅ Create `docs/ARCHITECTURE.md` documenting design decisions
- ✅ Update imports in all files to reflect new paths
- ✅ Create `.gitignore` entries for `output/`, `__pycache__/`

---

## 🧠 PHASE 2: Create Character Profiles & Theme Matching

### Why?
Current code doesn't validate if character matches lesson theme. Client wants:
> "Each lesson must have a character associated with it... The character associated with a lesson must match the theme of the lesson."

### Implementation
Create `src/character_profiles.py`:
```python
CHARACTER_PROFILES = {
    "ironclad": {
        "name": "Ironclad",
        "themes": ["resilience", "strength", "perseverance", "courage"],
        "backstory": "...",
        "personality_traits": ["determined", "steadfast", "protective"],
        "speaking_style": "direct, inspiring, confidence-building"
    },
    "nyra-moonveil": {
        "name": "Nyra Moonveil",
        "themes": ["wisdom", "intuition", "mindfulness", "reflection", "growth"],
        "backstory": "...",
        "personality_traits": ["thoughtful", "wise", "calm"],
        "speaking_style": "poetic, reflective, encouraging"
    },
    # ... 28 more characters
}
```

Create validation function:
```python
def validate_character_theme_match(character: str, lesson_title: str, lesson_description: str) -> bool:
    """Check if character aligns with lesson theme using NLP/fuzzy matching"""
    # Use keyword extraction from title/description
    # Compare against CHARACTER_PROFILES[character]["themes"]
    # Return True if match found
```

**Actions:**
- ✅ Research & document all 30 characters (backstory, personality, themes)
- ✅ Create `CHARACTER_PROFILES` dict in `src/character_profiles.py`
- ✅ Implement `validate_character_theme_match()` function
- ✅ Add validation to lesson generation flow
- ✅ Create `docs/CHARACTER-PROFILES.md` as human reference

---

## 📝 PHASE 3: Update System Prompt & Lesson Generation Logic

### Current Issues
1. System prompt is too generic, doesn't fully enforce Lesson Creation Rules
2. No character-specific messaging in steps
3. Intro & teach steps not emphasized enough
4. No explicit guidance on step independence

### System Prompt Enhancements
Update `system-prompt.md` to include:

**1. Lesson Creation Rules Section**
```
## LESSON STRUCTURE (LESSON CREATION RULES - NEW)

### Step 0: Intro
MUST:
- Brief overview of lesson theme
- Mention character by name
- Explain how character embodies this theme
- Set student expectations
- Narrative wrapped in character's personality

Example:
"Hi [greeting]! I'm Ironclad, and today we're learning about **Resilience** — 
the power to bounce back when things get tough. I've faced many challenges 
in my life, and resilience is what helped me overcome them. By the end of 
this lesson, YOU will have the skills to handle setbacks with strength and 
determination. Ready? Let's go!"

### Step 1: Teach
MUST:
- In-depth explanation of theme
- 3-5 key concepts or strategies
- Examples and anecdotes from character's experiences
- Relate to student's real life
- Progressive complexity

### Steps 2-8: Mixed Interactive Types
MUST:
- Each step independent & self-contained
- No assumptions about previous steps
- Progress in difficulty: 2-3 easy, 4-6 easy/medium, 7-8 medium/hard
- Use character's personality in feedback messages
- Tie all examples back to lesson theme

### Step 9: Completion
MUST:
- Summarize 2-3 key takeaways
- Celebrate student achievement
- Encourage reflection on real-life application
- Character sends off message

Example:
"Wow! You've learned what resilience truly means. Remember: Challenges 
don't define you — how you respond to them does. I'm proud of you. Now 
go practice resilience in your own life!"
```

**2. Character-Specific Guidance**
```
## CHARACTER MATCHING & VOICE

When generating lessons, you MUST:
1. Verify character matches lesson theme (use CHARACTER_PROFILES reference)
2. Use character's speaking style consistently across ALL steps
3. Include character's personality traits in narrative
4. Reference character's backstory when relevant
5. Make feedback messages character-authentic

Example: If character is Nyra-Moonveil (wise, reflective):
- Use poetic language
- Encourage introspection
- Reference moon/stars/nature metaphors
- Calm, soothing tone

Example: If character is Zappico (energetic, creative):
- Use excited language
- Include bold/creative ideas
- Reference electricity/speed metaphors
- Enthusiastic, motivating tone
```

**3. Step Independence Rule**
```
## STEP INDEPENDENCE (CRITICAL)

Every step must be self-contained:
- Do NOT reference previous step's answer or content
- Do NOT assume student remembers step 2 when in step 5
- Each step has complete context
- Can be understood in isolation

WRONG: "Now that you know about X from the last step..."
RIGHT: "Remember how X helps with Y? Here's a challenge..."
```

**Actions:**
- ✅ Rewrite `system-prompt.md` with new sections
- ✅ Add CHARACTER_PROFILES reference to prompt
- ✅ Add explicit Step Independence guidance
- ✅ Add Step 0 (Intro) and Step 1 (Teach) emphasis
- ✅ Add character-voice consistency rules
- ✅ Save updated prompt to `docs/SYSTEM-PROMPT-v2.md`

---

## 🔍 PHASE 4: Enhanced Validation & Quality Checks

### New Validators to Add

**1. Character-Theme Validator**
```python
def validate_character_theme_match(lesson_json, character_profiles):
    """Ensure character matches lesson theme"""
    # Extract keywords from lesson title, description, teaching points
    # Check against CHARACTER_PROFILES[character]["themes"]
    # Return error if no match
```

**2. Step Independence Validator**
```python
def validate_step_independence(steps):
    """Ensure each step is self-contained"""
    # Check that step messages don't reference other steps
    # Verify no "previous answer" or "like in step X" references
    # Return errors if found
```

**3. Intro Step Quality Validator**
```python
def validate_intro_step(intro_step, character, lesson_title):
    """Validate intro step meets Lesson Creation Rules"""
    # Must mention character by name
    # Must describe theme
    # Must explain character's relevance
    # Must have character voice
    # Must set expectations
```

**4. Teach Step Quality Validator**
```python
def validate_teach_step(teach_step, lesson_theme):
    """Validate teach step has depth"""
    # Must have 3+ teaching points
    # Must include examples/anecdotes
    # Must relate to character if available
    # Check content length (not too short)
```

**5. Completion Step Validator**
```python
def validate_completion_step(completion_step, intro_step, lesson_title):
    """Validate completion step summarizes lesson"""
    # Should reference key points from intro
    # Should encourage reflection
    # Should be encouraging/celebratory
```

**6. Duplicate Detection (Enhanced)**
```python
def check_for_step_duplication(steps):
    """Ensure no repeated step types in steps 1-8"""
    # Extract step_types for steps 1-8
    # Verify all are unique
    # Return error if duplicates found
```

**Actions:**
- ✅ Create `src/validators_advanced.py` with new validator functions
- ✅ Integrate into validation flow in `validator.py`
- ✅ Add detailed error messages for each failure
- ✅ Update `docs/TESTING-GUIDE.md` with new validators
- ✅ Create test cases in `tests/test_validators_advanced.py`

---

## 🚀 PHASE 5: Improve Code Quality & Remove AI-Generated Boilerplate

### Current Issues
- Too much generic AI-generated code without custom logic
- Not enough defensive programming
- Limited error handling
- No custom algorithms (character matching, theme validation)

### Improvements

**1. Remove Generic Boilerplate**
- Audit each function in `openai_client.py`
- Remove unnecessary docstrings that are just AI filler
- Simplify overly complex functions
- Add meaningful comments where logic is non-obvious

**2. Add Custom Logic**
- Character-theme validation
- Step independence checks
- Intro/teach/completion quality validation
- Better XP distribution logic

**3. Better Error Handling**
- Specific exception types for different failure modes
- Retry logic for API failures with exponential backoff
- Validation error messages pointing to specific issues
- User-friendly error output

**4. Testing**
- Add unit tests for character matching
- Add integration tests for lesson generation
- Add fixtures for sample lessons
- Test error cases

**Actions:**
- ✅ Refactor `openai_client.py` for clarity & custom logic
- ✅ Add custom character matching function
- ✅ Improve error handling throughout
- ✅ Add comprehensive test suite
- ✅ Document custom logic in `docs/ARCHITECTURE.md`

---

## 📚 PHASE 6: Documentation & Client Handoff

### Documentation Updates

**1. Main README**
- Update to reflect new folder structure
- Add quick reference for 3 modes
- Link to character profiles
- Link to Lesson Creation Rules

**2. CHARACTER-PROFILES.md** (NEW)
- All 30 characters documented
- Themes for each character
- Sample backstories
- Speaking styles
- Example lessons that work well with each

**3. ARCHITECTURE.md** (NEW)
- Code structure explanation
- How character matching works
- Validation flow diagram
- API client flow
- Extension points for future features

**4. LESSONS-RULES.md** (NEW)
- Copy Lesson Creation Rules from client
- Add examples for each requirement
- Show before/after of lesson structure
- Link to CHARACTER-PROFILES.md

**5. Update SYSTEM-PROMPT.md**
- Add new sections from Phase 3
- Add character profiles reference
- Add step independence rules

**Actions:**
- ✅ Write/update all documentation files
- ✅ Create diagrams/flowcharts where helpful
- ✅ Add examples throughout
- ✅ Proofread and clarify

---

## ✅ Verification Checklist

Before handoff to client, verify:

### Code Organization
- [ ] All Python files moved to `src/`
- [ ] All docs in `docs/`
- [ ] `output/` is git-ignored
- [ ] Imports updated throughout
- [ ] CLI entry point still works from root

### Character Profiles
- [ ] All 30 characters documented
- [ ] Themes defined for each character
- [ ] Validation function works
- [ ] Tests pass

### System Prompt
- [ ] Lesson Creation Rules integrated
- [ ] Character voice guidance added
- [ ] Step independence rule emphasized
- [ ] Intro/teach/completion sections detailed
- [ ] Examples provided

### Validation
- [ ] New validators implemented
- [ ] All validation logic accessible
- [ ] Error messages are clear
- [ ] Tests comprehensive

### Lessons Generated
- [ ] Test lesson generation with new system prompt
- [ ] Verify intro step meets rules
- [ ] Verify teach step has depth
- [ ] Verify completion step summarizes
- [ ] Verify character voice consistent
- [ ] Verify steps are independent
- [ ] Verify character-theme match validated
- [ ] Validate using all validators

### Documentation
- [ ] README updated with new structure
- [ ] CHARACTER-PROFILES.md complete
- [ ] ARCHITECTURE.md explains design
- [ ] LESSONS-RULES.md clear and useful
- [ ] QUICK-SETUP.md still works
- [ ] All links functional

### Client Readiness
- [ ] No warnings or errors on setup
- [ ] All 3 modes (fix, generate-single, batch) work
- [ ] Output JSON valid and complete
- [ ] README points client to right files
- [ ] PROJECT organized and findable

---

## 📋 Implementation Order

1. **Phase 1** - Folder reorganization (foundation for everything)
2. **Phase 2** - Character profiles (needed for validation)
3. **Phase 3** - System prompt update (guides AI generation)
4. **Phase 4** - Advanced validation (catches quality issues)
5. **Phase 5** - Code quality improvements (removes AI boilerplate)
6. **Phase 6** - Documentation (helps client understand & use)

---

## 🎯 Success Criteria

✅ **Client will say "YES" when they see:**
1. Code is organized, not messy
2. Python files in `src/`, docs in `docs/`
3. Character profiles available & documented
4. Lesson Creation Rules explicitly implemented in system prompt
5. Validation catches issues before publishing
6. Generated lessons have character voice & depth
7. Intro/teach/completion steps properly formatted
8. Documentation is clear & navigable
9. All 3 modes work correctly
10. No more "100% AI generated" feeling — code has custom logic

---

**Next Step:** Proceed to implementation with Code mode

