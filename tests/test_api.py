import allure
import pytest
BASE = '/rest/api'

@allure.step('Создать тестовый проект')
def project(client, name='Учебный проект'):
    r = client.post(f'{BASE}/projects', json={'name': name, 'description': 'Описание'})
    assert r.status_code == 201
    return r.json()

@allure.step('Создать тестовую задачу')
def task(client, project_id):
    r = client.post(f'{BASE}/tasks', json={'project_id': project_id, 'title': 'Тестирование'})
    assert r.status_code == 201
    return r.json()

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Проекты: CRUD')
@allure.suite('Проекты: CRUD')
@allure.title('Создание проекта: HTTP 201 и сохранённые поля')
@pytest.mark.api
def test_create_project(client):
    p = project(client)
    with allure.step("Проверка: p == {'id': 1, 'name': 'Учебный проект', 'description': 'Описание'}"):
        assert p == {'id': 1, 'name': 'Учебный проект', 'description': 'Описание'}

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Проекты: CRUD')
@allure.suite('Проекты: CRUD')
@allure.title('Получение списка проектов')
@pytest.mark.api
def test_list_projects(client):
    p = project(client)
    r = client.get(f'{BASE}/projects')
    with allure.step('Проверка: r.status_code == 200'):
        assert r.status_code == 200
    with allure.step('Проверка: r.json() == [p]'):
        assert r.json() == [p]

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Проекты: CRUD')
@allure.suite('Проекты: CRUD')
@allure.title('Получение проекта по ID')
@pytest.mark.api
def test_get_project(client):
    p = project(client)
    r = client.get(f"{BASE}/projects/{p['id']}")
    with allure.step('Проверка: r.status_code == 200'):
        assert r.status_code == 200
    with allure.step('Проверка: r.json() == p'):
        assert r.json() == p

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Проекты: CRUD')
@allure.suite('Проекты: CRUD')
@allure.title('Изменение проекта и проверка сохранения')
@pytest.mark.api
def test_update_project(client):
    p = project(client)
    data = {'name': 'Новое имя', 'description': 'Изменено'}
    r = client.put(f"{BASE}/projects/{p['id']}", json=data)
    with allure.step('Проверка: r.status_code == 200'):
        assert r.status_code == 200
    with allure.step("Проверка: r.json() == {'id': p['id'], **data}"):
        assert r.json() == {'id': p['id'], **data}
    with allure.step('Проверка: client.get(f"{BASE}/projects/{p[\'id\']}").json() == r.json()'):
        assert client.get(f"{BASE}/projects/{p['id']}").json() == r.json()

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Проекты: CRUD')
@allure.suite('Проекты: CRUD')
@allure.title('Удаление проекта: HTTP 204 и последующий 404')
@pytest.mark.api
def test_delete_project(client):
    p = project(client)
    r = client.delete(f"{BASE}/projects/{p['id']}")
    with allure.step('Проверка: r.status_code == 204'):
        assert r.status_code == 204
    with allure.step("Проверка: r.content == b''"):
        assert r.content == b''
    with allure.step('Проверка: client.get(f"{BASE}/projects/{p[\'id\']}").status_code == 404'):
        assert client.get(f"{BASE}/projects/{p['id']}").status_code == 404

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Задачи: CRUD')
@allure.suite('Задачи: CRUD')
@allure.title('Создание задачи со статусом по умолчанию')
@pytest.mark.api
def test_create_task(client):
    t = task(client, project(client)['id'])
    with allure.step("Проверка: t == {'id': 1, 'project_id': 1, 'title': 'Тестирование', 'description': '', 'status': 'todo'}"):
        assert t == {'id': 1, 'project_id': 1, 'title': 'Тестирование', 'description': '', 'status': 'todo'}

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Задачи: CRUD')
@allure.suite('Задачи: CRUD')
@allure.title('Получение списка задач')
@pytest.mark.api
def test_list_tasks(client):
    t = task(client, project(client)['id'])
    r = client.get(f'{BASE}/tasks')
    with allure.step('Проверка: r.status_code == 200'):
        assert r.status_code == 200
    with allure.step('Проверка: r.json() == [t]'):
        assert r.json() == [t]

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Задачи: CRUD')
@allure.suite('Задачи: CRUD')
@allure.title('Получение задачи по ID')
@pytest.mark.api
def test_get_task(client):
    t = task(client, project(client)['id'])
    r = client.get(f"{BASE}/tasks/{t['id']}")
    with allure.step('Проверка: r.status_code == 200'):
        assert r.status_code == 200
    with allure.step('Проверка: r.json() == t'):
        assert r.json() == t

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Задачи: CRUD')
@allure.suite('Задачи: CRUD')
@allure.title('Изменение задачи и перенос в другой проект')
@pytest.mark.api
def test_update_task(client):
    t = task(client, project(client)['id'])
    other = project(client, 'Другой проект')
    data = {'project_id': other['id'], 'title': 'Готово', 'description': 'Проверено', 'status': 'done'}
    r = client.put(f"{BASE}/tasks/{t['id']}", json=data)
    with allure.step('Проверка: r.status_code == 200'):
        assert r.status_code == 200
    with allure.step("Проверка: r.json() == {'id': t['id'], **data}"):
        assert r.json() == {'id': t['id'], **data}
    with allure.step('Проверка: client.get(f"{BASE}/tasks/{t[\'id\']}").json() == r.json()'):
        assert client.get(f"{BASE}/tasks/{t['id']}").json() == r.json()

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Задачи: CRUD')
@allure.suite('Задачи: CRUD')
@allure.title('Удаление задачи: HTTP 204 и последующий 404')
@pytest.mark.api
def test_delete_task(client):
    t = task(client, project(client)['id'])
    r = client.delete(f"{BASE}/tasks/{t['id']}")
    with allure.step('Проверка: r.status_code == 204'):
        assert r.status_code == 204
    with allure.step("Проверка: r.content == b''"):
        assert r.content == b''
    with allure.step('Проверка: client.get(f"{BASE}/tasks/{t[\'id\']}").status_code == 404'):
        assert client.get(f"{BASE}/tasks/{t['id']}").status_code == 404

