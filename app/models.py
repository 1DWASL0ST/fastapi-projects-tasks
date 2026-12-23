from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class Status(str, Enum):
    todo = 'todo'
    in_progress = 'in_progress'
    done = 'done'


class ProjectInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(default='', max_length=2000)


class Project(ProjectInput):
    id: int


class TaskInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    project_id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default='', max_length=2000)
    status: Status = Status.todo


class Task(TaskInput):
    id: int
