# HR Manager System - User Manual

## Table of Contents
1. [Overview](#overview)
2. [System Features](#system-features)
3. [Installation](#installation)
4. [Getting Started](#getting-started)
5. [Usage Instructions](#usage-instructions)
6. [System Requirements](#system-requirements)

---

## Overview
The **HR Manager System** is a comprehensive Human Resource Management application built with Python and Tkinter. It provides a user-friendly graphical interface for managing employee records, applicant tracking, recruitment processes, and system user administration.

This system is designed to streamline HR operations by centralizing employee data, managing job applications, scheduling interviews and exams, and handling payroll and employment status updates.

### Key Capabilities
- **Employee Management**: Add, update, view, and manage employee records
- **Applicant Tracking**: Manage job applicants and track their application status
- **Recruitment Pipeline**: Schedule interviews, conduct exams, and manage pre-employment/onboarding
- **User Authentication**: Secure login system with role-based access control
- **Payroll Management**: Track and manage employee salaries and compensation
- **Database Management**: SQLite database for persistent data storage

## System Features
### 1. **Authentication & User Management**
- Secure login with username and password authentication
- Password encryption using SHA-256 hashing
- Admin and regular user accounts
- User creation and management interface

### 2. **Employee Management**
- Create and maintain employee records
- Track personal information (name, age, gender, email)
- Manage employment details (position, department, salary, status)
- Update employment status (Active, Paid Leave, Special Contract, Part-time, Fired, Deceased)
- View detailed employee profiles

### 3. **Applicant & Recruitment Management**
- Track job applicants from initial application through hire
- Manage job positions and departments
- Schedule and record interviews
- Conduct and score exams
- Track application stages and status
- Pre-employment checks and onboarding

### 4. **Department Structure**
The system supports multiple departments including:
- IT & IT Support
- Engineering
- Product
- Sales
- Human Resources
- Marketing
- Finance
- Operations
- Support

## Installation
### Step-by-Step Installation

#### 1. **Install Python**
   - Download Python from [python.org](https://www.python.org/downloads/)
   - Ensure to check "Add Python to PATH" during installation
   - Verify installation by opening Command Prompt and running:
     ```
     python --version
     ```

#### 2. **Download the Project Files**
   - Extract all project files to a folder on your computer
   - Ensure all files are in the same directory:
     - `project_gui.py`
     - `project_functions_auth.py`
     - `project_functions_employee.py`
     - `project_functions_applicants.py`
     - `Databases.py`
     - `db_utils.py`

#### 3. **Install Required Dependencies**
   Open Command Prompt in the project directory and run:
   ```
   pip install sqlite3
   ```
   (Note: `sqlite3` is included with Python by default)

#### 4. **Initialize the Database**
   The system will automatically create the SQLite database (`Company.db`) when first run. Ensure the project folder has write permissions.

#### 5. **Run the Application**
   In Command Prompt, navigate to the project directory and run:
   ```
   python project_gui.py
   ```

## Getting Started
### First Launch
1. **Start the Application**
   - Run `python project_gui.py` from the command prompt
   - The Login window will appear

2. **Default Admin Credentials**
   - Username: `j`
   - Password: (Empty - just press Enter)
   - Note: Change the default password after first login for security

3. **Create Additional Users**
   - Log in with admin credentials
   - Navigate to "Users Management"
   - Create new user accounts for HR staff and managers

---

## Usage Instructions

### Logging In
1. Enter your username
2. Enter your password
3. Click "Login"
4. If credentials are incorrect, a message will appear
5. Upon successful login, the main application window opens

### Employee Management

#### Adding a New Employee
1. Click on "Employee" menu → "Add Employee"
2. Fill in the required fields:
   - **Name**: First and last name
   - **Age**: Employee age
   - **Gender**: Select from dropdown (Male/Female)
   - **Email**: Valid email address
   - **Position**: Select from available positions
   - **Department**: Automatically populated based on position
   - **Salary**: Annual salary amount
   - **Employment Status**: Active, Part-time, Special Contract
3. Click "Add Employee"
4. Confirm the operation when prompted

#### Viewing Employee Details
1. Click on "Employee" menu → "View Employees"
2. A window displays all employees
3. Select an employee to view detailed information
4. View personal, employment, and payroll information

#### Updating Employee Information
1. Select an employee from the list
2. Click "Update" button
3. Modify the required fields
4. Click "Save Changes"
5. Confirm the update

#### Managing Employee Status
1. Access employee list
2. Select an employee
3. Update "Employment Status" to:
   - **Active**: Currently employed
   - **Paid Leave**: On leave with pay
   - **Special Contract**: Contract-based employment
   - **Part-time**: Part-time employment
   - **Fired**: Terminated employment
   - **Deceased**: Employee has passed away

#### Payroll Management
1. Click on "Employee" menu → "Payroll"
2. View all employees and their salaries
3. Filter by department or status if needed
4. Export payroll reports (if available)

### Applicant Management

#### Adding a New Applicant
1. Click on "Applicant" menu → "Create Applicant"
2. Enter applicant details:
   - **Name**: First and last name
   - **Email**: Contact email
   - **Gender**: Male or Female
3. Click "Create"

#### Creating an Application
1. Click on "Applicant" menu → "Create Application"
2. Select applicant from dropdown
3. Select position applied for
4. Set initial status (e.g., "Received")
5. Click "Create Application"

#### Scheduling Interviews
1. Click on "Applicant" menu → "Schedule Interview"
2. Select the application
3. Choose interview date and time
4. Specify interview round (First, Second, etc.)
5. Click "Schedule"
6. After the interview, record the result (Pass/Fail)

#### Conducting Exams
1. Click on "Applicant" menu → "Schedule Exam"
2. Select the application
3. Choose exam type and scheduled date
4. Click "Schedule"
5. After the exam:
   - Enter score (0-100)
   - Record result (Pass/Fail)
   - Save exam record

#### Pre-Employment & Onboarding
1. Click on "Applicant" menu → "Pre-Employment"
2. Track background checks and verifications
3. Manage onboarding documents
4. Set onboarding date and orientation details

#### Tracking Application Status
1. Click on "Applicant" menu → "View Applications"
2. See all applicants and their current status
3. Track progress through recruitment pipeline:
   - Application Received
   - Under Review
   - Interview Scheduled
   - Interview Completed
   - Exam Scheduled
   - Exam Completed
   - Offer Extended
   - Onboarding
   - Hired

### User Management (Admin Only)

#### Creating a New User
1. Click on "Users" menu → "Create User"
2. Enter:
   - **Username**: Unique username for login
   - **Password**: Secure password
3. Click "Create User"
4. Confirm the creation

#### Viewing Users
1. Click on "Users" menu → "View Users"
2. See all registered system users
3. Delete users if necessary (confirmation required)

---

## Common Tasks & Workflows

### Complete Hiring Workflow
1. **Create Applicant** → Enter basic information
2. **Create Application** → Link applicant to position
3. **Schedule Interview** → Plan interview date/time
4. **Record Interview Result** → Document outcome
5. **Schedule Exam** → If required by position
6. **Record Exam Result** → Document score
7. **Pre-Employment** → Conduct background checks
8. **Onboarding** → Set onboarding date
9. **Convert to Employee** → Create employee record once hired

### Quarterly Payroll Review
1. Access "Payroll" section
2. Filter by department
3. Review all salaries
4. Identify any updates needed
5. Update employee records as required

### Updating Multiple Employee Records
1. Access "Employee" → "View Employees"
2. Select each employee needing updates
3. Modify relevant fields
4. Save changes individually

---

## Data Validation

The system includes validation for:
- **Names**: Cannot be empty or contain numbers
- **Email**: Must be in valid email format (example@domain.com)
- **Age**: Must be between 18 and 120
- **Salary**: Must be a positive number
- **Username**: Must be unique and not empty
- **Password**: Required for user accounts

---

## Troubleshooting

### Issue: "Database locked" error
- **Solution**: Ensure no other instance of the application is running
- Close all instances and restart

### Issue: Application won't start
- **Solution**: Verify Python is installed and in PATH
- Check that all required files are in the same directory
- Ensure no antivirus software is blocking the application

### Issue: Login fails with correct credentials
- **Solution**: Verify caps lock is off
- Ensure the database file (`Company.db`) exists in the project folder
- Try creating a new user account

### Issue: Cannot create new records
- **Solution**: Ensure all required fields are filled
- Check data validation (emails must be valid, ages 18-120, etc.)
- Verify you have appropriate user permissions

### Issue: Data not saving
- **Solution**: Ensure the project folder has write permissions
- Check available disk space
- Restart the application

---

## Database Structure

The system uses SQLite with the following main tables:

### Employee Tables
- `employees_personal`: Stores personal information (name, age, gender, email)
- `employees_company`: Stores employment details (position, department, salary, status)

### Applicant Tables
- `applicants`: Applicant basic information
- `applications`: Application records linking applicants to positions
- `interviews`: Interview scheduling and results
- `exams`: Exam scheduling and scores
- `application_stages`: Track application progress

### User Tables
- `users`: System user accounts with encrypted passwords

---

## Security Considerations

- **Password Encryption**: All passwords are hashed using SHA-256
- **User Authentication**: Required for all access
- **Admin Functions**: Certain operations require admin privileges
- **Default Credentials**: Change default admin password after first login
- **Database**: Stored locally on your computer (not cloud-based)

---

## Support & Maintenance

### Regular Maintenance
- Backup the `Company.db` file regularly
- Archive old applicant records annually
- Review and update employee information quarterly
- Maintain user account list by removing inactive accounts

### Tips for Best Performance
- Close unnecessary applications while using the HR system
- Keep Python updated to the latest stable version
- Perform database backups before major updates
- Document any system customizations made

---

## Version Information
- **Application Name**: HR Manager System
- **Version**: 1.0
- **Last Updated**: December 2025

---

**For additional help or questions, contact your system administrator.**
