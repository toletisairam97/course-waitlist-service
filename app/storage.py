from threading import Lock

from app.models import Course, Learner


class InMemoryStorage:
    """Mutable process-local state; service operations guard it with this lock."""

    def __init__(self, capacity: int = 3) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive integer")

        self._lock = Lock()
        self._course = Course(
            course_id="COURSE-001",
            course_name="Python Programming",
            capacity=capacity,
            prerequisite="PYTHON-BASICS",
        )
        self._learners = {
            f"L{number:03d}": Learner(
                learner_id=f"L{number:03d}",
                learner_name=f"Learner {number:03d}",
                completed_prerequisites=(
                    frozenset({"PYTHON-BASICS"}) if number != 6 else frozenset()
                ),
            )
            for number in range(1, 9)
        }
        self._enrolled: dict[str, None] = {}
        self._waitlist: list[str] = []