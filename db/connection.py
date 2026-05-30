from contextlib import contextmanager

import mysql.connector
from config import Config
from db.errors import friendly_db_error


def _connect():
    return mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
    )


def get_db():
    """Legacy accessor; prefer db_cursor()."""
    return _connect()


@contextmanager
def db_cursor(*, dictionary=False, write=False):
    conn = _connect()
    cursor = conn.cursor(dictionary=dictionary)
    try:
        yield cursor
        if write:
            conn.commit()
    except Exception as exc:
        conn.rollback()
        raise friendly_db_error(exc) from None
    finally:
        cursor.close()
        conn.close()