@pytest.mark.parametrize('resource', ['projects', 'tasks'])
@pytest.mark.parametrize('method', ['get', 'put', 'delete'])
@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Несуществующий объект: HTTP 404')
@pytest.mark.api
def test_missing(client, resource, method):
    data = {'name': 'X'} if resource == 'projects' else {'project_id': 1, 'title': 'X'}
    r = getattr(client, method)(f'{BASE}/{resource}/999', **{'json': data} if method == 'put' else {})
    with allure.step('Проверка: r.status_code == 404'):
        assert r.status_code == 404
    with allure.step("Проверка: 'detail' in r.json()"):
        assert 'detail' in r.json()

@pytest.mark.parametrize('name', ['', '   ', 'x' * 101])
@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Недопустимое название проекта: HTTP 422')
@pytest.mark.api
def test_invalid_project_name(client, name):
    with allure.step("Проверка: client.post(f'{BASE}/projects', json={'name': name}).status_code == 422"):
        assert client.post(f'{BASE}/projects', json={'name': name}).status_code == 422

@pytest.mark.parametrize('changes', [{'title': ''}, {'title': '   '}, {'title': 'x' * 201}, {'status': 'bad'}, {'project_id': 0}, {'unexpected': 1}])
@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Некорректные данные задачи: HTTP 422')
@pytest.mark.api
def test_invalid_task(client, changes):
    p = project(client)
    data = {'project_id': p['id'], 'title': 'Task', **changes}
    with allure.step("Проверка: client.post(f'{BASE}/tasks', json=data).status_code == 422"):
        assert client.post(f'{BASE}/tasks', json=data).status_code == 422

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Создание задачи без существующего проекта: HTTP 404')
@pytest.mark.api
def test_missing_parent(client):
    with allure.step("Проверка: client.post(f'{BASE}/tasks', json={'project_id': 999, 'title': 'Task'}).status_code == 404"):
        assert client.post(f'{BASE}/tasks', json={'project_id': 999, 'title': 'Task'}).status_code == 404

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Отклонённое изменение не повреждает задачу')
@pytest.mark.api
def test_failed_update_preserves_task(client):
    t = task(client, project(client)['id'])
    r = client.put(f"{BASE}/tasks/{t['id']}", json={'project_id': 999, 'title': 'Changed'})
    with allure.step('Проверка: r.status_code == 404'):
        assert r.status_code == 404
    with allure.step('Проверка: client.get(f"{BASE}/tasks/{t[\'id\']}").json() == t'):
        assert client.get(f"{BASE}/tasks/{t['id']}").json() == t

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Удаление проекта каскадно удаляет его задачи')
@pytest.mark.api
def test_cascade_delete(client):
    p = project(client)
    t = task(client, p['id'])
    client.delete(f"{BASE}/projects/{p['id']}")
    with allure.step('Проверка: client.get(f"{BASE}/tasks/{t[\'id\']}").status_code == 404'):
        assert client.get(f"{BASE}/tasks/{t['id']}").status_code == 404
    with allure.step("Проверка: client.get(f'{BASE}/tasks').json() == []"):
        assert client.get(f'{BASE}/tasks').json() == []

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Фильтрация задач по проекту')
@pytest.mark.api
def test_filter_tasks(client):
    p1, p2 = (project(client), project(client, 'Другой'))
    t1 = task(client, p1['id'])
    task(client, p2['id'])
    with allure.step("Проверка: client.get(f'{BASE}/tasks', params={'project_id': p1['id']}).json() == [t1]"):
        assert client.get(f'{BASE}/tasks', params={'project_id': p1['id']}).json() == [t1]

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Пагинация списка проектов')
@pytest.mark.api
def test_pagination(client):
    project(client, 'Первый')
    second = project(client, 'Второй')
    with allure.step("Проверка: client.get(f'{BASE}/projects?limit=1&offset=1').json() == [second]"):
        assert client.get(f'{BASE}/projects?limit=1&offset=1').json() == [second]

