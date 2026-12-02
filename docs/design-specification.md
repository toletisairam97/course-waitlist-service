# Course Waitlist Design Specification

## Objective and Scope

Provide enrollment, drop, prerequisite checks, and automatic FIFO promotion for one Python course offering. This is a bounded service feature; it does not provide course discovery, identity management, or multiple offerings.

## Existing Project Analysis

The workspace contained a small untracked FastAPI/Pydantic scaffold with thread-safe in-memory course CRUD and enrollment tests. It had no learner registry, prerequisite model, dropping, or promotion. No `Course-Registration-Rubric-Score.md` was found, so no rubric-based score is claimed. The fallback stack was retained; routes and models were changed to the assessment's single-offering contract.

## Architecture and Data

`app/main.py` exposes only the three required HTTP routes and maps service errors to HTTP responses. `app/service.py` owns validation and atomic business transitions. `app/storage.py` initializes the offering, eight predefined learners, enrollment map, waitlist, and one shared lock. `app/models.py` defines immutable course/learner records and Pydantic request/response schemas.

The default course is `COURSE-001` (Python Programming), capacity 3, prerequisite `PYTHON-BASICS`. `EnrollmentService(capacity=...)` configures test or embedded instances. `L001` through `L005`, `L007`, and `L008` have completed the prerequisite; `L006` has not. Eligibility always comes from these server-side records.

```mermaid
flowchart LR
	Client --> API[FastAPI routes]
	API --> Service[EnrollmentService]
	Service --> Lock[Shared threading.Lock]
	Lock --> State[Course, learners, enrolled map, FIFO list]
```

## API Contract

| Method and path | Request | Success |
|---|---|---|
| `POST /enroll` | `{"learner_id":"L001"}` | `200`, `status` enrolled or waitlisted, learner ID, available seats, optional one-based waitlist position |
| `POST /drop` | `{"learner_id":"L002"}` | `200`, dropped learner, promoted learner or `null`, available seats |
| `GET /course/status` | None | `200`, course ID/name/capacity, enrollment count, available seats, enrolled IDs, ordered waitlist and count |

Errors have `{"detail":{"code":string,"message":string}}`: `404` for an unknown learner; `409` for duplicate enrollment, duplicate waitlist request, or a learner who is not enrolled at drop time; `422` for malformed/blank IDs and unmet prerequisites. Successful state-changing operations use `200` as requested by the assessment.

## Enrollment and Drop Workflows

Enrollment validates learner existence, duplicate state, and prerequisite eligibility under the lock. It first fills any open seats from the eligible waitlist, then enrolls the caller if a seat remains; otherwise it appends the caller to the queue. This prevents a new request from bypassing a previously eligible learner.

Drop validates the learner and enrolled state, removes that enrollment, then scans the waitlist while still holding the same lock. The eligible learner with the earliest queue position is moved into enrollment. If no queued learner is eligible, the seat remains open.

```mermaid
flowchart TD
	A[Enroll request] --> B{Known learner?}
	B -- no --> E[404]
	B -- yes --> C{Already enrolled or queued?}
	C -- yes --> F[409]
	C -- no --> D{Prerequisite met?}
	D -- no --> G[422]
	D -- yes --> H[Promote eligible queued learners first]
	H --> I{Seat available?}
	I -- yes --> J[Enroll learner]
	I -- no --> K[Append learner to FIFO queue]
```

```mermaid
flowchart TD
	A[Drop request] --> B{Known and enrolled?}
	B -- no --> C[404 or 409; no state change]
	B -- yes --> D[Remove learner]
	D --> E[Scan queue in order]
	E --> F{Eligible learner found?}
	F -- yes --> G[Promote first eligible; remove only that entry]
	F -- no --> H[Leave seat open; retain queue]
```

## FIFO Eligibility Policy

Eligibility is checked both when joining and during promotion. A learner who becomes ineligible after joining is skipped, retained at the same relative queue position, and reconsidered on later promotion opportunities. Scanning continues until an eligible learner is found; only that learner is removed and promoted. If an earlier skipped learner becomes eligible again, their preserved position gives them priority over later eligible learners. No configurable policy engine or public prerequisite-management endpoint is provided.

Changing eligibility does not itself trigger promotion. A retained learner who becomes eligible is considered on the next valid, non-duplicate enrollment request or successful drop. For example, an enrollment request that arrives after eligibility is restored promotes the earlier waitlisted learner before admitting the new requester.

## Invariants

- Enrollment count stays between zero and capacity; available seats are capacity minus enrollment count.
- Enrollment and waitlist collections each contain unique learner IDs.
- A learner cannot be enrolled and waitlisted simultaneously.
- Only known learners can enter either collection; ineligible learners cannot newly enroll or be promoted.
- Rejected operations do not change state or queue order.
- Snapshots return copied lists and immutable Pydantic response objects, not internal collections.

## Concurrency and Persistence

One standard `threading.Lock` on the storage instance is shared by the service. Enrollment (including duplicate/eligibility checks and insertion), drop plus promotion, test-controlled prerequisite changes, and status snapshots are performed under the lock. Helpers called inside a transition do not acquire the lock again, avoiding nested acquisition. `Barrier` tests exercise simultaneous calls without timing sleeps.

Storage is in memory and local to one process. The lock does not coordinate multiple Uvicorn workers, processes, or hosts. One worker is required for coherent runtime state. Data is discarded on restart.

## Engineering Decisions, Errors, and Risks

The state model is deliberately proportionate to one offering: an insertion-ordered dictionary provides unique enrolled IDs, while a list provides FIFO order and permits retaining skipped entries. Domain errors carry a stable code and status for the API handler. The main tradeoff is volatile, single-process storage; durable or distributed use would require a transactional persistence design outside this assessment's scope. Other limitations are listed in [limitations.md](limitations.md).