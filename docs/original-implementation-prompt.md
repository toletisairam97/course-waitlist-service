# Original Implementation Prompt

The following is the complete original assessment prompt supplied by the user. Content is reproduced from the conversation; Markdown table and code-block formatting is normalized for readability.

# Role
Act as a Senior Software Engineer, Python Backend Developer, and Software Quality Engineer.

Implement an end-to-end solution for the **Focused AI-Assisted Engineering Assessment: Course Waitlist**.

Your objective is to deliver a reliable, maintainable, fully tested, and documented backend feature that satisfies all assessment acceptance criteria. Prioritize correctness, simplicity, engineering quality, and verification over unnecessary features.

# 1. Project Discovery and Requirement Analysis
Before making any changes:

- Inspect the entire existing project directory.
- Identify the programming language, framework, existing architecture, data models, APIs, persistence mechanism, dependencies, and testing conventions.
- Inspect README files and existing documentation.
- Locate and review `Course-Registration-Rubric-Score.md`, if available.
- Identify existing functionality that can be reused.
- Do not overwrite unrelated files or existing functionality.
- If a starter project exists, implement the feature within its existing architecture and technology stack.
- If no starter project exists, use the Python fallback architecture described below.
- If the rubric is unavailable, explicitly document that limitation.
Prepare a concise implementation plan before modifying source files.

# 2. Objective
Implement enrollment, dropping, and FIFO waitlist promotion for one course offering.

The application must allow:

- Eligible learners to enroll when seats are available.
- Eligible learners to join the waitlist when the course is full.
- Enrolled learners to drop the course.
- Automatic promotion of the earliest eligible waitlisted learner when a seat becomes available.
- Prevention of duplicate enrollment and waitlist records.
- Consistent handling of invalid requests and prerequisite failures.
This is a bounded service feature, not a complete course registration platform.

# 3. Technology Stack — Fallback Only
If no starter project is available, use:

- Python 3.11 or later
- FastAPI
- Pydantic
- Uvicorn
- Pytest
- HTTPX for API testing
- In-memory data storage
- Python threading.Lock for concurrency protection
- Python standard logging module where useful
Avoid unnecessary third-party dependencies.

Do not introduce a database, frontend, or deployment infrastructure.

# 4. Functional Requirements

## 4.1 Course Configuration
For the fallback implementation, create one course offering with:

- Course ID: COURSE-001
- Course Name: Python Programming
- Maximum Capacity: 3
- Prerequisite: PYTHON-BASICS
Capacity must be configurable through service initialization so automated tests can use different capacities.

Use predefined learner records instead of implementing learner registration or identity management.

Create the following sample learners:

| Learner ID | Prerequisite completed |
|---|---|
| L001 | Yes |
| L002 | Yes |
| L003 | Yes |
| L004 | Yes |
| L005 | Yes |
| L006 | No |
| L007 | Yes |
| L008 | Yes |

Prerequisite eligibility must be determined from server-side learner records, not from an eligibility flag supplied by the enrollment API caller.

## 4.2 Enrollment
When a learner requests enrollment:

1. Validate the learner identifier.
2. Verify that the learner exists.
3. Check whether the learner is already enrolled.
4. Check whether the learner is already waitlisted.
5. Validate prerequisite eligibility.
6. Respect existing eligible waitlist priority.
7. If a seat is available, enroll the learner.
8. If the course is full, add the eligible learner to the end of the FIFO waitlist.
9. Return a clear and structured operation result.
Duplicate requests must not create duplicate records or modify queue ordering.

An ineligible learner must not be enrolled or newly added to the waitlist.

## 4.3 Drop Enrollment
When a learner requests to drop a course:

1. Validate the learner identifier.
2. Verify that the learner exists.
3. Verify that the learner is currently enrolled.
4. Remove the enrollment.
5. Identify the earliest eligible waitlisted learner.
6. Promote that learner automatically.
7. Remove the promoted learner from the waitlist.
8. Return the dropped learner and promotion details.
Invalid drops, repeated drops, and drop requests from waitlisted-only learners must return clear results without modifying state.

