# Beginner Guide – Run, Test and Report

## 1. Words you must know
- **Test case**: one check written as steps + data + expected result.
- **Expected result**: what the app SHOULD do according to the requirement.
- **Actual result**: what the app REALLY did when you tried it. Pass = they match. Fail = they differ.
- **Defect (bug)**: a Fail that is caused by the application.
- **Severity**: how bad the damage is. **Priority**: how soon it should be fixed.
- **Positive test**: valid input, app should accept. **Negative test**: invalid input, app should reject.
- **Boundary value analysis (BVA)**: test at the edge of a limit (password min 8 -> test 7 and 8; phone 10 -> test 9, 10, 11).
- **Equivalence partitioning (EP)**: group inputs that behave the same (all emails without "@") and test one from each group.

## 2. Set up
1. Create folder `QA-Login-Project` (e.g. in Documents). Inside it create `app`, `docs`, `tests`.
2. Save the files exactly as in README.md (`app/index.html`, `app/js/auth.js`, `app/css/style.css` ...).
3. Install Python (python.org) if needed. Open a terminal:
   - Windows: `cd %USERPROFILE%\Documents\QA-Login-Project\app`
   - Mac/Linux: `cd ~/Documents/QA-Login-Project/app`
4. `python -m http.server 8080` (use `python3` on Mac/Linux). Keep this window open.
5. Open Chrome: http://localhost:8080/index.html

## 3. How to execute a test case (do this for every row of Test_Cases.xlsx)
1. Open `docs/Test_Cases.xlsx`. Read Scenario, Steps, Test Data, Expected Result.
2. **Clean start**: press F12 > Application > Local Storage > right-click localhost:8080 > Clear. Also Session Storage. Many tests depend on which users exist.
3. Follow the steps exactly. Type the Test Data exactly.
4. Watch what happens. Write it in the **Actual Result** column in plain words (what message, what page).
5. Compare with Expected. Same -> **Pass**. Different -> **Fail** and note the Defect ID.
6. For a Fail, take a screenshot (Windows: Win+Shift+S).

### Worked example – TC10 (password with 7 characters)
- Open register.html. Fill: Name Rahul Sharma, Email rahul.sharma@example.com, Phone 9876543210, Password `Abc@123`, Confirm `Abc@123`. Click Register.
- Expected: red text "Password must be at least 8 characters".
- Actual (observed): exactly that message, no account saved -> **Pass**.
- Why it matters: 7 is the boundary just below the allowed minimum – bugs hide at boundaries.

### Worked example – TC05 (email `rahul@example`)
- Expected: "Enter a valid email address". Actual: "Registration successful!" -> **Fail** -> BUG-004.

## 4. Writing a bug report
Title (short, specific) · Description · Steps to reproduce (so anyone can repeat it) · Expected · Actual · Severity · Priority · Status (New/Open -> Fixed -> Retested -> Closed). Attach a screenshot. See `Bug_Reports.xlsx` for 8 complete examples.

## 5. Finish
Fill the counts in the Summary sheet (it uses formulas) and update `Test_Summary_Report.docx`: total, passed, failed, execution % = executed / total x 100, defects, conclusion.

## 6. Interview explanation (60 seconds)
"I built a small login and registration web app with HTML, CSS and JavaScript and then tested it manually as a QA tester. I wrote 34 test cases with ID, steps, test data, expected and actual results, using positive and negative testing, boundary value analysis for phone and password length, equivalence partitioning for email and name formats, and UI and validation testing. I executed all 34 cases: 26 passed and 8 failed. The failures became 8 bug reports with steps to reproduce, severity and priority. The most serious was that passwords are saved as plain text in browser storage. Others were that email handling is case-sensitive, that an email like rahul@example is accepted, that spaces-only names and passwords are accepted, and that a very long name breaks the layout. I finished with a test summary report: 100% execution, 76.5% pass rate and a recommendation not to release until the high and medium defects are fixed and retested."

### Questions to expect
- *Severity vs priority?* Severity = impact on the system; priority = urgency to fix. A typo on the home page can be low severity but high priority.
- *Why test 7, 8 and 9 characters?* Boundary value analysis – errors cluster at limits.
- *What is regression testing?* Re-testing after a fix to make sure nothing else broke (after BUG-002 is fixed, re-run TC13, TC14, TC23).
- *Positive vs negative?* Valid vs invalid data.
