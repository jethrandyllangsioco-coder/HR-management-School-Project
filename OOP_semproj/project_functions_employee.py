"""
Employee Management Module

This module handles all employee-related operations including:
- Employee CRUD operations (create, read, update)
- Employee status management (active, fired, deceased, etc.)
- Employee personal information (name, age, gender, email)
- Company information (position, department, salary, employment status)
"""

from typing import List, Dict, Optional

# Import shared database utilities
from db_utils import _connect, DB_NAME, DB_TIMEOUT


# Ensures the gender column exists in the employees_personal table
def _ensure_employee_personal_columns():
    conn, cur = _connect()
    cur.execute("PRAGMA table_info(employees_personal)")
    cols = [c[1] for c in cur.fetchall()]
    if "gender" not in cols:
        cur.execute("ALTER TABLE employees_personal ADD COLUMN gender TEXT DEFAULT 'Unspecified'")
        conn.commit()
    conn.close()

#========== EMPLOYEE CLASS ==========#
class Employee:
    # Initializes an Employee instance with all employee information
    def __init__(
        self,
        employee_id: int,
        first_name: str,
        last_name: str,
        age: Optional[int],
        gender: Optional[str],
        life_status: str,
        email: str,
        position: str,
        department: str,
        employment_status: str,
        salary: float,
    ):
        self.employee_id = employee_id
        self.first_name = first_name
        self.last_name = last_name
        self.age = age
        self.gender = gender
        self.life_status = life_status
        self.email = email
        self.position = position
        self.department = department
        self.employment_status = employment_status
        self.salary = salary

    # ---------------------- CRUD ---------------------- #
    # Retrieves all employees from the database with their personal and company information
    @staticmethod
    def get_all_employees() -> List[Dict]:
        _ensure_employee_personal_columns()
        conn, cur = _connect()
        cur.execute(
            """
            SELECT ep.employee_id, ep.first_name, ep.last_name, ep.age, ep.gender, ep.life_status, ep.email,
                   ec.position, ec.department, ec.salary, ec.employment_status
            FROM employees_personal ep
            JOIN employees_company ec ON ep.employee_id = ec.employee_id
        """
        )
        rows = cur.fetchall()
        conn.close()
        return [
            {
                "employee_id": r[0],
                "first_name": r[1],
                "last_name": r[2],
                "age": r[3],
                "gender": r[4],
                "life_status": r[5],
                "email": r[6],
                "position": r[7],
                "department": r[8],
                "salary": r[9],
                "employment_status": r[10],
            }
            for r in rows
        ]

    # Creates a new employee record in the database and returns the Employee instance
    @classmethod
    def create_employee(
        cls,
        first_name: str,
        last_name: str,
        email: str,
        position: str,
        department: str,
        salary: float,
        age: Optional[int] = None,
        gender: str = "Unspecified",
        life_status: str = "Alive",
        employment_status: str = "Active",
    ):
        _ensure_employee_personal_columns()
        conn, cur = _connect()
        cur.execute(
            """
            INSERT INTO employees_personal (first_name, last_name, age, gender, life_status, email)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (first_name, last_name, age, gender, life_status, email),
        )
        employee_id = cur.lastrowid
        cur.execute(
            """
            INSERT INTO employees_company (employee_id, position, department, employment_status, salary)
            VALUES (?, ?, ?, ?, ?)
        """,
            (employee_id, position, department, employment_status, salary),
        )
        conn.commit()
        conn.close()
        return cls(
            employee_id,
            first_name,
            last_name,
            age,
            gender,
            life_status,
            email,
            position,
            department,
            employment_status,
            salary,
        )

    # Updates the employee's employment status and optionally updates life_status if status is 'Deceased'
    def change_status(self, new_status: str, reason: str = ""):
        conn, cur = _connect()
        # Ensure reason column exists
        cur.execute("PRAGMA table_info(employees_company)")
        cols = [c[1] for c in cur.fetchall()]
        if "status_reason" not in cols:
            cur.execute("ALTER TABLE employees_company ADD COLUMN status_reason TEXT")
        cur.execute(
            "UPDATE employees_company SET employment_status=?, status_reason=? WHERE employee_id=?",
            (new_status, reason or "", self.employee_id),
        )
        # Update life_status if status is Deceased
        if new_status == "Deceased":
            cur.execute(
                "UPDATE employees_personal SET life_status=? WHERE employee_id=?",
                ("Deceased", self.employee_id),
            )
        conn.commit()
        conn.close()
        self.employment_status = new_status
        if new_status == "Deceased":
            self.life_status = "Deceased"

    # Updates the employee's job position in the database
    def change_position(self, new_position: str):
        conn, cur = _connect()
        cur.execute(
            "UPDATE employees_company SET position=? WHERE employee_id=?",
            (new_position, self.employee_id),
        )
        conn.commit()
        conn.close()
        self.position = new_position

    # Updates the employee's department in the database
    def change_department(self, new_department: str):
        conn, cur = _connect()
        cur.execute(
            "UPDATE employees_company SET department=? WHERE employee_id=?",
            (new_department, self.employee_id),
        )
        conn.commit()
        conn.close()
        self.department = new_department

    # Updates the employee's salary in the database and updates the instance variable
    def update_salary(self, new_salary: float):
        conn, cur = _connect()
        cur.execute(
            "UPDATE employees_company SET salary=? WHERE employee_id=?",
            (new_salary, self.employee_id),
        )
        conn.commit()
        conn.close()
        self.salary = new_salary

    # Updates the employee's gender in the database
    def update_gender(self, gender: str):
        _ensure_employee_personal_columns()
        conn, cur = _connect()
        cur.execute("UPDATE employees_personal SET gender=? WHERE employee_id=?", (gender, self.employee_id))
        conn.commit()
        conn.close()
        self.gender = gender

    # Updates the employee's first name in the database
    def update_first_name(self, new_first_name: str):
        conn, cur = _connect()
        cur.execute("UPDATE employees_personal SET first_name=? WHERE employee_id=?", (new_first_name, self.employee_id))
        conn.commit()
        conn.close()
        self.first_name = new_first_name

    # Updates the employee's last name in the database
    def update_last_name(self, new_last_name: str):
        conn, cur = _connect()
        cur.execute("UPDATE employees_personal SET last_name=? WHERE employee_id=?", (new_last_name, self.employee_id))
        conn.commit()
        conn.close()
        self.last_name = new_last_name

    # Updates the employee's email address in the database
    def update_email(self, new_email: str):
        conn, cur = _connect()
        cur.execute("UPDATE employees_personal SET email=? WHERE employee_id=?", (new_email, self.employee_id))
        conn.commit()
        conn.close()
        self.email = new_email

    # Retrieves detailed information about a specific employee including personal and company details
    @staticmethod
    def get_employee_details(employee_id: int) -> Optional[Dict]:
        _ensure_employee_personal_columns()
        conn, cur = _connect()
        # Ensure reason column exists
        cur.execute("PRAGMA table_info(employees_company)")
        cols = [c[1] for c in cur.fetchall()]
        if "status_reason" not in cols:
            cur.execute("ALTER TABLE employees_company ADD COLUMN status_reason TEXT")
        cur.execute(
            """
            SELECT ep.employee_id, ep.first_name, ep.last_name, ep.age, ep.gender, ep.life_status, ep.email,
                   ec.position, ec.department, ec.salary, ec.employment_status, ec.status_reason
            FROM employees_personal ep
            JOIN employees_company ec ON ep.employee_id = ec.employee_id
            WHERE ep.employee_id = ?
        """,
            (employee_id,),
        )
        row = cur.fetchone()
        conn.close()
        if not row:
            return None
        return {
            "employee_id": row[0],
            "first_name": row[1],
            "last_name": row[2],
            "age": row[3],
            "gender": row[4],
            "life_status": row[5],
            "email": row[6],
            "position": row[7],
            "department": row[8],
            "salary": row[9],
            "employment_status": row[10],
            "status_reason": row[11] if len(row) > 11 else "",
        }

# ==================== PAYROLL ==================== #
class SimplePayroll:
    # Initializes a SimplePayroll instance for the specified employee
    def __init__(self, employee_id: int):
        self.employee_id = employee_id

    # Retrieves the current salary for this employee from the database
    def _get_salary(self) -> float:
        conn, cur = _connect()
        cur.execute("SELECT salary FROM employees_company WHERE employee_id=?", (self.employee_id,))
        row = cur.fetchone()
        conn.close()
        if not row:
            raise ValueError("Employee not found for payroll.")
        return row[0]


    # Updates the employee's salary in the database (SimplePayroll class method - does not update instance variable since SimplePayroll doesn't store salary)
    def update_salary(self, new_salary: float):
        conn, cur = _connect()
        cur.execute("UPDATE employees_company SET salary=? WHERE employee_id=?", (new_salary, self.employee_id))
        conn.commit()
        conn.close()

    # Adds a bonus amount to the employee's current salary
    def apply_bonus(self, amount: float):
        conn, cur = _connect()
        current = self._get_salary()
        cur.execute("UPDATE employees_company SET salary=? WHERE employee_id=?", (current + amount, self.employee_id))
        conn.commit()
        conn.close()

