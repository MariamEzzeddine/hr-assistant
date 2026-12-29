import random
import sqlite3
from contextlib import closing
from datetime import date, timedelta

TOTAL_EMPLOYEES = 100
random.seed(42)  # same fake data every time

ROLES = {
    "Engineering": ["Software Engineer", "QA Engineer", "DevOps Engineer"],
    "Data": ["Data Scientist", "Data Analyst", "AI Engineer"],
    "Finance": ["Accountant", "Financial Analyst"],
    "Human Resources": ["Recruiter", "HR Specialist"],
    "Sales": ["Sales Representative", "Account Manager"],
    "Marketing": ["Content Writer", "Marketing Specialist"],
}

FIRST_NAMES = ["Ali", "Sara", "Omar", "Nour", "Rami", "Dana", "Hadi", "Yara",
               "Jad", "Rana", "Tarek", "Hiba", "Ziad", "Layal", "Fadi", "Joelle"]
LAST_NAMES = ["Saleh", "Mansour", "Farah", "Aoun", "Hamdan", "Saab", "Daher",
              "Karam", "Najjar", "Rizk", "Sabbagh", "Tannous"]

# Every first + last name combination, shuffled, so no name repeats
names = [f"{first} {last}" for first in FIRST_NAMES for last in LAST_NAMES]
random.shuffle(names)


def make_employee(employee_id, name, department, role, manager_id, leave=None):
    email = name.lower().replace(" ", ".") + "@example.com"
    hire_date = date(2016, 1, 1) + timedelta(days=random.randint(0, 3650))
    if leave is None:
        leave = random.randint(0, 25)
    return (employee_id, name, email, department, role,
            manager_id, hire_date.isoformat(), leave)


# 1. One manager per department
managers = {"Human Resources": "E24680"}
employees = [make_employee("E24680", "Maya Khoury", "Human Resources",
                           "HR Manager", None, 18)]
next_number = 10001

for department in ROLES:
    if department not in managers:
        employee_id = f"E{next_number}"
        next_number += 1
        managers[department] = employee_id
        employees.append(make_employee(employee_id, names.pop(), department,
                                       f"{department} Manager", None))

# 2. The two employees we use in our tests
employees.append(make_employee("E12345", "Lina Haddad", "Engineering",
                               "Software Engineer", managers["Engineering"], 12))
employees.append(make_employee("E67890", "Karim Nassar", "Finance",
                               "Accountant", managers["Finance"], 5))

# 3. Random employees until we reach the total
while len(employees) < TOTAL_EMPLOYEES:
    department = random.choice(list(ROLES))
    employees.append(make_employee(f"E{next_number}", names.pop(), department,
                                   random.choice(ROLES[department]),
                                   managers[department]))
    next_number += 1

with closing(sqlite3.connect("hr.db")) as conn:
    conn.execute("DROP TABLE IF EXISTS employees")
    conn.execute("""
        CREATE TABLE employees (
            employee_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            department TEXT NOT NULL,
            role TEXT NOT NULL,
            manager_id TEXT REFERENCES employees(employee_id),
            hire_date TEXT NOT NULL,
            leave_balance INTEGER NOT NULL
        )
    """)
    conn.executemany(
        "INSERT INTO employees VALUES (?, ?, ?, ?, ?, ?, ?, ?)", employees
    )
    conn.commit()

    print("Employees created:", len(employees))
    for department, count in conn.execute(
        "SELECT department, COUNT(*) FROM employees GROUP BY department"
    ):
        print(f"  {department}: {count}")