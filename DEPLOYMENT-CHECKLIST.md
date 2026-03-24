# Deployment Checklist

## Pre-Deployment (Do Before Release)

- [x] All tests passing (25/25)
- [x] QC audit passed
- [x] Reviewer approved
- [x] Documentation complete
- [x] Sample lessons verified
- [x] No critical issues

## Client Setup (Client Does)

- [ ] Clone repository
- [ ] Install Python 3.9+
- [ ] Run: `pip install -r requirements.txt`
- [ ] Create `.env` file with OpenAI API key
- [ ] Test: `python run_lesson_maker.py --help`
- [ ] Generate sample lesson to verify setup

## Verification Steps (Client Should Do)

- [ ] Run fix mode: `python run_lesson_maker.py fix sample-generated-lessons/confidence_easy.json --instructions "Fix intro/teach/completion quality issues and preserve schema"`
- [ ] Run single mode: `python run_lesson_maker.py generate-single --topic "mind-mastery" --chapter "04-focus-attention-skills" --title "Test Lesson" --description "A focused lesson with examples and celebratory completion." --difficulty easy --character "aeris-greenbloom"`
- [ ] Run batch mode: `python run_lesson_maker.py generate-batch --topic "relationships" --chapter "02-friendship-social-skills" --description "Building friendship and social skills for better relationships."`
- [ ] Verify output files created in `output/`
- [ ] Spot-check generated lesson for quality

## Post-Deployment Monitoring

- [ ] Monitor API usage (OpenAI costs)
- [ ] Track lesson generation success rate
- [ ] Gather user feedback on lesson quality
- [ ] Plan Phase 2 enhancements based on feedback

## Rollback Plan (If Needed)

If critical issue found:
1. Revert to previous version: `git checkout v0.x`
2. Deploy previous version
3. Report issue for investigation
4. Create fix release (v1.0.1)
