using CourseWaitlist;

var tests = new (string Name, Action Run)[]
{
    ("enrolls when capacity remains", EnrollsWhenCapacityRemains),
    ("rejects ineligible learner without state change", RejectsIneligibleLearner),
    ("waitlists once and prevents duplicate records", WaitlistsOnce),
    ("promotes the earliest eligible waiter after a drop", PromotesFifo),
    ("handles invalid and repeated drops without corruption", HandlesInvalidDrops),
    ("preserves capacity and uniqueness under concurrent requests", HandlesConcurrentRequests)
};

var failures = new List<string>();
foreach (var test in tests)
{
    try { test.Run(); Console.WriteLine($"PASS  {test.Name}"); }
    catch (Exception ex) { failures.Add($"FAIL  {test.Name}: {ex.Message}"); }
}

foreach (var failure in failures) Console.Error.WriteLine(failure);
return failures.Count == 0 ? 0 : 1;

static CourseRegistrationService Service(int capacity = 1) => new(new("CS-101-01", capacity, "INTRO-101"));
static Learner Eligible(string id) => new(id, new HashSet<string>(StringComparer.Ordinal) { "INTRO-101" });
static Learner Ineligible(string id) => new(id, new HashSet<string>(StringComparer.Ordinal));
static void Equal<T>(T expected, T actual) where T : notnull
{
    if (!EqualityComparer<T>.Default.Equals(expected, actual)) throw new InvalidOperationException($"Expected {expected}; got {actual}.");
}
static void SequenceEqual(IEnumerable<string> expected, IEnumerable<string> actual)
{
    if (!expected.SequenceEqual(actual)) throw new InvalidOperationException($"Expected [{string.Join(',', expected)}]; got [{string.Join(',', actual)}].");
}
static void True(bool value, string message) { if (!value) throw new InvalidOperationException(message); }

static void EnrollsWhenCapacityRemains()
{
    var service = Service();
    Equal(RegistrationStatus.Enrolled, service.Enroll(Eligible("a")).Status);
    SequenceEqual(new[] { "a" }, service.GetSnapshot().EnrolledLearnerIds);
}
static void RejectsIneligibleLearner()
{
    var service = Service();
    Equal(RegistrationStatus.Ineligible, service.Enroll(Ineligible("a")).Status);
    var snapshot = service.GetSnapshot(); Equal(0, snapshot.EnrolledLearnerIds.Count); Equal(0, snapshot.WaitlistedLearnerIds.Count);
}
static void WaitlistsOnce()
{
    var service = Service(); service.Enroll(Eligible("a"));
    Equal(RegistrationStatus.Waitlisted, service.Enroll(Eligible("b")).Status);
    Equal(RegistrationStatus.AlreadyWaitlisted, service.Enroll(Eligible("b")).Status);
    SequenceEqual(new[] { "b" }, service.GetSnapshot().WaitlistedLearnerIds);
}
static void PromotesFifo()
{
    var service = Service(); service.Enroll(Eligible("a")); service.Enroll(Eligible("b")); service.Enroll(Eligible("c"));
    Equal(RegistrationStatus.Dropped, service.Drop("a").Status);
    var snapshot = service.GetSnapshot(); SequenceEqual(new[] { "b" }, snapshot.EnrolledLearnerIds); SequenceEqual(new[] { "c" }, snapshot.WaitlistedLearnerIds);
}
static void HandlesInvalidDrops()
{
    var service = Service(); service.Enroll(Eligible("a"));
    Equal(RegistrationStatus.NotEnrolled, service.Drop("missing").Status);
    Equal(RegistrationStatus.Dropped, service.Drop("a").Status);
    Equal(RegistrationStatus.NotEnrolled, service.Drop("a").Status);
    Equal(0, service.GetSnapshot().EnrolledLearnerIds.Count);
}
static void HandlesConcurrentRequests()
{
    var service = Service(25);
    Parallel.For(0, 100, i => service.Enroll(Eligible($"learner-{i:D3}")));
    var snapshot = service.GetSnapshot();
    Equal(25, snapshot.EnrolledLearnerIds.Count); Equal(75, snapshot.WaitlistedLearnerIds.Count);
    True(snapshot.EnrolledLearnerIds.Concat(snapshot.WaitlistedLearnerIds).Distinct().Count() == 100, "Learners must have exactly one record.");
}
