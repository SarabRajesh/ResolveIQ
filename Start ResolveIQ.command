#!/bin/bash
cd -- "$(dirname -- "$0")" || exit 1
PY='./.venv-1/bin/python'
if [ ! -x "$PY" ]; then PY='./.venv/bin/python'; fi
fail() { printf '\n%s\n' "$1"; read -r -p 'Press Enter to close... ' unused; exit 1; }
[ -x "$PY" ] || fail 'Python virtual environment not found. Put this launcher in the ResolveIQ project folder.'
[ -f app.py ] && [ -f db.py ] || fail 'Move this launcher into the folder containing app.py and db.py.'
# Check the saved Keychain credential and original local MySQL server.
"$PY" -c 'import db; print("Database connected:", db.categories())' || fail 'Database check failed. Ensure original MySQL is running; run setup_db.py if the saved password is invalid.'
"$PY" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless false
result=$?
[ "$result" -eq 0 ] || fail 'Streamlit stopped with an error. If port 8501 is already in use, close the other ResolveIQ session.'
