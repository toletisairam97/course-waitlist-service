import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.service import EnrollmentService


@pytest.fixture
def service() -> EnrollmentService:
    return EnrollmentService()


@pytest.fixture
def client(service: EnrollmentService) -> TestClient:
    return TestClient(create_app(service))