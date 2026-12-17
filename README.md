# Nonfiction skills: extract-view and structure-nonfiction

Two skills for Claude Code (and other agent harnesses that read `SKILL.md`) for writing nonfiction that
stays the author's own. The agent asks and arranges. The author thinks and writes.

- **`extract-view`** interviews a person on a subject, or works from their raw notes, and produces a
  View Brief: their positions in their exact words, each traceable to the turn where they said it. It
  questions without suggesting answers first, and challenges only after the person's own view is on
  record. It can then stitch an outline or draft from their words, leaving a marked gap wherever a link
  is missing, with no bridge written by the model.
- **`structure-nonfiction`** takes that brief, or an existing outline or draft, and works on the reader's
  path: which single question carries the piece, what is cut or parked, what order earns each step, and
  how each unit hands over to the next. Its review reads the text cold in an isolated subagent and
  reports at most five findings, each with one closed repair move. It never rewrites paragraphs or
  proposes transition sentences.

The problem both address: an articulate model offers a plausible synthesis early, the author starts
editing the model's framing, and agreement gets mistaken for authorship.

## Layout

| Path | What |
| --- | --- |
| `skills/extract-view/SKILL.md` | The sitting: intake, clean elicitation (ten rules), phase gate, stress test, View Brief, optional stitched outline, draft, talking points or work-side prompt. |
| `skills/extract-view/references/` | Probe table and shorthand decoding, questioning under confidentiality limits, record and View Brief formats, tag grammar, modules for longer projects, six failure cases. |
| `skills/extract-view/scripts/verify_view.py` | Optional checker for file-backed sessions: every quote in a brief or stitched draft must match a subject turn in the record; mere agreement with the interviewer's wording cannot source a position. Also writes a subject-only clean copy and a tag-free reading copy. Stdlib only. |
| `skills/structure-nonfiction/SKILL.md` | `plan` mode (brief to outline) and `review` mode (cold read, five structural tests, reconciliation with the brief, report). |
| `skills/structure-nonfiction/references/` | Outline and review templates, defect codes, the reading research behind the rules, nine regression cases. |
| `skills/structure-nonfiction/scripts/structure_check.py` | Optional mechanical views and linters: paragraph seams, no-lookahead slices for the cold read, walkthrough cues, outline and review checks, leaked editor text in a rewritten draft. Stdlib only. |

## Install

```powershell
git clone https://github.com/pvpanov/nonfiction-skills
Copy-Item -Recurse nonfiction-skills/skills/extract-view "$HOME/.claude/skills/extract-view"
Copy-Item -Recurse nonfiction-skills/skills/structure-nonfiction "$HOME/.claude/skills/structure-nonfiction"
```

Keep the two folders side by side: `structure-nonfiction` writes outlines that `verify_view.py` can check,
and its tests call that script by relative path. Then ask the agent to "interview me on my notes about X"
or "does this draft hang together?".

Tests:

```powershell
python -m unittest discover -s skills/extract-view/tests
python -m unittest discover -s skills/structure-nonfiction/tests
```

## Requirements and what is tied to the original setup

- Both scripts need only Python 3.10+. An ordinary sitting or review runs from `SKILL.md` alone, with no
  script call.
- `<skills>/` in the command examples stands for the folder that holds both skills.
- `extract-view` routes "help me study X first" to a separate tutor skill,
  [`learn`](https://github.com/pvpanov/learn-skill). Without it, ordinary reading does the same job.
- The cold read in `structure-nonfiction` assumes the harness can start a fresh subagent. Without one, the
  skill describes a weaker fallback and labels the report accordingly.
- All examples and test fixtures are synthetic.

## Status

`extract-view` has been used in real sittings. `structure-nonfiction` is newer and has so far been tested
only on its synthetic fixtures. Each skill was merged from three independent model designs.

## Licence

MIT, for the code and text in this repository.
