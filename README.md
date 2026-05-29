# QAlytics

QAlytics is a Flask-based QA Management and Analytics Platform for managing projects, bugs, test cases, automation results, sprint tracking, and testing workflows with visual dashboard analytics.

## Project Overview

This project was built as an internship-ready QA management system using Flask, SQLite, Bootstrap, Chart.js, and Selenium. It provides a complete workflow for reporting bugs, organizing them by project, managing test cases, storing automation results, and reviewing QA metrics from a dashboard.

## Features

- Project management with create and view project pages
- Bug tracking with project, priority, severity, status, assigned user, and created date
- Full bug edit and delete functionality
- Search and severity filter for bug records
- Styled bug submission success page
- Test case management with pass/fail status
- Automation results page for Selenium test output
- Dashboard analytics with Bootstrap cards
- Chart.js pie chart and bar chart for bug severity counts
- Recent activity section for latest project, bug, and test case updates
- Database overview page with table counts and relationship summary
- Common Bootstrap navigation bar and footer across all pages
- Placeholder route for future PDF bug report export

## Tech Stack

- Python
- Flask
- SQLite
- Bootstrap 5
- Chart.js
- Selenium
- HTML/CSS

## Project Structure

```text
qa-management-system/
├── app.py
├── requirements.txt
├── automation/
│   └── automation_test.py
├── database/
│   └── oracle_test.py
├── static/
│   └── css/
│       └── style.css
└── templates/
    ├── base.html
    ├── home.html
    ├── dashboard.html
    ├── index.html
    ├── bugs.html
    ├── edit_bug.html
    ├── bug_added.html
    ├── projects.html
    ├── create_project.html
    ├── testcases.html
    ├── view_testcases.html
    ├── automation_results.html
    ├── database_overview.html
    └── pdf_export.html
```

## Setup Instructions

1. Clone the repository:

```powershell
git clone https://github.com/serenajustin2652-cmd/qa-management-system.git
cd qa-management-system
```

2. Create a virtual environment:

```powershell
py -m venv venv
```

3. Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

4. Install dependencies:

```powershell
pip install -r requirements.txt
```

5. Run the Flask app:

```powershell
python app.py
```

6. Open the application:

```text
http://127.0.0.1:5000
```

## Main Routes

| Route | Description |
| --- | --- |
| `/` | QAlytics landing page |
| `/dashboard` | Analytics dashboard |
| `/projects` | View projects |
| `/create_project` | Create project |
| `/report_bug` | Add bug form |
| `/bugs` | View, search, filter, edit, and delete bugs |
| `/testcases` | Add test case |
| `/view_testcases` | View test cases |
| `/automation_results` | View automation test results |
| `/database_overview` | View database counts and relationships |
| `/download_bug_report` | PDF export placeholder |

## Database Design

QAlytics uses SQLite with relational tables:

- `users`
- `projects`
- `bugs`
- `test_cases`
- `automation_results`
- `sprints`

Relationships:

- Users -> Bugs
- Projects -> Bugs
- Projects -> Test Cases
- Sprints -> Bugs

The SQLite database is initialized automatically when the Flask app starts. Existing local database files are ignored by Git.

## Automation Testing

The `automation/automation_test.py` script uses Selenium to open the application homepage and store the automation result in the SQLite database.

Run it after starting the Flask server:

```powershell
python automation/automation_test.py
```

## Notes

- The project keeps Flask, SQLite, Bootstrap, Chart.js, and Selenium as the core tools.
- The PDF export route is currently a styled placeholder and can be extended later.
- If the virtual environment breaks, delete `venv` and recreate it with `py -m venv venv`.
