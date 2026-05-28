from selenium import webdriver
from selenium.webdriver.common.by import By
import sqlite3
import time

# Open browser
driver = webdriver.Chrome()

# Open application
driver.get("http://127.0.0.1:5000")

time.sleep(2)

# Test result
if "QA" in driver.title:
    result = "Passed"
else:
    result = "Failed"

# Save result to database
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

cursor.execute('''
    INSERT INTO automation_results (test_name, result)
    VALUES (?, ?)
''', ("Homepage Automation Test", result))

conn.commit()
conn.close()

print(result)

driver.quit()