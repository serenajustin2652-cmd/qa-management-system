from datetime import date
import os
import sqlite3

from flask import Flask, redirect, render_template, request, url_for


app = Flask(__name__)
DB_PATH = os.path.join('database', 'database.db')

BUG_PRIORITIES = ['P1', 'P2', 'P3', 'P4']
BUG_SEVERITIES = ['Low', 'Medium', 'High', 'Critical']
BUG_STATUSES = [
    'Open',
    'Assigned',
    'In Progress',
    'Fixed',
    'Retesting',
    'Closed'
]


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')

    return conn


def optional_int(value):
    return int(value) if value else None


def seed_table_if_empty(cursor, table_name, insert_sql, rows):
    cursor.execute(f'SELECT COUNT(*) AS total FROM {table_name}')

    if cursor.fetchone()['total'] == 0:
        cursor.executemany(insert_sql, rows)


def add_column_if_missing(cursor, table_name, column_name, column_definition):
    cursor.execute(f'PRAGMA table_info({table_name})')
    columns = [column['name'] for column in cursor.fetchall()]

    if column_name not in columns:
        cursor.execute(
            f'ALTER TABLE {table_name} ADD COLUMN {column_definition}'
        )


def get_default_project_id():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT id FROM projects ORDER BY id LIMIT 1')
    project = cursor.fetchone()

    conn.close()

    return project['id'] if project else None


def get_reference_data():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT id, project_name FROM projects ORDER BY project_name')
    projects = cursor.fetchall()

    cursor.execute('SELECT id, name FROM users ORDER BY name')
    users = cursor.fetchall()

    cursor.execute('SELECT id, sprint_name FROM sprints ORDER BY id')
    sprints = cursor.fetchall()

    conn.close()

    return projects, users, sprints


def get_count(cursor, table_name):
    cursor.execute(f'SELECT COUNT(*) AS total FROM {table_name}')

    return cursor.fetchone()['total']


