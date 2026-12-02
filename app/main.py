from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.models import CourseStatusResponse, DropResponse, EnrollmentResponse, LearnerRequest
from app.service import EnrollmentError, EnrollmentService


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

    @app.post("/enroll", response_model=EnrollmentResponse)
    def enroll(request: LearnerRequest) -> EnrollmentResponse:
        return enrollment_service.enroll(request.learner_id)

    @app.post("/drop", response_model=DropResponse)
    def drop(request: LearnerRequest) -> DropResponse:
        return enrollment_service.drop(request.learner_id)

    @app.get("/course/status", response_model=CourseStatusResponse)
    def get_course_status() -> CourseStatusResponse:
        return enrollment_service.get_course_status()

    return app


app = create_app()