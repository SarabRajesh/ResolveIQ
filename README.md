# ResolveIQ

A small IT service desk prototype built with Python, MySQL, Streamlit and scikit-learn. Employees can submit a complaint, review a suggested category and track ticket status. The queue records status changes, and the overview shows category counts.

## Run on macOS (VS Code terminal)

Prerequisites: Python 3.11 or 3.12, MySQL 8+, and the MySQL command-line client. If you already have MySQL installed, start your existing server. If you use Homebrew and have no MySQL installation, install it with `brew install mysql` and start with `brew services start mysql`. Do not install a second server unnecessarily.

1. Extract the ZIP and open the ResolveIQ folder in VS Code.
2. In Terminal, run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

3. Create the database using your MySQL administrator account. The `-p` flag prompts for its password (press Enter if your local root account has no password).

```bash
mysql -u root -p < schema.sql
mysql -u root -p
```

In the MySQL prompt, run the following, replacing `replace_this_password` with a strong local password:

```sql
CREATE USER IF NOT EXISTS 'resolveiq_app'@'localhost' IDENTIFIED BY 'replace_this_password';
GRANT SELECT, INSERT, UPDATE ON resolveiq.* TO 'resolveiq_app'@'localhost';
EXIT;
```

If this account already exists, use its existing password or change it with your administrator. Never commit passwords to GitHub. Optionally load demo records once:

```bash
mysql -u root -p < seed.sql
```

4. In the same terminal, configure the app password without typing it into shell history (macOS default zsh):

```zsh
read -s 'DB_PASSWORD?MySQL app password: '
export DB_PASSWORD
export DB_USER=resolveiq_app
python -m streamlit run app.py --server.address 127.0.0.1
```

Open http://localhost:8501 in your browser. Stop with Ctrl+C. Repeat the password setup in a new terminal session. Optional environment variables: DB_HOST (default 127.0.0.1), DB_PORT (default 3306).

## Demonstration

1. Open New ticket. Enter a fictional employee name and `Cannot access company VPN from home`.
2. Review the predicted Network category, choose impact and urgency, and submit.
3. Open Ticket queue, select your ticket, change status to In progress, then Resolved.
4. Review history and return to Overview. Counts come from the database.

## Files

- `app.py`: three Streamlit screens.
- `logic.py`: input validation, priority calculation and allowed status changes.
- `db.py`: parameterized SQL, transactions and database connection.
- `classifier.py`: TF-IDF and logistic regression pipeline.
- `training_data.csv`: 64 manually constructed synthetic complaints, four categories.
- `schema.sql`: three related database tables.
- `seed.sql`: three fictional demo tickets.
- `queries.sql`: ten SQL interview practice queries (MySQL 8+, mostly portable SQL).
- `tests/test_logic.py`: nine tests for priority, validation, transitions and classifier smoke behavior.

## Learn and verify

```bash
python -m pytest -q
python classifier.py
```

The classifier uses a stratified 75/25 train/test split for its report, then the app trains on all 64 examples. The holdout is small and synthetic; do not claim real-world model accuracy. The model always suggests one of four known categories; users can override it or choose Other. It is not a generative AI model.

## Limitations

This is a local educational prototype, not a production service. There is no login or role-based access, so keep the application bound to localhost and use fictional data. No real employee records, cloud deployment, external AI APIs, or automated engineer assignment are included. Before exposing it publicly, implement authentication, authorization, privacy controls and secure database configuration. The core tests and Python syntax were checked in the build environment; the full Streamlit/MySQL integration needs verification on your machine.

## Interview preparation

Explain why categories are separate from tickets (foreign key and reduced repetition), why parameterized queries protect against injection, why status and history updates use one transaction, how impact × urgency determines priority, how TF-IDF represents text, why logistic regression works for classification, and why synthetic test results are limited. Recreate the priority function and write three joins without looking at the source. Only claim features you have personally run and understood.
