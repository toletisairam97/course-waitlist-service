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

## Final Review Cycle (2026-12-02)

### Prompt Provided to Copilot

The actual review prompt submitted in this session was:

> Act as a Senior Software Engineer performing the final review of my Course Waitlist engineering assessment.
>
> The implementation is already completed and published at:
>
> [https://github.com/toletisairam97/course-waitlist-service](https://github.com/toletisairam97/course-waitlist-service)
>
> Review and correct the existing project without rebuilding it or introducing unnecessary features.
>
> The following issues were identified during an external ChatGPT repository review:
>
> 1. README.md contains committed Git merge conflict markers and a duplicate project description. Remove the markers and retain the complete professional README.
> 2. .gitignore contains committed Git merge conflict markers. Clean up the file and preserve all necessary Python, virtual environment, cache, environment variable and credential exclusion rules.
> 3. An unexpected file named "tatus" exists in the repository root. Inspect its contents and remove it if it is an accidentally generated file.
> 4. Scan the entire tracked repository for remaining Git merge conflict markers.
> 5. Review app/main.py, app/models.py, app/service.py and app/storage.py for capacity violations, duplicate requests, FIFO promotion, prerequisite validation, invalid drops, race conditions and deadlocks.
> 6. Review the consistency of API validation errors and custom business error responses.
> 7. Review concurrency tests and introduce appropriate timeouts where practical to avoid indefinite test execution.
> 8. Investigate the existing Starlette/HTTPX deprecation warning. Do not blindly upgrade dependencies or suppress the warning without understanding the cause.
> 9. Review requirements.txt and verify that dependencies can be installed in a clean Python environment.
> 10. Review docs/ai-usage-record.md. Accurately record this external ChatGPT review, the actual prompt, findings, AI-assisted corrections and verification results. Include the complete original implementation prompt if available and permitted to be shared.
> 11. Document any accepted, modified or rejected AI suggestions. Do not fabricate candidate approvals or independent human review.
> 12. Run the complete automated test suite and focused concurrency tests.
> 13. Update docs/verification-report.md with actual test execution results.
> 14. Review the documented eligibility assumptions, including whether restored eligibility triggers immediate promotion or waits for the next valid operation.
> 15. Review all changes against the original assessment acceptance criteria and scope boundaries.
>
> Do not add Docker, Kubernetes, Terraform, frontend, databases, CI/CD pipelines or other out-of-scope functionality.
>
> Do not commit or push automatically.
>
> At completion, provide:
>
> - Issues identified.
> - Issues corrected.
> - Files modified.
> - Actual test execution results.
> - Remaining warnings and limitations.
> - Candidate review checklist.
> - Exact Git commands to commit and push the final changes.
>
> Clearly distinguish AI-performed verification from independent candidate verification.
>
> Proceed with the review and necessary corrections.

The external ChatGPT review's own original prompt or transcript was not included in the repository or supplied separately; only the 15 findings above were provided. No content is invented on its behalf. The original implementation assessment prompt is archived in [original-implementation-prompt.md](original-implementation-prompt.md), reproduced from the conversation with Markdown table/code formatting normalized.

### Findings, Suggestions, and Disposition

| Finding or suggestion | Result and disposition |
|---|---|
| README had committed conflict markers and a duplicate trailing project description. | Accepted and corrected: retained the full professional README, removed markers and duplicate. |
| `.gitignore` had committed conflict markers. | Accepted and corrected: retained the Python template's environment/cache/build exclusions and added local environment and credential patterns, with `.env.example` explicitly allowed. |
| Root `tatus` file may be generated. | Inspected `HEAD:tatus`: it contained an 18-line Git diff-stat output. It was absent from the working tree and its deletion was already staged before this review. Preserved that staged deletion without staging or altering it. |
| Scan tracked repository for markers. | Accepted: after correction, `git grep` reported no remaining conflict markers in tracked working-tree files. |
| Capacity, state transitions, FIFO, eligibility, drop, locking review. | Review found a real invalid-configuration edge case: `capacity=1.5` passed storage initialization, enrollment mutated state, then Pydantic response construction raised. Accepted correction: storage now requires a positive non-boolean integer; six invalid capacity cases were added. No additional valid-capacity race/deadlock defect was found. |
| Validation errors and business errors should be consistent. | Accepted: FastAPI request validation now returns the same `{detail: {code, message}}` shape as business errors; API tests assert the shape and invalid requests leave state unchanged. |
| Swagger should describe the normalized runtime error response. | Accepted: review confirmed OpenAPI still described FastAPI's default `HTTPValidationError`; added explicit `ErrorResponse` schemas for 404/409/422 on both write routes and a contract test. |
| Concurrency tests should not hang indefinitely. | Accepted: added 10-second barrier waits, 15-second future waits, `pytest-timeout==2.4.0`, and 20-second hard test timeouts using its thread method. |
| Investigate Starlette/HTTPX warning. | Investigated Starlette 1.10.0 source. `TestClient` prefers `httpx2`; with the assessment-required HTTPX 0.29.0 it deliberately falls back and emits `StarletteDeprecationWarning`. Modified suggestion: did not add `httpx2`, pin/downgrade Starlette, upgrade HTTPX, or suppress the warning; retained the assessment's HTTPX test stack and documented the known warning. |
| Install declared dependencies cleanly and run full/focused tests. | Accepted and executed in a newly-created temporary Python 3.14.7 environment; exact results are in [verification-report.md](verification-report.md). |
| Eligibility restoration timing. | Accepted: documented that changing eligibility alone does not promote. A retained learner is reconsidered on the next valid non-duplicate enrollment request or successful drop; added an assertion for the open-seat state before that next operation. |
| Stay within scope and avoid false human-review claims. | Accepted: no infrastructure/frontend/database features added; candidate review remains pending. |

No suggestions were rejected as technically wrong. The HTTPX remedy was modified to preserve the explicit assessment dependency requirement while making the deprecation cause and remaining warning clear.

### AI-Performed Verification

- Clean temporary venv creation and `pip install -r requirements.txt`: succeeded on Python 3.14.7, including the newly declared `pytest-timeout==2.4.0`.
- `pytest -v` in that environment: **34 passed, 1 warning, 0 failed**.
- `pytest -v tests/test_concurrency.py` in that environment: **3 passed, 1 warning, 0 failed**.
- The warning is Starlette 1.10.0's intentional HTTPX fallback deprecation; it remains visible and is not suppressed.
- `git grep` conflict-marker scan after cleanup: no matches.

These are AI-performed checks only. The candidate must independently inspect the changes, run the documented commands, and complete the checklist above; no candidate approval is claimed.