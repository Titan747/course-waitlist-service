namespace CourseWaitlist;

public sealed record Learner(string Id, IReadOnlySet<string> CompletedCourses)
{
    public bool HasCompleted(string prerequisite) => CompletedCourses.Contains(prerequisite);
}

public sealed record CourseOffering
{
    public CourseOffering(string id, int capacity, string requiredPrerequisite)
    {
        if (string.IsNullOrWhiteSpace(id)) throw new ArgumentException("An offering id is required.", nameof(id));
        if (capacity < 1) throw new ArgumentOutOfRangeException(nameof(capacity), "Capacity must be at least one.");
        if (string.IsNullOrWhiteSpace(requiredPrerequisite)) throw new ArgumentException("A prerequisite is required.", nameof(requiredPrerequisite));
        Id = id;
        Capacity = capacity;
        RequiredPrerequisite = requiredPrerequisite;
    }

    public string Id { get; }
    public int Capacity { get; }
    public string RequiredPrerequisite { get; }
}

public enum RegistrationStatus
{
    Enrolled,
    Waitlisted,
    AlreadyEnrolled,
    AlreadyWaitlisted,
    Ineligible,
    Dropped,
    NotEnrolled,
    InvalidRequest
}

public sealed record RegistrationResult(RegistrationStatus Status, string Message);

public sealed record OfferingSnapshot(
    string OfferingId,
    int Capacity,
    IReadOnlyList<string> EnrolledLearnerIds,
    IReadOnlyList<string> WaitlistedLearnerIds);