Dropping an enrolled learner and promoting a waitlisted learner must be performed as one atomic operation.

## 4.4 FIFO Waitlist Promotion
Implement a First In, First Out waitlist.

Use the following documented eligibility policy:

- Learners must satisfy prerequisites when initially joining the waitlist.
- Eligibility must be checked again during promotion.
- A learner who becomes ineligible after joining the waitlist must be skipped but retained in their original relative queue position.
- Continue scanning the waitlist until the earliest eligible learner is found.
- Promote the earliest eligible learner.
- Remove only the promoted learner from the queue.
- Preserve the relative ordering of all remaining learners.
- If no eligible learner exists, leave the seat available.
- New enrollment requests must not bypass earlier eligible waitlisted learners when seats are available.
- If a previously ineligible waitlisted learner becomes eligible, their original queue priority must be preserved for subsequent promotion opportunities.
Do not implement a configurable policy engine.

Do not implement a public prerequisite-management API. Eligibility changes may be simulated through controlled service or test fixtures to verify promotion behavior.

# 5. Data Model
For the fallback implementation, create simple models representing:

## Course

- course_id
- course_name
- capacity
- prerequisite

## Learner

- learner_id
- learner_name
- completed_prerequisites

## Enrollment State

- Enrolled learner identifiers

## Waitlist State

- Ordered collection of waitlisted learner identifiers
Use appropriate Python data structures to guarantee uniqueness and preserve FIFO ordering.

Keep the data model proportionate to a single course offering.

Avoid unnecessary abstraction layers, repositories, factories, or enterprise design patterns.

# 6. Business Logic
Implement a dedicated enrollment service with clearly defined responsibilities.

Suggested methods:

- enroll(learner_id)
- drop(learner_id)
- is_eligible(learner_id)
- get_course_status()
- _promote_waitlisted()
Internal method names may be adjusted to match existing project conventions.

Maintain the following invariants:

1. Enrollment count must never exceed course capacity.
2. Enrollment count must never be negative.
3. A learner cannot appear more than once in enrollment.
4. A learner cannot appear more than once in the waitlist.
5. A learner cannot be enrolled and waitlisted simultaneously.
6. Every enrolled or waitlisted learner must exist in the learner store.
7. Ineligible learners must never be newly enrolled or promoted.
8. Eligible learners must be promoted according to FIFO ordering.
9. Invalid operations must not corrupt or unexpectedly modify state.
10. Available seats must always equal capacity minus enrollment count.
Do not expose mutable internal state directly to callers.

# 7. Concurrency and Atomicity
If the starter project already uses database transactions or locking, preserve its existing approach.

For the in-memory fallback:

- Use one shared threading lock for service state.
- Protect the complete enrollment operation with the lock.
- Protect the complete drop and promotion operation with the lock.
- Protect consistent status snapshots.
- Ensure any controlled eligibility changes use the same synchronization approach.
- Avoid nested lock acquisition and potential deadlocks.
- Ensure simultaneous enrollment requests cannot exceed capacity.
- Ensure concurrent drop and enrollment requests cannot bypass eligible waitlisted learners.
- Ensure concurrent duplicate requests cannot create duplicate records.
Document that the in-memory lock provides protection within a single application process only.

Do not claim distributed concurrency support.

# 8. REST API Implementation
If using the FastAPI fallback, implement only the following endpoints.

## POST /enroll
Request:

```json
{
  "learner_id": "L001"
}
```
Successful enrollment response example:

```json
{
  "status": "enrolled",
  "learner_id": "L001",
  "available_seats": 2
}
```
Waitlist response example:

```json
{
  "status": "waitlisted",
  "learner_id": "L004",
  "waitlist_position": 1
}
```

## POST /drop
Request:

```json
{
  "learner_id": "L002"
}
```
Successful response example:

