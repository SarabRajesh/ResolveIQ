"""Fictional incidents for one Streamlit session. No database or shared cache."""
from datetime import datetime

from logic import TRANSITIONS, validate_ticket


class DemoDesk:
    """Implement the operations used by app.py, with temporary in-memory data."""

    _categories = ("Access", "Hardware", "Network", "Other", "Software")

    def __init__(self):
        self._tickets = {}
        self._events = {}
        self.add_ticket("Demo A", "Cannot join a video call over Wi-Fi", "Network", "High")
        laptop = self.add_ticket("Demo B", "Laptop display is flickering", "Hardware", "Medium")
        account = self.add_ticket("Demo C", "Please unlock my account", "Access", "Low")
        self.update_status(laptop, "In progress")
        self.update_status(account, "In progress")
        self.update_status(account, "Resolved")

    def categories(self):
        return list(self._categories)

    def add_ticket(self, employee, description, category, priority):
        validate_ticket(employee, description)
        if category not in self._categories:
            raise ValueError("Unknown category.")
        if priority not in {"Low", "Medium", "High", "Critical"}:
            raise ValueError("Unknown priority.")
        number = len(self._tickets) + 1
        self._tickets[number] = dict(
            ticket_id=number, employee=employee.strip(), description=description.strip(),
            category=category, priority=priority, status="Open",
            created_at=datetime.now(), resolved_at=None,
        )
        self._events[number] = []
        return number

    def tickets(self, status=None):
        return [row.copy() for row in reversed(self._tickets.values())
                if status is None or row["status"] == status]

    def update_status(self, ticket_id, new_status):
        row = self._tickets.get(ticket_id)
        if row is None or new_status not in TRANSITIONS[row["status"]]:
            raise ValueError("Invalid status transition. Refresh the queue.")
        now = datetime.now()
        self._events[ticket_id].append(dict(
            old_status=row["status"], new_status=new_status, changed_at=now,
        ))
        row["status"] = new_status
        row["resolved_at"] = now if new_status == "Resolved" else None

    def history(self, ticket_id):
        return [item.copy() for item in reversed(self._events.get(ticket_id, []))]

    def report(self):
        groups = {name: dict(category=name, total=0, resolved=0) for name in self._categories}
        for row in self._tickets.values():
            group = groups[row["category"]]
            group["total"] += 1
            group["resolved"] += int(row["status"] == "Resolved")
        return sorted(groups.values(), key=lambda row: (-row["total"], row["category"]))
