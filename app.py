from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

# Create database and tables
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL
        )
    ''')

        # Bugs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bugs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            severity TEXT NOT NULL,
            status TEXT NOT NULL,
            assigned_to INTEGER,
            FOREIGN KEY (assigned_to)
            REFERENCES users(id)
        )
    ''')

    # Test cases table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS test_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scenario TEXT NOT NULL,
            testing_type TEXT NOT NULL,
            expected_result TEXT NOT NULL,
            actual_result TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')

    # Automation results table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS automation_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_name TEXT NOT NULL,
            result TEXT NOT NULL
        )
    ''')
     # Insert sample users
    cursor.execute("""
        INSERT INTO users (name, email)
        VALUES ('Serena', 'serena@test.com')
    """)

    cursor.execute("""
        INSERT INTO users (name, email)
        VALUES ('Arun', 'arun@test.com')
    """)


    conn.commit()
    conn.close()

# Homepage
@app.route('/')
def home():
    return render_template('index.html')

# Add bug
@app.route('/add_bug', methods=['POST'])
def add_bug():

    title = request.form['title']
    description = request.form['description']
    severity = request.form['severity']
    assigned_to = request.form['assigned_to']

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO bugs(title, description, severity, status, assigned_to)
        VALUES (?, ?, ?, ?, ?)
    ''', (title, description, severity, 'Open', assigned_to))

    conn.commit()
    conn.close()

    return "Bug Added Successfully!"

# View bugs
@app.route('/bugs')
def view_bugs():

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
    SELECT
        bugs.id,
        bugs.title,
        bugs.description,
        bugs.severity,
        bugs.status,
        users.name
    FROM bugs
    INNER JOIN users
    ON bugs.assigned_to = users.id
''')

    bugs = cursor.fetchall()

    conn.close()

    return render_template('bugs.html', bugs=bugs)

# Test case page
@app.route('/testcases')
def testcases():
    return render_template('testcases.html')

# Add test case
@app.route('/add_testcase', methods=['POST'])
def add_testcase():

    scenario = request.form['scenario']
    testing_type = request.form['testing_type']
    expected_result = request.form['expected_result']
    actual_result = request.form['actual_result']
    status = request.form['status']

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO test_cases
        (scenario, testing_type, expected_result, actual_result, status)
        VALUES (?, ?, ?, ?, ?)
    ''', (scenario, testing_type, expected_result, actual_result, status))

    conn.commit()
    conn.close()

    return "Test Case Added Successfully!"

# View test cases
@app.route('/view_testcases')
def view_testcases():

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM test_cases')

    testcases = cursor.fetchall()

    conn.close()

    return render_template(
        'view_testcases.html',
        testcases=testcases
    )

# View automation results
@app.route('/automation_results')
def automation_results():

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM automation_results')

    tests = cursor.fetchall()

    conn.close()

    return render_template(
        'automation_results.html',
        tests=tests
    )
# Dashboard
@app.route('/dashboard')
def dashboard():

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Total bugs
    cursor.execute('SELECT COUNT(*) FROM bugs')
    total_bugs = cursor.fetchone()[0]

    # Failed test cases
    cursor.execute("""
        SELECT COUNT(*)
        FROM test_cases
        WHERE status='Fail'
    """)
    failed_tests = cursor.fetchone()[0]

    # Total test cases
    cursor.execute('SELECT COUNT(*) FROM test_cases')
    total_tests = cursor.fetchone()[0]

    # Pass rate calculation
    if total_tests > 0:
        pass_rate = int(
            ((total_tests - failed_tests) / total_tests) * 100
        )
    else:
        pass_rate = 0

    # Recent bug
    cursor.execute('''
        SELECT title, severity
        FROM bugs
        ORDER BY id DESC
        LIMIT 1
    ''')

    recent_bug = cursor.fetchone()

    # Recent automation result
    cursor.execute('''
        SELECT test_name, result
        FROM automation_results
        ORDER BY id DESC
        LIMIT 1
    ''')

    automation_result = cursor.fetchone()

    conn.close()

    return render_template(
        'dashboard.html',
        total_bugs=total_bugs,
        failed_tests=failed_tests,
        pass_rate=pass_rate,
        recent_bug=recent_bug,
        automation_result=automation_result
    )

if __name__ == '__main__':
    init_db()
    app.run(debug=True)