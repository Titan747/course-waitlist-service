using CourseWaitlist;

var service = new CourseRegistrationService(new CourseOffering("CS-101-01", 2, "INTRO-101"));
var learners = new[]
{
    new Learner("ava", new HashSet<string>(StringComparer.Ordinal) { "INTRO-101" }),
    new Learner("ben", new HashSet<string>(StringComparer.Ordinal) { "INTRO-101" }),
    new Learner("chloe", new HashSet<string>(StringComparer.Ordinal) { "INTRO-101" }),
    new Learner("dev", new HashSet<string>(StringComparer.Ordinal))
};

Console.WriteLine("COURSE WAITLIST DEMO");
Console.WriteLine("Offering: CS-101-01 | Capacity: 2 | Prerequisite: INTRO-101\n");

foreach (var learner in learners)
    PrintResult($"Enroll {learner.Id}", service.Enroll(learner));

PrintSnapshot("State after enrollment", service.GetSnapshot());
PrintResult("Drop ava", service.Drop("ava"));
PrintSnapshot("State after drop and promotion", service.GetSnapshot());

static void PrintResult(string action, RegistrationResult result) =>
    Console.WriteLine($"{action,-18} -> {result.Status}: {result.Message}");

static void PrintSnapshot(string title, OfferingSnapshot snapshot)
{
    Console.WriteLine($"\n{title}");
    Console.WriteLine($"  Enrolled ({snapshot.EnrolledLearnerIds.Count}/{snapshot.Capacity}): {Display(snapshot.EnrolledLearnerIds)}");
    Console.WriteLine($"  Waitlist ({snapshot.WaitlistedLearnerIds.Count}): {Display(snapshot.WaitlistedLearnerIds)}");
}

static string Display(IReadOnlyList<string> ids) => ids.Count == 0 ? "(none)" : string.Join(", ", ids);
