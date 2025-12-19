"""
Applicant Management Module

This module handles all applicant-related operations including:
- Applicant CRUD operations (create, read, update)
- Application workflow management (stages, interviews, exams)
- Interview scheduling and result tracking
- Exam scheduling and score management
- Pre-employment requirements tracking
- Onboarding process management
- Conversion of applicants to employees
"""

from datetime import datetime
from typing import List, Dict, Optional

from project_functions_employee import Employee

# Import shared database utilities
from db_utils import _connect, DB_NAME, DB_TIMEOUT

# Ensures the interview_round column exists in the interviews table
def _ensure_interview_round_column(cur):
    cur.execute("PRAGMA table_info(interviews)")
    cols = [c[1] for c in cur.fetchall()]
    if "interview_round" not in cols:
        cur.execute("ALTER TABLE interviews ADD COLUMN interview_round TEXT DEFAULT 'First'")


# Ensures the exam_round column exists in the exams table
def _ensure_exam_round_column(cur):
    cur.execute("PRAGMA table_info(exams)")
    cols = [c[1] for c in cur.fetchall()]
    if "exam_round" not in cols:
        cur.execute("ALTER TABLE exams ADD COLUMN exam_round TEXT DEFAULT 'First'")

# Ensures the sex column exists in the applicants table
def _ensure_applicant_sex_column():
    conn, cur = _connect()
    cur.execute("PRAGMA table_info(applicants)")
    cols = [c[1] for c in cur.fetchall()]
    if "sex" not in cols:
        cur.execute("ALTER TABLE applicants ADD COLUMN sex TEXT DEFAULT 'Unspecified'")
        conn.commit()
    conn.close()