@pytest.mark.parametrize('query', ['limit=0', 'limit=101', 'offset=-1'])
@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Ошибочные параметры пагинации: HTTP 422')
@pytest.mark.api
def test_invalid_pagination(client, query):
    with allure.step("Проверка: client.get(f'{BASE}/projects?{query}').status_code == 422"):
        assert client.get(f'{BASE}/projects?{query}').status_code == 422

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Пустые списки проектов и задач')
@pytest.mark.api
def test_empty_lists(client):
    for resource in ['projects', 'tasks']:
        with allure.step("Проверка: client.get(f'{BASE}/{resource}').json() == []"):
            assert client.get(f'{BASE}/{resource}').json() == []

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Удаление пробелов по краям названия')
@pytest.mark.api
def test_trim(client):
    with allure.step("Проверка: client.post(f'{BASE}/projects', json={'name': '  Привет  '}).json()['name'] == 'Привет'"):
        assert client.post(f'{BASE}/projects', json={'name': '  Привет  '}).json()['name'] == 'Привет'

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('SQL-подобная строка сохраняется как обычные данные')
@pytest.mark.api
def test_sql_text_is_data(client):
    p = project(client, "'; DROP TABLE projects; --")
    with allure.step('Проверка: client.get(f"{BASE}/projects/{p[\'id\']}").json() == p'):
        assert client.get(f"{BASE}/projects/{p['id']}").json() == p

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('Данные сохраняются после пересоздания приложения')
@pytest.mark.api
def test_persistence(tmp_path):
    from fastapi.testclient import TestClient
    from app.main import create_app
    path = str(tmp_path / 'persistent.db')
    with TestClient(create_app(path)) as c:
        p = project(c)
    with TestClient(create_app(path)) as c:
        with allure.step('Проверка: c.get(f"{BASE}/projects/{p[\'id\']}").json() == p'):
            assert c.get(f"{BASE}/projects/{p['id']}").json() == p

@allure.epic('Projects & Tasks API')
@allure.parent_suite('API-тесты')
@allure.feature('Валидация и дополнительные сценарии')
@allure.suite('Валидация и дополнительные сценарии')
@allure.title('OpenAPI содержит ровно 10 CRUD-операций')
@pytest.mark.api
def test_exactly_ten_operations(client):
    paths = client.get('/openapi.json').json()['paths']
    with allure.step('Проверка: sum((len(methods) for methods in paths.values())) == 10'):
        assert sum((len(methods) for methods in paths.values())) == 10