def init_db():
    os.makedirs('database', exist_ok=True)

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            description TEXT NOT NULL,
            created_date TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sprints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sprint_name TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bugs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'P3',
            severity TEXT NOT NULL,
            status TEXT NOT NULL,
            assigned_to INTEGER,
            sprint_id INTEGER,
            created_date TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id),
            FOREIGN KEY (assigned_to) REFERENCES users(id),
            FOREIGN KEY (sprint_id) REFERENCES sprints(id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS test_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER,
            scenario TEXT NOT NULL,
            testing_type TEXT NOT NULL,
            expected_result TEXT NOT NULL,
            actual_result TEXT NOT NULL,
            status TEXT NOT NULL,
            created_date TEXT,
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS automation_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_name TEXT NOT NULL,
            result TEXT NOT NULL
        )
    ''')

    add_column_if_missing(cursor, 'bugs', 'project_id', 'project_id INTEGER')
    add_column_if_missing(cursor, 'bugs', 'priority', "priority TEXT DEFAULT 'P3'")
    add_column_if_missing(cursor, 'bugs', 'created_date', 'created_date TEXT')
    add_column_if_missing(cursor, 'bugs', 'sprint_id', 'sprint_id INTEGER')
    add_column_if_missing(cursor, 'test_cases', 'project_id', 'project_id INTEGER')
    add_column_if_missing(cursor, 'test_cases', 'created_date', 'created_date TEXT')

    seed_table_if_empty(
        cursor,
        'users',
        'INSERT INTO users (name, email) VALUES (?, ?)',
        [
            ('Serena', 'serena@test.com'),
            ('Arun', 'arun@test.com')
        ]
    )

    seed_table_if_empty(
        cursor,
        'projects',
        'INSERT INTO projects (project_name, description, created_date) VALUES (?, ?, ?)',
        [
            (
                'QAlytics Demo Project',
                'Default project for bug tracking and testing workflows.',
                date.today().isoformat()
            )
        ]
    )

    seed_table_if_empty(
        cursor,
        'sprints',
        'INSERT INTO sprints (sprint_name, status) VALUES (?, ?)',
        [
            ('Sprint 1', 'Active'),
            ('Sprint 2', 'Completed')
        ]
    )

    cursor.execute('SELECT id FROM projects ORDER BY id LIMIT 1')
    default_project = cursor.fetchone()

    if default_project:
        cursor.execute(
            'UPDATE bugs SET project_id = ? WHERE project_id IS NULL',
            (default_project['id'],)
        )
        cursor.execute(
            'UPDATE test_cases SET project_id = ? WHERE project_id IS NULL',
            (default_project['id'],)
        )

    cursor.execute(
        "UPDATE bugs SET priority = 'P3' WHERE priority IS NULL OR priority = ''"
    )
    cursor.execute(
        "UPDATE bugs SET created_date = DATE('now') WHERE created_date IS NULL OR created_date = ''"
    )
    cursor.execute(
        "UPDATE test_cases SET created_date = DATE('now') WHERE created_date IS NULL OR created_date = ''"
    )

    conn.commit()
    conn.close()


@app.route('/')
def home():
    return render_template('home.html')


@app.route('/report_bug')
def report_bug():
    projects, users, sprints = get_reference_data()

    return render_template(
        'index.html',
        projects=projects,
        users=users,
        sprints=sprints,
        priorities=BUG_PRIORITIES,
        severities=BUG_SEVERITIES
    )


@app.route('/add_bug', methods=['POST'])
def add_bug():
    project_id = optional_int(request.form.get('project_id'))
    assigned_to = optional_int(request.form.get('assigned_to'))
    sprint_id = optional_int(request.form.get('sprint_id'))

    if project_id is None:
        project_id = get_default_project_id()

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO bugs (
            project_id,
            title,
            description,
            priority,
            severity,
            status,
            assigned_to,
            sprint_id,
            created_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        project_id,
        request.form['title'],
        request.form['description'],
        request.form['priority'],
        request.form['severity'],
        'Open',
        assigned_to,
        sprint_id,
        date.today().isoformat()
    ))

    conn.commit()
    conn.close()

    return redirect(url_for('bug_added'))


@app.route('/bug_added')
def bug_added():
    return render_template('bug_added.html')


@app.route('/bugs')
def view_bugs():
    search = request.args.get('search', '').strip()
    severity = request.args.get('severity', '').strip()

    query = '''
        SELECT
            bugs.id,
            projects.project_name,
            bugs.title,
            bugs.description,
            bugs.priority,
            bugs.severity,
            bugs.status,
            COALESCE(users.name, 'Unassigned') AS assigned_user,
            bugs.created_date
        FROM bugs
        INNER JOIN projects
        ON bugs.project_id = projects.id
        LEFT JOIN users
        ON bugs.assigned_to = users.id
    '''
    params = []
    filters = []

    if search:
        filters.append('bugs.title LIKE ?')
        params.append(f'%{search}%')

    if severity:
        filters.append('bugs.severity = ?')
        params.append(severity)

    if filters:
        query += ' WHERE ' + ' AND '.join(filters)

    query += ' ORDER BY bugs.id DESC'

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    bugs = cursor.fetchall()
    conn.close()

    return render_template(
        'bugs.html',
        bugs=bugs,
        severities=BUG_SEVERITIES,
        search=search,
        selected_severity=severity
    )


@app.route('/edit_bug/<int:bug_id>', methods=['GET', 'POST'])
def edit_bug(bug_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        cursor.execute('''
            UPDATE bugs
            SET project_id = ?,
                title = ?,
                description = ?,
                priority = ?,
                severity = ?,
                status = ?,
                assigned_to = ?,
                sprint_id = ?
            WHERE id = ?
        ''', (
            optional_int(request.form.get('project_id')),
            request.form['title'],
            request.form['description'],
            request.form['priority'],
            request.form['severity'],
            request.form['status'],
            optional_int(request.form.get('assigned_to')),
            optional_int(request.form.get('sprint_id')),
            bug_id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for('view_bugs'))

    cursor.execute('SELECT * FROM bugs WHERE id = ?', (bug_id,))
    bug = cursor.fetchone()
    conn.close()

    if bug is None:
        return redirect(url_for('view_bugs'))

    projects, users, sprints = get_reference_data()

    return render_template(
        'edit_bug.html',
        bug=bug,
        projects=projects,
        users=users,
        sprints=sprints,
        priorities=BUG_PRIORITIES,
        severities=BUG_SEVERITIES,
        statuses=BUG_STATUSES
    )


@app.route('/delete_bug/<int:bug_id>', methods=['POST'])
def delete_bug(bug_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('DELETE FROM bugs WHERE id = ?', (bug_id,))

    conn.commit()
    conn.close()

    return redirect(url_for('view_bugs'))


@app.route('/close_bug/<int:bug_id>')
def close_bug(bug_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE bugs SET status = 'Closed' WHERE id = ?",
        (bug_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('view_bugs'))


@app.route('/projects')
def projects():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT id, project_name, description, created_date
        FROM projects
        ORDER BY id DESC
    ''')
    project_rows = cursor.fetchall()

    conn.close()

    return render_template('projects.html', projects=project_rows)


