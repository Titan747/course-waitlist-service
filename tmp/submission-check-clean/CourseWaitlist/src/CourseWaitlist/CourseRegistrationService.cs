namespace CourseWaitlist;

/// <summary>
/// Thread-safe, in-memory registration service for one course offering.
/// Each state transition is serialized by one private lock, so capacity and
/// FIFO queue invariants are observed atomically.
/// </summary>
public sealed class CourseRegistrationService
{
    private readonly object _gate = new();
    private readonly CourseOffering _offering;
    private readonly Dictionary<string, Learner> _enrolled = new(StringComparer.Ordinal);
    private readonly LinkedList<Learner> _waitlist = [];
    private readonly HashSet<string> _waitlistedIds = new(StringComparer.Ordinal);

    public CourseRegistrationService(CourseOffering offering) => _offering = offering ?? throw new ArgumentNullException(nameof(offering));

    public RegistrationResult Enroll(Learner? learner)
    {
        if (learner is null || string.IsNullOrWhiteSpace(learner.Id))
            return new(RegistrationStatus.InvalidRequest, "A learner with an id is required.");

        lock (_gate)
        {
            if (!IsEligible(learner))
                return new(RegistrationStatus.Ineligible, "Learner has not completed the required prerequisite.");

            if (_enrolled.ContainsKey(learner.Id))
                return new(RegistrationStatus.AlreadyEnrolled, "Learner is already enrolled.");

            if (_waitlistedIds.Contains(learner.Id))
                return new(RegistrationStatus.AlreadyWaitlisted, "Learner is already on the waitlist.");

            if (_enrolled.Count < _offering.Capacity)
            {
                _enrolled.Add(learner.Id, learner);
                return new(RegistrationStatus.Enrolled, "Learner enrolled.");
            }

            _waitlist.AddLast(learner);
            _waitlistedIds.Add(learner.Id);
            return new(RegistrationStatus.Waitlisted, "Offering is full; learner added to the waitlist.");
        }
    }

    public RegistrationResult Drop(string? learnerId)
    {
        if (string.IsNullOrWhiteSpace(learnerId))
            return new(RegistrationStatus.InvalidRequest, "A learner id is required.");

        lock (_gate)
        {
            if (!_enrolled.Remove(learnerId))
                return new(RegistrationStatus.NotEnrolled, "Learner is not enrolled; no state changed.");

            PromoteEligibleLearners();
            return new(RegistrationStatus.Dropped, "Learner dropped; any open seat was offered to the earliest eligible learner.");
        }
    }

    public OfferingSnapshot GetSnapshot()
    {
        lock (_gate)
        {
            return new(_offering.Id, _offering.Capacity, _enrolled.Keys.Order().ToArray(), _waitlist.Select(x => x.Id).ToArray());
        }
    }

    private bool IsEligible(Learner learner) => learner.HasCompleted(_offering.RequiredPrerequisite);

    private void PromoteEligibleLearners()
    {
        while (_enrolled.Count < _offering.Capacity && _waitlist.First is not null)
        {
            var candidate = _waitlist.First.Value;
            _waitlist.RemoveFirst();
            _waitlistedIds.Remove(candidate.Id);

            // Eligibility is re-evaluated at promotion. A stale/ineligible entry is
            // skipped and removed, so it can never block later eligible learners.
            if (!IsEligible(candidate)) continue;

            _enrolled.Add(candidate.Id, candidate);
        }
    }
}
