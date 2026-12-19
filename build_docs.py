import json
from collections import Counter, OrderedDict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

R = json.load(open("tests/results.json"))
DATE = "18-Dec-2026"
ENV = "Windows/Linux, Google Chrome (latest), app served at http://localhost:8080"

BUGS = [
 dict(id="BUG-001", tc="TC33", title="Passwords are stored in plain text in browser storage", module="Registration / Security",
  desc="After registration the password is saved exactly as typed inside localStorage ('users'). Anyone with access to the browser (DevTools) can read every user's password.",
  steps="1. Open register.html\n2. Register with password Test@1234\n3. Press F12 > Application > Local Storage > http://localhost:8080\n4. Open the 'users' key",
  exp="Password is not readable (should be stored as a hash).", act="Stored value is the readable text 'Test@1234'.",
  sev="High", pri="High", shot="TC33.png"),
 dict(id="BUG-002", tc="TC14", title="Duplicate account can be created using the same email in different letter case", module="Registration",
  desc="The duplicate-email check compares emails exactly, so rahul.sharma@example.com and RAHUL.SHARMA@EXAMPLE.COM are treated as two different users.",
  steps="1. Register rahul.sharma@example.com\n2. Open register.html again\n3. Register with RAHUL.SHARMA@EXAMPLE.COM and other valid data",
  exp="Message 'An account with this email already exists'; only 1 account stored.", act="'Registration successful!' shown; 2 accounts now stored.",
  sev="Medium", pri="Medium", shot="TC14.png"),
 dict(id="BUG-003", tc="TC23", title="Login fails when email is typed in a different letter case", module="Login",
  desc="Login compares the email exactly as typed, so a registered user who types their email in capital letters is told no account exists.",
  steps="1. Register rahul.sharma@example.com\n2. Open index.html\n3. Enter RAHUL.SHARMA@EXAMPLE.COM and password Test@1234\n4. Click Login",
  exp="Login succeeds and dashboard opens.", act="Message 'No account found with this email'; user stays on login page.",
  sev="Medium", pri="Medium", shot="TC23.png"),
 dict(id="BUG-004", tc="TC05", title="Email without a domain extension (e.g. rahul@example) is accepted", module="Registration",
  desc="Email validation only checks that text exists before and after '@'. An address with no dot in the domain is not a valid email but is accepted.",
  steps="1. Open register.html\n2. Enter Name Rahul Sharma, Email rahul@example, Phone 9876543210, Password Test@1234 (both fields)\n3. Click Register",
  exp="Error 'Enter a valid email address' shown; no account created.", act="No error; 'Registration successful!' shown; account saved.",
  sev="Medium", pri="Medium", shot="TC05.png"),
 dict(id="BUG-005", tc="TC15", title="Full Name containing only spaces is accepted", module="Registration",
  desc="The required check for Full Name does not trim spaces, so three spaces count as a filled field.",
  steps="1. Open register.html\n2. Type 3 spaces in Full Name; fill the other fields with valid data\n3. Click Register",
  exp="Error 'Full name is required' shown.", act="No error; registration succeeds with a blank-looking name.",
  sev="Medium", pri="Medium", shot="TC15.png"),
 dict(id="BUG-006", tc="TC17", title="Password made only of spaces is accepted", module="Registration",
  desc="Password only checks length (8). Eight spaces pass the length rule and are saved as a password.",
  steps="1. Open register.html\n2. Fill valid data; type 8 spaces in Password and Confirm Password\n3. Click Register",
  exp="Error shown; account not created.", act="No error; registration succeeds.",
  sev="Medium", pri="Medium", shot="TC17.png"),
 dict(id="BUG-007", tc="TC16", title="Full Name accepts digits and symbols only (e.g. 1234@@@)", module="Registration",
  desc="No character validation exists for Full Name, so a value without any letters is accepted.",
  steps="1. Open register.html\n2. Enter 1234@@@ as Full Name; other data valid\n3. Click Register",
  exp="Error asking for a valid name.", act="No error; account created and name '1234@@@' is shown on dashboard.",
  sev="Low", pri="Low", shot="TC16.png"),
 dict(id="BUG-008", tc="TC34", title="Very long name breaks the dashboard layout", module="Dashboard / UI",
  desc="A 300-character name with no spaces overflows the white card; text runs outside the card and creates a horizontal scrollbar. Inputs also have no maximum length.",
  steps="1. Register with Full Name = 300 letter 'A' (no spaces)\n2. Login\n3. Look at the dashboard",
  exp="Text stays inside the card (wraps or is shortened).", act="Heading and Name text are about 5200 px wide, far outside the 420 px card; page scrolls sideways.",
  sev="Low", pri="Low", shot="TC34.png"),
]
tc2bug = {b["tc"]: b["id"] for b in BUGS}
assert set(tc2bug) == {r["id"] for r in R if r["status"] == "Fail"}, "bug list must match failed tests"

