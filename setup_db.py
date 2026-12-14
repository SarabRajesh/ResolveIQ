"""Verify the local database password before saving it in macOS Keychain."""
from getpass import getpass
import mysql.connector
from db import Keyring, SERVICE, USER, connect_with_password, categories


def main():
    password = getpass('Enter the latest resolveiq_app password: ')
    try:
        with connect_with_password(password) as conn:
            with conn.cursor() as cursor:
                cursor.execute('SELECT name FROM categories ORDER BY name')
                cursor.fetchall()
    except mysql.connector.Error as exc:
        print(f'Database verification failed: {exc}')
        print('No password was saved. Check the MySQL account first.')
        return 1
    try:
        Keyring().set_password(SERVICE, USER, password)
        print('Connected successfully:', categories())
        print('Password saved in macOS Keychain.')
    except Exception as exc:
        print(f'Keychain setup or verification failed: {type(exc).__name__}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
