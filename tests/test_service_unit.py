import allure
from unittest.mock import Mock
import pytest
from app.models import ProjectInput, TaskInput
from app.service import Service, NotFound

@pytest.fixture
def repo():
    return Mock()

@allure.epic('Projects & Tasks API')
@allure.parent_suite('Unit-тесты')
@allure.feature('Бизнес-логика сервиса')
@allure.suite('Бизнес-логика сервиса')
@allure.title('Сервис возвращает найденный объект')
@pytest.mark.unit
def test_get(repo):
    repo.get.return_value = {'id': 1}
    with allure.step("Проверка: Service(repo).get('projects', 1) == {'id': 1}"):
        assert Service(repo).get('projects', 1) == {'id': 1}
    repo.get.assert_called_once_with('projects', 1)

@allure.epic('Projects & Tasks API')
@allure.parent_suite('Unit-тесты')
@allure.feature('Бизнес-логика сервиса')
@allure.suite('Бизнес-логика сервиса')
@allure.title('Сервис отклоняет получение отсутствующего объекта')
@pytest.mark.unit
def test_get_missing(repo):
    repo.get.return_value = None
    with pytest.raises(NotFound):
        Service(repo).get('projects', 1)

@allure.epic('Projects & Tasks API')
@allure.parent_suite('Unit-тесты')
@allure.feature('Бизнес-логика сервиса')
@allure.suite('Бизнес-логика сервиса')
@allure.title('Сервис передаёт новый проект репозиторию')
@pytest.mark.unit
def test_create_project(repo):
    repo.create.return_value = {'id': 1, 'name': 'X', 'description': ''}
    with allure.step("Проверка: Service(repo).save('projects', ProjectInput(name='X'))['id'] == 1"):
        assert Service(repo).save('projects', ProjectInput(name='X'))['id'] == 1
    repo.create.assert_called_once_with('projects', {'name': 'X', 'description': ''})

@allure.epic('Projects & Tasks API')
@allure.parent_suite('Unit-тесты')
@allure.feature('Бизнес-логика сервиса')
@allure.suite('Бизнес-логика сервиса')
@allure.title('Сервис не создаёт задачу без проекта')
@pytest.mark.unit
def test_create_task_missing_parent(repo):
    repo.get.return_value = None
    with pytest.raises(NotFound):
        Service(repo).save('tasks', TaskInput(project_id=1, title='X'))
    repo.create.assert_not_called()

@allure.epic('Projects & Tasks API')
@allure.parent_suite('Unit-тесты')
@allure.feature('Бизнес-логика сервиса')
@allure.suite('Бизнес-логика сервиса')
@allure.title('Сервис передаёт изменения репозиторию')
@pytest.mark.unit
def test_update(repo):
    repo.get.return_value = {'id': 1}
    repo.update.return_value = {'id': 1, 'name': 'X', 'description': ''}
    with allure.step("Проверка: Service(repo).save('projects', ProjectInput(name='X'), 1)['name'] == 'X'"):
        assert Service(repo).save('projects', ProjectInput(name='X'), 1)['name'] == 'X'
    repo.update.assert_called_once_with('projects', 1, {'name': 'X', 'description': ''})

@allure.epic('Projects & Tasks API')
@allure.parent_suite('Unit-тесты')
@allure.feature('Бизнес-логика сервиса')
@allure.suite('Бизнес-логика сервиса')
@allure.title('Сервис удаляет существующий объект')
@pytest.mark.unit
def test_delete(repo):
    repo.delete.return_value = True
    Service(repo).delete('projects', 1)
    repo.delete.assert_called_once_with('projects', 1)

@allure.epic('Projects & Tasks API')
@allure.parent_suite('Unit-тесты')
@allure.feature('Бизнес-логика сервиса')
@allure.suite('Бизнес-логика сервиса')
@allure.title('Сервис отклоняет удаление отсутствующего объекта')
@pytest.mark.unit
def test_delete_missing(repo):
    repo.delete.return_value = False
    with pytest.raises(NotFound):
        Service(repo).delete('projects', 999)

@allure.epic('Projects & Tasks API')
@allure.parent_suite('Unit-тесты')
@allure.feature('Бизнес-логика сервиса')
@allure.suite('Бизнес-логика сервиса')
@allure.title('Сервис передаёт параметры списка и фильтра')
@pytest.mark.unit
def test_list(repo):
    repo.list.return_value = []
    with allure.step("Проверка: Service(repo).list('tasks', 10, 2, 1) == []"):
        assert Service(repo).list('tasks', 10, 2, 1) == []
    repo.list.assert_called_once_with('tasks', 10, 2, 1)
