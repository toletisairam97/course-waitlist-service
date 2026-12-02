from app.models import CourseStatusResponse, DropResponse, EnrollmentResponse, Learner
from app.storage import InMemoryStorage


class EnrollmentError(Exception):
    def __init__(self, code: str, message: str, status_code: int) -> None:
        super().__init__(message)
        self.code = code
        self.status_code = status_code


class EnrollmentService:
    """Apply enrollment and drop transitions atomically to one course offering."""

    def __init__(self, capacity: int = 3, storage: InMemoryStorage | None = None) -> None:
        self._storage = storage or InMemoryStorage(capacity)

    def enroll(self, learner_id: str) -> EnrollmentResponse:
        with self._storage._lock:
            learner = self._get_learner(learner_id)
            if learner.learner_id in self._storage._enrolled:
                raise EnrollmentError("already_enrolled", "Learner is already enrolled", 409)
            if learner.learner_id in self._storage._waitlist:
                raise EnrollmentError("already_waitlisted", "Learner is already waitlisted", 409)
            if not self._is_eligible(learner):
                raise EnrollmentError(
                    "prerequisite_not_met",
                    "Learner has not completed the course prerequisite",
                    422,
                )

            self._promote_waitlisted()
            course = self._storage._course
            if len(self._storage._enrolled) < course.capacity:
                self._storage._enrolled[learner.learner_id] = None
                return EnrollmentResponse(
                    status="enrolled",
                    learner_id=learner.learner_id,
                    available_seats=course.capacity - len(self._storage._enrolled),
                )

            self._storage._waitlist.append(learner.learner_id)
            return EnrollmentResponse(
                status="waitlisted",
                learner_id=learner.learner_id,
                available_seats=course.capacity - len(self._storage._enrolled),
                waitlist_position=len(self._storage._waitlist),
            )

    def drop(self, learner_id: str) -> DropResponse:
        with self._storage._lock:
            learner = self._get_learner(learner_id)
            if learner.learner_id not in self._storage._enrolled:
                raise EnrollmentError("not_enrolled", "Learner is not currently enrolled", 409)

            del self._storage._enrolled[learner.learner_id]
            promoted = self._promote_waitlisted(limit=1)
            course = self._storage._course
            return DropResponse(
                status="dropped",
                learner_id=learner.learner_id,
                promoted_learner=promoted,
                available_seats=course.capacity - len(self._storage._enrolled),
            )

    def get_course_status(self) -> CourseStatusResponse:
        with self._storage._lock:
            course = self._storage._course
            enrolled = list(self._storage._enrolled)
            waitlist = list(self._storage._waitlist)
            return CourseStatusResponse(
                course_id=course.course_id,
                course_name=course.course_name,
                maximum_capacity=course.capacity,
                enrollment_count=len(enrolled),
                available_seats=course.capacity - len(enrolled),
                enrolled_learners=enrolled,
                waitlist=waitlist,
                waitlist_count=len(waitlist),
            )

    def is_eligible(self, learner_id: str) -> bool:
        with self._storage._lock:
            learner = self._get_learner(learner_id)
            return self._is_eligible(learner)

    def _set_prerequisite_completed(self, learner_id: str, completed: bool) -> None:
        """Controlled hook for tests; prerequisite changes have no public API."""
        with self._storage._lock:
            learner = self._get_learner(learner_id)
            prerequisites = set(learner.completed_prerequisites)
            prerequisite = self._storage._course.prerequisite
            if completed:
                prerequisites.add(prerequisite)
            else:
                prerequisites.discard(prerequisite)
            self._storage._learners[learner.learner_id] = type(learner)(
                learner_id=learner.learner_id,
                learner_name=learner.learner_name,
                completed_prerequisites=frozenset(prerequisites),
            )

    def _get_learner(self, learner_id: str) -> Learner:
        if not isinstance(learner_id, str) or not learner_id.strip():
            raise EnrollmentError("invalid_learner_id", "learner_id must not be blank", 422)
        learner = self._storage._learners.get(learner_id.strip())
        if learner is None:
            raise EnrollmentError("unknown_learner", "Learner does not exist", 404)
        return learner

    def _is_eligible(self, learner: Learner) -> bool:
        return self._storage._course.prerequisite in learner.completed_prerequisites

    def _promote_waitlisted(self, limit: int | None = None) -> str | None:
        """Promote eligible learners in FIFO order, retaining skipped entries."""
        promoted_first = None
        promotions = 0
        course = self._storage._course
        while (
            self._storage._waitlist
            and len(self._storage._enrolled) < course.capacity
            and (limit is None or promotions < limit)
        ):
            promoted_index = next(
                (
                    index
                    for index, learner_id in enumerate(self._storage._waitlist)
                    if self._is_eligible(self._storage._learners[learner_id])
                ),
                None,
            )
            if promoted_index is None:
                break
            learner_id = self._storage._waitlist.pop(promoted_index)
            self._storage._enrolled[learner_id] = None
            promoted_first = promoted_first or learner_id
            promotions += 1
        return promoted_first