import os
from fastapi import APIRouter, FastAPI, Path, Query, Request, Response
from fastapi.responses import JSONResponse
from app.models import Project, ProjectInput, Task, TaskInput
from app.repository import Repository
from app.service import NotFound, Service


def create_app(db_path: str | None = None) -> FastAPI:
    service = Service(Repository(db_path or os.getenv('DATABASE_PATH', 'data/app.db')))
    app = FastAPI(title='Projects & Tasks REST API', version='1.0.0', description='Учебный API: 10 CRUD-операций для проектов и задач.')
    router = APIRouter(prefix='/rest/api')

    @app.exception_handler(NotFound)
    async def not_found_handler(request: Request, exc: NotFound):
        return JSONResponse(status_code=404, content={'detail': str(exc)})

    @router.post('/projects', response_model=Project, status_code=201, tags=['Проекты'])
    def create_project(body: ProjectInput):
        return service.save('projects', body)

    @router.get('/projects', response_model=list[Project], tags=['Проекты'])
    def list_projects(limit: int = Query(100, ge=1, le=100), offset: int = Query(0, ge=0)):
        return service.list('projects', limit, offset)

    @router.get('/projects/{project_id}', response_model=Project, tags=['Проекты'])
    def get_project(project_id: int = Path(gt=0)):
        return service.get('projects', project_id)

    @router.put('/projects/{project_id}', response_model=Project, tags=['Проекты'])
    def update_project(body: ProjectInput, project_id: int = Path(gt=0)):
        return service.save('projects', body, project_id)

    @router.delete('/projects/{project_id}', status_code=204, response_class=Response, tags=['Проекты'])
    def delete_project(project_id: int = Path(gt=0)):
        service.delete('projects', project_id)
        return Response(status_code=204)

    @router.post('/tasks', response_model=Task, status_code=201, tags=['Задачи'])
    def create_task(body: TaskInput):
        return service.save('tasks', body)

    @router.get('/tasks', response_model=list[Task], tags=['Задачи'])
    def list_tasks(limit: int = Query(100, ge=1, le=100), offset: int = Query(0, ge=0), project_id: int | None = Query(None, gt=0)):
        return service.list('tasks', limit, offset, project_id)

    @router.get('/tasks/{task_id}', response_model=Task, tags=['Задачи'])
    def get_task(task_id: int = Path(gt=0)):
        return service.get('tasks', task_id)

    @router.put('/tasks/{task_id}', response_model=Task, tags=['Задачи'])
    def update_task(body: TaskInput, task_id: int = Path(gt=0)):
        return service.save('tasks', body, task_id)

    @router.delete('/tasks/{task_id}', status_code=204, response_class=Response, tags=['Задачи'])
    def delete_task(task_id: int = Path(gt=0)):
        service.delete('tasks', task_id)
        return Response(status_code=204)

    app.include_router(router)
    return app
