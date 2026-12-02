import pytest

from app.service import EnrollmentError, EnrollmentService


def assert_invariants(service: EnrollmentService) -> None:
    status = service.get_course_status()
    assert status.enrollment_count <= status.maximum_capacity
    assert status.available_seats == status.maximum_capacity - status.enrollment_count
    assert len(status.enrolled_learners) == len(set(status.enrolled_learners))
    assert len(status.waitlist) == len(set(status.waitlist))
    assert not set(status.enrolled_learners).intersection(status.waitlist)


@pytest.mark.parametrize("capacity", [0, -1, 1.5, True, "2", None])
def test_capacity_must_be_a_positive_integer(capacity: object) -> None:
    with pytest.raises(ValueError, match="positive integer"):
        EnrollmentService(capacity=capacity)


def test_eligible_learner_enrolls_with_available_capacity() -> None:
    service = EnrollmentService(capacity=2)

    result = service.enroll("L001")

    assert result.status == "enrolled"
    assert result.available_seats == 1
    assert service.get_course_status().enrolled_learners == ["L001"]
    assert_invariants(service)


def test_eligible_learner_joins_full_course_waitlist() -> None:
    service = EnrollmentService(capacity=1)
    service.enroll("L001")

    result = service.enroll("L002")

    assert result.status == "waitlisted"
    assert result.waitlist_position == 1
    assert service.get_course_status().waitlist == ["L002"]
    assert_invariants(service)


def test_duplicate_enrollment_is_rejected_without_state_change() -> None:
    service = EnrollmentService(capacity=2)
    service.enroll("L001")
    before = service.get_course_status()

    with pytest.raises(EnrollmentError, match="already enrolled"):
        service.enroll("L001")

    assert service.get_course_status() == before
    assert_invariants(service)


def test_duplicate_waitlist_request_preserves_queue_position() -> None:
    service = EnrollmentService(capacity=1)
    service.enroll("L001")
    service.enroll("L002")
    service.enroll("L003")
    before = service.get_course_status()

    with pytest.raises(EnrollmentError, match="already waitlisted"):
        service.enroll("L002")

    assert service.get_course_status() == before
    assert_invariants(service)


@pytest.mark.parametrize("full", [False, True])
def test_ineligible_learner_is_rejected_with_seat_or_full(full: bool) -> None:
    service = EnrollmentService(capacity=1)
    if full:
        service.enroll("L001")
    before = service.get_course_status()

    with pytest.raises(EnrollmentError, match="prerequisite"):
        service.enroll("L006")

    assert service.get_course_status() == before
    assert_invariants(service)


def test_unknown_learner_and_blank_identifier_are_rejected() -> None:
    service = EnrollmentService()

    with pytest.raises(EnrollmentError) as unknown:
        service.enroll("L999")
    with pytest.raises(EnrollmentError) as blank:
        service.enroll("  ")

    assert unknown.value.status_code == 404
    assert blank.value.status_code == 422
    assert_invariants(service)


def test_drop_without_waitlist_leaves_available_seat() -> None:
    service = EnrollmentService(capacity=1)
    service.enroll("L001")

    result = service.drop("L001")

    assert result.promoted_learner is None
    assert result.available_seats == 1
    assert service.get_course_status().enrolled_learners == []
    assert_invariants(service)


def test_repeated_drop_and_waitlisted_only_drop_preserve_state() -> None:
    service = EnrollmentService(capacity=1)
    service.enroll("L001")
    service.enroll("L002")
    with pytest.raises(EnrollmentError, match="not currently enrolled"):
        service.drop("L002")
    assert service.get_course_status().waitlist == ["L002"]
    dropped = service.drop("L001")
    after_first_drop = service.get_course_status()
    with pytest.raises(EnrollmentError, match="not currently enrolled"):
        service.drop("L001")

    assert service.get_course_status() == after_first_drop
    assert dropped.promoted_learner == "L002"
    assert after_first_drop.waitlist == []
    assert_invariants(service)


def test_drop_of_unknown_learner_is_rejected() -> None:
    with pytest.raises(EnrollmentError) as error:
        EnrollmentService().drop("L999")

    assert error.value.status_code == 404