@app.route('/create_project', methods=['GET', 'POST'])
def create_project():
    if request.method == 'POST':
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO projects (project_name, description, created_date)
            VALUES (?, ?, ?)
        ''', (
            request.form['project_name'],
            request.form['description'],
            date.today().isoformat()
        ))

        conn.commit()
        conn.close()

        return redirect(url_for('projects'))

    return render_template('create_project.html')


@app.route('/add_project', methods=['POST'])
def add_project():
    return create_project()


@app.route('/testcases')
def testcases():
    projects, _, _ = get_reference_data()

    return render_template('testcases.html', projects=projects)


@app.route('/add_testcase', methods=['POST'])
def add_testcase():
    project_id = optional_int(request.form.get('project_id'))

    if project_id is None:
        project_id = get_default_project_id()

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO test_cases (
            project_id,
            scenario,
            testing_type,
            expected_result,
            actual_result,
            status,
            created_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        project_id,
        request.form['scenario'],
        request.form['testing_type'],
        request.form['expected_result'],
        request.form['actual_result'],
        request.form['status'],
        date.today().isoformat()
    ))

    conn.commit()
    conn.close()

    return redirect(url_for('view_testcases'))


@app.route('/view_testcases')
def view_testcases():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT
            test_cases.id,
            projects.project_name,
            test_cases.scenario,
            test_cases.testing_type,
            test_cases.expected_result,
            test_cases.actual_result,
            test_cases.status
        FROM test_cases
        INNER JOIN projects
        ON test_cases.project_id = projects.id
        ORDER BY test_cases.id DESC
    ''')
    testcase_rows = cursor.fetchall()

    conn.close()

    return render_template('view_testcases.html', testcases=testcase_rows)


@app.route('/automation_results')
def automation_results():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM automation_results ORDER BY id DESC')
    tests = cursor.fetchall()

    conn.close()

    return render_template('automation_results.html', tests=tests)


@app.route('/dashboard')
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) AS total FROM bugs')
    total_bugs = cursor.fetchone()['total']

    severity_counts = {}

    for severity in BUG_SEVERITIES:
        cursor.execute(
            'SELECT COUNT(*) AS total FROM bugs WHERE severity = ?',
            (severity,)
        )
        severity_counts[severity] = cursor.fetchone()['total']

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM test_cases
        WHERE status = 'Fail'
    """)
    failed_tests = cursor.fetchone()['total']

    cursor.execute('SELECT COUNT(*) AS total FROM test_cases')
    total_tests = cursor.fetchone()['total']

    if total_tests > 0:
        pass_rate = int(((total_tests - failed_tests) / total_tests) * 100)
    else:
        pass_rate = 0

    cursor.execute('''
        SELECT sprint_name
        FROM sprints
        WHERE status = 'Active'
        ORDER BY id DESC
        LIMIT 1
    ''')
    active_sprint = cursor.fetchone()

    cursor.execute('''
        SELECT title, severity
        FROM bugs
        ORDER BY id DESC
        LIMIT 1
    ''')
    recent_bug = cursor.fetchone()

    cursor.execute('''
        SELECT test_name, result
        FROM automation_results
        ORDER BY id DESC
        LIMIT 1
    ''')
    automation_result = cursor.fetchone()

    recent_activity = []

    cursor.execute('''
        SELECT title AS item, created_date
        FROM bugs
        ORDER BY id DESC
        LIMIT 1
    ''')
    activity = cursor.fetchone()

    if activity:
        recent_activity.append({
            'action': 'Bug Created',
            'item': activity['item'],
            'created_date': activity['created_date']
        })

    cursor.execute('''
        SELECT scenario AS item, created_date
        FROM test_cases
        ORDER BY id DESC
        LIMIT 1
    ''')
    activity = cursor.fetchone()

    if activity:
        recent_activity.append({
            'action': 'Test Case Added',
            'item': activity['item'],
            'created_date': activity['created_date']
        })

    cursor.execute('''
        SELECT project_name AS item, created_date
        FROM projects
        ORDER BY id DESC
        LIMIT 1
    ''')
    activity = cursor.fetchone()

    if activity:
        recent_activity.append({
            'action': 'Project Added',
            'item': activity['item'],
            'created_date': activity['created_date']
        })

    conn.close()

    return render_template(
        'dashboard.html',
        total_bugs=total_bugs,
        failed_tests=failed_tests,
        pass_rate=pass_rate,
        active_sprint=active_sprint['sprint_name'] if active_sprint else 'Sprint 1',
        recent_bug=recent_bug,
        automation_result=automation_result,
        high_bugs=severity_counts['High'],
        medium_bugs=severity_counts['Medium'],
        low_bugs=severity_counts['Low'],
        critical_bugs=severity_counts['Critical'],
        severity_counts=severity_counts,
        recent_activity=recent_activity
    )


@app.route('/database_overview')
def database_overview():
    conn = get_db_connection()
    cursor = conn.cursor()

    counts = {
        'Users': get_count(cursor, 'users'),
        'Projects': get_count(cursor, 'projects'),
        'Bugs': get_count(cursor, 'bugs'),
        'Test Cases': get_count(cursor, 'test_cases'),
        'Automation Results': get_count(cursor, 'automation_results')
    }

    conn.close()

    return render_template('database_overview.html', counts=counts)


@app.route('/download_bug_report')
def download_bug_report():
    return render_template('pdf_export.html')


init_db()


if __name__ == '__main__':
    app.run(debug=True)
