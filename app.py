from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

# Create database and table
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bugs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            severity TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')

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

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO bugs (title, description, severity, status)
        VALUES (?, ?, ?, ?)
    ''', (title, description, severity, 'Open'))

    conn.commit()
    conn.close()

    return "Bug Added Successfully!"
# View all bugs
@app.route('/bugs')
def view_bugs():

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM bugs')

    bugs = cursor.fetchall()

    conn.close()

    return render_template('bugs.html', bugs=bugs)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)