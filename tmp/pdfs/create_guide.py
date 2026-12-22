import sys
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, XPreformatted

output = r"D:\Projects9\output\pdf\CourseWaitlist-Explanation-Guide.pdf"

navy = colors.HexColor("#173F4F")
teal = colors.HexColor("#23766C")
mint = colors.HexColor("#EAF4F1")
orange = colors.HexColor("#D8784C")
ink = colors.HexColor("#23313D")
muted = colors.HexColor("#5D6B75")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="GuideTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=28, leading=33, textColor=navy, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name="Subtitle", parent=styles["Normal"], fontName="Helvetica", fontSize=12, leading=17, textColor=muted, alignment=TA_CENTER, spaceAfter=22))
styles.add(ParagraphStyle(name="H1Guide", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=18, leading=23, textColor=navy, spaceBefore=8, spaceAfter=10))
styles.add(ParagraphStyle(name="H2Guide", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12.5, leading=16, textColor=teal, spaceBefore=10, spaceAfter=5))
styles.add(ParagraphStyle(name="BodyGuide", parent=styles["BodyText"], fontName="Helvetica", fontSize=10.2, leading=14.5, textColor=ink, spaceAfter=7))
styles.add(ParagraphStyle(name="SmallGuide", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.8, leading=12, textColor=muted))
styles.add(ParagraphStyle(name="CodeGuide", fontName="Courier", fontSize=7.7, leading=10.2, textColor=colors.HexColor("#17232D"), backColor=colors.HexColor("#F3F6F7"), borderColor=colors.HexColor("#D5E1E2"), borderWidth=0.5, borderPadding=8, spaceBefore=4, spaceAfter=10))
styles.add(ParagraphStyle(name="TableHeader", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=colors.white))

def p(text, style="BodyGuide"):
    return Paragraph(text, styles[style])

def bullets(items):
    return [p("- " + item) for item in items]

def code(text):
    return XPreformatted(text, styles["CodeGuide"])

def header(text):
    return p(text, "TableHeader")

def section(title, body):
    return [p(title, "H1Guide"), *body]

def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(teal)
    canvas.setLineWidth(0.7)
    canvas.line(doc.leftMargin, letter[1] - 38, letter[0] - doc.rightMargin, letter[1] - 38)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(navy)
    canvas.drawString(doc.leftMargin, letter[1] - 29, "COURSE WAITLIST | EXPLANATION GUIDE")
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(muted)
    canvas.drawRightString(letter[0] - doc.rightMargin, 27, f"Page {doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(output, pagesize=letter, rightMargin=52, leftMargin=52, topMargin=62, bottomMargin=48, title="Course Waitlist Explanation Guide", author="Siva Kumar Addanki")
story = []

story += [Spacer(1, 0.55*inch), p("Course Waitlist", "GuideTitle"), p("Explanation, operating guide, and implementation overview", "Subtitle")]
intro = Table([[p("<b>Purpose</b><br/>A concise guide to the bounded course-registration feature submitted for the assessment.", "BodyGuide"), p("<b>What it demonstrates</b><br/>Correct capacity handling, prerequisite checks, FIFO waitlist promotion, duplicate protection, and safe in-process concurrency.", "BodyGuide")]], colWidths=[3.35*inch, 3.35*inch])
intro.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), mint), ("BOX", (0,0), (-1,-1), 0.75, teal), ("INNERGRID", (0,0), (-1,-1), 0.5, colors.white), ("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 12), ("RIGHTPADDING", (0,0), (-1,-1), 12), ("TOPPADDING", (0,0), (-1,-1), 12), ("BOTTOMPADDING", (0,0), (-1,-1), 12)]))
story += [intro, Spacer(1, 0.25*inch)]
story += section("1. What this application is for", [
    p("This is a deliberately focused service for <b>one course offering</b>. It models the part of registration that is easy to get wrong: deciding whether a learner receives a seat now, must wait, or cannot register because the prerequisite is missing."),
    p("It is not a complete university system. It has no website, payments, identity integration, database, course catalog, or multi-term scheduling. Those omissions are intentional so the important queue and capacity rules remain easy to review and test."),
    p("The service is useful when a course has limited seats. It prevents accidental over-enrollment, preserves the order in which eligible learners wait, and immediately fills a newly opened seat from that queue.")
])
story += section("2. The rules in plain language", bullets([
    "A learner must have completed INTRO-101 before they can enroll or join the waitlist.",
    "If fewer learners are enrolled than the course capacity, an eligible learner is enrolled immediately.",
    "If the course is full, an eligible learner is added once to the end of the waitlist.",
    "A learner cannot be enrolled twice or appear twice on the waitlist.",
    "When an enrolled learner drops, the earliest eligible learner on the waitlist is promoted.",
    "If a queued learner has become ineligible by promotion time, the service removes that stale entry and continues to the next learner so the queue does not block."
]))
story += [PageBreak()]

story += section("3. How the workflow works", [
    p("The following sequence uses the exact data from the included demo. The offering CS-101-01 has capacity 2 and requires INTRO-101."),
])
flow = Table([
    [header("Step"), header("Action"), header("Outcome")],
    ["1", "Ava enrolls", "Eligible and a seat is available - enrolled."],
    ["2", "Ben enrolls", "Eligible and receives the second seat."],
    ["3", "Chloe enrolls", "Eligible, but capacity is full - added to waitlist."],
    ["4", "Dev enrolls", "Missing prerequisite - rejected and not waitlisted."],
    ["5", "Ava drops", "Chloe is first eligible on the waitlist - promoted into Ava's seat."]
], colWidths=[0.55*inch, 2.0*inch, 4.15*inch])
flow.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), navy), ("TEXTCOLOR", (0,0), (-1,0), colors.white), ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"), ("FONTNAME", (0,1), (-1,-1), "Helvetica"), ("FONTSIZE", (0,0), (-1,-1), 9), ("LEADING", (0,0), (-1,-1), 12), ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#C7D8D8")), ("BACKGROUND", (0,1), (-1,-1), colors.white), ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F6FAF9")]), ("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 7), ("RIGHTPADDING", (0,0), (-1,-1), 7), ("TOPPADDING", (0,0), (-1,-1), 7), ("BOTTOMPADDING", (0,0), (-1,-1), 7)]))
story += [flow]
story += section("4. Data the application shows", [
    p("The service exposes a read-only <b>OfferingSnapshot</b>. It is the state a caller would inspect after operations. It contains the offering id, capacity, enrolled learner ids, and waitlisted learner ids. The demo prints that snapshot before and after a drop."),
    code("State after enrollment\n  Enrolled (2/2): ava, ben\n  Waitlist (1): chloe\n\nState after drop and promotion\n  Enrolled (2/2): ben, chloe\n  Waitlist (0): (none)"),
    p("It also returns a <b>RegistrationResult</b> for every request. The result includes a status such as Enrolled, Waitlisted, Ineligible, AlreadyEnrolled, AlreadyWaitlisted, Dropped, NotEnrolled, or InvalidRequest, plus a clear message. This makes no-op and error cases visible without corrupting state.")
])
story += [PageBreak()]

