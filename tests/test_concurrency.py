from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from app.service import EnrollmentError, EnrollmentService


@pytest.mark.timeout(20, method="thread")
def test_simultaneous_enrollment_requests_compete_for_capacity() -> None:
    service = EnrollmentService(capacity=1)
    eligible_learner_numbers = (1, 2, 3, 4, 5, 7, 8)
    barrier = Barrier(len(eligible_learner_numbers))

    def enroll(number: int) -> str:
        barrier.wait(timeout=10)
        return service.enroll(f"L{number:03d}").status

    with ThreadPoolExecutor(max_workers=len(eligible_learner_numbers)) as executor:
        futures = [executor.submit(enroll, number) for number in eligible_learner_numbers]
        statuses = [future.result(timeout=15) for future in futures]

    result = service.get_course_status()
    assert statuses.count("enrolled") == 1
    assert statuses.count("waitlisted") == len(eligible_learner_numbers) - 1
    assert result.enrollment_count == 1
    assert len(result.waitlist) == len(eligible_learner_numbers) - 1
    assert result.available_seats == 0


@pytest.mark.timeout(20, method="thread")
def test_concurrent_duplicate_requests_create_one_record() -> None:
    service = EnrollmentService(capacity=2)
    barrier = Barrier(8)

    def enroll() -> str:
        barrier.wait(timeout=10)
        try:
            service.enroll("L001")
            return "created"
        except EnrollmentError:
            return "rejected"

    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(enroll) for _ in range(8)]
        results = [future.result(timeout=15) for future in futures]

    status = service.get_course_status()
    assert results.count("created") == 1
    assert results.count("rejected") == 7
    assert status.enrolled_learners == ["L001"]
    assert status.waitlist == []


@pytest.mark.timeout(20, method="thread")
def test_concurrent_drop_and_enrollment_preserve_waitlist_priority() -> None:
    service = EnrollmentService(capacity=1)
    service.enroll("L001")
    service.enroll("L002")
    barrier = Barrier(2)

    def drop() -> None:
        barrier.wait(timeout=10)
        service.drop("L001")

    def enroll() -> None:
        barrier.wait(timeout=10)
        service.enroll("L003")

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(drop), executor.submit(enroll)]
        for future in futures:
            future.result(timeout=15)

    status = service.get_course_status()
    assert status.enrolled_learners == ["L002"]
    assert status.waitlist == ["L003"]
    assert status.enrollment_count == 1
    assert status.available_seats == 0