# Web Application Manual Testing – QA Testing Project

A small User Login & Registration web app (HTML, CSS, JavaScript) built to practise **manual software testing**: test case design, execution, defect reporting and test summary reporting.

## Folder structure
```
QA-Login-Project/
├── app/                      <- the application under test
│   ├── index.html            (Login)
│   ├── register.html         (Registration)
│   ├── forgot.html           (Forgot password)
│   ├── dashboard.html        (Dashboard + Logout)
│   ├── css/style.css
│   └── js/auth.js            (all validation and login logic)
├── docs/
│   ├── Test_Cases.xlsx       (34 test cases + summary sheet)
│   ├── Bug_Reports.xlsx      (8 defects)
│   ├── Test_Summary_Report.docx
│   └── Beginner_Guide.md     (how to run and test step by step)
├── tests/
│   ├── run_tests.py          (script that replays every test case in Chrome)
│   ├── build_docs.py         (builds the Excel/Word files from results.json)
│   ├── results.json
│   └── screenshots/          (one screenshot per test case = evidence)
└── README.md
```

## Run the application
```
cd QA-Login-Project/app
python -m http.server 8080
```
Open http://localhost:8080/index.html in Chrome. (Double-clicking index.html also works.)

## Features
Login, registration, forgot password, dashboard with user details, logout.
Validations: empty fields, invalid email, wrong password, password mismatch, minimum 8-character password, 10-digit phone number, duplicate email.
Data is kept in the browser (localStorage) – there is no server.

## Testing summary (executed 18-Dec-2026, Google Chrome)
| Total | Executed | Passed | Failed | Execution % | Pass % | Defects |
|---|---|---|---|---|---|---|
| 34 | 34 | 26 | 8 | 100% | 76.5% | 8 (1 High, 5 Medium, 2 Low) |

Techniques: functional, positive/negative, boundary value analysis, equivalence partitioning, UI, validation and basic security testing.

## Defects found
| ID | Title | Severity |
|---|---|---|
| BUG-001 | Passwords stored in plain text in browser storage | High |
| BUG-002 | Duplicate account possible with email in different case | Medium |
| BUG-003 | Login fails when email typed in different case | Medium |
| BUG-004 | Email without domain extension (rahul@example) accepted | Medium |
| BUG-005 | Full Name of only spaces accepted | Medium |
| BUG-006 | Password of only spaces accepted | Medium |
| BUG-007 | Full Name of digits/symbols accepted | Low |
| BUG-008 | 300-character name breaks dashboard layout | Low |

## About the results
The app was written as a simple front-end exercise; the defects above were **not** hidden on purpose – they are the real gaps found when the test cases were run. Each test case was executed in Chrome with a script (`tests/run_tests.py`) that follows the written steps, and the observed behaviour was recorded as the Actual Result. Re-run every case by hand and update the sheets with what you observe.

## Re-run everything
```
cd QA-Login-Project/app && python -m http.server 8080 &
cd ../tests && pip install playwright && python run_tests.py
```
