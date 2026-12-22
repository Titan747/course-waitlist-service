# AI-assisted engineering record

## Activity

AI was used as an engineering assistant to propose a small, dependency-free .NET design and a focused test matrix.

## Prompt used

> Design a bounded in-memory C# service for one course offering. It must enroll eligible learners up to capacity, prevent duplicate enrollment or waitlist entries, maintain FIFO waitlist promotion after a drop, define a policy for ineligible learners, and be safe for concurrent calls. Propose concise automated tests.

## Review and decisions

- **Accepted:** a single private lock around mutations. It directly protects the capacity check-and-add operation in the allowed in-memory scope.
- **Edited:** the suggested behavior for ineligible waitlist entries. The implementation rejects ineligible enrollment immediately and, if a queued entry becomes stale, removes it during promotion so it cannot block later eligible learners.
- **Accepted:** explicit result statuses for duplicate, ineligible, and invalid requests; this keeps no-op outcomes observable.
- **Rejected:** a database, REST API, frontend, and configurable policy engine because they exceed the stated scope.
- **Accepted later:** a small console demo that constructs sample learners and prints snapshots. It is a read-only demonstration aid for reviewers, not a frontend or a second service boundary.

## Verification evidence

The executable test suite covers spare capacity, full capacity, duplicate requests, FIFO promotion, prerequisite failure, invalid/repeated drops, and parallel enrollment. Run it with the command in `README.md`. The concurrency test asserts that 100 simultaneous requests result in exactly 25 enrolled and 75 waitlisted learners with no duplicated ids.
