# Design specification

## Service boundary

`CourseRegistrationService` owns the state for one `CourseOffering`. Its public API is `Enroll(Learner)`, `Drop(learnerId)`, and `GetSnapshot()`. Responses use explicit statuses rather than exceptions for expected business outcomes.

## Data and invariants

The offering has an id, positive capacity, and one prerequisite course id. A learner has a stable id and completed-course set. The service maintains enrolled learners, an ordered waitlist, and a waitlist-id set.

At all times: enrolled count is at most capacity; a learner id is in at most one collection; and each waitlisted learner appears once in FIFO order.

## Enrollment and promotion

An eligible learner enrolls immediately if a seat exists. Otherwise, they join the tail of the queue once. A duplicate request reports the learner's existing state. Dropping an enrolled learner opens a seat and promotes from the head. The promotion path rechecks eligibility: an ineligible stale entry is removed and skipped, rather than blocking the queue; the first later eligible entry takes the seat.

## Concurrency and persistence

All reads of mutable state and all state transitions are guarded by one private lock. This makes the capacity check plus insert, and drop plus promotion, atomic in a single process. This is intentionally appropriate for the in-memory assessment fallback. A production durable version would keep enrollment and waitlist rows in one transaction, lock the offering/capacity row, and enforce unique `(offering_id, learner_id)` membership.
