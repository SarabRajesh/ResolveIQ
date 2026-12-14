"""Business rules, independent of the interface and database."""


def priority(impact, urgency):
    if impact not in (1, 2, 3) or urgency not in (1, 2, 3):
        raise ValueError('Impact and urgency must be between 1 and 3.')
    score = impact * urgency
    if score == 9:
        return 'Critical'
    if score >= 6:
        return 'High'
    if score >= 3:
        return 'Medium'
    return 'Low'


def validate_ticket(name, description):
    if not name.strip() or len(name.strip()) > 100:
        raise ValueError('Enter an employee name of 1–100 characters.')
    if not 10 <= len(description.strip()) <= 1000:
        raise ValueError('Description must contain 10–1000 characters.')


TRANSITIONS = {'Open': ['In progress'], 'In progress': ['Resolved', 'Open'],
               'Resolved': ['Open']}