F = "Arial"
hdr_fill = PatternFill("solid", fgColor="1F3A8A"); hdr_font = Font(name=F, bold=True, color="FFFFFF", size=10)
thin = Side(style="thin", color="BBBBBB"); border = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical="top")
def style_header(ws, row=1):
    for c in ws[row]:
        c.fill, c.font, c.border = hdr_fill, hdr_font, border
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
def body(ws, r0, widths):
    for row in ws.iter_rows(min_row=r0):
        for c in row:
            c.font = Font(name=F, size=10); c.alignment = wrap; c.border = border
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w

# ---------------- Test_Cases.xlsx ----------------
wb = Workbook(); ws = wb.active; ws.title = "Test Cases"
cols = ["Test Case ID","Module","Test Scenario","Technique","Type","Priority","Test Steps","Test Data","Expected Result","Actual Result","Status","Defect ID","Why This Test Matters"]
ws.append(cols)
for r in R:
    ws.append([r["id"],r["module"],r["scenario"],r["technique"],r["type"],r["priority"],r["steps"],r["data"],r["expected"],r["actual"],r["status"],tc2bug.get(r["id"],""),r["why"]])
style_header(ws); body(ws, 2, [10,14,34,24,10,9,42,30,36,44,9,10,36]); ws.freeze_panes = "D2"; ws.auto_filter.ref = ws.dimensions
last = ws.max_row
ws.conditional_formatting.add(f"K2:K{last}", CellIsRule(operator="equal", formula=['"Pass"'], fill=PatternFill("solid", bgColor="C6EFCE"), font=Font(name=F, color="006100", bold=True)))
ws.conditional_formatting.add(f"K2:K{last}", CellIsRule(operator="equal", formula=['"Fail"'], fill=PatternFill("solid", bgColor="FFC7CE"), font=Font(name=F, color="9C0006", bold=True)))
for r in range(2, last+1): ws.cell(r, 11).alignment = Alignment(horizontal="center", vertical="top")

s = wb.create_sheet("Summary")
rows = [("Metric","Value"),
 ("Total test cases", f"=COUNTA('Test Cases'!A2:A{last})"),
 ("Executed", f"=COUNTIF('Test Cases'!K2:K{last},\"Pass\")+COUNTIF('Test Cases'!K2:K{last},\"Fail\")"),
 ("Passed", f"=COUNTIF('Test Cases'!K2:K{last},\"Pass\")"),
 ("Failed", f"=COUNTIF('Test Cases'!K2:K{last},\"Fail\")"),
 ("Not executed", "=B2-B3"),
 ("Execution %", "=B3/B2"),
 ("Pass %", "=B4/B3"),
 ("Defects linked to failed tests", f"=COUNTA('Test Cases'!L2:L{last})")]
for x in rows: s.append(x)
style_header(s); body(s, 2, [34,16])
s["B7"].number_format = s["B8"].number_format = "0.0%"
for r in range(2, 10): s.cell(r,1).font = Font(name=F, size=10, bold=True)
s["A11"] = "Note"; s["A11"].font = Font(name=F, bold=True, size=10)
s["A12"] = (f"Executed on {DATE} in Google Chrome against the app at http://localhost:8080. Results were captured by running each test's exact steps "
            "in a real browser through a script (tests/run_tests.py). Re-run the steps by hand and update the Actual Result / Status columns with what YOU observe.")
s["A12"].alignment = wrap; s["A12"].font = Font(name=F, size=10); s.merge_cells("A12:B16")
wb.save("docs/Test_Cases.xlsx")

# ---------------- Bug_Reports.xlsx ----------------
wb = Workbook(); ws = wb.active; ws.title = "Bug Reports"
ws.append(["Bug ID","Bug Title","Module","Description","Steps to Reproduce","Expected Result","Actual Result","Severity","Priority","Status","Found In Test Case","Reported On","Environment","Evidence (screenshot)"])
for b in BUGS:
    ws.append([b["id"],b["title"],b["module"],b["desc"],b["steps"],b["exp"],b["act"],b["sev"],b["pri"],"Open",b["tc"],DATE,ENV,"tests/screenshots/"+b["shot"]])
style_header(ws); body(ws, 2, [10,34,16,44,44,30,34,10,10,9,12,12,30,26]); ws.freeze_panes = "C2"; ws.auto_filter.ref = ws.dimensions
l = ws.max_row
for txt, col in (("High","FFC7CE"),("Medium","FFEB9C"),("Low","DDEBF7")):
    ws.conditional_formatting.add(f"H2:I{l}", CellIsRule(operator="equal", formula=[f'"{txt}"'], fill=PatternFill("solid", bgColor=col)))
g = wb.create_sheet("Severity vs Priority Guide")
for row in [("Term","Meaning","Example from this project"),
 ("Severity","How badly the defect damages the application (technical impact).","BUG-001: passwords readable = High"),
 ("Priority","How soon the team should fix it (business urgency).","BUG-008: long-name layout = Low"),
 ("High","Security, data loss or main feature broken.",""),("Medium","Feature works but with wrong or inconsistent behaviour.","BUG-002, BUG-003"),("Low","Cosmetic or rare edge case.","BUG-007, BUG-008")]: g.append(row)
style_header(g); body(g, 2, [14,60,40])
wb.save("docs/Bug_Reports.xlsx")

