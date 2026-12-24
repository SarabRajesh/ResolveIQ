"""Run the local demo with no external database, no credentials and fictional tickets."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import mysql.connector
import pytest
from streamlit.testing.v1 import AppTest

import setup_db
from demo_desk import DemoDesk

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_sessions_are_independent():
    first, other = DemoDesk(), DemoDesk()
    first.add_ticket("Demo", "Example request", "Other", "High")
    assert len(other.tickets()) == 3
    assert len(first.tickets()) == 4
    assert len(other.tickets("Open")) == 1


def test_transition_history_and_counts():
    desk = DemoDesk()
    number = desk.add_ticket("Demo", "Cannot start printer", "Hardware", "Medium")
    with pytest.raises(ValueError):
        desk.update_status(number, "Resolved")
    assert desk.history(number) == []
    for state in ("In progress", "Resolved", "Open"):
        desk.update_status(number, state)
        assert desk.tickets()[0]["status"] == state
        assert (desk.tickets()[0]["resolved_at"] is not None) == (state == "Resolved")
        assert sum(row["resolved"] for row in desk.report()) == 1 + int(state == "Resolved")
    assert [r["new_status"] for r in desk.history(number)] == ["Open", "Resolved", "In progress"]
    assert sum(row["total"] for row in desk.report()) == 4


@pytest.mark.parametrize("name,text,category,level", [
    ("", "Laptop is offline", "Network", "Low"),
    ("Test", "tiny", "Access", "Low"),
    ("Test", "Laptop is offline", "Invalid", "Low"),
    ("Test", "Laptop is offline", "Network", "Invalid"),
])
def test_invalid_input_does_not_create_ticket(name, text, category, level):
    desk = DemoDesk()
    with pytest.raises(ValueError):
        desk.add_ticket(name, text, category, level)
    assert len(desk.tickets()) == 3


def test_setup_skips_demo(monkeypatch):
    monkeypatch.setenv("DB_MODE", "demo")
    prompt = Mock(side_effect=AssertionError("Unexpected password prompt"))
    monkeypatch.setattr(setup_db, "getpass", prompt)
    assert setup_db.main() == 1
    prompt.assert_not_called()


def test_local_setup_with_simulated_keychain(monkeypatch):
    import keyring.backends.macOS as mac
    keychain = Mock()
    monkeypatch.setattr(mac, "Keyring", lambda: keychain)
    monkeypatch.setattr(setup_db, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setenv("DB_MODE", "local")
    monkeypatch.setattr(setup_db, "getpass", lambda prompt: "example")
    monkeypatch.setattr(setup_db, "connect_with_password", MagicMock())
    monkeypatch.setattr(setup_db, "categories", lambda: ["Hardware"])
    assert setup_db.main() == 0
    keychain.set_password.assert_called_once_with(setup_db.SERVICE, setup_db.USER, "example")


def by_label(widgets, label):
    return next(item for item in widgets if item.label == label)


def test_streamlit_demo(monkeypatch):
    monkeypatch.setenv("DB_MODE", "demo")
    connect = Mock(side_effect=AssertionError("Demo must never contact MySQL"))
    monkeypatch.setattr(mysql.connector, "connect", connect)
    ui = AppTest.from_file(str(APP), default_timeout=30).run()
    assert not ui.exception and not ui.error
    assert ui.title[0].value == "Service overview"
    ui.button(key="nav_New incident").click().run()
    ui.text_input[0].set_value("Test person")
    ui.text_area[0].set_value("VPN connection fails every morning").run()
    assert by_label(ui.selectbox, "Category").value == "Network"
    by_label(ui.button, "Submit incident").click().run()
    assert "INC-0004" in ui.success[0].value
    for state in ("In progress", "Resolved"):
        by_label(ui.selectbox, "New status").select(state).run()
        by_label(ui.button, "Save changes").click().run()
        assert not ui.exception and not ui.error
        assert ui.session_state["demo_desk"].tickets()[0]["status"] == state
    ui.button(key="nav_Reports").click().run()
    assert not ui.exception and not ui.error
    assert ui.title[0].value == "Reports"
    assert ui.dataframe[0].value["Total"].sum() == 4
    assert ui.dataframe[0].value["Resolved"].sum() == 2
    connect.assert_not_called()


def test_report_distinguishes_empty_categories_from_zero_percent(monkeypatch):
    monkeypatch.setenv("DB_MODE", "demo")
    ui = AppTest.from_file(str(APP), default_timeout=30).run()
    desk = ui.session_state["demo_desk"]
    number = desk.add_ticket("Demo D", "VPN connection fails", "Network", "Critical")
    desk.update_status(number, "In progress")
    desk.update_status(number, "Resolved")
    ui.button(key="nav_Reports").click().run()
    assert not ui.exception and not ui.error

    table = ui.dataframe[0]
    rates = table.value.set_index("Category")["Resolution rate (%)"]
    assert rates.loc[["Other", "Software"]].isna().all()
    assert rates["Hardware"] == 0
    assert rates["Network"] == 50
    assert rates["Access"] == 100
    # The placeholder changes the rendered cells while preserving numeric data.
    assert table.proto.placeholder == "N/A"
