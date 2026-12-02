<<<<<<< HEAD
# Course Waitlist

## Overview

A bounded backend assessment implementation for enrolling learners in one course offering, maintaining a FIFO waitlist, and promoting an eligible learner when an enrolled learner drops.

The configured offering is **COURSE-001, Python Programming**, with a default capacity of 3 and prerequisite `PYTHON-BASICS`. Capacity can be changed when constructing `EnrollmentService`. Learner records are predefined in server-side storage.

## Features

- Enrollment and waitlisting for eligible learners.
- Duplicate enrollment and waitlist rejection without changing queue order.
- Atomic drop and promotion, with prerequisite rechecks at promotion time.
- FIFO handling that skips, but retains, currently ineligible waitlisted learners.
- Consistent status snapshots and structured errors.
- Independent service instances for tests and embedding.

## Technology

Python 3.11+, FastAPI, Pydantic, Uvicorn, pytest, and HTTPX. State is held in process-local memory and guarded by `threading.Lock`.

## Project Structure

```text
app/       API routes, request/response models, service, and in-memory state
tests/     isolated service, API, waitlist, and concurrency tests
docs/      design, AI usage, verification evidence, and limitations
```

## Prerequisites and Installation

Install Python 3.11 or later. From the project root, create a virtual environment and install dependencies.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Linux/macOS:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Start the API

Use a single Uvicorn worker because multiple worker processes do not share the in-memory state or lock.

```sh
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Swagger UI: <http://localhost:8000/docs>

## API Contract

`POST /enroll` accepts `{"learner_id":"L001"}`. `POST /drop` accepts the same body. `GET /course/status` returns course metadata, enrollment count, available seats, enrolled learner IDs, and the ordered waitlist. FastAPI's generated Swagger documentation describes the schemas.

Successful operations return `200`. A new enrollment returns `status: "enrolled"` and the remaining seat count; a full course returns `status: "waitlisted"` and a one-based queue position. A successful drop returns the dropped learner, the promoted learner (or `null`), and available seats.

Errors use a structured `detail` object with a stable `code` and human-readable `message`:

- `404`: unknown learner.
- `409`: already enrolled, already waitlisted, or learner is not currently enrolled when dropped.
- `422`: invalid request data or unmet prerequisite.

Example:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/enroll -ContentType 'application/json' -Body '{"learner_id":"L001"}'
Invoke-RestMethod -Method Get -Uri http://localhost:8000/course/status
Invoke-RestMethod -Method Post -Uri http://localhost:8000/drop -ContentType 'application/json' -Body '{"learner_id":"L001"}'
```

Expected enrollment response:

```json
{"status":"enrolled","learner_id":"L001","available_seats":2,"waitlist_position":null}
```

## Testing

```sh
python -m pytest -v
python -m pytest tests/test_concurrency.py -v
```

## Concurrency and Limitations

One lock protects all state transitions and status snapshots within this process. It prevents local thread races but does not coordinate multiple processes or hosts. State is lost on restart. The implementation supports one course and predefined learners only; it has no authentication, public prerequisite-management API, durable persistence, or background promotion task. See [the design specification](docs/design-specification.md) and [limitations](docs/limitations.md).

## Assessment Records

- [Design specification](docs/design-specification.md)
- [AI usage record](docs/ai-usage-record.md)
- [Verification report](docs/verification-report.md)
- [Limitations](docs/limitations.md)
=======
# course-waitlist-service
AI-assisted course enrollment and FIFO waitlist management service using Python, FastAPI and Pytest.
>>>>>>> b4a036f74f54052b2445fe6370be3f7e4171b5b0