#========== APPLICANT CLASS ==========#
class Applicant:
    # Initializes an Applicant instance with basic applicant information
    def __init__(self, applicant_id: int, first_name: str, last_name: str, email: str):
        self.applicant_id = applicant_id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email

    # Closes any open database connections (for cleanup)
    def close(self):
        pass

    # ------------------ Queries ------------------ #
    # Retrieves all applicants from the database with their application and position information
    @classmethod
    def get_all_applicants(cls) -> List[Dict]:
        _ensure_applicant_sex_column()
        conn, cur = _connect()
        cur.execute(
            """
            SELECT a.applicant_id, a.first_name, a.last_name, a.email, a.sex,
                   ap.application_id, ap.status,
                   (
                     SELECT stage_name FROM application_stages s
                     WHERE s.application_id = ap.application_id
                     ORDER BY s.stage_id DESC
                     LIMIT 1
                   ) as current_stage,
                   jp.title as position_title
            FROM applicants a
            LEFT JOIN applications ap ON ap.applicant_id = a.applicant_id
            LEFT JOIN job_positions jp ON jp.position_id = ap.position_id
        """
        )
        rows = cur.fetchall()
        conn.close()
        return [
            {
                "applicant_id": r[0],
                "first_name": r[1],
                "last_name": r[2],
                "email": r[3],
                "sex": r[4] or "Unspecified",
                "application_id": r[5],
                "application_status": r[6],
                "current_stage": r[7],
                "position_title": r[8] or "",
            }
            for r in rows
        ]

    # Creates a new applicant record in the database and returns the Applicant instance
    @classmethod
    def create_applicant(cls, first_name: str, last_name: str, email: str, sex: str = "Unspecified"):
        _ensure_applicant_sex_column()
        conn, cur = _connect()
        cur.execute(
            "INSERT INTO applicants (first_name, last_name, email, sex) VALUES (?, ?, ?, ?)",
            (first_name, last_name, email, sex),
        )
        applicant_id = cur.lastrowid
        conn.commit()
        conn.close()
        return cls(applicant_id, first_name, last_name, email)

    @classmethod
    def update_applicant(cls, applicant_id: int, first_name: str, last_name: str, email: str, sex: str = None):
        # Updates an existing applicant's information in the database
        _ensure_applicant_sex_column()
        conn, cur = _connect()
        if sex is not None:
            cur.execute(
                """
                UPDATE applicants
                SET first_name=?, last_name=?, email=?, sex=?
                WHERE applicant_id=?
                """,
                (first_name, last_name, email, sex, applicant_id),
            )
        else:
            cur.execute(
                """
                UPDATE applicants
                SET first_name=?, last_name=?, email=?
                WHERE applicant_id=?
            """,
            (first_name, last_name, email, applicant_id),
        )
        conn.commit()
        conn.close()

    # Retrieves detailed information about an applicant including personal info, application details, stages, interviews, and exams
    @classmethod
    def get_details(cls, applicant_id: int, application_id: Optional[int]) -> Dict:
        _ensure_applicant_sex_column()
        conn, cur = _connect()
        _ensure_interview_round_column(cur)
        _ensure_exam_round_column(cur)
        details = {"stages": [], "interviews": [], "exams": [], "current_stage": None, "personal_info": {}, "application_info": {}}
        
        # Get personal info
        cur.execute("SELECT first_name, last_name, email, sex FROM applicants WHERE applicant_id=?", (applicant_id,))
        pers_row = cur.fetchone()
        if pers_row:
            details["personal_info"] = {
                "first_name": pers_row[0],
                "last_name": pers_row[1],
                "email": pers_row[2],
                "sex": pers_row[3] or "Unspecified",
            }

        if application_id:
            # Get position and department information
            cur.execute(
                """
                SELECT jp.title, jp.department, ap.status
                FROM applications ap
                LEFT JOIN job_positions jp ON jp.position_id = ap.position_id
                WHERE ap.application_id=?
                """,
                (application_id,),
            )
            app_info_row = cur.fetchone()
            if app_info_row:
                details["application_info"] = {
                    "position_title": app_info_row[0] or "N/A",
                    "department": app_info_row[1] or "N/A",
                    "status": app_info_row[2] or "N/A",
                }
            cur.execute(
                "SELECT stage_name FROM application_stages WHERE application_id=? ORDER BY stage_id DESC LIMIT 1",
                (application_id,),
            )
            row = cur.fetchone()
            details["current_stage"] = row[0] if row else None

            cur.execute(
                "SELECT stage_id, stage_name FROM application_stages WHERE application_id=? ORDER BY stage_id DESC",
                (application_id,),
            )
            details["stages"] = [{"stage_id": r[0], "stage_name": r[1]} for r in cur.fetchall()]

            cur.execute(
                """
                SELECT interview_id, interview_date, interview_time, result, interview_round
                FROM interviews WHERE application_id=?
                ORDER BY interview_id DESC
                """,
                (application_id,),
            )
            details["interviews"] = [
                {
                    "interview_id": r[0],
                    "interview_date": r[1],
                    "interview_time": r[2],
                    "result": r[3],
                    "interview_round": r[4],
                }
                for r in cur.fetchall()
            ]

            cur.execute(
                """
                SELECT exam_id, exam_type, scheduled_date, score, result, exam_round
                FROM exams WHERE application_id=?
                ORDER BY exam_id DESC
                """,
                (application_id,),
            )
            details["exams"] = [
                {
                    "exam_id": r[0],
                    "exam_type": r[1],
                    "scheduled_date": r[2],
                    "score": r[3],
                    "result": r[4],
                    "exam_round": r[5],
                }
                for r in cur.fetchall()
            ]
        conn.close()
        return details

    # ------------------ Workflow Methods ------------------ #
    def apply_for_position(self, position_id: int, position_title: str, department: str):
        # Creates a new job application for this applicant, ensuring they don't already have an application
        conn, cur = _connect()
        try:
            # Check if applicant already has an application
            cur.execute("SELECT application_id FROM applications WHERE applicant_id=?", (self.applicant_id,))
            existing = cur.fetchone()
            if existing:
                raise ValueError("This applicant already has an application. Each applicant can only have one application.")
            
            # Ensure position exists
            cur.execute("SELECT 1 FROM job_positions WHERE position_id=?", (position_id,))
            if not cur.fetchone():
                cur.execute(
                    "INSERT INTO job_positions (position_id, title, department) VALUES (?, ?, ?)",
                    (position_id, position_title, department),
                )
            cur.execute(
                "INSERT INTO applications (applicant_id, position_id, status) VALUES (?, ?, ?)",
                (self.applicant_id, position_id, "Applied"),
            )
            conn.commit()
            application_id = cur.lastrowid
            return application_id
        finally:
            conn.close()

    # Updates the application stage and status in the database
    def change_stage(self, application_id: int, stage_name: str, stage_status: str = "In Progress"):
        conn, cur = _connect()
        try:
            cur.execute(
                """
                INSERT INTO application_stages (application_id, stage_name)
                VALUES (?, ?)
            """,
                (application_id, stage_name),
            )
            # Auto-update application status based on stage
            if stage_status == "In Progress":
                cur.execute("UPDATE applications SET status=? WHERE application_id=?", (stage_name, application_id))
            else:
                cur.execute("UPDATE applications SET status=? WHERE application_id=?", (stage_status, application_id))
            conn.commit()
        finally:
            conn.close()

    def schedule_interview(self, application_id: int, interview_date: str, interview_time: str, interview_round: str = "First", result: str = "Pending"):
        # Schedules a new interview for an application and updates the application stage
        conn, cur = _connect()
        try:
            _ensure_interview_round_column(cur)            
            # Prevent scheduling for applications that are already in a final status
            cur.execute("SELECT status FROM applications WHERE application_id=?", (application_id,))
            status_row = cur.fetchone()
            if status_row and status_row[0] and status_row[0].lower() in ("hired", "offered"):
                raise ValueError(f"Cannot schedule interview: application status is '{status_row[0]}'.")

            cur.execute(
                """
                INSERT INTO interviews (application_id, interview_date, interview_time, result, interview_round)
                VALUES (?, ?, ?, ?, ?)
            """,
                (application_id, interview_date, interview_time, result, interview_round),
            )
            # Auto-update stage to interview stage
            stage_name = f"Interview - {interview_round}"
            cur.execute(
                """
                INSERT INTO application_stages (application_id, stage_name)
                VALUES (?, ?)
            """,
                (application_id, stage_name),
            )
            cur.execute("UPDATE applications SET status=? WHERE application_id=?", (stage_name, application_id))
            conn.commit()
        finally:
            conn.close()

    # Records a new exam for an application and updates the application stage
    def record_exam(self, application_id: int, exam_type: str, scheduled_date: str, score: Optional[int] = None, result: str = "Pending", exam_round: str = "First"):
        conn, cur = _connect()
        try:
            _ensure_exam_round_column(cur)
            cur.execute(
                """
                INSERT INTO exams (application_id, exam_type, scheduled_date, score, result, exam_round)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (application_id, exam_type, scheduled_date, score, result, exam_round),
            )
            # Auto-update stage to exam stage
            stage_name = f"Exam - {exam_round} ({exam_type})"
            cur.execute(
                """
                INSERT INTO application_stages (application_id, stage_name)
                VALUES (?, ?)
            """,
                (application_id, stage_name),
            )
            cur.execute("UPDATE applications SET status=? WHERE application_id=?", (stage_name, application_id))
            conn.commit()
        finally:
            conn.close()

    def job_offer(self, application_id: int, salary: float, position_name: str):
        # Creates a job offer for an application and updates the application status to 'Offered'
        conn, cur = _connect()
        try:
            cur.execute(
                """
                INSERT INTO job_offers (application_id, salary, position_name, applicant_decision, offered_at)
                VALUES (?, ?, ?, ?, ?)
            """,
                (application_id, salary, position_name, "Pending", datetime.utcnow().isoformat()),
            )
            cur.execute("UPDATE applications SET status=? WHERE application_id=?", ("Offered", application_id))
            conn.commit()
        finally:
            conn.close()

    # Records the applicant's decision on a job offer and updates the application status
    def offer_decision(self, application_id: int, decision: str):
        conn, cur = _connect()
        try:
            cur.execute(
                "UPDATE job_offers SET applicant_decision=? WHERE application_id=?",
                (decision, application_id),
            )
            cur.execute("UPDATE applications SET status=? WHERE application_id=?", (decision, application_id))
            conn.commit()
        finally:
            conn.close()

    def update_interview(
        self,
        interview_id: int,
        interview_date: Optional[str] = None,
        interview_time: Optional[str] = None,
        result: Optional[str] = None,
        interview_round: Optional[str] = None,
    ):
        # Updates only the provided interview fields. Passing None leaves a column unchanged
        conn, cur = _connect()
        try:
            _ensure_interview_round_column(cur)
            updates = []
            params = []
            if interview_date is not None:
                updates.append("interview_date=?")
                params.append(interview_date)
            if interview_time is not None:
                updates.append("interview_time=?")
                params.append(interview_time)
            if result is not None:
                updates.append("result=?")
                params.append(result)
            if interview_round is not None:
                updates.append("interview_round=?")
                params.append(interview_round)

            if not updates:
                return

            params.append(interview_id)
            sql = f"UPDATE interviews SET {', '.join(updates)} WHERE interview_id=?"
            cur.execute(sql, params)
            conn.commit()
        finally:
            conn.close()

    # Updates an exam record with new score, result, and other information
    def update_exam(self, exam_id: int, scheduled_date: str, score: Optional[int], result: str, exam_round: str = "First"):
        conn, cur = _connect()
        try:
            _ensure_exam_round_column(cur)
            cur.execute(
                """
                UPDATE exams
                SET scheduled_date=?, score=?, result=?, exam_round=?
                WHERE exam_id=?
                """,
                (scheduled_date, score, result, exam_round, exam_id),
            )
            conn.commit()
        finally:
            conn.close()

    def convert_to_employee(
        self,
        application_id: int,
        position: str,
        department: str,
        salary: float,
        age: Optional[int] = None,
        life_status: str = "Alive",
    ) -> Employee:
        # Converts an applicant to an employee and updates the application status to 'Hired'
        # Fetch applicant data from database if not already loaded
        _ensure_applicant_sex_column()
        conn, cur = _connect()
        try:
            if not self.first_name or not self.last_name or not self.email:
                cur.execute("SELECT first_name, last_name, email, sex FROM applicants WHERE applicant_id=?", (self.applicant_id,))
                row = cur.fetchone()
                if row:
                    self.first_name = row[0] or self.first_name
                    self.last_name = row[1] or self.last_name
                    self.email = row[2] or self.email
            
            # Get gender/sex from database
            cur.execute("SELECT sex FROM applicants WHERE applicant_id=?", (self.applicant_id,))
            sex_row = cur.fetchone()
            gender = (sex_row[0] if sex_row and sex_row[0] else "Unspecified") if sex_row else "Unspecified"
            
            employee = Employee.create_employee(
                first_name=self.first_name,
                last_name=self.last_name,
                email=self.email,
                position=position,
                department=department,
                salary=salary,
                age=age,
                gender=gender,
                life_status=life_status,
            )
            cur.execute("UPDATE applications SET status=? WHERE application_id=?", ("Hired", application_id))
            conn.commit()
            return employee
        finally:
            conn.close()

    # Creates a new pre-employment requirement record for an application
    def create_pre_employment(self, application_id: int, government_ids: str, medical_exam: str, school_records: str):
        conn, cur = _connect()
        try:
            cur.execute(
                """
                INSERT INTO pre_employment (application_id, government_ids, medical_exam, school_records)
                VALUES (?, ?, ?, ?)
            """,
                (application_id, government_ids, medical_exam, school_records),
            )
            conn.commit()
        finally:
            conn.close()

    def update_pre_employment(self, requirement_id: int, government_ids: str = None, medical_exam: str = None, school_records: str = None):
        # Updates a pre-employment requirement record with new values
        conn, cur = _connect()
        try:
            updates = []
            params = []
            if government_ids is not None:
                updates.append("government_ids=?")
                params.append(government_ids)
            if medical_exam is not None:
                updates.append("medical_exam=?")
                params.append(medical_exam)
            if school_records is not None:
                updates.append("school_records=?")
                params.append(school_records)
            if updates:
                params.append(requirement_id)
                cur.execute(
                    f"UPDATE pre_employment SET {', '.join(updates)} WHERE requirement_id=?",
                    params,
                )
                conn.commit()
        finally:
            conn.close()

    # Retrieves pre-employment requirement information for an application
    def get_pre_employment(self, application_id: int) -> Optional[Dict]:
        conn, cur = _connect()
        try:
            cur.execute(
                "SELECT requirement_id, government_ids, medical_exam, school_records FROM pre_employment WHERE application_id=?",
                (application_id,),
            )
            row = cur.fetchone()
            if row:
                return {
                    "requirement_id": row[0],
                    "government_ids": row[1],
                    "medical_exam": row[2],
                    "school_records": row[3],
                }
            return None
        finally:
            conn.close()

    def create_onboarding(self, application_id: int, orientation_date: str, orientation_status: str, tools_issued: str, team_meeting: str, training_status: str):
        # Creates a new onboarding record for an application
        conn, cur = _connect()
        try:
            cur.execute(
                """
                INSERT INTO onboarding (application_id, orientation_date, orientation_status, tools_issued, team_meeting, training_status)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (application_id, orientation_date, orientation_status, tools_issued, team_meeting, training_status),
            )
            conn.commit()
        finally:
            conn.close()

    # Updates an onboarding record with new values for the specified fields
    def update_onboarding(self, onboarding_id: int, orientation_date: str = None, orientation_status: str = None, tools_issued: str = None, team_meeting: str = None, training_status: str = None):
        conn, cur = _connect()
        try:
            updates = []
            params = []
            if orientation_date is not None:
                updates.append("orientation_date=?")
                params.append(orientation_date)
            if orientation_status is not None:
                updates.append("orientation_status=?")
                params.append(orientation_status)
            if tools_issued is not None:
                updates.append("tools_issued=?")
                params.append(tools_issued)
            if team_meeting is not None:
                updates.append("team_meeting=?")
                params.append(team_meeting)
            if training_status is not None:
                updates.append("training_status=?")
                params.append(training_status)
            if updates:
                params.append(onboarding_id)
                cur.execute(
                    f"UPDATE onboarding SET {', '.join(updates)} WHERE onboarding_id=?",
                    params,
                )
                conn.commit()
        finally:
            conn.close()

    def get_onboarding(self, application_id: int) -> Optional[Dict]:
        # Retrieves onboarding information for an application
        conn, cur = _connect()
        try:
            cur.execute(
                "SELECT onboarding_id, orientation_date, orientation_status, tools_issued, team_meeting, training_status FROM onboarding WHERE application_id=?",
                (application_id,),
            )
            row = cur.fetchone()
            if row:
                return {
                    "onboarding_id": row[0],
                    "orientation_date": row[1],
                    "orientation_status": row[2],
                    "tools_issued": row[3],
                    "team_meeting": row[4],
                    "training_status": row[5],
                }
            return None
        finally:
            conn.close()