```json
{
  "status": "dropped",
  "learner_id": "L002",
  "promoted_learner": "L004",
  "available_seats": 0
}
```
If no learner is promoted, return null for the promotion field.

## GET /course/status
Return:

- Course ID
- Course name
- Maximum capacity
- Enrollment count
- Available seats
- Enrolled learners
- Ordered waitlist
- Waitlist count
Use consistent response models and meaningful HTTP status codes.

Suggested HTTP status codes:

- 200: Successful operation or status retrieval
- 404: Unknown learner
- 409: Duplicate enrollment, duplicate waitlist request, or invalid drop
- 422: Invalid request body or prerequisite failure
Document the final API contract and status-code decisions.

Use FastAPI's automatically generated Swagger documentation.

Do not build a separate frontend.

# 9. Project Structure
If no starter project exists, use the following structure:

```text
course-waitlist/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── service.py
│   └── storage.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_enrollment.py
│   ├── test_waitlist.py
│   ├── test_api.py
│   └── test_concurrency.py
├── docs/
│   ├── design-specification.md
│   ├── ai-usage-record.md
│   ├── verification-report.md
│   └── limitations.md
├── .gitignore
├── requirements.txt
└── README.md
```
Adjust this structure if the existing starter project has established conventions.

Avoid unnecessary files and duplicated documentation.

# 10. Automated Testing
Implement focused automated tests using the existing test framework or Pytest for the fallback implementation.

Tests must be isolated and must not depend on execution order or shared state from previous tests.

Cover at least the following scenarios:

## Enrollment Tests

- Eligible learner enrolls when capacity is available.
- Eligible learner joins waitlist when capacity is full.
- Duplicate enrollment is rejected without modifying state.
- Duplicate waitlist request is rejected without changing queue position.
- Ineligible learner is rejected when seats are available.
- Ineligible learner is rejected when the course is full.
- Unknown learner is rejected.
- Invalid or empty learner identifier is rejected.
- Enrollment never exceeds capacity.

## Drop Tests

- Enrolled learner successfully drops.
- Dropping without a waitlist leaves an available seat.
- Dropping with a waitlist automatically promotes the earliest eligible learner.
- Repeated drop is rejected without modifying state.
- Dropping an unknown learner is rejected.
- Dropping a waitlisted-only learner is rejected.

## FIFO and Eligibility Tests

- Multiple learners are promoted in FIFO order across successive drops.
- Ineligible learner at the front of the waitlist is skipped.
- Skipped learner remains in their original relative queue position.
- Earliest eligible learner behind an ineligible learner is promoted.
- If all waitlisted learners are ineligible, the seat remains available.
- Previously skipped learner retains queue priority after becoming eligible.
- New enrollment requests cannot bypass earlier eligible waitlisted learners.
- Promoted learner is removed from the waitlist.
- No learner is enrolled and waitlisted simultaneously.

## Concurrency Tests

- Multiple simultaneous requests compete for one available seat.
- Exactly one learner obtains the final available seat.
- Other eligible learners join the waitlist once.
- Concurrent duplicate enrollment requests do not create duplicate records.
- Concurrent drop and enrollment operations preserve capacity and waitlist priority.
Use synchronization primitives such as threading.Barrier where appropriate.

Avoid relying on arbitrary sleep durations for concurrency correctness.

## API Tests

- Successful enrollment response.
- Successful waitlist response.
- Successful drop and promotion response.
- Duplicate request response.
- Prerequisite failure response.
- Unknown learner response.
- Invalid request body response.
- Course status response.
For rejected operations, verify that the enrollment and waitlist state remains unchanged.

Assert relevant invariants after state-changing operations.

Do not write superficial tests that only verify HTTP status codes.

# 11. Code Quality Requirements
Follow clean engineering practices:

