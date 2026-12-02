from fastapi.testclient import TestClient


def test_successful_enrollment_response(client: TestClient) -> None:
    response = client.post("/enroll", json={"learner_id": "L001"})

    assert response.status_code == 200
    assert response.json() == {
        "status": "enrolled",
        "learner_id": "L001",
        "available_seats": 2,
        "waitlist_position": None,
    }


def test_waitlist_response(client: TestClient) -> None:
    for learner_id in ("L001", "L002", "L003"):
        assert client.post("/enroll", json={"learner_id": learner_id}).status_code == 200

    response = client.post("/enroll", json={"learner_id": "L004"})

    assert response.status_code == 200
    assert response.json()["status"] == "waitlisted"
    assert response.json()["waitlist_position"] == 1


def test_drop_promotes_earliest_waitlisted_learner(client: TestClient) -> None:
    for learner_id in ("L001", "L002", "L003", "L004"):
        client.post("/enroll", json={"learner_id": learner_id})

    response = client.post("/drop", json={"learner_id": "L002"})

    assert response.status_code == 200
    assert response.json() == {
        "status": "dropped",
        "learner_id": "L002",
        "promoted_learner": "L004",
        "available_seats": 0,
    }


def test_duplicate_enrollment_returns_conflict_without_state_change(
    client: TestClient,
) -> None:
    client.post("/enroll", json={"learner_id": "L001"})
    before = client.get("/course/status").json()

    response = client.post("/enroll", json={"learner_id": "L001"})

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "already_enrolled"
    assert client.get("/course/status").json() == before


def test_duplicate_waitlist_enrollment_returns_conflict(client: TestClient) -> None:
    for learner_id in ("L001", "L002", "L003", "L004"):
        client.post("/enroll", json={"learner_id": learner_id})
    before = client.get("/course/status").json()

    response = client.post("/enroll", json={"learner_id": "L004"})

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "already_waitlisted"
    assert client.get("/course/status").json() == before


def test_prerequisite_unknown_and_invalid_requests(client: TestClient) -> None:
    before = client.get("/course/status").json()

    prerequisite = client.post("/enroll", json={"learner_id": "L006"})
    unknown = client.post("/enroll", json={"learner_id": "L999"})
    invalid = client.post("/enroll", json={"learner_id": "  "})
    malformed = client.post("/enroll", json={})

    assert prerequisite.status_code == 422
    assert prerequisite.json()["detail"]["code"] == "prerequisite_not_met"
    assert unknown.status_code == 404
    assert unknown.json()["detail"]["code"] == "unknown_learner"
    assert invalid.status_code == 422
    assert malformed.status_code == 422
    assert invalid.json()["detail"] == malformed.json()["detail"] == {
        "code": "invalid_request",
        "message": "Request body is invalid",
    }
    assert client.get("/course/status").json() == before


def test_openapi_documents_custom_error_response_schema(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()

    for path in ("/enroll", "/drop"):
        responses = schema["paths"][path]["post"]["responses"]
        for status_code in ("404", "409", "422"):
            assert responses[status_code]["content"]["application/json"]["schema"] == {
                "$ref": "#/components/schemas/ErrorResponse"
            }

    assert schema["components"]["schemas"]["ErrorResponse"]["properties"] == {
        "detail": {"$ref": "#/components/schemas/ErrorDetail"}
    }


def test_course_status_response(client: TestClient) -> None:
    client.post("/enroll", json={"learner_id": "L001"})

    response = client.get("/course/status")

    assert response.status_code == 200
    assert response.json() == {
        "course_id": "COURSE-001",
        "course_name": "Python Programming",
        "maximum_capacity": 3,
        "enrollment_count": 1,
        "available_seats": 2,
        "enrolled_learners": ["L001"],
        "waitlist": [],
        "waitlist_count": 0,
    }


def test_complete_assessment_workflow(client: TestClient) -> None:
    for learner_id in ("L001", "L002", "L003"):
        assert client.post("/enroll", json={"learner_id": learner_id}).status_code == 200

    fourth = client.post("/enroll", json={"learner_id": "L004"})
    fifth = client.post("/enroll", json={"learner_id": "L005"})
    duplicate_enrolled = client.post("/enroll", json={"learner_id": "L001"})
    duplicate_waitlisted = client.post("/enroll", json={"learner_id": "L005"})
    ineligible = client.post("/enroll", json={"learner_id": "L006"})

    assert fourth.json()["waitlist_position"] == 1
    assert fifth.json()["waitlist_position"] == 2
    assert duplicate_enrolled.status_code == 409
    assert duplicate_waitlisted.status_code == 409
    assert ineligible.status_code == 422

    drop = client.post("/drop", json={"learner_id": "L002"})
    repeated_drop = client.post("/drop", json={"learner_id": "L002"})
    status = client.get("/course/status").json()

    assert drop.json()["promoted_learner"] == "L004"
    assert repeated_drop.status_code == 409
    assert status["enrolled_learners"] == ["L001", "L003", "L004"]
    assert status["waitlist"] == ["L005"]
    assert status["enrollment_count"] == status["maximum_capacity"] == 3
    assert status["available_seats"] == 0