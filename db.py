"""Parameterized SQL and transaction handling."""
from contextlib import contextmanager
import mysql.connector
from logic import TRANSITIONS, validate_ticket


# Local Mac setup: always use the original MySQL socket and macOS Keychain.
import os
import certifi

SERVICE = 'ResolveIQ local MySQL'
USER = 'resolveiq_app'
SOCKET = '/tmp/mysql.sock'


def connect_with_password(password):
    return mysql.connector.connect(unix_socket=SOCKET, user=USER,
                                   password=password, database='resolveiq',
                                   connection_timeout=5)


@contextmanager
def connection():
    if os.getenv('DB_MODE') == 'cloud':
        conn = mysql.connector.connect(
            host=os.environ['DB_HOST'], port=int(os.getenv('DB_PORT', '4000')),
            user=os.environ['DB_USER'], password=os.environ['DB_PASSWORD'],
            database=os.getenv('DB_NAME', 'resolveiq'),
            ssl_ca=certifi.where(), ssl_verify_cert=True,
            ssl_verify_identity=True, connection_timeout=10)
    else:
        from keyring.backends.macOS import Keyring
        password = Keyring().get_password(SERVICE, USER)
        if not password:
            raise mysql.connector.Error('Run setup_db.py to save your database password.')
        conn = connect_with_password(password)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def query(sql, params=()):
    with connection() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        return cursor.fetchall()


def categories():
    return [r['name'] for r in query('SELECT name FROM categories ORDER BY name')]


def add_ticket(employee, description, category, priority):
    validate_ticket(employee, description)
    with connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT category_id FROM categories WHERE name = %s', (category,))
        row = cursor.fetchone()
        if not row:
            raise ValueError('Unknown category.')
        cursor.execute('INSERT INTO tickets (employee, description, category_id, priority) VALUES (%s,%s,%s,%s)',
                       (employee.strip(), description.strip(), row[0], priority))
        return cursor.lastrowid


def tickets(status=None):
    sql = '''SELECT t.ticket_id, t.employee, t.description, c.name AS category,
                    t.priority, t.status, t.created_at, t.resolved_at
             FROM tickets t JOIN categories c ON t.category_id = c.category_id'''
    if status:
        return query(sql + ' WHERE t.status = %s ORDER BY t.ticket_id DESC', (status,))
    return query(sql + ' ORDER BY t.ticket_id DESC')


def update_status(ticket_id, new_status):
    with connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT status FROM tickets WHERE ticket_id = %s FOR UPDATE', (ticket_id,))
        row = cursor.fetchone()
        if not row or new_status not in TRANSITIONS[row[0]]:
            raise ValueError('Invalid status transition. Refresh the queue.')
        cursor.execute('''UPDATE tickets SET status = %s,
            resolved_at = CASE WHEN %s = 'Resolved' THEN CURRENT_TIMESTAMP ELSE NULL END
            WHERE ticket_id = %s''', (new_status, new_status, ticket_id))
        cursor.execute('INSERT INTO ticket_history (ticket_id, old_status, new_status) VALUES (%s,%s,%s)',
                       (ticket_id, row[0], new_status))


def history(ticket_id):
    return query('SELECT old_status, new_status, changed_at FROM ticket_history WHERE ticket_id = %s ORDER BY history_id DESC', (ticket_id,))


def report():
    return query('''SELECT c.name AS category, COUNT(t.ticket_id) AS total,
            SUM(CASE WHEN t.status = 'Resolved' THEN 1 ELSE 0 END) AS resolved
            FROM categories c LEFT JOIN tickets t ON c.category_id = t.category_id
            GROUP BY c.category_id, c.name ORDER BY total DESC''')

