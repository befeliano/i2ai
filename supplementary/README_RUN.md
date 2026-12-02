# How to run the course selector on your own computer

## Requirements
- Python 3.9 or newer (tested with 3.9.6 on macOS). No other system software.
- Internet access: the timetable page is fetched live on every run.

## Setup (once)
From the repository root:
```
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r supplementary/requirements.txt
```

## Run
Run from the `supplementary/` folder:
```
cd supplementary
python -m module.cli --profile examples/profile_example.json
```
Options:
| Option | Meaning |
|---|---|
| `--profile FILE` | required; student profile JSON (fields in `contracts/CONTRACT.md` section 2) |
| `--url LINK` | timetable page; default is the 2026-27 spring page |
| `--objective ects,prefs,compact` | priority order (lexicographic); e.g. `prefs,ects,compact` |
| `--json` | print the selection JSON (contract section 3) instead of the table |
| `--out FILE` | also write the selection JSON to FILE |
| `--debug` | show a full traceback on an internal error |

To see the effect of a different objective, run the same student twice:
```
python -m module.cli --profile examples/profile_example.json
python -m module.cli --profile examples/profile_example.json --objective prefs,ects,compact
```

## The profile file
`examples/profile_example.json`: a 2nd-year student on the 2024 curriculum who retakes Calculus II
(152112017), is not available on Friday afternoon, avoids one instructor (case-insensitive substring) and
wants one non-technical elective. Days are `Mon`..`Fri`, times `HH:MM` (24 h). Elective group names
match the page's group names; case and Turkish dotted letters do not matter.

## Errors (one line on stderr, non-zero exit)
| Exit | When |
|---|---|
| 2 | bad option, unreadable profile, wrong field/type/day/time, unknown course code or elective group |
| 3 | timetable page unreachable or not a timetable |
| 4 | no valid selection for this profile |
| 1 | internal error (rerun with `--debug`) |

## Sample output
See `handoffs/a-cli.md` (Evidence) for a full run on the live page.
