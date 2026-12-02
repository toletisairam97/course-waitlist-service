from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.models import (
    CourseStatusResponse,
    DropResponse,
    EnrollmentResponse,
    ErrorResponse,
    LearnerRequest,
)
from app.service import EnrollmentError, EnrollmentService


ERROR_RESPONSES = {
    404: {"model": ErrorResponse, "description": "Unknown learner"},
    409: {"model": ErrorResponse, "description": "Enrollment conflict"},
    422: {"model": ErrorResponse, "description": "Invalid request or prerequisite"},
}


def create_app(service: EnrollmentService | None = None) -> FastAPI:
    enrollment_service = service or EnrollmentService()
    app = FastAPI(title="Course Waitlist API", version="1.0.0")

    @app.exception_handler(EnrollmentError)
    async def handle_enrollment_error(
        _request: Request, error: EnrollmentError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=error.status_code,
            content={"detail": {"code": error.code, "message": str(error)}},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation_error(
        _request: Request, _error: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "detail": {
                    "code": "invalid_request",
                    "message": "Request body is invalid",
                }
            },
        )

    @app.post(
        "/enroll",
        response_model=EnrollmentResponse,
        responses=ERROR_RESPONSES,
    )
    def enroll(request: LearnerRequest) -> EnrollmentResponse:
        return enrollment_service.enroll(request.learner_id)

    @app.post(
        "/drop",
        response_model=DropResponse,
        responses=ERROR_RESPONSES,
    )
    def drop(request: LearnerRequest) -> DropResponse:
        return enrollment_service.drop(request.learner_id)

    @app.get("/course/status", response_model=CourseStatusResponse)
    def get_course_status() -> CourseStatusResponse:
        return enrollment_service.get_course_status()

    return app


app = create_app()