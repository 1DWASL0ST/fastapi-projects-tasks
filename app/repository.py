import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Repository:
    def __init__(self, path: str):
        self.path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as conn:
            conn.executescript('''
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('todo','in_progress','done'))
                );
            ''')

    @contextmanager
    def connection(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA foreign_keys = ON')
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    @staticmethod
    def table_name(table):
        if table not in {'projects', 'tasks'}:
            raise ValueError('Unknown table')
        return table

    def get(self, table, item_id):
        table = self.table_name(table)
        with self.connection() as conn:
            row = conn.execute(f'SELECT * FROM {table} WHERE id = ?', (item_id,)).fetchone()
            return dict(row) if row else None

    def list(self, table, limit=100, offset=0, project_id=None):
        table = self.table_name(table)
        where = ' WHERE project_id = ?' if table == 'tasks' and project_id is not None else ''
        args = [project_id] if where else []
        with self.connection() as conn:
            rows = conn.execute(f'SELECT * FROM {table}{where} ORDER BY id LIMIT ? OFFSET ?', [*args, limit, offset]).fetchall()
            return [dict(row) for row in rows]

    def create(self, table, data):
        table = self.table_name(table)
        self.check_columns(table, data)
        columns = ', '.join(data)
        placeholders = ', '.join('?' for _ in data)
        with self.connection() as conn:
            cursor = conn.execute(f'INSERT INTO {table} ({columns}) VALUES ({placeholders})', list(data.values()))
            row = conn.execute(f'SELECT * FROM {table} WHERE id = ?', (cursor.lastrowid,)).fetchone()
            return dict(row)

    def update(self, table, item_id, data):
        table = self.table_name(table)
        self.check_columns(table, data)
        assignments = ', '.join(f'{key} = ?' for key in data)
        with self.connection() as conn:
            cursor = conn.execute(f'UPDATE {table} SET {assignments} WHERE id = ?', [*data.values(), item_id])
            if not cursor.rowcount:
                return None
            return dict(conn.execute(f'SELECT * FROM {table} WHERE id = ?', (item_id,)).fetchone())

    def delete(self, table, item_id):
        table = self.table_name(table)
        with self.connection() as conn:
            return conn.execute(f'DELETE FROM {table} WHERE id = ?', (item_id,)).rowcount > 0

    @staticmethod
    def check_columns(table, data):
        allowed = {'name', 'description'} if table == 'projects' else {'project_id', 'title', 'description', 'status'}
        if set(data) != allowed:
            raise ValueError('Invalid columns')