story += section("5. How it was built", [
    p("The solution is a small .NET 10 solution with three projects. The core library has no third-party dependencies."),
])
architecture = Table([
    [header("Project"), header("Responsibility")],
    ["CourseWaitlist", "Domain records and the thread-safe CourseRegistrationService."],
    ["CourseWaitlist.Tests", "Dependency-free executable test runner with six focused checks."],
    ["CourseWaitlist.Demo", "A console walkthrough that prints actions and snapshots for sample learners."]
], colWidths=[2.05*inch, 4.65*inch])
architecture.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), teal), ("TEXTCOLOR", (0,0), (-1,0), colors.white), ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"), ("FONTNAME", (0,1), (-1,-1), "Helvetica"), ("FONTSIZE", (0,0), (-1,-1), 9), ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#C7D8D8")), ("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 7), ("RIGHTPADDING", (0,0), (-1,-1), 7), ("TOPPADDING", (0,0), (-1,-1), 7), ("BOTTOMPADDING", (0,0), (-1,-1), 7)]))
story += [architecture]
story += section("6. Why the lock is used", [
    p("Several requests can arrive at nearly the same time. Without protection, two callers could both see the last seat and both enroll, causing capacity to be exceeded. The service wraps every mutable state transition in one private lock."),
    p("That means the capacity check and seat assignment happen as one atomic action. The same protection applies to dropping and promoting from the waitlist. It is the appropriate concurrency approach for this in-memory, single-process assessment implementation."),
    p("If this were deployed across multiple application instances, the equivalent protection would need a database transaction, a lock on the offering or capacity row, and a uniqueness constraint for each offering and learner pair.")
])
story += section("7. How correctness was checked", bullets([
    "Available capacity: an eligible learner is enrolled.",
    "Prerequisite failure: an ineligible learner is neither enrolled nor waitlisted.",
    "Full capacity and duplicate request: one waitlist record is created and preserved.",
    "FIFO promotion: the earliest eligible waiter receives the next open seat.",
    "Invalid and repeated drops: no enrollment, capacity, or waitlist state is corrupted.",
    "Concurrency: 100 parallel enrollment requests against capacity 25 result in exactly 25 enrolled, 75 waitlisted, and 100 unique learner ids."
]))
story += [PageBreak()]

story += section("8. How to run and inspect it", [
    p("Open PowerShell in the project folder. The commands below require the .NET 10 SDK. Run the tests first; then run the demo to see the data and state changes printed to the console."),
    p("<b>1. Build the complete solution</b>", "H2Guide"),
    code("dotnet build CourseWaitlist.sln --configuration Release"),
    p("<b>2. Run the automated checks</b>", "H2Guide"),
    code("dotnet run --project tests/CourseWaitlist.Tests/CourseWaitlist.Tests.csproj --configuration Release"),
    p("Expected result: six lines beginning with PASS. These are checks, not sample business data."),
    p("<b>3. Run the interactive data walkthrough</b>", "H2Guide"),
    code("dotnet run --project src/CourseWaitlist.Demo/CourseWaitlist.Demo.csproj --configuration Release"),
    p("Expected result: the console displays the course identifier, its capacity and prerequisite, each registration outcome, and the enrolled/waitlisted learner ids before and after a promotion."),
])
story += section("9. What to submit", [
    p("Submit the project archive together with this guide if an explanation document is requested. The project already includes a design specification, AI-use record, limitation summary, source code, automated checks, and the runnable demo."),
    p("<b>Important limitation:</b> all data is in memory. When the demo ends, its sample data is discarded. This is intentional for the assessment's bounded fallback implementation.")
])
story += [Spacer(1, 0.18*inch), p("Prepared for the Course Waitlist assessment - .NET 10", "SmallGuide")]

doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
print(output)
