# Limitations and Follow-up Risks

- In-memory course, learner, enrollment, and waitlist data are lost when the process restarts.
- Exactly one course offering is supported.
- Learners are predefined; learner registration and identity management are out of scope.
- Authentication and authorization are not implemented.
- The `threading.Lock` protects threads in one process only. Multiple workers or hosts do not share state; run one Uvicorn worker.
- Prerequisite changes have no public API; tests use a controlled service hook.
- A learner who becomes ineligible while waitlisted is retained and can remain queued indefinitely until eligible or removed by a future feature.
- No background promotion process exists. Restoring a waitlisted learner's eligibility does not immediately promote them; the next valid, non-duplicate enrollment request or successful drop triggers a promotion scan.
- No durable audit history, cancellation endpoint for waitlisted learners, or notifications are included.