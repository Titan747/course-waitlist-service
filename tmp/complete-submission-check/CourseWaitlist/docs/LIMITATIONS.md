# Limitations and follow-up risks

- State is lost on process restart; there is no persistence or audit trail.
- The lock is process-local. Horizontal deployment requires transactional persistence and database-level uniqueness/capacity protection.
- The model has one prerequisite and no prerequisites graph, schedule conflicts, section changes, notifications, or authorization.
- Promotion happens only after a drop in this bounded service. A production system should also handle explicit capacity changes and publish reliable notifications.
