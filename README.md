# ResolveIQ
[![Live Demo](https://img.shields.io/badge/Live_Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://resolveiq-sarab.streamlit.app/)

## Try ResolveIQ

Explore ResolveIQ directly in your browser without installation or database configuration.

- Create and manage sample incidents
- Test automatic ticket classification
- Explore interactive dashboards
- Generate CSV reports

[Launch Live Demo](https://resolveiq-sarab.streamlit.app/) | [Submit Feedback](https://github.com/SarabRajesh/ResolveIQ/issues/new?template=feedback.md)

> Please use fictional information only. Demo data resets when you reload the page.
Try an IT service desk with fictional incidents. Describe an issue, review the suggested category, assign a priority and follow the ticket through resolution. The app uses Streamlit, Python and a small scikit-learn model.

## Try the demo without a database

Use Python 3.11 or 3.12. Open a terminal in the folder containing `app.py`. Use fictional names and tickets only. The demo stores changes in the current browser session. A full page reload starts over.

**macOS or Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
DB_MODE=demo python -m streamlit run app.py --server.address 127.0.0.1
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DB_MODE = "demo"
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Open the local URL printed in the terminal. Press Ctrl+C in the terminal to stop the app. The Python connector is installed with the other libraries. The demo needs no MySQL server, password or API key.

### Follow a ticket from start to finish

1. **Overview** opens with three fictional tickets. One is resolved.
2. Select **New incident**. Enter `Demo D` and `VPN connection fails every morning`. Check the suggested category and correct it if needed.
3. Select **Company** and **Work stopped**. The priority should be **Critical**. Submit the incident.
4. In **Incidents**, open **INC-0004**. Save **In progress** and then **Resolved**. Look for two entries in the activity history.
5. Check **Reports**. You should see four tickets in total, two resolved and a 50% resolution rate.

If a step fails, [open an issue](https://github.com/SarabRajesh/ResolveIQ/issues/new/choose) with the step number, expected outcome and what appeared. Remove all personal data, secrets and private logs.

## Testing and contributions

After installation, use the virtual environment's Python to run the tests. The automated suite exercises the priority rules, input validation, ticket history, classifier, demo screens and simulated Keychain setup. A live MySQL connection and a Mac are unnecessary for these tests.

```bash
python -m pytest -q
python classifier.py
```

On Windows use `.\.venv\Scripts\python.exe` in place of `python`. For changes, include a regression test or steps to reproduce the behavior. The workflow in `.github/workflows/tests.yml` checks Python 3.11 and 3.12 on pull requests and on pushes to main.

## Optional persistent storage on macOS

The default local mode uses MySQL 8+, the MySQL command-line client and macOS Keychain. Install the Python packages using the instructions above. Start your MySQL server and confirm it uses the socket `/tmp/mysql.sock` expected by `db.py`. Use a separate development database with fictional data.

Create the database using your MySQL administrator account. The `-p` flag prompts for its password (press Enter if your local root account has no password).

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

With the virtual environment active, run the setup command once to verify the application account and save its password in macOS Keychain. Run it again after changing that password.

```bash
DB_MODE=local python setup_db.py
DB_MODE=local python -m streamlit run app.py --server.address 127.0.0.1
```

For manual database checks see [TEST_GUIDE.md](TEST_GUIDE.md). Use the persistence test only in MySQL mode. Demo data resets when the session ends.

## Existing cloud database option

An already configured MySQL-compatible database with the ResolveIQ tables can be selected with `DB_MODE=cloud`. Supply `DB_HOST`, `DB_USER` and `DB_PASSWORD` through private environment settings. Set `DB_NAME` and `DB_PORT` if they differ from the defaults of `resolveiq` and `4000`. Keep credentials out of the repository. This mode uses the certificate and hostname checks in `db.py`.

## Scope and limitations

- The app is an educational prototype without sign-in or per-user permissions. Keep it local and use fictional records. Never use real support data in the demo or issue reports.
- The classifier learns from 64 synthetic examples across four categories. Its small synthetic test set cannot establish real-world accuracy. Review predictions manually or select **Other**.
- A successful demo run verifies the temporary workflow. Test persistent storage separately before relying on it.
