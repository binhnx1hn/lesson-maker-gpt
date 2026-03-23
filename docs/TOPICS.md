# Curriculum folder: `topics/`

This directory is the **hard-copy curriculum library** the client ships alongside the tool. It mirrors how lessons are organised on disk (by curriculum → locale → unit → lesson files). Use it to **align `--topic`, titles, and descriptions** with existing content — not as direct input to `lesson_maker.py` (the CLI does not read this folder automatically).

---

## Path pattern

```
topics/{curriculum}/{locale}/{unit-folder}/lessons/{order}-{lesson-slug}.json
```

| Segment | Meaning | Examples |
|--------|---------|----------|
| `curriculum` | Top-level subject / product line | `mind-mastery`, `uk-year_7-science-lab`, `digital-future` |
| `locale` | Language / locale code | `en` |
| `unit-folder` | Ordered unit (often `NN-unit-slug`) | `01-mindset-confidence`, `20-space-physics` |
| `lessons/*.json` | One file per published lesson | `01-growth-mindset.json` |

**Examples of real paths:**

- `topics/mind-mastery/en/01-mindset-confidence/lessons/01-growth-mindset.json`
- `topics/uk-year_7-science-lab/en/20-space-physics/lessons/01-weight-and-gravitational-field-strength.json`

---

## Mapping to `--topic` (recommended)

Pass a **logical topic path** that matches the folder structure **without** `topics/`, **`lessons/`**, or the filename — so the model and your own records stay consistent with the corpus:

```bash
# Mirrors: topics/mind-mastery/en/01-mindset-confidence/lessons/...
python lesson_maker.py \
  --topic "mind-mastery/en/01-mindset-confidence" \
  --title "Your New Lesson Title" \
  --description "Learning outcomes and tone — see similar JSON under this unit." \
  --order 10 \
  --output output/new-lesson.json \
  --validate
```

Shorter topic aliases (e.g. `mind-mastery/confidence`) match the quick-start guides; save JSON under **`output/`** (e.g. `output/building-confidence.json`) and run `python validate.py` on that path. Any short path is valid **free text** for MVP, but **matching full `topics/` paths** (as above) makes handoff and dedup context clearer.

Use **`--order`** for the next sequence number within the unit (existing files often use `01`, `02`, … in the filename).

Put **learning outcomes**, vocabulary, or pedagogy notes in **`--description`** (and optionally repeat the unit path in natural language) — structured “learning outcomes” fields are not separate CLI flags in v1.

---

## Legacy vs Lesson Maker contract

Files under `topics/` are **production exports** and may predate the current generator rules. Many validate cleanly; some may have **step counts other than 10** or older shapes. The **contract for new output** is always in `requirement_client.md`:

- Exactly **10** steps: intro (0) + **8** distinct interactive types + completion (9)
- **19** client step types; **no video** generation
- Full rules enforced by `python validate.py` on **new** JSON from `lesson_maker.py`

So: **`topics/` = reference + continuity**; **`validate.py` on new files = strict gate** before import.

---

## Related files

| File | Role |
|------|------|
| `lessons-index.json` | Flat index used for **deduplication** vs existing lessons (~1.6k) when you run `validate.py` |
| `requirement_client.md` | Source of truth for characters, types, step content shapes |
| `STEP-TYPES-REFERENCE.md` | Per-type JSON examples |

---

## See also

- [`README.md`](./README.md) — CLI and validation
- [`GENERATION-GUIDE.md`](./GENERATION-GUIDE.md) — parameters and examples
- [`AUDIT-REQUIREMENTS-CHECK.md`](./AUDIT-REQUIREMENTS-CHECK.md) — requirement checklist
