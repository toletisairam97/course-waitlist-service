from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field, field_validator


@dataclass(frozen=True)
class Course:
    course_id: str
    course_name: str
    capacity: int
    prerequisite: str


@dataclass(frozen=True)
class Learner:
    learner_id: str
    learner_name: str
    completed_prerequisites: frozenset[str]


class LearnerRequest(BaseModel):
    learner_id: str = Field(min_length=1, max_length=40)

    @field_validator("learner_id")
    @classmethod
    def strip_learner_id(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("learner_id must not be blank")
        return value


class EnrollmentResponse(BaseModel):
    status: Literal["enrolled", "waitlisted"]
    learner_id: str
    available_seats: int
    waitlist_position: int | None = None


class DropResponse(BaseModel):
    status: Literal["dropped"]
    learner_id: str
    promoted_learner: str | None
    available_seats: int


class CourseStatusResponse(BaseModel):
    course_id: str
    course_name: str
    maximum_capacity: int
    enrollment_count: int
    available_seats: int
    enrolled_learners: list[str]
    waitlist: list[str]
    waitlist_count: int


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    detail: ErrorDetail


