import json
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import allure
import pytest
from fastapi.testclient import TestClient
from app.main import create_app


SENSITIVE = {'password', 'token', 'access_token', 'refresh_token', 'authorization', 'cookie', 'set-cookie'}


def redact(value):
    if isinstance(value, dict):
        return {k: '[REDACTED]' if k.lower() in SENSITIVE else redact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def safe_url(url):
    parts = urlsplit(str(url))
    query = urlencode([(k, '[REDACTED]' if k.lower() in SENSITIVE else v) for k, v in parse_qsl(parts.query)])
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, ''))


class ReportingClient(TestClient):
    def request(self, method, url, *args, **kwargs):
        with allure.step(f'{method.upper()} {safe_url(url)}'):
            if 'json' in kwargs:
                allure.attach(json.dumps(redact(kwargs['json']), ensure_ascii=False, indent=2),
                              name='Тело тестового запроса', attachment_type=allure.attachment_type.JSON)
            if kwargs.get('params'):
                allure.attach(json.dumps(redact(dict(kwargs['params'])), ensure_ascii=False, indent=2),
                              name='Параметры запроса', attachment_type=allure.attachment_type.JSON)
            response = super().request(method, url, *args, **kwargs)
            allure.attach(f'HTTP {response.status_code}', name='HTTP-статус', attachment_type=allure.attachment_type.TEXT)
            if response.content:
                try:
                    text = json.dumps(redact(response.json()), ensure_ascii=False, indent=2)
                    attachment_type = allure.attachment_type.JSON
                except ValueError:
                    text = '[Ответ не в формате JSON; тело не прикладывается]'
                    attachment_type = allure.attachment_type.TEXT
                allure.attach(text, name='Ответ API', attachment_type=attachment_type)
            return response


@pytest.fixture
def client(tmp_path):
    with allure.step('Создать приложение с изолированной временной SQLite'):
        app = create_app(str(tmp_path / 'test.db'))
    with ReportingClient(app) as client:
        yield client
