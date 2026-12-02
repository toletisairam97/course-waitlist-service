from app.service import EnrollmentService


def test_successive_drops_promote_waitlist_in_fifo_order() -> None:
    service = EnrollmentService(capacity=2)
    service.enroll("L001")
    service.enroll("L002")
    service.enroll("L003")
    service.enroll("L004")

    first_drop = service.drop("L001")
    second_drop = service.drop("L002")
    status = service.get_course_status()

    assert first_drop.promoted_learner == "L003"
    assert second_drop.promoted_learner == "L004"
    assert status.enrolled_learners == ["L003", "L004"]
    assert status.waitlist == []


def test_ineligible_front_is_skipped_and_retained_in_order() -> None:
    service = EnrollmentService(capacity=1)
    service.enroll("L001")
    service.enroll("L002")
    service.enroll("L003")
    service._set_prerequisite_completed("L002", False)

    result = service.drop("L001")
    status = service.get_course_status()

    assert result.promoted_learner == "L003"
    assert status.enrolled_learners == ["L003"]
    assert status.waitlist == ["L002"]


def test_all_ineligible_waitlisted_learners_leave_seat_available() -> None:
    service = EnrollmentService(capacity=1)
    service.enroll("L001")
    service.enroll("L002")
    service.enroll("L003")
    service._set_prerequisite_completed("L002", False)
    service._set_prerequisite_completed("L003", False)

    result = service.drop("L001")
    status = service.get_course_status()

    assert result.promoted_learner is None
    assert status.available_seats == 1
    assert status.waitlist == ["L002", "L003"]


def test_skipped_learner_retains_priority_after_becoming_eligible() -> None:
    service = EnrollmentService(capacity=1)
    service.enroll("L001")
    service.enroll("L002")
    service.enroll("L003")
    service.enroll("L004")
    service._set_prerequisite_completed("L002", False)

    first_drop = service.drop("L001")
    service._set_prerequisite_completed("L002", True)
    second_drop = service.drop("L003")

    assert first_drop.promoted_learner == "L003"
    assert second_drop.promoted_learner == "L002"
    assert service.get_course_status().waitlist == ["L004"]


def test_new_enrollment_does_not_bypass_eligible_waitlist() -> None:
    service = EnrollmentService(capacity=1)
    service.enroll("L001")
    service.enroll("L002")
    service._set_prerequisite_completed("L002", False)
    service.drop("L001")
    service._set_prerequisite_completed("L002", True)
    status_before_next_operation = service.get_course_status()

    assert status_before_next_operation.available_seats == 1
    assert status_before_next_operation.waitlist == ["L002"]

    result = service.enroll("L003")
    status = service.get_course_status()

    assert result.status == "waitlisted"
    assert status.enrolled_learners == ["L002"]
    assert status.waitlist == ["L003"]


def test_promoted_learner_is_not_left_on_waitlist() -> None:
    service = EnrollmentService(capacity=1)
    service.enroll("L001")
    service.enroll("L002")

    service.drop("L001")
    status = service.get_course_status()

    assert "L002" in status.enrolled_learners
    assert "L002" not in status.waitlist