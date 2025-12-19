import sqlite3
conn = sqlite3.connect('Company.db')
cur = conn.cursor()
#=====Personal Info of Employee Table=====#
cur.execute(""" CREATE TABLE IF NOT EXISTS employees_personal ( employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL, last_name TEXT NOT NULL, 
            age INT, gender TEXT DEFAULT 'Unspecified', life_status TEXT NOT NULL,
            email TEXT NOT NULL)""")
#=====Company Employees Table=====#
cur.execute(""" CREATE TABLE IF NOT EXISTS employees_company ( company_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL, 
            position TEXT NOT NULL, 
            department TEXT NOT NULL, employment_status TEXT  NOT NULL, 
            salary REAL, 
            FOREIGN KEY(employee_id) REFERENCES employees_personal(employee_id))""")

conn.commit()

applicant_tables = {
    "applicants": """ CREATE TABLE IF NOT EXISTS applicants ( applicant_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL, last_name TEXT NOT NULL, email TEXT NOT NULL, sex TEXT DEFAULT 'Unspecified')""",

    "job_positions": """ CREATE TABLE IF NOT EXISTS job_positions ( position_id INTEGER PRIMARY KEY AUTOINCREMENT, 
    title TEXT NOT NULL, department TEXT NOT NULL)""",

    "applications": """ CREATE TABLE IF NOT EXISTS applications ( application_id INTEGER PRIMARY KEY AUTOINCREMENT,
    applicant_id INTEGER, position_id INTEGER, status TEXT NOT NULL, FOREIGN KEY(applicant_id) REFERENCES applicants(applicant_id),
    FOREIGN KEY(position_id) REFERENCES job_positions(position_id))""",

    "application_stages": """ CREATE TABLE IF NOT EXISTS application_stages ( stage_id INTEGER PRIMARY KEY AUTOINCREMENT, 
    application_id INTEGER, stage_name TEXT NOT NULL)""",

    "interviews": """ CREATE TABLE IF NOT EXISTS interviews ( interview_id INTEGER PRIMARY KEY AUTOINCREMENT, 
    application_id INTEGER NOT NULL, interview_date TEXT NOT NULL, interview_time TEXT NOT NULL, result TEXT NOT NULL,
    interview_round TEXT DEFAULT 'First',
    FOREIGN KEY(application_id) REFERENCES applications)""",

    "exams": """ CREATE TABLE IF NOT EXISTS exams ( exam_id INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id INTEGER, exam_type TEXT NOT NULL, scheduled_date TEXT NOT NULL, score INTEGER, 
    result TEXT NOT NULL, exam_round TEXT DEFAULT 'First',
    FOREIGN KEY(application_id) REFERENCES applications)""",

    "job_offers": """ CREATE TABLE IF NOT EXISTS job_offers ( offer_id INTEGER PRIMARY KEY AUTOINCREMENT, application_id INTEGER,
    salary REAL, position_name TEXT NOT NULL, applicant_decision TEXT NOT NULL, FOREIGN KEY(application_id) REFERENCES applications)""",

    "pre_employment": """ CREATE TABLE IF NOT EXISTS pre_employment ( requirement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id INTEGER, government_ids TEXT NOT NULL, medical_exam TEXT NOT NULL, school_records TEXT NOT NULL, 
    FOREIGN KEY(application_id) REFERENCES applications)""",

    "onboarding": """ CREATE TABLE IF NOT EXISTS onboarding ( onboarding_id INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id INTEGER, orientation_date TEXT NOT NULL, orientation_status TEXT NOT NULL, tools_issued TEXT NOT NULL, 
    team_meeting TEXT NOT NULL, training_status TEXT NOT NULL)"""
}

for table_name, sql in applicant_tables.items():
    cur.execute(sql)
    print("Table")

conn.commit()
conn.close()