- Use meaningful variable and function names.
- Use Python type hints.
- Use concise docstrings for important business logic.
- Keep business logic separate from HTTP routing.
- Avoid unnecessary code duplication.
- Use consistent exception or result handling.
- Validate input appropriately.
- Avoid broad exception handling that hides errors.
- Do not use hardcoded credentials or secrets.
- Avoid unnecessary global mutable state.
- Keep service instances independently testable.
- Do not overengineer the solution.

# 12. Design Specification
Create `docs/design-specification.md`.

Include:

1. Objective and scope.
2. Existing project analysis or fallback decision.
3. Functional requirements.
4. Architecture and service boundaries.
5. Relevant data models.
6. API contract.
7. Prerequisite assumptions.
8. FIFO waitlist promotion policy.
9. Handling of ineligible waitlisted learners.
10. Enrollment and capacity invariants.
11. Enrollment and drop workflows.
12. Concurrency and locking approach.
13. Persistence approach.
14. Error handling.
15. Key engineering decisions and tradeoffs.
16. Limitations and follow-up risks.
Include a simple Mermaid architecture diagram and enrollment/drop flow diagrams if useful.

Keep the specification proportionate to this bounded feature.

# 13. AI Prompt and Usage Record
Create `docs/ai-usage-record.md`.

This is a mandatory assessment deliverable.

Record actual AI-assisted engineering activities, including:

- AI tool used.
- Actual prompt submitted.
- Relevant AI response excerpts or summaries.
- Suggestions generated.
- Files or design decisions affected.
- Whether each suggestion is proposed, accepted, edited, or rejected.
- Reasoning behind decisions where genuinely available.
- Verification commands executed.
- Actual verification results.
- Outstanding human review requirements.
Include the current master prompt as an actual AI interaction.

Document AI-assisted activities such as:

- Requirement analysis.
- Architecture design.
- Implementation.
- Edge-case identification.
- Concurrency analysis.
- Automated test development.
- Code review.
- Documentation.
Clearly distinguish between:

- AI-generated implementation.
- AI-performed verification.
- Candidate-performed independent review.
Do not fabricate human decisions, candidate approvals, independent verification, previous prompts, test results, or review evidence.

Where candidate review has not occurred, explicitly mark the item as **Pending candidate review**.

Provide a candidate review section that I can complete after independently reviewing and executing the implementation.

Do not include credentials, secrets, or sensitive information.

# 14. Setup and Run Instructions
Create a professional README.md containing:

- Project overview.
- Assessment objective.
- Features implemented.
- Technology stack.
- Project structure.
- Prerequisites.
- Installation instructions.
- Windows PowerShell setup.
- Linux/macOS setup.
- Application startup instructions.
- Swagger URL.
- Example API requests.
- Expected responses.
- Automated testing instructions.
- Concurrency approach.
- Known limitations.
- Links to design and AI usage documentation.
For the Python fallback, include the following commands.

Create a virtual environment:

```text
python -m venv .venv
```
Activate on Windows:

```text
.\.venv\Scripts\Activate.ps1
```
Activate on Linux/macOS:

```text
source .venv/bin/activate
```
Install dependencies:

```text
python -m pip install -r requirements.txt
```
Start the application:

