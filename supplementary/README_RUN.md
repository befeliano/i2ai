# How to run the course selector on your own computer

## Requirements
- Python 3.9 or newer (tested with 3.9.6 on macOS). No other system software.
- Internet access: the timetable page is fetched live on every run.

## Setup (once)
Get the project folder (unzip the submission, or clone the repository), then open a terminal in its root:
the folder that contains `supplementary/`.
```
python3 -m venv .venv                # Windows: py -m venv .venv
source .venv/bin/activate            # Windows cmd: .venv\Scripts\activate  PowerShell: .venv\Scripts\Activate.ps1
pip install -r supplementary/requirements.txt
```
After activation `python` is the venv's Python. A "new pip version available" warning is harmless.
In a new terminal, activate again before running.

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

To see the effect of a different objective, run the demo student (who wants 152114012) twice:
```
python -m module.cli --profile examples/profile_objective_demo.json
python -m module.cli --profile examples/profile_objective_demo.json --objective prefs,ects,compact
```
The first run keeps 152114023 (more ECTS); the second places the wanted 152114012 instead (`prefs=1`).
`profile_example.json` has no wanted courses, so both orders give the same selection for it.

## The profile file
`examples/profile_example.json`: a 2nd-year student on the 2024 curriculum with GPA 2.75 who retakes
Calculus II (152112017), is not available on Friday afternoon, avoids one instructor (case-insensitive
substring; the example uses a placeholder name) and wants one non-technical elective.
`year` is required (1-4, "YL", "Dk"). `curriculum` is optional: "2024" (default) or "2021".
`gpa` is optional: a number from 0.00 to 4.00, or null. The ECTS load cap is 30, or 45 when gpa >= 3.00;
no gpa means 30. The applied cap is printed in the header line. Codes in `exclude` that are not on the
page give a stderr note and the run continues (a passed course may not be offered this term).
Days are `Mon`..`Fri`, times `HH:MM` (24 h). Elective group names match the page's group names; case and
Turkish dotted letters do not matter.

## Errors (one line on stderr, non-zero exit)
| Exit | When |
|---|---|
| 2 | bad option, unreadable profile, wrong field/type/day/time, unknown course code or elective group |
| 3 | timetable page unreachable or not a timetable |
| 4 | no valid selection for this profile |
| 1 | internal error (rerun with `--debug`) |

## Sample output
See `supplementary/handoffs/a-cli.md` (Evidence, Fresh install test) for a full run on the live page.
