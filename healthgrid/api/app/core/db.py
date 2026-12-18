"""Database access. The only module that opens a connection.

Nothing here connects yet: the schema is in ../../schema.sql and the wiring is
the first backend task. `connect()` is the single seam every repository uses, so
replacing it later does not touch feature code.
"""
from contextlib import contextmanager

from .config import get_settings


@contextmanager
def connect():
    import psycopg

    with psycopg.connect(get_settings().database_url) as con:
        con.row_factory = dict
        yield con