```text
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Swagger:

```text
http://localhost:8000/docs
```
Run tests:

```text
python -m pytest -v
```
Run concurrency tests:

```text
python -m pytest tests/test_concurrency.py -v
```
Use a single Uvicorn worker for the in-memory implementation.

Ensure the documented commands match the actual implementation.

# 15. Verification and Acceptance Criteria Mapping
Create `docs/verification-report.md`.

Map every assessment acceptance criterion to:

- Implementation file.
- Relevant function or method.
- Automated test name.
- Verification command.
- Actual verification result.
- Remaining risks, if any.
Execute the automated tests in the available environment.

If tests fail:

1. Analyze the root cause.
2. Correct the implementation or test where justified.
3. Rerun the affected tests.
4. Rerun the complete test suite.
5. Document significant fixes.
Do not weaken tests merely to make them pass.

Where practical, manually verify the complete API workflow:

1. Enroll L001.
2. Enroll L002.
3. Enroll L003.
4. Enroll L004 and verify waitlist position 1.
5. Enroll L005 and verify waitlist position 2.
6. Attempt duplicate enrollment.
7. Attempt duplicate waitlist enrollment.
8. Attempt enrollment for L006 and verify prerequisite rejection.
9. Drop L002.
10. Verify L004 is promoted.
11. Verify L005 remains waitlisted.
12. Repeat the drop request and verify rejection.
13. Verify final capacity and enrollment state.
Record actual results only.

If dependencies cannot be installed or tests cannot be executed due to environment restrictions, document the blocker clearly. Do not claim successful verification.

# 16. Limitations and Follow-Up Risks
Document relevant limitations, including:

- In-memory data is lost when the application restarts.
- Only one course offering is supported.
- Learner data is predefined.
- Authentication and authorization are outside scope.
- Threading locks protect only a single process.
- Multiple application workers do not share in-memory state.
- Eligibility changes are not exposed through a public API.
- Retained ineligible learners may remain waiting indefinitely.
- No background promotion process is implemented.
Only include limitations that apply to the final implementation.

# 17. Scope Boundaries
Do not implement:

- Frontend applications.
- React, Angular, or Vue.
- Course catalog.
- Payment processing.
- Authentication or identity integrations.
- Multi-course or multi-term registration.
- PostgreSQL, MySQL, MongoDB, or Redis unless already required by the starter.
- Docker or Docker Compose.
- Kubernetes.
- Terraform.
- AWS infrastructure.
- CI/CD pipelines.
- Email or notification services.
- Background workers.
- Configurable prerequisite policy engines.
- Unrelated registration features.
Do not expand the assignment beyond its acceptance criteria.

# 18. Final Engineering Review
After implementation, perform a complete review against the original requirements.

Specifically check:

- Capacity violations.
- Duplicate records.
- FIFO ordering.
- Prerequisite validation.
- Ineligible learner handling.
- Race conditions.
- Deadlocks.
- Invalid request handling.
- Repeated drops.
- Test isolation.
- Missing edge cases.
- Documentation accuracy.
- Unnecessary complexity.
- Unrelated changes.
Inspect the final Git diff if Git is available.

Do not commit, push, or publish changes without explicit permission.

If the rubric file is available, evaluate the implementation against the rubric using actual evidence. Clearly identify this as an AI-assisted preliminary evaluation, not an official assessment score.

# 19. Execution Instructions
Work autonomously through the following phases:

Phase 1: Inspect the existing project.

Phase 2: Analyze requirements and document assumptions.

Phase 3: Prepare the implementation plan.

Phase 4: Implement models and storage.

Phase 5: Implement enrollment, dropping, and waitlist promotion.

Phase 6: Implement API endpoints.

Phase 7: Implement automated tests.

Phase 8: Execute tests and resolve failures.

Phase 9: Perform engineering review.

Phase 10: Generate all required documentation.

Phase 11: Perform final verification.

Phase 12: Provide a completion summary and candidate review checklist.

Do not stop after generating a plan. Implement the complete solution in the current workspace and execute the available verification commands.

If a significant ambiguity cannot be resolved from the assessment or starter project, state the assumption or request clarification where necessary.

# 20. Final Completion Report
At the end, provide a concise report containing:

- Starter project analysis.
- Architecture selected.
- Files created or modified.
- Features implemented.
- Acceptance criteria coverage.
- Number of tests executed.
- Number of tests passed, failed, or skipped.
- Actual verification commands and results.
- Bugs identified and fixed during review.
- AI-assisted engineering contributions.
- Important assumptions and decisions.
- Known limitations.
- Setup and execution commands.
- Pending candidate review activities.
- Submission readiness.
Do not claim the assessment is fully verified if required checks remain incomplete.

The final solution must be runnable, understandable, maintainable, appropriately scoped, and supported by genuine verification evidence.

Begin by inspecting the current workspace and proceed with the complete implementation.