# ---------------- Test_Summary_Report.docx ----------------
total = len(R); passed = sum(r["status"]=="Pass" for r in R); failed = total - passed
mods = OrderedDict()
for r in R: mods.setdefault(r["module"], Counter())[r["status"]] += 1
sev = Counter(b["sev"] for b in BUGS)

d = Document()
for sct in d.sections: sct.left_margin = sct.right_margin = Inches(0.9); sct.top_margin = sct.bottom_margin = Inches(0.9)
st = d.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10.5); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
for n, sz in (("Heading 1",15),("Heading 2",12)):
    h = d.styles[n]; h.font.name = "Arial"; h.font.size = Pt(sz); h.font.color.rgb = RGBColor(0x1F,0x3A,0x8A); h.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd"); sh.set(qn("w:val"),"clear"); sh.set(qn("w:color"),"auto"); sh.set(qn("w:fill"),color); tcPr.append(sh)
def table(rows, widths, header=True):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j); c.width = Inches(widths[j]); c.text = ""
            run = c.paragraphs[0].add_run(str(v)); run.font.size = Pt(9.5); run.font.name = "Arial"
            if header and i == 0: run.bold = True; run.font.color.rgb = RGBColor(255,255,255); shade(c, "1F3A8A")
    d.add_paragraph(); return t

t = d.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_ = t.add_run("Test Summary Report"); r_.bold = True; r_.font.size = Pt(22); r_.font.color.rgb = RGBColor(0x1F,0x3A,0x8A)
t = d.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER; t.add_run("Web Application Manual Testing – User Login and Registration").italic = True

d.add_heading("1. Project Information", 1)
table([("Item","Details"),("Application under test","User Login & Registration web app (HTML, CSS, JavaScript)"),("Pages tested","Login, Registration, Forgot Password, Dashboard"),
 ("Test type","Manual / functional testing (steps executed against a live browser)"),("Environment",ENV),("Test date",DATE),("Tester","[Your name]")], [1.9,4.8])

d.add_heading("2. Scope and Approach", 1)
d.add_paragraph("In scope: registration, login, forgot password, dashboard, logout, form validations, basic UI and basic security checks. Out of scope: performance, load testing, real e-mail delivery and a real back-end (the app stores data in the browser).")
d.add_paragraph("Techniques used: functional, positive and negative testing; boundary value analysis (phone length 9/10/11, password length 7/8); equivalence partitioning (email, phone and name formats); UI testing (links, masking, mobile width, long text) and validation testing.")

d.add_heading("3. Test Execution Summary", 1)
table([("Metric","Result"),("Total test cases",total),("Executed",f"{total}"),("Passed",passed),("Failed",failed),("Not executed",0),
 ("Execution percentage",f"{total/total:.0%}"),("Pass percentage",f"{passed/total:.1%}"),("Defects identified",len(BUGS))], [3,2])
d.add_heading("Results by module", 2)
table([("Module","Total","Pass","Fail")] + [(m, sum(c.values()), c["Pass"], c["Fail"]) for m,c in mods.items()], [2.6,1,1,1])

d.add_heading("4. Defects Identified", 1)
d.add_paragraph(f"{len(BUGS)} defects were found: {sev['High']} High, {sev['Medium']} Medium and {sev['Low']} Low severity. All are currently Open. Full details, steps and screenshots are in Bug_Reports.xlsx.")
table([("ID","Title","Severity","Priority","Test Case")] + [(b["id"],b["title"],b["sev"],b["pri"],b["tc"]) for b in BUGS], [0.8,3.6,0.8,0.8,0.8])

d.add_heading("5. Observations (not counted as defects)", 1)
d.add_paragraph("Login shows different messages for 'No account found' and 'Incorrect password'. This matches the stated requirement, but it lets an outsider discover which emails are registered. A production system would normally show one general message.")
d.add_paragraph("The app has no back-end, so data lives in the browser only and could not be tested for server-side validation.")

d.add_heading("6. Conclusion", 1)
d.add_paragraph(f"All {total} planned test cases were executed. {passed} passed ({passed/total:.1%}) and {failed} failed. The core flows (register, login, forgot password, dashboard, logout, access to dashboard without login) work, and all the specified validations (empty fields, invalid email format, wrong password, password mismatch, minimum password length, phone number length) behave correctly. "
                "The failures are in edge cases: stricter email/name/password checks, case-insensitive email handling, layout with very long text and, most importantly, plain-text password storage (BUG-001).")
d.add_paragraph("Recommendation: the application is not ready for release until BUG-001 is fixed and BUG-002 to BUG-006 are corrected and re-tested. Low severity items may be fixed in the next cycle.")

d.add_heading("7. How these results were obtained", 1)
d.add_paragraph(f"Each test case in Test_Cases.xlsx was executed on {DATE} in Google Chrome, step by step as written, and the observed behaviour was recorded as the Actual Result. Execution was done with a script (tests/run_tests.py) that performs the same clicks and typing a human would, then reads what the page shows. The tester should repeat the steps manually and replace any Actual Result that differs.")
d.save("docs/Test_Summary_Report.docx")
print("built", total, passed, failed)
