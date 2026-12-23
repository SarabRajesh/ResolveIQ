# ResolveIQ — manual acceptance tests
Use fictional employee data only. These tests create one test incident and change its status; they do not delete records. Record the starting dashboard totals first. The macOS test launcher checks the Python suite, read-only database consistency and synthetic ML evaluation. Use the steps below to verify the actual app with a local MySQL database. For the temporary demo, follow the five steps in the README instead.

| Test | Action | Expected |
|---|---|---|
| Startup | Double-click Start ResolveIQ.command after Keychain setup | Connection check succeeds; browser opens on localhost:8501 |
| Overview | Record current totals | Total = Open + In progress + Resolved; charts agree |
| Validation | New incident, blank requester and short description; submit | Warning; no new record |
| ML | Type VPN connection fails every morning | Network suggestion; review and correct if necessary |
| Priority | Select Company and Work stopped | Critical |
| Creation | Enter QA Demo as requester and above description, Network category; submit | New INC reference; total increases by one, Open increases by one |
| Search | Incidents, search QA Demo or new INC reference | Matching ticket shown |
| Filters | Select Open, Critical, Network | Test incident shown; incompatible filter hides it |
| Details | Select new incident in Open incident details | Requester, description, priority and status correct |
| Transition | Save In progress; reset status filter if needed | Status updates; history records Open to In progress |
| Resolution | Save Resolved | History records In progress to Resolved; resolved count increases by one |
| Reopen | Save Open, then optionally return via In progress to Resolved | History records Resolved to Open; dashboard reflects change |
| Reports | Open Reports | Category totals and resolution rate match Overview |
| CSV | Export from Incidents and Reports | CSV downloads and contains displayed records / report |
| Persistence | Stop server with Control+C; reopen launcher | Test incident and history remain, no manual password entry |

Optional ML examples: laptop battery not charging (Hardware); application crashes (Software); account locked or password reset (Access). These are expected categories to check, not guaranteed predictions. The original schema includes Other as a manual category; the model trains on four labels. The app allows category correction. The model evaluation uses synthetic data only.
