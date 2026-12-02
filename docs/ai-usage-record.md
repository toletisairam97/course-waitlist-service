# AI Usage Record

## Tool and Provenance

Tool: GitHub Copilot in VS Code, used in this conversation. The code, tests, and documentation below were generated or edited with AI assistance. This record distinguishes those actions from candidate review; **candidate review is pending**.

## Actual Prompts

### Earlier scaffold request

The earlier user request was the project tree, beginning `course-waitlist/` and listing `app/{__init__.py,main.py,models.py,service.py,storage.py}`, `tests/{__init__.py,test_enrollment.py,test_concurrency.py}`, `docs/{design-specification.md,ai-usage-record.md}`, `.gitignore`, `requirements.txt`, and `README.md`. That request led to the initial generic course CRUD scaffold.

### Current master prompt

The current actual user prompt was the full attachment **“Focused AI-Assisted Engineering Assessment: Course Waitlist”**, submitted in this conversation. Its opening text was:

> # Role
> Act as a Senior Software Engineer, Python Backend Developer, and Software Quality Engineer.
>
> Implement an end-to-end solution for the **Focused AI-Assisted Engineering Assessment: Course Waitlist**.
>
> Your objective is to deliver a reliable, maintainable, fully tested, and documented backend feature that satisfies all assessment acceptance criteria. Prioritize correctness, simplicity, engineering quality, and verification over unnecessary features.

The actual attachment then supplied 20 numbered sections covering repository discovery, the single-course objective, fallback stack, course/learner seed data, enrollment, drop and FIFO eligibility rules, state invariants, atomic locking, exact FastAPI routes/statuses, project structure, test matrix, design specification, AI record, setup instructions, evidence mapping, limitations, scope boundaries, review checklist, execution phases, and final report. It ended with: “Begin by inspecting the current workspace and proceed with the complete implementation.” The complete prompt is preserved as the actual user message in the Copilot conversation transcript; this record identifies that prompt rather than silently presenting a shortened paraphrase as verbatim.

## AI-Assisted Activities

| Activity | AI response or suggestion | Files/design affected | Disposition |
|---|---|---|---|
| Requirement analysis | Inspected the existing scaffold and found no rubric file. Identified that the old arbitrary-course API lacked learner records, prerequisite checks, drop, and promotion. | `app/main.py`, models, service, tests, documentation | Accepted; implementation narrowed to the assessment's single-offering scope. |
| Architecture | Keep FastAPI/Pydantic and in-memory storage; use one `threading.Lock` for state transitions and status snapshots; keep eligibility and FIFO policy in the service. | `app/storage.py`, `app/service.py` | Accepted and implemented. |
| Implementation | Seed COURSE-001 and L001-L008; structure errors with code/message/status; return copied status lists; atomically drop and scan/promo the earliest eligible waitlisted learner. | `app/models.py`, `app/storage.py`, `app/service.py`, `app/main.py` | Applied by AI; pending candidate review. |
| Edge cases | Preserve skipped ineligible learners, recheck eligibility at promotion, prevent new enrollments bypassing an eligible queue, reject duplicate and invalid drops without mutation. | `app/service.py`, `tests/test_waitlist.py`, `tests/test_enrollment.py` | Accepted and covered by tests. |
| Concurrency analysis | Use one lock over complete operations and `Barrier` tests instead of timing sleeps. | `app/service.py`, `tests/test_concurrency.py` | Accepted and implemented. |
| Test development | Add isolated fixtures and service, API, promotion, and concurrent operation tests, including the requested L001-L005 workflow. | `tests/conftest.py`, `tests/test_*.py` | Applied by AI; results recorded below. |
| Documentation | Document API codes, FIFO rules, single-process limitation, and the absence of the rubric. | `README.md`, `docs/*.md` | Applied by AI; pending candidate review. |
| Dependency review | Replace an environment-style list of transitive pins with the five direct dependencies used by this application. | `requirements.txt` | Applied; final requirements installation succeeded. |

## Verification Performed by AI

Commands executed in the available Windows virtual environment:

- `\.venv\Scripts\python.exe -m pytest -q` before implementation: 5 passed, 1 Starlette/httpx deprecation warning.
- `\.venv\Scripts\python.exe -m pip install -r requirements.txt` after reducing the final requirements list: succeeded; all five direct dependencies were already satisfied in the environment.
- `\.venv\Scripts\python.exe -m pytest -v` on the final implementation: 27 passed, 1 Starlette/httpx deprecation warning, 0 failed.
- `\.venv\Scripts\python.exe -m pytest tests/test_concurrency.py -v`: 3 passed, 1 Starlette/httpx deprecation warning, 0 failed.
- An intermediate run failed while old tests still targeted removed routes and two additional tests had incorrect assumptions. The stale tests were replaced for the new contract; concurrency now uses only eligible seeded learners, and the drop assertion verifies the promoted learner leaves the queue. The final passing run followed these corrections.

The warning says Starlette's `TestClient` use of `httpx` is deprecated in favor of `httpx2`; it did not affect test results. AI-performed verification is not independent candidate verification.

## Candidate Review (Pending)

- [ ] Independently inspect the implementation and final Git diff.
- [ ] Create/activate a clean Python 3.11+ environment and install current `requirements.txt`.
- [ ] Execute both documented pytest commands and inspect any warnings.
- [ ] Run the API locally and manually inspect the complete Swagger/API workflow.
- [ ] Confirm the design and assessment interpretation, including the documented error status choices.
- [ ] Add a rubric evaluation if `Course-Registration-Rubric-Score.md` becomes available.

No candidate approval, independent test execution, official score, or human code review is claimed here.