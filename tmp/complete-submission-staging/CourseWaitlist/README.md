# Course Waitlist Assessment

A deliberately bounded, in-memory .NET 10 implementation for one course offering. It covers enrollment, drop, and FIFO waitlist promotion; it does not implement a course catalog, UI, database, identity system, payments, or multi-term registration.

## Run

```powershell
dotnet run --project tests/CourseWaitlist.Tests/CourseWaitlist.Tests.csproj
```

The test project is a dependency-free executable test runner so the submission can build and run without restoring third-party packages.

## See the data flow

```powershell
dotnet run --project src/CourseWaitlist.Demo/CourseWaitlist.Demo.csproj --configuration Release
```

The demo prints the offering id, capacity, prerequisite, result of each action, then the enrolled and waitlisted learner ids before and after a promotion.

## Assumptions

- The offering has exactly one required prerequisite. A learner is eligible when their completed-course set contains it.
- Ineligible learners are rejected at enrollment and are not waitlisted.
- Waitlist order is FIFO. Eligibility is checked again during promotion; a stale ineligible record is skipped and removed, allowing the next eligible learner to advance.
- The service is in-memory. A single lock makes each mutation atomic within this process. A production multi-instance service would use a database transaction with a capacity-safe constraint/row lock.

See [the design specification](docs/DESIGN.md), [AI use record](docs/AI_USE_RECORD.md), and [limitations](docs/LIMITATIONS.md).
