#!/bin/bash
cd -- "$(dirname -- "$0")" || exit 1
PY='./.venv-1/bin/python'
if [ ! -x "$PY" ]; then PY='./.venv/bin/python'; fi
if [ ! -x "$PY" ] || [ ! -f app.py ]; then echo 'Move this launcher into the ResolveIQ project folder.'; read -r; exit 1; fi
failed=0
printf '\n--- Python and ML unit tests ---\n'
"$PY" -m pytest -q || failed=1
printf '\n--- Read-only database checks ---\n'
"$PY" -c 'import db; cats=db.categories(); rows=db.tickets(); report=db.report(); assert {"Access","Hardware","Network","Software"}.issubset(cats); assert sum(int(r["total"]) for r in report)==len(rows); assert sum(int(r["resolved"]) for r in report)==sum(r["status"]=="Resolved" for r in rows); print("Categories:", cats); print("Tickets:",len(rows)); print("Report totals match ticket records.")' || failed=1
printf '\n--- ML evaluation on synthetic test data ---\n'
"$PY" classifier.py || failed=1
if [ "$failed" -eq 0 ]; then echo 'Automated checks passed. Complete the manual UI tests in TEST_GUIDE.md.'; else echo 'One or more checks failed; review the errors above.'; fi
read -r -p 'Press Enter to close... ' unused
exit "$failed"
