import sqlite3
from app.repository import Repository


class NotFound(Exception):
    pass


class Service:
    def __init__(self, repository: Repository):
        self.repository = repository

    def get(self, table, item_id):
        item = self.repository.get(table, item_id)
        if item is None:
            raise NotFound('Объект не найден')
        return item

    def list(self, table, limit=100, offset=0, project_id=None):
        return self.repository.list(table, limit, offset, project_id)

    def save(self, table, model, item_id=None):
        if item_id is not None:
            self.get(table, item_id)
        data = model.model_dump(mode='json')
        if table == 'tasks':
            self.get('projects', data['project_id'])
        try:
            result = (self.repository.create(table, data) if item_id is None
                      else self.repository.update(table, item_id, data))
        except sqlite3.IntegrityError as exc:
            if table == 'tasks' and 'FOREIGN KEY' in str(exc):
                raise NotFound('Проект не найден') from exc
            raise
        if result is None:
            raise NotFound('Объект не найден')
        return result

    def delete(self, table, item_id):
        if not self.repository.delete(table, item_id):
            raise NotFound('Объект не найден')
