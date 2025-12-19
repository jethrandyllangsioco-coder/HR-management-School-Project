"""
HR Manager System - GUI Module

This module provides the graphical user interface for the HR Management System.
It includes:
- Login window for user authentication
- Main application window with employee and applicant management
- Employee management: add, update, view details, payroll, status changes
- Applicant management: create, update, schedule interviews/exams, pre-employment, onboarding
- Users management: create and view system users with encrypted passwords
- Calendar date picker for scheduling
- Data validation for inputs (names, emails, ages, salaries)
"""
import tkinter as tk
from tkinter import ttk, messagebox
import re
from datetime import datetime, timedelta, date
from project_functions_auth import authenticate, create_user, get_all_users, delete_user, get_current_user, is_admin, user_creation, ADMIN_USERNAME
from project_functions_applicants import Applicant
from project_functions_employee import Employee

# Position to Department mapping
POSITION_DEPARTMENT_MAP = {
    "Software Developer": "IT Support", "Senior Software Developer": "IT Support", 
    "Software Developer": "IT Support", "QA Engineer": "Engineering", 
    "DevOps Engineer": "Engineering", "Product Manager": "Product",
    "Product Designer": "Product", "UX Designer": "Product",
    "UI Designer": "Product", "Sales Representative": "Sales",
    "Sales Manager": "Sales", "Account Executive": "Sales",
    "Business Development": "Sales", "HR Manager": "Human Resources",
    "HR Specialist": "Human Resources", "Recruiter": "Human Resources",
    "Marketing Manager": "Marketing", "Marketing Specialist": "Marketing",
    "Content Writer": "Marketing", "Finance Manager": "Finance",
    "Accountant": "Finance", "Financial Analyst": "Finance",
    "Operations Manager": "Operations", "Operations Specialist": "Operations",
    "Customer Support": "Support", "Customer Success": "Support",
    "IT Support": "IT", "System Administrator": "IT", "Network Engineer": "IT",
}

# Common constants
SEX_OPTIONS = [("Male", "Male"), ("Female", "Female")]
# Options used when updating an employee (includes leave types and termination reasons)
STATUS_OPTIONS = ["", "Active", "Paid Leave", "Special Contract", "Part-time", "Fired", "Deceased"]

# Options allowed when creating a new employee (should not include leave-only statuses)
EMPLOYMENT_STATUS_OPTIONS = ["Active", "Special Contract", "Part-time"]
FORM_PADDING = {"padx": 12, "pady": 12}
DEFAULT_ENTRY_WIDTH = 26
DEFAULT_COMBO_WIDTH = 24

# Returns the department name associated with a given job position
def get_department_for_position(position: str) -> str:
    return POSITION_DEPARTMENT_MAP.get(position, "General")

#========== LOGIN WINDOW ==========#
class LoginWindow(tk.Toplevel):
    # Initializes and displays the login dialog window for user authentication
    def __init__(self, master):
        super().__init__(master)
        self.title("Login")
        self.resizable(False, False)
        # Use default tk widgets to keep native colors
        self.username = tk.StringVar()
        self.password = tk.StringVar()
        tk.Label(self, text="Username").grid(row=0, column=0, padx=8, pady=4)
        tk.Entry(self, textvariable=self.username).grid(row=0, column=1, padx=8, pady=4)
        tk.Label(self, text="Password").grid(row=1, column=0, padx=8, pady=4)
        tk.Entry(self, textvariable=self.password, show="*").grid(row=1, column=1, padx=8, pady=4)
        tk.Button(self, text="Login", command=self._do_login).grid(row=2, column=0, columnspan=2, pady=8)
        self.result = False
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self._close)

    # Authenticates user credentials and closes dialog on successful login
    def _do_login(self):
        if authenticate(self.username.get(), self.password.get()):
            self.result = True
            self.destroy()
        else:
            messagebox.showerror("Error", "Invalid credentials")

    # Closes the login dialog without authenticating
    def _close(self):
        self.result = False
        self.destroy()

#========== HR APP CLASS ==========#
class HRApp(tk.Tk):
    # Initializes the main HR application window and sets up the UI components
    def __init__(self):
        super().__init__()
        self.withdraw()  # Hide until login succeeds
        self.title("HR Manager")
        self.geometry("1100x700")
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        dark_bg = "#1f1f1f"
        dark_fg = "#e6e6e6"
        style.configure("TFrame", background=dark_bg)
        style.configure("TLabel", background=dark_bg, foreground=dark_fg)
        style.configure("TLabelframe", background=dark_bg, foreground=dark_fg)
        style.configure("TLabelframe.Label", background=dark_bg, foreground=dark_fg)
        style.configure("TButton", padding=6, background="#333333", foreground=dark_fg)
        style.configure("TNotebook", background=dark_bg)
        self.configure(background=dark_bg)

        # Header with system name and live datetime
        header = ttk.Frame(self)
        header.pack(side="top", fill="x", padx=10, pady=5)
        ttk.Label(header, text="HR Manager System", font=("Arial", 18, "bold")).pack(side="left", padx=10)
        ttk.Button(header, text="Logout", command=self._logout).pack(side="right", padx=10)
        self.datetime_label = ttk.Label(header, font=("Arial", 12))
        self.datetime_label.pack(side="right", padx=10)
        self._tick_time()

        # Main layout: left actions + right content
        main = ttk.Frame(self)
        main.pack(fill="both", expand=True)

        sidebar = ttk.Frame(main, width=200)
        sidebar.pack(side="left", fill="y", padx=8, pady=8)
        ttk.Label(sidebar, text="Actions", font=("Arial", 12, "bold")).pack(pady=6)
        ttk.Button(sidebar, text="Employee Management", command=self.show_employee_frame).pack(fill="x", pady=6)
        ttk.Button(sidebar, text="Applicant Management", command=self.show_applicant_frame).pack(fill="x", pady=6)
        ttk.Button(sidebar, text="Users Management", command=self.show_users_management).pack(fill="x", pady=6)
        ttk.Button(sidebar, text="Refresh Applicants", command=self.load_applicants).pack(fill="x", pady=6)
        ttk.Button(sidebar, text="Refresh Employees", command=self.load_employees).pack(fill="x", pady=6)
        
        # Logged in user display at bottom left
        self.user_label = ttk.Label(sidebar, text="Logged in: Unknown", font=("Arial", 9))
        self.user_label.pack(side="bottom", pady=10)

        self.content = ttk.Frame(main)
        self.content.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        self.placeholder_label = ttk.Label(
            self.content,
            text="Welcome to HR Manager System.\nSelect an action on the left to manage applicants or employees.",
            font=("Arial", 12),
            anchor="center",
            justify="center",
        )
        self.placeholder_label.pack(expand=True)

        self.applicant_tab = ttk.Frame(self.content)
        self.employee_tab = ttk.Frame(self.content)

        # Detail panels for applicants
        self.current_stage_var = tk.StringVar(value="Unknown")
        self.selected_application_id = None
        self.selected_interview_id = None
        self.selected_exam_id = None

        self._build_applicant_tab()
        self._build_employee_tab()
        self.load_applicants()
        self.load_employees()

    # Hides all other panels and displays only the specified frame
    def _show_only(self, frame):
        for f in (self.placeholder_label, self.applicant_tab, self.employee_tab):
            try:
                f.pack_forget()
            except Exception:
                pass
        frame.pack(fill="both", expand=True)

    # Displays a calendar popup for date selection and returns an ISO date string within the specified range
    def _pick_date(self, min_days: int = 0, max_days: int = 90) -> str:
        import calendar

        top = tk.Toplevel(self)
        top.title("Select Date")
        top.geometry("320x360")
        top.transient(self)
        top.grab_set()

        today = date.today()
        min_date = today + timedelta(days=min_days)
        max_date = today + timedelta(days=max_days)

        current_year = min_date.year
        current_month = min_date.month
        selected = {"value": None}

        header = ttk.Frame(top)
        header.pack(fill="x", pady=4)
        month_label = ttk.Label(header, text="")
        month_label.pack(side="top", pady=4)

        grid = ttk.Frame(top)
        grid.pack(fill="both", expand=True, padx=8, pady=8)

        #========== RENDERS CALENDAR DESIGN/FUNCTION ==========#
        # Render calendar grid for year/month
        # Renders the calendar grid for the specified year and month
        def render(y, m):
            for w in grid.winfo_children():
                w.destroy()
            month_label.config(text=f"{calendar.month_name[m]} {y}")
            days = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
            for c, d in enumerate(days):
                ttk.Label(grid, text=d, width=4, anchor="center").grid(row=0, column=c)
            cal = calendar.monthcalendar(y, m)
            for r, week in enumerate(cal, start=1):
                for c, day in enumerate(week):
                    if day == 0:
                        ttk.Label(grid, text="").grid(row=r, column=c)
                        continue
                    d_date = date(y, m, day)
                    state = tk.DISABLED
                    if min_date <= d_date <= max_date:
                        state = tk.NORMAL
                    btn = ttk.Button(
                        grid,
                        text=str(day),
                        width=3,
                        state=state,
                        command=lambda d_date=d_date: select_date(d_date),
                    )
                    btn.grid(row=r, column=c, padx=2, pady=2)

        # Handle date selection and close popup
        # Handles date selection and closes the calendar popup
        def select_date(d_date: date):
            selected["value"] = d_date.isoformat()
            top.destroy()

        # Navigate to previous month in calendar
        # Navigates to the previous month in the calendar view
        def prev_month():
            nonlocal current_year, current_month
            if current_month == 1:
                current_month = 12
                current_year -= 1
            else:
                current_month -= 1
            render(current_year, current_month)

        # Navigate to next month in calendar
        # Navigates to the next month in the calendar view
        def next_month():
            nonlocal current_year, current_month
            if current_month == 12:
                current_month = 1
                current_year += 1
            else:
                current_month += 1
            render(current_year, current_month)

        nav = ttk.Frame(header)
        nav.pack()
        ttk.Button(nav, text="<", command=prev_month).pack(side="left", padx=6)
        ttk.Button(nav, text=">", command=next_month).pack(side="right", padx=6)

        render(current_year, current_month)
        self.wait_window(top)
        return selected["value"]

    # ---------------- Utility Methods ---------------- #
    # Creates a simple modal top-level window with the specified title and size
    def _simple_top(self, title: str, size: str = "520x420"):
        top = tk.Toplevel(self)
        top.title(title)
        top.geometry(size)
        top.transient(self)
        top.grab_set()
        return top

    # Updates the live datetime label every second with the current date and time
    def _tick_time(self):
        self.datetime_label.config(text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.after(1000, self._tick_time)

    # Creates a form field (label + widget) and returns the widget
    def _create_form_field(self, parent, row, label_text, var, widget_type="entry", 
                           width=None, readonly=False, values=None, callback=None, state="normal"):
        width = width or (DEFAULT_ENTRY_WIDTH if widget_type == "entry" else DEFAULT_COMBO_WIDTH)
        ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky="w", pady=3)
        if widget_type == "entry":
            widget = ttk.Entry(parent, textvariable=var, width=width, 
                              state="readonly" if readonly else state)
        elif widget_type == "combobox":
            widget = ttk.Combobox(parent, textvariable=var, values=values or [], width=width)
            if callback:
                widget.bind("<<ComboboxSelected>>", callback)
        elif widget_type == "radiobutton":
            frame = ttk.Frame(parent)
            frame.grid(row=row, column=1, sticky="w", pady=3)
            for text, value in values or []:
                ttk.Radiobutton(frame, text=text, variable=var, value=value).pack(side="left", padx=5)
            return frame
        else:
            widget = ttk.Entry(parent, textvariable=var, width=width, state=state)
        widget.grid(row=row, column=1, pady=3)
        return widget

    # Generic form builder that creates fields from configuration
    def _build_form(self, parent, fields_config, initial_data=None):
        vars_ = {}
        widgets = {}
        form = ttk.Frame(parent)
        form.pack(fill="both", expand=True, **FORM_PADDING)
        
        for idx, field_config in enumerate(fields_config):
            if len(field_config) == 3:
                label, key, config = field_config
            else:
                label, key = field_config
                config = {"widget_type": "entry"}
            
            default_value = initial_data.get(key, "") if initial_data else ""
            vars_[key] = tk.StringVar(value=str(default_value))
            
            # Convert "widget" to "widget_type" for compatibility
            if "widget" in config:
                config["widget_type"] = config.pop("widget")
            
            # Handle special callbacks
            callback = config.pop("callback", None)
            widgets[key] = self._create_form_field(form, idx, label, vars_[key], callback=callback, **config)
        
        return form, vars_, widgets

    # Wrapper for database operations with error handling
    def _handle_db_operation(self, operation, success_msg, refresh_callback=None, window=None):
        try:
            result = operation()
            messagebox.showinfo("Success", success_msg)
            if refresh_callback:
                refresh_callback()
            if window:
                window.destroy()
            return result
        except Exception as exc:
            messagebox.showerror("Error", str(exc))
            return None

    # Configures a treeview for faster scrolling with mousewheel
    def _configure_fast_scroll(self, treeview):
        # Handles mousewheel scrolling events for faster navigation
        def on_mousewheel(event):
            if event.delta:
                treeview.yview_scroll(int(-1 * (event.delta / 120) * 3), "units")
            return "break"
        treeview.bind("<MouseWheel>", on_mousewheel)

    # Configures a treeview with alternating row background colors for better readability
    def _configure_alternating_rows(self, treeview):
        style = ttk.Style()
        # Configure tags for alternating rows
        treeview.tag_configure("even", background="#ffffff")
        treeview.tag_configure("odd", background="#e0e0e0")

    # Updates the displayed logged-in username in the sidebar
    def update_user_label(self):
        current_username = get_current_user()
        self.user_label.config(text=f"Logged in: {current_username}")

    # Logs out the current user and restarts the application
    def _logout(self):
        self.destroy()
        main()

    # ---------------- Validation helpers ---------------- #
    # Validates that a name contains only allowed letters and characters
    @staticmethod
    def _validate_name(value: str, field: str, allow_spaces=True):
        pattern = r"^[A-Za-z][A-Za-z\s'-]*$" if allow_spaces else r"^[A-Za-z'-]+$"
        if not value or not re.match(pattern, value):
            raise ValueError(f"{field} must contain letters only.")
    # Validates email format to ensure it contains a valid email structure
    @staticmethod
    def _validate_email(value: str):
        if not value or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", value):
            raise ValueError("Invalid email format.")

    # Validates that age is numeric and within the allowed range (default 18-70)
    @staticmethod
    def _validate_age(value: str, min_age: int = 18, max_age: int = 70) -> int:
        if not value.isdigit():
            raise ValueError("Age must be a number.")
        age = int(value)
        if age < min_age or age > max_age:
            raise ValueError(f"Age must be between {min_age} and {max_age}.")
        return age
    # Validates that salary is numeric and above the minimum wage threshold
    @staticmethod
    def _validate_salary(value: str) -> float:
        try:
            salary = float(value)
        except ValueError:
            raise ValueError("Salary must be numeric.")
        if salary <= 658:
            raise ValueError("Salary must be greater than minimum wage (658).")
        return salary

    # Validates that the provided date/time is in the future within the allowed window
    @staticmethod
    def _validate_future_datetime(date_str: str, time_str: str, min_days: int = 0):
        try:
            dt = datetime.fromisoformat(f"{date_str}T{time_str}")
        except Exception:
            raise ValueError("Use ISO date/time: YYYY-MM-DD and HH:MM (24h).")
        now = datetime.now()
        min_dt = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=min_days)
        if dt < min_dt:
            raise ValueError(f"Date/time must be at least {min_days} day(s) from today.")
        if dt > now + timedelta(days=90):
            raise ValueError("Date cannot be more than 3 months (90 days) ahead.")

    # ---------------- Frame Navigation ---------------- #
    # Switches the view to the applicant management tab
    def show_applicant_frame(self):
        self._show_only(self.applicant_tab)

    # Switches the view to the employee management tab
    def show_employee_frame(self):
        self._show_only(self.employee_tab)

    # Displays the welcome placeholder panel
    def show_placeholder(self):
        self._show_only(self.placeholder_label)

    # ---------------- Applicants ---------------- #
    # Builds and configures the applicant management tab UI with filters and action buttons
    def _build_applicant_tab(self):
        self.app_filter = tk.StringVar()
        self.current_stage_var = tk.StringVar(value="Unknown")
        self.selected_application_id = None
        self.selected_interview_id = None
        self.selected_exam_id = None
        self.selected_applicant_id = None
        self.application_id = tk.StringVar()

        action_bar = ttk.Frame(self.applicant_tab)
        action_bar.pack(side="top", fill="x", padx=40, pady=12)
        btn_opts = {"pady": 6, "ipadx": 8, "ipady": 5}
        
        # First row of buttons - centered
        row1 = ttk.Frame(action_bar)
        row1.pack(fill="x", pady=4)
        ttk.Button(row1, text="Add Applicant", command=self.popup_add_applicant).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row1, text="Update Applicant", command=self.popup_update_applicant).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row1, text="Create Application", command=self.popup_create_application).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row1, text="Update Stage", command=self.popup_update_stage).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row1, text="View Details", command=self.view_applicant_details).pack(side="left", padx=4, **btn_opts)
        
        # Second row of buttons - centered
        row2 = ttk.Frame(action_bar)
        row2.pack(fill="x", pady=4)
        ttk.Button(row2, text="Schedule Interview", command=self.popup_schedule_interview).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row2, text="Schedule Exam", command=self.popup_schedule_exam).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row2, text="Update Interview Result", command=self.popup_update_interview_result).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row2, text="Update Exam Result", command=self.popup_update_exam_result).pack(side="left", padx=4, **btn_opts)
        
        # Third row of buttons - centered
        row3 = ttk.Frame(action_bar)
        row3.pack(fill="x", pady=4)
        ttk.Button(row3, text="Pre-Employment", command=self.popup_pre_employment).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row3, text="Update Pre-Employment", command=self.popup_update_pre_employment).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row3, text="View Pre-Employment Status", command=self.view_pre_employment_status).pack(side="left", padx=4, **btn_opts)
        
        # Fourth row of buttons - centered
        row4 = ttk.Frame(action_bar)
        row4.pack(fill="x", pady=4)
        ttk.Button(row4, text="Onboarding", command=self.popup_onboarding).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row4, text="Update Onboarding", command=self.popup_update_onboarding).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row4, text="View Onboarding Status", command=self.view_onboarding_status).pack(side="left", padx=4, **btn_opts)
        ttk.Button(row4, text="Contract / Hire", command=self.popup_contract_hire).pack(side="left", padx=4, **btn_opts)

        # Filters
        filter_frame = ttk.LabelFrame(self.applicant_tab, text="Filter")
        filter_frame.pack(side="top", fill="x", padx=10, pady=5)
        ttk.Label(filter_frame, text="Search (name/email)").grid(row=0, column=0, padx=5, pady=2)
        ttk.Entry(filter_frame, textvariable=self.app_filter, width=25).grid(row=0, column=1, padx=5, pady=2)
        self.app_id_filter = tk.StringVar()
        ttk.Label(filter_frame, text="Applicant ID").grid(row=0, column=2, padx=5, pady=2)
        ttk.Entry(filter_frame, textvariable=self.app_id_filter, width=12).grid(row=0, column=3, padx=5, pady=2)
        self.app_stage_filter = tk.StringVar()
        ttk.Label(filter_frame, text="Stage").grid(row=0, column=4, padx=5, pady=2)
        ttk.Combobox(filter_frame, textvariable=self.app_stage_filter, values=["", "Applied", "Screening", "Interview", "Exam", "Pre-Employment", "Onboarding", "Hired", "Rejected"], width=15).grid(row=0, column=5, padx=5, pady=2)
        ttk.Button(filter_frame, text="Apply", command=self.load_applicants).grid(row=0, column=6, padx=5, pady=2)

        columns = ("applicant_id", "first_name", "last_name", "email", "position", "status", "stage")
        self.applicant_tree = ttk.Treeview(self.applicant_tab, columns=columns, show="headings", height=18)
        for col in columns:
            self.applicant_tree.heading(col, text=col.replace("_", " ").title())
            self.applicant_tree.column(col, width=120)
        self.applicant_tree.pack(fill="both", expand=True, padx=10, pady=5)
        self.applicant_tree.bind("<<TreeviewSelect>>", self.on_applicant_select)
        self._configure_fast_scroll(self.applicant_tree)
        self._configure_alternating_rows(self.applicant_tree)

    # Populates the applicants treeview with data from the database, applying active filters
    def load_applicants(self):
        for i in self.applicant_tree.get_children():
            self.applicant_tree.delete(i)
        term = (self.app_filter.get() or "").lower()
        app_id_filter = self.app_id_filter.get() if hasattr(self, "app_id_filter") else ""
        stage_filter = self.app_stage_filter.get() if hasattr(self, "app_stage_filter") else ""
        row_index = 0
        for row in Applicant.get_all_applicants():
            # Filter by applicant ID
            if app_id_filter:
                try:
                    if row.get("applicant_id") != int(app_id_filter):
                        continue
                except ValueError:
                    # If ID filter is not a valid integer, skip this filter
                    pass
            # Filter by stage
            if stage_filter:
                current_stage = row.get("current_stage") or ""
                if current_stage != stage_filter:
                    continue
            if term:
                joined = " ".join(
                    [
                        str(row.get("first_name", "")),
                        str(row.get("last_name", "")),
                        str(row.get("email", "")),
                        str(row.get("application_status", "")),
                    ]
                ).lower()
                if term not in joined:
                    continue
            tag = "even" if row_index % 2 == 0 else "odd"
            
            # Determine status display: "Done", "In Progress", or "Rejected"
            app_status = (row.get("application_status") or "").strip()
            status_display = ""
            if app_status == "Rejected":
                status_display = "Rejected"
            elif app_status == "Hired":
                status_display = "Done"
            elif app_status and app_status not in ["Rejected", "Hired"]:
                status_display = "In Progress"
            else:
                status_display = "In Progress"  # Default for empty or unknown status
            
            self.applicant_tree.insert(
                "", "end",
                values=(
                    row["applicant_id"],
                    row["first_name"],
                    row["last_name"],
                    row["email"],
                    row.get("position_title") or "",
                    status_display,
                    row.get("current_stage") or "",
                ),
                tags=(tag,),
            )
            row_index += 1

    # Updates the selected applicant and application IDs when a user selects a row in the treeview
    def on_applicant_select(self, event=None):
        sel = self.applicant_tree.selection()
        if sel:
            item = self.applicant_tree.item(sel[0])["values"]
            self.selected_applicant_id = item[0] if item else None
            # Get application_id from the data source since it's no longer in the display
            if self.selected_applicant_id:
                all_apps = Applicant.get_all_applicants()
                app_data = next((a for a in all_apps if a["applicant_id"] == self.selected_applicant_id), None)
                self.selected_application_id = app_data.get("application_id") if app_data else None
            else:
                self.selected_application_id = None

    #========== FOR CREATING APPLICANT ==========#
    # Displays a popup dialog to add a new applicant to the system
    def popup_add_applicant(self):
        top = self._simple_top("Add Applicant", "380x300")
        fields = [
            ("First Name", "first_name", {"widget_type": "entry", "width": 30}),
            ("Last Name", "last_name", {"widget_type": "entry", "width": 30}),
            ("Email", "email", {"widget_type": "entry", "width": 30}),
            ("Sex", "sex", {"widget_type": "radiobutton", "values": SEX_OPTIONS}),
        ]
        form, vars_, _ = self._build_form(top, fields, {"sex": "Unspecified"})
        
        def save():
            self._handle_db_operation(
                lambda: Applicant.create_applicant(
                    vars_["first_name"].get(), 
                    vars_["last_name"].get(), 
                    vars_["email"].get(), 
                    vars_["sex"].get()
                ),
                f"Applicant created",
                self.load_applicants,
                top
            )

        ttk.Button(form, text="Save", command=save).grid(row=len(fields), column=0, columnspan=2, pady=10)

    #========== FOR UPDATING APPLICANT ==========#
    # Displays a popup dialog to update the selected applicant's information
    def popup_update_applicant(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        applicant_id = self.selected_applicant_id
        item = self.applicant_tree.item(self.applicant_tree.selection()[0])["values"]
        all_apps = Applicant.get_all_applicants()
        app_data = next((a for a in all_apps if a["applicant_id"] == applicant_id), None)
        current_sex = app_data.get("sex", "Male") if app_data else "Male"
        if current_sex not in ["Male", "Female"]:
            current_sex = "Male"
        
        top = self._simple_top("Update Applicant", "380x300")
        initial_data = {
            "first_name": item[1],
            "last_name": item[2],
            "email": item[3],
            "sex": current_sex
        }
        fields = [
            ("First Name", "first_name", {"widget_type": "entry", "width": 30}),
            ("Last Name", "last_name", {"widget_type": "entry", "width": 30}),
            ("Email", "email", {"widget_type": "entry", "width": 30}),
            ("Sex", "sex", {"widget_type": "radiobutton", "values": SEX_OPTIONS}),
        ]
        form, vars_, _ = self._build_form(top, fields, initial_data)

        def save():
            try:
                self._validate_name(vars_["first_name"].get(), "First name")
                self._validate_name(vars_["last_name"].get(), "Last name")
                self._validate_email(vars_["email"].get())
                Applicant.update_applicant(
                    applicant_id, 
                    vars_["first_name"].get(), 
                    vars_["last_name"].get(), 
                    vars_["email"].get(), 
                    vars_["sex"].get()
                )
                messagebox.showinfo("Updated", "Applicant updated.")
                self.load_applicants()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(form, text="Save", command=save).grid(row=len(fields), column=0, columnspan=2, pady=10)

    #========== FOR CREATING APPLICATION ==========#
    # Displays a popup dialog to create a job application for the selected applicant
    def popup_create_application(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        
        # Check if applicant already has an application
        all_apps = Applicant.get_all_applicants()
        existing_app = next((a for a in all_apps if a["applicant_id"] == self.selected_applicant_id and a.get("application_id")), None)
        if existing_app:
            messagebox.showerror("Error", "This applicant already has an application. Each applicant can only have one application.")
            return
        
        top = self._simple_top("Create Application", "420x240")
        fields = [
            ("Applicant ID", "applicant_id", {"widget_type": "entry", "width": 24, "readonly": True}),
            ("Position", "position", {"widget_type": "combobox", "values": list(POSITION_DEPARTMENT_MAP.keys()), "width": 21}),
            ("Department", "department", {"widget_type": "entry", "width": 24, "readonly": True}),
        ]
        initial_data = {"applicant_id": str(self.selected_applicant_id)}
        form, vars_, widgets = self._build_form(top, fields, initial_data)
        
        # Set up position callback
        if "position" in widgets:
            def on_position_change(event=None):
                pos = vars_["position"].get()
                if pos:
                    vars_["department"].set(get_department_for_position(pos))
            widgets["position"].bind("<<ComboboxSelected>>", on_position_change)

        def create():
            try:
                if not vars_["position"].get():
                    raise ValueError("Please select a position.")
                app_obj = Applicant(int(vars_["applicant_id"].get()), "", "", "")
                position_id_val = hash(vars_["position"].get()) % 1000000
                application_id = app_obj.apply_for_position(position_id_val, vars_["position"].get(), vars_["department"].get())
                self.application_id.set(application_id)
                messagebox.showinfo("Success", f"Application created: {application_id}")
                self.load_applicants()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(form, text="Create", command=create).grid(row=len(fields), column=0, columnspan=2, pady=10)

    #========== FOR UPDATING APPLICANT STAGE ==========#
    # Displays a popup dialog to update the stage and status of an application
    def popup_update_stage(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        if not self.selected_application_id:
            messagebox.showerror("Error", "Selected applicant has no application. Create an application first.")
            return
        top = self._simple_top("Update Stage", "420x260")
        stage_options = ["Applied", "Screening", "Interview", "Exam", "Pre-Employment", "Onboarding", "Hired", "Rejected"]
        fields = [
            ("Applicant ID", "applicant_id", {"widget_type": "entry", "readonly": True}),
            ("Application ID", "application_id", {"widget_type": "entry", "readonly": True}),
            ("Stage Name", "stage_name", {"widget_type": "combobox", "values": stage_options, "width": 23}),
            ("Status", "stage_status", {"widget_type": "combobox", "values": ["In Progress", "Completed", "Pending"], "width": 23}),
        ]
        initial_data = {
            "applicant_id": str(self.selected_applicant_id),
            "application_id": str(self.selected_application_id),
            "stage_status": "In Progress"
        }
        form, vars_, _ = self._build_form(top, fields, initial_data)

        def save():
            try:
                if not vars_["stage_name"].get():
                    raise ValueError("Please select a stage.")
                app_obj = Applicant(int(vars_["applicant_id"].get()), "", "", "")
                app_obj.change_stage(int(vars_["application_id"].get()), vars_["stage_name"].get(), vars_["stage_status"].get())
                self.load_applicants()
                messagebox.showinfo("Updated", "Stage updated")
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(form, text="Save", command=save).grid(row=len(fields), column=0, columnspan=2, pady=10)

    #========== SCHEDULING INTERVIEWS ==========#
    # Displays a popup dialog to schedule an interview for an application
    def popup_schedule_interview(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        if not self.selected_application_id:
            messagebox.showerror("Error", "Selected applicant has no application. Create an application first.")
            return
        top = self._simple_top("Schedule Interview", "420x320")
        fields = [
            ("Applicant ID", "applicant_id", {"widget_type": "entry", "width": 18, "readonly": True}),
            ("Application ID", "application_id", {"widget_type": "entry", "width": 18, "readonly": True}),
            ("Time (HH:MM)", "time_str", {"widget_type": "entry", "width": 12}),
            ("Round", "interview_round", {"widget_type": "combobox", "values": ["First", "Second", "Final"], "width": 16}),
        ]
        initial_data = {
            "applicant_id": str(self.selected_applicant_id),
            "application_id": str(self.selected_application_id),
            "interview_round": "First"
        }
        form, vars_, _ = self._build_form(top, fields, initial_data)
        date_val = tk.StringVar()
        ttk.Button(form, text="Pick Date", command=lambda: date_val.set(self._pick_date(min_days=3, max_days=90) or "")).grid(row=len(fields), column=0, columnspan=2, pady=4)

        def save():
            try:
                if vars_["interview_round"].get() not in ["First", "Second", "Final"]:
                    raise ValueError("Interview round must be First, Second, or Final.")
                if not date_val.get():
                    raise ValueError("Pick a date.")
                app_obj = Applicant(int(vars_["applicant_id"].get()), "", "", "")
                details = Applicant.get_details(int(vars_["applicant_id"].get()), int(vars_["application_id"].get()))
                existing_interviews = details.get("interviews", [])
                
                if len(existing_interviews) >= 3:
                    raise ValueError("Maximum of 3 interviews allowed. Cannot schedule more.")
                
                target_round_norm = (vars_["interview_round"].get() or "").strip().lower()
                for iv in existing_interviews:
                    iv_round_norm = (iv.get("interview_round") or "").strip().lower()
                    if iv_round_norm == target_round_norm:
                        raise ValueError(f"Interview round '{vars_['interview_round'].get()}' already exists for this application.")

                def has_round(name: str) -> bool:
                    n = name.strip().lower()
                    return any(((iv.get("interview_round") or "").strip().lower() == n) for iv in existing_interviews)

                if target_round_norm == "second":
                    if not has_round("First"):
                        raise ValueError("Must schedule 'First' interview before scheduling 'Second' interview.")

                if target_round_norm == "final":
                    if not has_round("First"):
                        raise ValueError("Must schedule 'First' interview before scheduling 'Final' interview.")
                    if not has_round("Second"):
                        raise ValueError("Must schedule 'Second' interview before scheduling 'Final' interview.")
                
                self._validate_future_datetime(date_val.get(), vars_["time_str"].get(), min_days=3)
                app_obj.schedule_interview(int(vars_["application_id"].get()), date_val.get(), vars_["time_str"].get(), vars_["interview_round"].get())
                messagebox.showinfo("Scheduled", "Interview saved")
                self.load_applicants()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(form, text="Save", command=save).grid(row=len(fields) + 1, column=0, columnspan=2, pady=10)

    #========== SCHEDULING EXAM ==========#
    # Displays a popup dialog to schedule an exam for an application
    def popup_schedule_exam(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        if not self.selected_application_id:
            messagebox.showerror("Error", "Selected applicant has no application. Create an application first.")
            return
        top = self._simple_top("Schedule Exam", "420x320")
        fields = [
            ("Applicant ID", "applicant_id", {"widget_type": "entry", "width": 18, "readonly": True}),
            ("Application ID", "application_id", {"widget_type": "entry", "width": 18, "readonly": True}),
            ("Exam Type", "exam_type", {"widget_type": "combobox", "values": ["Technical", "Aptitude", "Personality", "General Knowledge"], "width": 22}),
            ("Exam Round", "exam_round", {"widget_type": "combobox", "values": ["First", "Second"], "width": 18}),
        ]
        initial_data = {
            "applicant_id": str(self.selected_applicant_id),
            "application_id": str(self.selected_application_id),
            "exam_round": "First"
        }
        form, vars_, _ = self._build_form(top, fields, initial_data)
        date_val = tk.StringVar()
        ttk.Button(form, text="Pick Date", command=lambda: date_val.set(self._pick_date(min_days=3, max_days=90) or "")).grid(row=len(fields), column=0, columnspan=2, pady=4)

        def save():
            try:
                if not vars_["exam_type"].get():
                    raise ValueError("Please select an exam type.")
                if vars_["exam_round"].get() not in ["First", "Second"]:
                    raise ValueError("Exam round must be First or Second.")
                if not date_val.get():
                    raise ValueError("Pick a date.")
                app_obj = Applicant(int(vars_["applicant_id"].get()), "", "", "")
                details = Applicant.get_details(int(vars_["applicant_id"].get()), int(vars_["application_id"].get()))
                existing_exams = details.get("exams", [])
                
                if len(existing_exams) >= 4:
                    raise ValueError("Maximum of 4 exams allowed. Cannot schedule more.")
                
                for exam in existing_exams:
                    if exam.get("exam_type") == vars_["exam_type"].get():
                        raise ValueError(f"Exam type '{vars_['exam_type'].get()}' already exists for this application.")
                
                first_round_exams = [e for e in existing_exams if e.get("exam_round") == "First"]
                second_round_exams = [e for e in existing_exams if e.get("exam_round") == "Second"]
                
                if vars_["exam_round"].get() == "Second":
                    if len(first_round_exams) == 0:
                        raise ValueError("Must schedule and complete at least one 'First' round exam before scheduling 'Second' round exam.")
                    pending_first = [e for e in first_round_exams if e.get("result") == "Pending"]
                    if pending_first:
                        raise ValueError(f"Must complete all 'First' round exams (currently {len(pending_first)} pending) before scheduling 'Second' round exam.")
                
                unique_exam_types = set(e.get("exam_type") for e in existing_exams)
                if vars_["exam_type"].get() in unique_exam_types:
                    raise ValueError(f"Exam type '{vars_['exam_type'].get()}' has already been scheduled for this application.")
                
                self._validate_future_datetime(date_val.get(), "00:00", min_days=3)
                app_obj.record_exam(int(vars_["application_id"].get()), vars_["exam_type"].get(), date_val.get(), None, "Pending", vars_["exam_round"].get())
                messagebox.showinfo("Scheduled", "Exam saved")
                self.load_applicants()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(form, text="Save", command=save).grid(row=len(fields) + 1, column=0, columnspan=2, pady=10)

    #========== CONTRACTING METHOD ==========#
    # Displays a popup dialog to convert an applicant/application into an employee (hire)
    def popup_contract_hire(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        if not self.selected_application_id:
            messagebox.showerror("Error", "Selected applicant has no application. Create an application first.")
            return
        
        # Get applicant's application details to auto-fill position and department
        app_obj = Applicant(int(self.selected_applicant_id), "", "", "")
        details = Applicant.get_details(int(self.selected_applicant_id), int(self.selected_application_id))
        app_info = details.get("application_info", {})
        applied_position = app_info.get("position_title", "")
        applied_department = app_info.get("department", "")
        
        top = self._simple_top("Contract / Hire", "460x320")
        applicant_id = tk.StringVar(value=str(self.selected_applicant_id))
        application_id = tk.StringVar(value=str(self.selected_application_id))
        position = tk.StringVar(value=applied_position)
        dept = tk.StringVar(value=applied_department)
        salary = tk.StringVar()
        start = tk.StringVar()
        end = tk.StringVar()
        frm = ttk.Frame(top)
        frm.pack(fill="both", expand=True, padx=12, pady=12)
        
        ttk.Label(frm, text="Applicant ID").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=applicant_id, width=24, state="readonly").grid(row=0, column=1, pady=4)
        
        ttk.Label(frm, text="Position").grid(row=1, column=0, sticky="w", pady=4)
        position_combo = ttk.Combobox(frm, textvariable=position, values=list(POSITION_DEPARTMENT_MAP.keys()), width=21)
        position_combo.grid(row=1, column=1, pady=4)
        
        ttk.Label(frm, text="Department").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=dept, width=24, state="readonly").grid(row=2, column=1, pady=4)
        
        ttk.Label(frm, text="Hourly Wage").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=salary, width=24).grid(row=3, column=1, pady=4)
        
        # Updates the department field when a position is selected
        def on_position_change(event=None):
            pos = position.get()
            if pos:
                dept.set(get_department_for_position(pos))
        
        position_combo.bind("<<ComboboxSelected>>", on_position_change)
        
        ttk.Button(frm, text="Pick Start Date", command=lambda: start.set(self._pick_date(min_days=3, max_days=90) or "")).grid(row=4, column=0, columnspan=2, pady=4)
        ttk.Button(frm, text="Pick End Date", command=lambda: end.set(self._pick_date(min_days=1, max_days=1825) or "")).grid(row=5, column=0, columnspan=2, pady=4)

        # Converts the applicant to an employee after validating pre-employment requirements
        def save():
            try:
                # Check pre-employment requirements
                app_obj = Applicant(int(applicant_id.get()), "", "", "")
                pre_emp = app_obj.get_pre_employment(int(application_id.get()))
                if not pre_emp:
                    raise ValueError("Pre-employment record not found. Create pre-employment record first.")
                if pre_emp.get("government_ids") != "Verified":
                    raise ValueError("Government IDs must be Verified before contracting/hiring.")
                if pre_emp.get("medical_exam") != "Completed":
                    raise ValueError("Medical Exam must be Completed before contracting/hiring.")
                if pre_emp.get("school_records") != "Verified":
                    raise ValueError("School Records must be Verified before contracting/hiring.")
                # Validate start date
                if start.get():
                    try:
                        start_date = datetime.fromisoformat(start.get())
                        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
                        min_start_date = today + timedelta(days=3)
                        if start_date < min_start_date:
                            raise ValueError("Start date must be at least 3 days in advance.")
                        if start_date.date() == today.date():
                            raise ValueError("Start date cannot be scheduled on the same day.")
                    except ValueError as ve:
                        if "must be at least" in str(ve) or "cannot be scheduled" in str(ve):
                            raise
                        raise ValueError("Invalid start date format. Use YYYY-MM-DD.")
                
                # Validate end date
                if end.get():
                    try:
                        end_date = datetime.fromisoformat(end.get())
                        if start.get():
                            start_date = datetime.fromisoformat(start.get())
                            if end_date <= start_date:
                                raise ValueError("End date must be after start date.")
                    except ValueError as ve:
                        if "must be after" in str(ve):
                            raise
                        raise ValueError("Invalid end date format. Use YYYY-MM-DD.")
                
                self._validate_name(position.get(), "Position")
                self._validate_name(dept.get(), "Department")
                # Validate salary - only check if it's <= 0
                try:
                    hourly_wage = float(salary.get())
                    if hourly_wage <= 0:
                        raise ValueError("Salary must be greater than 0.")
                    # Convert hourly wage to annual salary (40 hours/week, 52 weeks/year)
                    annual_salary = hourly_wage * 40 * 52
                except ValueError as ve:
                    if "must be greater" in str(ve):
                        raise
                    raise ValueError("Salary must be numeric.")
                employee = app_obj.convert_to_employee(int(application_id.get()), position.get(), dept.get(), annual_salary)
                # Update stage to "Hired" with status "Finished"
                app_obj.change_stage(int(application_id.get()), "Hired", "Finished")
                messagebox.showinfo("Hired", f"Employee ID: {employee.employee_id}")
                self.load_applicants()
                self.load_employees()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(frm, text="Convert / Hire", command=save).grid(row=6, column=0, columnspan=2, pady=10)
    
    #========== UPDATE INTERVIEW RESULT ==========#
    # Displays a popup dialog to update the result of an interview
    def popup_update_interview_result(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        top = self._simple_top("Update Interview Result", "420x280")
        applicant_id = tk.StringVar(value=str(self.selected_applicant_id))
        interview_id = tk.StringVar()
        result = tk.StringVar()
        frm = ttk.Frame(top)
        frm.pack(fill="both", expand=True, padx=12, pady=12)
        ttk.Label(frm, text="Applicant ID").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=applicant_id, width=20, state="readonly").grid(row=0, column=1, pady=4)
        ttk.Label(frm, text="Interview ID").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=interview_id, width=20).grid(row=1, column=1, pady=4)
        ttk.Label(frm, text="Result").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=result, values=["Pending", "Passed", "Failed", "On Hold"], width=18).grid(row=2, column=1, pady=4)

        # Saves the updated interview result to the database
        def save():
            try:
                if not interview_id.get():
                    raise ValueError("Please enter Interview ID.")
                if not result.get():
                    raise ValueError("Please select a result.")
                app_obj = Applicant(int(applicant_id.get()), "", "", "")
                # Only pass fields that should be updated; avoid overwriting interview_round if not provided
                app_obj.update_interview(int(interview_id.get()), interview_date=None, interview_time=None, result=result.get(), interview_round=None)
                messagebox.showinfo("Updated", "Interview result updated.")
                self.load_applicants()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(frm, text="Save", command=save).grid(row=3, column=0, columnspan=2, pady=10)

    #========== UPDATE EXAM RESULT ==========#
    # Displays a popup dialog to enter or update exam score and result
    def popup_update_exam_result(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        top = self._simple_top("Update Exam Result", "420x360")
        applicant_id = tk.StringVar(value=str(self.selected_applicant_id))
        exam_id = tk.StringVar()
        score = tk.StringVar()
        result = tk.StringVar()
        frm = ttk.Frame(top)
        frm.pack(fill="both", expand=True, padx=12, pady=12)
        ttk.Label(frm, text="Applicant ID").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=applicant_id, width=20, state="readonly").grid(row=0, column=1, pady=4)
        ttk.Label(frm, text="Exam ID").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=exam_id, width=20).grid(row=1, column=1, pady=4)
        ttk.Label(frm, text="Score").grid(row=2, column=0, sticky="w", pady=4)
        score_entry = ttk.Entry(frm, textvariable=score, width=20)
        score_entry.grid(row=2, column=1, pady=4)
        ttk.Label(frm, text="(All exams are up to 100)", font=("Arial", 8)).grid(row=3, column=0, columnspan=2, pady=2)
        ttk.Label(frm, text="Result (Auto-calculated)").grid(row=4, column=0, sticky="w", pady=4)
        result_display = ttk.Label(frm, text="Enter score to calculate", width=18, relief="sunken")
        result_display.grid(row=4, column=1, pady=4)

        # Calculates exam result (Passed/Failed) based on the entered score
        def calculate_result():
            try:
                if score.get():
                    score_val = int(score.get())
                    if score_val < 0 or score_val > 100:
                        result_display.config(text="Invalid (0-100)", foreground="red")
                        result.set("")
                        return
                    # Pass if score >= 75, Fail if < 75
                    calculated_result = "Passed" if score_val >= 75 else "Failed"
                    result.set(calculated_result)
                    result_display.config(text=calculated_result, foreground="green" if calculated_result == "Passed" else "red")
                else:
                    result_display.config(text="Enter score", foreground="black")
                    result.set("")
            except ValueError:
                result_display.config(text="Invalid number", foreground="red")
                result.set("")

        score_entry.bind("<KeyRelease>", lambda e: calculate_result())

        # Saves the exam score and calculated result to the database
        def save():
            try:
                if not exam_id.get():
                    raise ValueError("Please enter Exam ID.")
                if not score.get():
                    raise ValueError("Please enter a score.")
                score_val = int(score.get())
                if score_val < 0 or score_val > 100:
                    raise ValueError("Score must be between 0 and 100.")
                # Auto-calculate result based on score
                calculated_result = "Passed" if score_val >= 50 else "Failed"
                app_obj = Applicant(int(applicant_id.get()), "", "", "")
                app_obj.update_exam(int(exam_id.get()), "", score_val, calculated_result)
                messagebox.showinfo("Updated", f"Exam result updated. Score: {score_val}, Result: {calculated_result}")
                self.load_applicants()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(frm, text="Save", command=save).grid(row=5, column=0, columnspan=2, pady=10)

    #========== PRE EMPLOYMENT METHODS ==========#
    # Displays a popup dialog to create pre-employment requirement records for an applicant
    def popup_pre_employment(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        if not self.selected_application_id:
            messagebox.showerror("Error", "Selected applicant has no application. Create an application first.")
            return
        top = self._simple_top("Pre-Employment", "480x320")
        applicant_id = tk.StringVar(value=str(self.selected_applicant_id))
        application_id = tk.StringVar(value=str(self.selected_application_id))
        government_ids = tk.StringVar()
        medical_exam = tk.StringVar()
        school_records = tk.StringVar()
        frm = ttk.Frame(top)
        frm.pack(fill="both", expand=True, padx=12, pady=12)
        ttk.Label(frm, text="Applicant ID").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=applicant_id, width=24, state="readonly").grid(row=0, column=1, pady=4)
        ttk.Label(frm, text="Government IDs").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=government_ids, values=["Pending", "Submitted", "Verified"], width=21).grid(row=1, column=1, pady=4)
        ttk.Label(frm, text="Medical Exam").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=medical_exam, values=["Pending", "Completed", "Failed"], width=21).grid(row=2, column=1, pady=4)
        ttk.Label(frm, text="School Records").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=school_records, values=["Pending", "Submitted", "Verified"], width=21).grid(row=3, column=1, pady=4)

        # Creates a new pre-employment record for the applicant
        def save():
            try:
                app_obj = Applicant(int(applicant_id.get()), "", "", "")
                app_obj.create_pre_employment(int(application_id.get()), government_ids.get(), medical_exam.get(), school_records.get())
                app_obj.change_stage(int(application_id.get()), "Pre-Employment", "In Progress")
                messagebox.showinfo("Created", "Pre-employment record created.")
                self.load_applicants()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(frm, text="Save", command=save).grid(row=4, column=0, columnspan=2, pady=10)

    # Displays a popup dialog to update existing pre-employment records
    def popup_update_pre_employment(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        if not self.selected_application_id:
            messagebox.showerror("Error", "Selected applicant has no application. Create an application first.")
            return
        # Get existing pre-employment data for the selected applicant
        app_obj = Applicant(int(self.selected_applicant_id), "", "", "")
        existing_pre_emp = app_obj.get_pre_employment(int(self.selected_application_id))
        if not existing_pre_emp:
            messagebox.showerror("Error", "No pre-employment record found for this applicant. Create pre-employment record first.")
            return
        
        top = self._simple_top("Update Pre-Employment", "480x320")
        applicant_id = tk.StringVar(value=str(self.selected_applicant_id))
        requirement_id = tk.StringVar(value=str(existing_pre_emp.get("requirement_id", "")))
        government_ids = tk.StringVar(value=existing_pre_emp.get("government_ids", ""))
        medical_exam = tk.StringVar(value=existing_pre_emp.get("medical_exam", ""))
        school_records = tk.StringVar(value=existing_pre_emp.get("school_records", ""))
        
        frm = ttk.Frame(top)
        frm.pack(fill="both", expand=True, padx=12, pady=12)
        ttk.Label(frm, text="Applicant ID").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=applicant_id, width=24, state="readonly").grid(row=0, column=1, pady=4)
        ttk.Label(frm, text="Requirement ID").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=requirement_id, width=24, state="readonly").grid(row=1, column=1, pady=4)
        ttk.Label(frm, text="Government IDs").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=government_ids, values=["Pending", "Submitted", "Verified"], width=21).grid(row=2, column=1, pady=4)
        ttk.Label(frm, text="Medical Exam").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=medical_exam, values=["Pending", "Completed", "Failed"], width=21).grid(row=3, column=1, pady=4)
        ttk.Label(frm, text="School Records").grid(row=4, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=school_records, values=["Pending", "Submitted", "Verified"], width=21).grid(row=4, column=1, pady=4)

        # Updates the pre-employment record with new values
        def save():
            try:
                update_app_obj = Applicant(int(applicant_id.get()), "", "", "")
                gov = government_ids.get() if government_ids.get() else None
                med = medical_exam.get() if medical_exam.get() else None
                sch = school_records.get() if school_records.get() else None
                update_app_obj.update_pre_employment(int(requirement_id.get()), gov, med, sch)
                messagebox.showinfo("Updated", "Pre-employment updated.")
                self.load_applicants()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(frm, text="Save", command=save).grid(row=5, column=0, columnspan=2, pady=10)

    #========== ON BOARDING METHODS ==========#
    # Displays a popup dialog to schedule or create onboarding tasks for a hired applicant
    def popup_onboarding(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        if not self.selected_application_id:
            messagebox.showerror("Error", "Selected applicant has no application. Create an application first.")
            return
        top = self._simple_top("Onboarding", "480x420")
        applicant_id = tk.StringVar(value=str(self.selected_applicant_id))
        application_id = tk.StringVar(value=str(self.selected_application_id))
        orientation_date = tk.StringVar()
        orientation_status = tk.StringVar(value="Pending")
        team_meeting = tk.StringVar()
        training_status = tk.StringVar(value="Pending")
        frm = ttk.Frame(top)
        frm.pack(fill="both", expand=True, padx=12, pady=12)
        ttk.Label(frm, text="Applicant ID").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=applicant_id, width=24, state="readonly").grid(row=0, column=1, pady=4)
        ttk.Button(frm, text="Pick Orientation Date", command=lambda: orientation_date.set(self._pick_date(min_days=3, max_days=90) or "")).grid(row=1, column=0, columnspan=2, pady=4)
        ttk.Label(frm, text="Orientation Status").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=orientation_status, values=["Pending", "Scheduled", "Completed"], width=21).grid(row=2, column=1, pady=4)
        team_meeting_date = tk.StringVar()
        ttk.Button(frm, text="Pick Team Meeting Date", command=lambda: team_meeting_date.set(self._pick_date(min_days=3, max_days=28) or "")).grid(row=3, column=0, columnspan=2, pady=4)
        ttk.Label(frm, text="Team Meeting Status").grid(row=4, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=team_meeting, values=["Pending", "Scheduled", "Completed"], width=21).grid(row=4, column=1, pady=4)
        ttk.Label(frm, text="Training Status").grid(row=5, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=training_status, values=["Pending", "In Progress", "Completed"], width=21).grid(row=5, column=1, pady=4)

        # Creates a new onboarding record after validating pre-employment requirements
        def save():
            try:
                if not orientation_date.get():
                    raise ValueError("Pick an orientation date.")
                # Check pre-employment requirements
                app_obj = Applicant(int(applicant_id.get()), "", "", "")
                pre_emp = app_obj.get_pre_employment(int(application_id.get()))
                if not pre_emp:
                    raise ValueError("Pre-employment record not found. Create pre-employment record first.")
                if pre_emp.get("government_ids") != "Verified":
                    raise ValueError("Government IDs must be Verified before proceeding to onboarding.")
                if pre_emp.get("medical_exam") != "Completed":
                    raise ValueError("Medical Exam must be Completed before proceeding to onboarding.")
                if pre_emp.get("school_records") != "Verified":
                    raise ValueError("School Records must be Verified before proceeding to onboarding.")
                # Validate date is at least 3 days in advance
                try:
                    selected_date = datetime.fromisoformat(orientation_date.get())
                    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
                    min_date = today + timedelta(days=3)
                    if selected_date < min_date:
                        raise ValueError("Orientation date must be at least 3 days in advance.")
                    if selected_date.date() == today.date():
                        raise ValueError("Orientation date cannot be scheduled on the same day.")
                except ValueError as ve:
                    if "must be at least" in str(ve) or "cannot be scheduled" in str(ve):
                        raise
                    raise ValueError("Invalid date format. Use YYYY-MM-DD.")
                app_obj.create_onboarding(int(application_id.get()), orientation_date.get(), orientation_status.get(), "", team_meeting.get(), training_status.get())
                app_obj.change_stage(int(application_id.get()), "Onboarding", "In Progress")
                messagebox.showinfo("Created", "Onboarding record created.")
                self.load_applicants()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(frm, text="Save", command=save).grid(row=6, column=0, columnspan=2, pady=10)

    # Displays a popup dialog to update onboarding records for an application
    def popup_update_onboarding(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        if not self.selected_application_id:
            messagebox.showerror("Error", "Selected applicant has no application. Create an application first.")
            return
        # Get existing onboarding data for the selected applicant
        app_obj = Applicant(int(self.selected_applicant_id), "", "", "")
        existing_onboarding = app_obj.get_onboarding(int(self.selected_application_id))
        if not existing_onboarding:
            messagebox.showerror("Error", "No onboarding record found for this applicant. Create onboarding first.")
            return
        
        top = self._simple_top("Update Onboarding", "480x350")
        applicant_id = tk.StringVar(value=str(self.selected_applicant_id))
        application_id = tk.StringVar(value=str(self.selected_application_id))
        onboarding_id = tk.StringVar(value=str(existing_onboarding.get("onboarding_id", "")))
        orientation_status = tk.StringVar(value=existing_onboarding.get("orientation_status", ""))
        team_meeting = tk.StringVar(value=existing_onboarding.get("team_meeting", ""))
        training_status = tk.StringVar(value=existing_onboarding.get("training_status", ""))
        frm = ttk.Frame(top)
        frm.pack(fill="both", expand=True, padx=12, pady=12)
        ttk.Label(frm, text="Applicant ID").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=applicant_id, width=24, state="readonly").grid(row=0, column=1, pady=4)
        ttk.Label(frm, text="Onboarding ID").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=onboarding_id, width=24, state="readonly").grid(row=1, column=1, pady=4)
        ttk.Label(frm, text="Orientation Status").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=orientation_status, values=["Pending", "Scheduled", "Completed"], width=21).grid(row=2, column=1, pady=4)
        ttk.Label(frm, text="Team Meeting Status").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=team_meeting, values=["Pending", "Scheduled", "Completed"], width=21).grid(row=3, column=1, pady=4)
        ttk.Label(frm, text="Training Status").grid(row=4, column=0, sticky="w", pady=4)
        ttk.Combobox(frm, textvariable=training_status, values=["Pending", "In Progress", "Completed"], width=21).grid(row=4, column=1, pady=4)

        # Updates the onboarding record with new status values
        def save():
            try:
                # Create new connection for update
                update_app_obj = Applicant(int(applicant_id.get()), "", "", "")
                or_stat = orientation_status.get() if orientation_status.get() else None
                team = team_meeting.get() if team_meeting.get() else None
                train = training_status.get() if training_status.get() else None
                # Note: team_meeting_date is not stored in the database schema, so we'll skip it for now
                # If you want to store it, you'd need to add a team_meeting_date column to the onboarding table
                update_app_obj.update_onboarding(int(onboarding_id.get()), None, or_stat, None, team, train)
                messagebox.showinfo("Updated", "Onboarding updated.")
                self.load_applicants()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(frm, text="Save", command=save).grid(row=6, column=0, columnspan=2, pady=10)

    #========== VIEW PRE-EMPLOYMENT STATUS ==========#
    # Displays a read-only view of pre-employment requirement status for the selected applicant
    def view_pre_employment_status(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        if not self.selected_application_id:
            messagebox.showerror("Error", "Selected applicant has no application. Create an application first.")
            return
        app_obj = Applicant(int(self.selected_applicant_id), "", "", "")
        pre_emp = app_obj.get_pre_employment(int(self.selected_application_id))
        if not pre_emp:
            messagebox.showinfo("No Record", "No pre-employment record found for this applicant.")
            return
        
        # Get applicant name
        all_apps = Applicant.get_all_applicants()
        app_data = next((a for a in all_apps if a["applicant_id"] == int(self.selected_applicant_id)), None)
        applicant_name = f"{app_data.get('first_name', '')} {app_data.get('last_name', '')}" if app_data else "Unknown"
        
        top = tk.Toplevel(self)
        top.title("Pre-Employment Status")
        top.geometry("500x350")
        top.transient(self)
        top.grab_set()
        
        frame = ttk.Frame(top)
        frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        ttk.Label(frame, text="Pre-Employment Requirements Status", font=("Arial", 12, "bold")).pack(pady=5)
        ttk.Label(frame, text=f"Applicant ID: {self.selected_applicant_id} | Name: {applicant_name}", font=("Arial", 10)).pack(pady=5)
        
        status_frame = ttk.LabelFrame(frame, text="Requirements")
        status_frame.pack(fill="both", expand=True, pady=10)
        
        ttk.Label(status_frame, text=f"Government IDs: {pre_emp.get('government_ids', 'N/A')}", font=("Arial", 10)).pack(anchor="w", padx=10, pady=5)
        ttk.Label(status_frame, text=f"Medical Exam: {pre_emp.get('medical_exam', 'N/A')}", font=("Arial", 10)).pack(anchor="w", padx=10, pady=5)
        ttk.Label(status_frame, text=f"School Records: {pre_emp.get('school_records', 'N/A')}", font=("Arial", 10)).pack(anchor="w", padx=10, pady=5)
        
        # Check if all requirements are verified
        all_verified = (pre_emp.get("government_ids") == "Verified" and 
                       pre_emp.get("medical_exam") == "Completed" and 
                       pre_emp.get("school_records") == "Verified")
        
        if all_verified:
            ttk.Label(status_frame, text="✓ All requirements verified - Ready for onboarding/contracting", 
                     font=("Arial", 10, "bold"), foreground="green").pack(pady=10)
        else:
            ttk.Label(status_frame, text="⚠ Not all requirements are verified", 
                     font=("Arial", 10, "bold"), foreground="orange").pack(pady=10)
        
        ttk.Button(frame, text="Close", command=top.destroy).pack(pady=10)

    #========== VIEW ONBOARDING STATUS ==========#
    # Displays a read-only view of onboarding progress and status for the selected applicant
    def view_onboarding_status(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        if not self.selected_application_id:
            messagebox.showerror("Error", "Selected applicant has no application. Create an application first.")
            return
        app_obj = Applicant(int(self.selected_applicant_id), "", "", "")
        onboarding = app_obj.get_onboarding(int(self.selected_application_id))
        if not onboarding:
            messagebox.showinfo("No Record", "No onboarding record found for this applicant.")
            return
        
        # Get applicant name
        all_apps = Applicant.get_all_applicants()
        app_data = next((a for a in all_apps if a["applicant_id"] == int(self.selected_applicant_id)), None)
        applicant_name = f"{app_data.get('first_name', '')} {app_data.get('last_name', '')}" if app_data else "Unknown"
        
        top = tk.Toplevel(self)
        top.title("Onboarding Status")
        top.geometry("500x400")
        top.transient(self)
        top.grab_set()
        
        frame = ttk.Frame(top)
        frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        ttk.Label(frame, text="Onboarding Status", font=("Arial", 12, "bold")).pack(pady=5)
        ttk.Label(frame, text=f"Applicant ID: {self.selected_applicant_id} | Name: {applicant_name}", font=("Arial", 10)).pack(pady=5)
        
        status_frame = ttk.LabelFrame(frame, text="Onboarding Details")
        status_frame.pack(fill="both", expand=True, pady=10)
        
        ttk.Label(status_frame, text=f"Orientation Date: {onboarding.get('orientation_date', 'N/A')}", font=("Arial", 10)).pack(anchor="w", padx=10, pady=5)
        ttk.Label(status_frame, text=f"Orientation Status: {onboarding.get('orientation_status', 'N/A')}", font=("Arial", 10)).pack(anchor="w", padx=10, pady=5)
        ttk.Label(status_frame, text=f"Team Meeting: {onboarding.get('team_meeting', 'N/A')}", font=("Arial", 10)).pack(anchor="w", padx=10, pady=5)
        ttk.Label(status_frame, text=f"Training Status: {onboarding.get('training_status', 'N/A')}", font=("Arial", 10)).pack(anchor="w", padx=10, pady=5)
        
        ttk.Button(frame, text="Close", command=top.destroy).pack(pady=10)

    # Displays a detailed, read-only report for the selected applicant including personal info, application details, stages, interviews, and exams
    def view_applicant_details(self):
        if not hasattr(self, 'selected_applicant_id') or not self.selected_applicant_id:
            messagebox.showerror("Error", "Select an applicant first.")
            return
        applicant_id = self.selected_applicant_id
        application_id = self.selected_application_id
        details = Applicant.get_details(applicant_id, application_id)
        top = tk.Toplevel(self)
        top.title("Applicant Full Details")
        top.geometry("1000x650")
        top.transient(self)
        top.grab_set()

        # Personal Info Section
        personal_frame = ttk.LabelFrame(top, text="Personal Information")
        personal_frame.pack(fill="x", padx=10, pady=6)
        pers_info = details.get("personal_info", {})
        
        # Create a grid layout for better organization
        pers_grid = ttk.Frame(personal_frame)
        pers_grid.pack(fill="x", padx=10, pady=8)
        
        ttk.Label(pers_grid, text="Full Name:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", padx=5, pady=3)
        ttk.Label(pers_grid, text=f"{pers_info.get('first_name', '')} {pers_info.get('last_name', '')}", font=("Arial", 10)).grid(row=0, column=1, sticky="w", padx=5, pady=3)
        
        ttk.Label(pers_grid, text="Email:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="w", padx=5, pady=3)
        ttk.Label(pers_grid, text=pers_info.get('email', 'N/A'), font=("Arial", 10)).grid(row=1, column=1, sticky="w", padx=5, pady=3)
        
        ttk.Label(pers_grid, text="Sex:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="w", padx=5, pady=3)
        ttk.Label(pers_grid, text=pers_info.get('sex', 'Unspecified'), font=("Arial", 10)).grid(row=2, column=1, sticky="w", padx=5, pady=3)
        
        ttk.Label(pers_grid, text="Applicant ID:", font=("Arial", 10, "bold")).grid(row=0, column=2, sticky="w", padx=5, pady=3)
        ttk.Label(pers_grid, text=str(applicant_id), font=("Arial", 10)).grid(row=0, column=3, sticky="w", padx=5, pady=3)

        # Application Info
        app_frame = ttk.LabelFrame(top, text="Application Information")
        app_frame.pack(fill="x", padx=10, pady=6)
        
        app_info = details.get("application_info", {})
        app_grid = ttk.Frame(app_frame)
        app_grid.pack(fill="x", padx=10, pady=8)
        
        if application_id:
            ttk.Label(app_grid, text="Application ID:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", padx=5, pady=3)
            ttk.Label(app_grid, text=str(application_id), font=("Arial", 10)).grid(row=0, column=1, sticky="w", padx=5, pady=3)
            
            ttk.Label(app_grid, text="Position Applied For:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="w", padx=5, pady=3)
            ttk.Label(app_grid, text=app_info.get('position_title', 'N/A'), font=("Arial", 10)).grid(row=1, column=1, sticky="w", padx=5, pady=3)
            
            ttk.Label(app_grid, text="Department:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="w", padx=5, pady=3)
            ttk.Label(app_grid, text=app_info.get('department', 'N/A'), font=("Arial", 10)).grid(row=2, column=1, sticky="w", padx=5, pady=3)
            
            ttk.Label(app_grid, text="Application Status:", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky="w", padx=5, pady=3)
            ttk.Label(app_grid, text=app_info.get('status', 'N/A'), font=("Arial", 10)).grid(row=3, column=1, sticky="w", padx=5, pady=3)
            
            ttk.Label(app_grid, text="Current Stage:", font=("Arial", 10, "bold")).grid(row=4, column=0, sticky="w", padx=5, pady=3)
            ttk.Label(app_grid, text=details.get('current_stage') or 'N/A', font=("Arial", 10)).grid(row=4, column=1, sticky="w", padx=5, pady=3)
        else:
            ttk.Label(app_grid, text="No application found for this applicant.", font=("Arial", 10), foreground="gray").grid(row=0, column=0, columnspan=2, padx=5, pady=3)

        body = ttk.Frame(top)
        body.pack(fill="both", expand=True, padx=10, pady=6)

        # Stages
        ttk.Label(body, text="Stages", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 4))
        stage_cols = ("stage_id", "stage_name")
        stage_tree = ttk.Treeview(body, columns=stage_cols, show="headings", height=6)
        for c in stage_cols:
            stage_tree.heading(c, text=c.replace("_", " ").title())
            stage_tree.column(c, width=160)
        stage_tree.grid(row=1, column=0, sticky="nsew", padx=4, pady=4)
        self._configure_fast_scroll(stage_tree)
        self._configure_alternating_rows(stage_tree)

        # Interviews
        ttk.Label(body, text="Interviews", font=("Arial", 10, "bold")).grid(row=0, column=1, sticky="w", pady=(0, 4))
        iv_cols = ("interview_id", "interview_date", "interview_time", "result", "round")
        iv_tree = ttk.Treeview(body, columns=iv_cols, show="headings", height=6)
        for c in iv_cols:
            iv_tree.heading(c, text=c.replace("_", " ").title())
            iv_tree.column(c, width=120)
        iv_tree.grid(row=1, column=1, sticky="nsew", padx=4, pady=4)
        self._configure_fast_scroll(iv_tree)
        self._configure_alternating_rows(iv_tree)

        # Exams
        ttk.Label(body, text="Exams", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="w", pady=(8, 4))
        ex_cols = ("exam_id", "exam_type", "scheduled_date", "score", "result", "round")
        ex_tree = ttk.Treeview(body, columns=ex_cols, show="headings", height=6)
        for c in ex_cols:
            ex_tree.heading(c, text=c.replace("_", " ").title())
            ex_tree.column(c, width=120)
        ex_tree.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=4, pady=4)
        self._configure_fast_scroll(ex_tree)
        self._configure_alternating_rows(ex_tree)

        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(1, weight=1)
        body.grid_rowconfigure(3, weight=1)

        for idx, s in enumerate(details.get("stages", [])):
            tag = "even" if idx % 2 == 0 else "odd"
            stage_tree.insert("", "end", values=(s["stage_id"], s["stage_name"]), tags=(tag,))
        for idx, iv in enumerate(details.get("interviews", [])):
            tag = "even" if idx % 2 == 0 else "odd"
            iv_tree.insert("", "end", values=(iv["interview_id"], iv["interview_date"], iv["interview_time"], iv["result"], iv.get("interview_round", "")), tags=(tag,))
        for idx, ex in enumerate(details.get("exams", [])):
            tag = "even" if idx % 2 == 0 else "odd"
            ex_tree.insert("", "end", values=(ex["exam_id"], ex["exam_type"], ex["scheduled_date"], ex["score"], ex["result"], ex.get("exam_round", "")), tags=(tag,))

        ttk.Button(top, text="Close", command=top.destroy).pack(pady=6)

    # ---------------- Employees ---------------- #
    # Builds and configures the employee management tab UI with filters and action buttons
    def _build_employee_tab(self):
        action_bar = ttk.Frame(self.employee_tab)
        action_bar.pack(side="top", fill="x", padx=40, pady=20)
        btn_opts = {"padx": 12, "pady": 8, "ipadx": 12, "ipady": 8}
        ttk.Button(action_bar, text="Add Employee", command=self.open_employee_insert_window).pack(side="left", **btn_opts)
        ttk.Button(action_bar, text="Update Employee", command=self.open_employee_update_window).pack(side="left", **btn_opts)
        ttk.Button(action_bar, text="Payroll", command=self.open_payroll_window).pack(side="left", **btn_opts)
        ttk.Button(action_bar, text="View Employee Detail", command=self.open_view_employee_detail).pack(side="left", **btn_opts)

        # Filters
        filter_frame = ttk.LabelFrame(self.employee_tab, text="Filter")
        filter_frame.pack(side="top", fill="x", padx=10, pady=5)
        self.emp_filter = tk.StringVar()
        ttk.Label(filter_frame, text="Search (name/email)").grid(row=0, column=0, padx=5, pady=2)
        ttk.Entry(filter_frame, textvariable=self.emp_filter, width=28).grid(row=0, column=1, padx=5, pady=2)
        self.emp_id_filter = tk.StringVar()
        ttk.Label(filter_frame, text="Employee ID").grid(row=0, column=2, padx=5, pady=2)
        ttk.Entry(filter_frame, textvariable=self.emp_id_filter, width=12).grid(row=0, column=3, padx=5, pady=2)
        self.emp_status_filter = tk.StringVar()
        ttk.Label(filter_frame, text="Status").grid(row=0, column=4, padx=5, pady=2)
        ttk.Combobox(filter_frame, textvariable=self.emp_status_filter, values=["", "Active", "On Leave", "Paid Leave", "Special Contract", "Part-time", "Contract", "Fired", "Deceased"], width=15).grid(row=0, column=5, padx=5, pady=2)
        ttk.Button(filter_frame, text="Apply", command=self.load_employees).grid(row=0, column=6, padx=5, pady=2)

        columns = ("employee_id", "first_name", "last_name", "email", "position", "department", "hourly_wage", "status")
        self.employee_tree = ttk.Treeview(self.employee_tab, columns=columns, show="headings", height=14)
        for col in columns:
            self.employee_tree.heading(col, text=col.replace("_", " ").title())
            self.employee_tree.column(col, width=120)
        self.employee_tree.pack(fill="both", expand=True, padx=10, pady=5)
        self.employee_tree.bind("<<TreeviewSelect>>", self.on_employee_select)
        self._configure_fast_scroll(self.employee_tree)
        self._configure_alternating_rows(self.employee_tree)
        self.selected_employee_id = None

    #========== EMPLOYEE METHODS ==========#
    # Populates the employees treeview with data from the database, applying active filters
    def load_employees(self):
        for i in self.employee_tree.get_children():
            self.employee_tree.delete(i)
        term = (self.emp_filter.get() or "").lower() if hasattr(self, "emp_filter") else ""
        emp_id_filter = self.emp_id_filter.get() if hasattr(self, "emp_id_filter") else ""
        status_filter = self.emp_status_filter.get() if hasattr(self, "emp_status_filter") else ""
        row_index = 0
        for row in Employee.get_all_employees():
            # Filter by employee ID
            if emp_id_filter:
                try:
                    if row.get("employee_id") != int(emp_id_filter):
                        continue
                except ValueError:
                    # If ID filter is not a valid integer, skip this filter
                    pass
            # Show all employees including fired/deceased
            if term:
                joined = " ".join(
                    [
                        str(row.get("first_name", "")),
                        str(row.get("last_name", "")),
                        str(row.get("email", "")),
                    ]
                ).lower()
                if term not in joined:
                    continue
            if status_filter and row.get("employment_status") != status_filter:
                continue
            tag = "even" if row_index % 2 == 0 else "odd"
            # Convert salary to hourly wage (assuming 40 hours/week, 52 weeks/year)
            hourly_wage = row["salary"] / (40 * 52) if row["salary"] else 0
            self.employee_tree.insert(
                "", "end",
                values=(
                    row["employee_id"],
                    row["first_name"],
                    row["last_name"],
                    row["email"],
                    row["position"],
                    row["department"],
                    f"₱{hourly_wage:.2f}/hr",
                    row["employment_status"],
                ),
                tags=(tag,),
            )
            row_index += 1

    # Updates the selected employee ID when a user selects a row in the treeview
    def on_employee_select(self, event=None):
        sel = self.employee_tree.selection()
        if sel:
            item = self.employee_tree.item(sel[0])["values"]
            self.selected_employee_id = item[0] if item else None

    # Displays a popup dialog to add a new employee record to the system
    def open_employee_insert_window(self):
        top = self._simple_top("Add Employee", "520x450")
        initial_data = {"gender": "Unspecified", "status": "Active"}
        fields = [
            ("First Name", "first", {"widget_type": "entry", "width": 28}),
            ("Last Name", "last", {"widget_type": "entry", "width": 28}),
            ("Email", "email", {"widget_type": "entry", "width": 28}),
            ("Position", "position", {
                "widget_type": "combobox", 
                "values": list(POSITION_DEPARTMENT_MAP.keys()),
                "width": 25
            }),
            ("Department", "department", {"widget_type": "entry", "width": 28, "readonly": True}),
            ("Hourly Wage", "salary", {"widget_type": "entry", "width": 28}),
            ("Age", "age", {"widget_type": "entry", "width": 28}),
            ("Sex", "gender", {"widget_type": "radiobutton", "values": SEX_OPTIONS}),
            ("Status", "status", {"widget_type": "combobox", "values": EMPLOYMENT_STATUS_OPTIONS, "width": 25}),
        ]
        form, vars_, widgets = self._build_form(top, fields, initial_data)
        
        # Set up position callback
        if "position" in widgets:
            def on_position_change(event=None):
                pos = vars_["position"].get()
                if pos:
                    vars_["department"].set(get_department_for_position(pos))
            widgets["position"].bind("<<ComboboxSelected>>", on_position_change)

        # Saves the new employee to the database after validation
        def save():
            try:
                self._validate_name(vars_["first"].get(), "First name")
                self._validate_name(vars_["last"].get(), "Last name")
                self._validate_email(vars_["email"].get())
                if not vars_["position"].get():
                    raise ValueError("Please select a position.")
                # Convert hourly wage to annual salary
                try:
                    hourly_wage = float(vars_["salary"].get())
                    annual_salary = hourly_wage * 40 * 52
                except ValueError:
                    raise ValueError("Invalid hourly wage format.")
                age_val = self._validate_age(vars_["age"].get(), 18, 70) if vars_["age"].get() else None
                if not vars_["status"].get():
                    raise ValueError("Please select an employment status.")
                employee = Employee.create_employee(
                    first_name=vars_["first"].get(),
                    last_name=vars_["last"].get(),
                    email=vars_["email"].get(),
                    position=vars_["position"].get(),
                    department=vars_["department"].get(),
                    salary=annual_salary,
                    age=age_val,
                    gender=vars_["gender"].get() or "Unspecified",
                    employment_status=vars_["status"].get(),
                )
                messagebox.showinfo("Success", f"Employee created: {employee.employee_id}")
                self.load_employees()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(form, text="Save", command=save).grid(row=len(fields), column=0, columnspan=2, pady=10)

    # Displays a popup dialog to edit the selected employee's details
    def open_employee_update_window(self):
        if not self.selected_employee_id:
            messagebox.showerror("Error", "Please select an employee first.")
            return
        top = self._simple_top("Update Employee", "540x360")
        vars_ = {
            "id": tk.StringVar(),
            "first_name": tk.StringVar(),
            "last_name": tk.StringVar(),
            "email": tk.StringVar(),
            "position": tk.StringVar(),
            "department": tk.StringVar(),
            "salary": tk.StringVar(),
            "status": tk.StringVar(),
            "reason": tk.StringVar(),
            "gender": tk.StringVar(),
        }
        # Pre-fill with selected employee data
        emp_data = [e for e in Employee.get_all_employees() if e["employee_id"] == self.selected_employee_id]
        initial_data = {}
        if emp_data:
            emp = emp_data[0]
            current_gender = emp.get("gender", "Male")
            if current_gender not in ["Male", "Female"]:
                current_gender = "Male"
            # Convert salary to hourly wage for display
            try:
                annual_salary = float(emp["salary"])
                hourly_wage = annual_salary / (40 * 52)
                salary_display = f"{hourly_wage:.2f}"
            except:
                salary_display = str(emp["salary"])
            initial_data = {
                "id": str(self.selected_employee_id),
                "first_name": emp["first_name"],
                "last_name": emp["last_name"],
                "email": emp["email"],
                "position": emp["position"],
                "department": emp["department"],
                "salary": salary_display,
                "gender": current_gender,
                "status": emp["employment_status"],
                "reason": ""
            }
        
        fields_config = [
            ("Employee ID", "id", {"widget_type": "entry", "readonly": True}),
            ("First Name", "first_name", {"widget_type": "entry"}),
            ("Last Name", "last_name", {"widget_type": "entry"}),
            ("Email", "email", {"widget_type": "entry"}),
            ("Position", "position", {
                "widget_type": "combobox", 
                "values": list(POSITION_DEPARTMENT_MAP.keys())
            }),
            ("Department", "department", {"widget_type": "entry", "readonly": True}),
            ("Hourly Wage", "salary", {"widget_type": "entry"}),
            ("Sex", "gender", {"widget_type": "radiobutton", "values": SEX_OPTIONS}),
            ("Status", "status", {"widget_type": "combobox", "values": STATUS_OPTIONS}),
            ("Reason (for status change)", "reason", {"widget_type": "entry"}),
        ]
        form, vars_, widgets = self._build_form(top, fields_config, initial_data)
        
        # Fix position callback
        if "position" in widgets:
            def on_position_change(event=None):
                pos = vars_["position"].get()
                if pos:
                    vars_["department"].set(get_department_for_position(pos))
            widgets["position"].bind("<<ComboboxSelected>>", on_position_change)

        # Applies the updates entered in the employee update form to the database
        def apply_update():
            try:
                emp_id = int(vars_["id"].get())
                emp_data = [e for e in Employee.get_all_employees() if e["employee_id"] == emp_id]
                if not emp_data:
                    raise ValueError("Employee not found.")
                emp = emp_data[0]
                employee = Employee(
                    emp_id,
                    emp["first_name"],
                    emp["last_name"],
                    emp["age"],
                    emp.get("gender"),
                    emp["life_status"],
                    emp["email"],
                    emp["position"],
                    emp["department"],
                    emp["employment_status"],
                    emp["salary"],
                )
                if vars_["first_name"].get():
                    self._validate_name(vars_["first_name"].get(), "First name")
                    employee.update_first_name(vars_["first_name"].get())
                if vars_["last_name"].get():
                    self._validate_name(vars_["last_name"].get(), "Last name")
                    employee.update_last_name(vars_["last_name"].get())
                if vars_["email"].get():
                    self._validate_email(vars_["email"].get())
                    employee.update_email(vars_["email"].get())
                if vars_["position"].get():
                    employee.change_position(vars_["position"].get())
                if vars_["department"].get():
                    employee.change_department(vars_["department"].get())
                if vars_["salary"].get():
                    # Convert hourly wage back to annual salary
                    try:
                        hourly_wage = float(vars_["salary"].get())
                        annual_salary = hourly_wage * 40 * 52
                        employee.update_salary(annual_salary)
                    except ValueError:
                        raise ValueError("Invalid hourly wage format.")
                if vars_["gender"].get():
                    employee.update_gender(vars_["gender"].get())
                if vars_["status"].get():
                    if vars_["status"].get() in ["Fired", "Deceased"] and not vars_["reason"].get():
                        raise ValueError(f"Reason is required for status '{vars_['status'].get()}'.")
                    employee.change_status(vars_["status"].get(), reason=vars_["reason"].get() or "")
                messagebox.showinfo("Updated", "Employee updated.")
                self.load_employees()
                top.destroy()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(form, text="Update", command=apply_update).grid(row=len(fields_config), column=0, columnspan=2, pady=12)

    #===== PAYROLL WINDOW =====#
    # Displays a popup dialog to compute payroll for the selected employee based on hours worked
    def open_payroll_window(self):
        if not self.selected_employee_id:
            messagebox.showerror("Error", "Please select an employee first.")
            return
        # Get employee data to show hourly wage
        emp_data = [e for e in Employee.get_all_employees() if e["employee_id"] == self.selected_employee_id]
        if not emp_data:
            messagebox.showerror("Error", "Employee not found.")
            return
        emp = emp_data[0]
        hourly_wage = emp["salary"] / (40 * 52) if emp["salary"] else 0
        
        top = self._simple_top("Salary Computation", "420x320")
        emp_id = tk.StringVar(value=str(self.selected_employee_id))
        hours_worked = tk.StringVar()
        overtime_hours = tk.StringVar(value="0")
        frm = ttk.Frame(top)
        frm.pack(fill="both", expand=True, padx=12, pady=12)
        ttk.Label(frm, text="Employee ID").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=emp_id, state="readonly").grid(row=0, column=1, pady=4)
        ttk.Label(frm, text=f"Hourly Wage: ₱{hourly_wage:.2f}/hr", font=("Arial", 10, "bold")).grid(row=1, column=0, columnspan=2, pady=4)
        ttk.Label(frm, text="Hours Worked").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=hours_worked, width=20).grid(row=2, column=1, pady=4)
        ttk.Label(frm, text="Overtime Hours").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=overtime_hours, width=20).grid(row=3, column=1, pady=4)

        # Computes the payroll based on hours worked and overtime hours
        def compute():
            try:
                if not hours_worked.get():
                    raise ValueError("Please enter hours worked.")
                hours = float(hours_worked.get())
                overtime = float(overtime_hours.get() or 0)
                if hours < 0 or overtime < 0:
                    raise ValueError("Hours cannot be negative.")
                
                # Calculate regular pay
                regular_pay = hours * hourly_wage
                # Overtime is typically 1.5x hourly wage
                overtime_pay = overtime * hourly_wage * 1.5
                total_pay = regular_pay + overtime_pay
                
                result_msg = f"Regular Pay ({hours} hrs × ₱{hourly_wage:.2f}): ₱{regular_pay:.2f}\n"
                result_msg += f"Overtime Pay ({overtime} hrs × ₱{hourly_wage:.2f} × 1.5): ₱{overtime_pay:.2f}\n"
                result_msg += f"Total Pay: ₱{total_pay:.2f}"
                messagebox.showinfo("Salary Computation", result_msg)
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(frm, text="Compute", command=compute).grid(row=4, column=0, columnspan=2, pady=10)

    # Displays a detailed, read-only view of employee information including personal and company details
    def open_view_employee_detail(self):
        if not self.selected_employee_id:
            messagebox.showerror("Error", "Please select an employee first.")
            return
        details = Employee.get_employee_details(self.selected_employee_id)
        if not details:
            messagebox.showerror("Error", "Employee not found.")
            return
        
        top = tk.Toplevel(self)
        top.title("Employee Details")
        top.geometry("600x500")
        top.transient(self)
        top.grab_set()
        
        frame = ttk.Frame(top)
        frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Personal Information
        personal_frame = ttk.LabelFrame(frame, text="Personal Information")
        personal_frame.pack(fill="x", pady=5)
        ttk.Label(personal_frame, text=f"Employee ID: {details['employee_id']}").pack(anchor="w", padx=5, pady=2)
        ttk.Label(personal_frame, text=f"Name: {details['first_name']} {details['last_name']}").pack(anchor="w", padx=5, pady=2)
        ttk.Label(personal_frame, text=f"Age: {details['age'] or 'N/A'}").pack(anchor="w", padx=5, pady=2)
        ttk.Label(personal_frame, text=f"Gender: {details['gender'] or 'Unspecified'}").pack(anchor="w", padx=5, pady=2)
        ttk.Label(personal_frame, text=f"Email: {details['email']}").pack(anchor="w", padx=5, pady=2)
        ttk.Label(personal_frame, text=f"Life Status: {details['life_status']}").pack(anchor="w", padx=5, pady=2)
        
        # Company Information
        company_frame = ttk.LabelFrame(frame, text="Company Information")
        company_frame.pack(fill="x", pady=5)
        ttk.Label(company_frame, text=f"Position: {details['position']}").pack(anchor="w", padx=5, pady=2)
        ttk.Label(company_frame, text=f"Department: {details['department']}").pack(anchor="w", padx=5, pady=2)
        ttk.Label(company_frame, text=f"Salary: {details['salary']}").pack(anchor="w", padx=5, pady=2)
        ttk.Label(company_frame, text=f"Employment Status: {details['employment_status']}").pack(anchor="w", padx=5, pady=2)
        # Show reason if status is Fired or Deceased and reason exists
        if details.get('status_reason') and details['employment_status'] in ('Fired', 'Deceased'):
            ttk.Label(company_frame, text=f"Reason: {details['status_reason']}").pack(anchor="w", padx=5, pady=2)
        
        ttk.Button(frame, text="Close", command=top.destroy).pack(pady=10)

    # Entry point for users management - displays a password prompt before accessing user management features
    def show_users_management(self):
        password_window = tk.Toplevel(self)
        password_window.title("Users Management Access")
        password_window.geometry("300x120")
        password_window.transient(self)
        password_window.grab_set()
        
        password_var = tk.StringVar()
        ttk.Label(password_window, text="Enter password:").pack(pady=10)
        password_entry = ttk.Entry(password_window, textvariable=password_var, show="*", width=25)
        password_entry.pack(pady=5)
        
        # Validates the password and opens users management window if correct
        def check_password():
            if password_var.get() == user_creation:
                password_window.destroy()
                self.open_users_management_window()
            else:
                messagebox.showerror("Error", "Incorrect password.")
        
        ttk.Button(password_window, text="Submit", command=check_password).pack(pady=10)
        password_entry.bind("<Return>", lambda e: check_password())
        password_entry.focus()

    # Opens the users management window for listing, creating, and deleting system users
    def open_users_management_window(self):
        top = tk.Toplevel(self)
        top.title("Users Management")
        top.geometry("500x400")
        top.transient(self)
        top.grab_set()
        
        frame = ttk.Frame(top)
        frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Only admin can create users
        if is_admin():
            ttk.Button(frame, text="Create User", command=self.create_user_window).pack(pady=10)
        else:
            ttk.Label(frame, text="Only admin can create users", font=("Arial", 10)).pack(pady=10)
        ttk.Button(frame, text="View Users Table", command=self.view_users_table).pack(pady=10)
        
        ttk.Button(frame, text="Close", command=top.destroy).pack(pady=10)

    # Displays a popup dialog to create a new system user with username and password
    def create_user_window(self):
        top = tk.Toplevel(self)
        top.title("Create User")
        top.geometry("350x200")
        top.transient(self)
        top.grab_set()
        
        frame = ttk.Frame(top)
        frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        username_var = tk.StringVar()
        password_var = tk.StringVar()
        
        ttk.Label(frame, text="Username:").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(frame, textvariable=username_var, width=25).grid(row=0, column=1, pady=5)
        ttk.Label(frame, text="Password:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(frame, textvariable=password_var, show="*", width=25).grid(row=1, column=1, pady=5)
        
        # Creates a new system user with the provided username and password
        def save_user():
            if not username_var.get() or not password_var.get():
                messagebox.showerror("Error", "Username and password are required.")
                return
            if create_user(username_var.get(), password_var.get()):
                messagebox.showinfo("Success", "User created successfully.")
                top.destroy()
            else:
                messagebox.showerror("Error", "Failed to create user. Username may already exist.")
        
        ttk.Button(frame, text="Create", command=save_user).grid(row=2, column=0, columnspan=2, pady=15)

    # Displays a table of all system users and allows deletion of selected users
    def view_users_table(self):
        top = tk.Toplevel(self)
        top.title("Users Table")
        top.geometry("600x450")
        top.transient(self)
        top.grab_set()
        
        frame = ttk.Frame(top)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        columns = ("username", "password_hash")
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
        tree.heading("username", text="Username")
        tree.heading("password_hash", text="Encrypted Password")
        tree.column("username", width=200)
        tree.column("password_hash", width=350)
        tree.pack(fill="both", expand=True)
        self._configure_fast_scroll(tree)
        self._configure_alternating_rows(tree)
        
        users = get_all_users()
        for idx, user in enumerate(users):
            tag = "even" if idx % 2 == 0 else "odd"
            tree.insert("", "end", values=(user["username"], user["password_hash"]), tags=(tag,))
        
        # Deletes the selected user from the system after confirmation
        def delete_selected():
            sel = tree.selection()
            if not sel:
                messagebox.showerror("Error", "Select a user to delete.")
                return
            item = tree.item(sel[0])["values"]
            username = item[0]
            if username == ADMIN_USERNAME:
                messagebox.showerror("Error", "Cannot delete admin user.")
                return
            if messagebox.askyesno("Confirm", f"Delete user '{username}'?"):
                if delete_user(username):
                    messagebox.showinfo("Success", f"User '{username}' deleted.")
                    # Refresh the tree
                    for item in tree.get_children():
                        tree.delete(item)
                    users = get_all_users()
                    for idx, user in enumerate(users):
                        tag = "even" if idx % 2 == 0 else "odd"
                        tree.insert("", "end", values=(user["username"], user["password_hash"]), tags=(tag,))
                else:
                    messagebox.showerror("Error", "Failed to delete user.")
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=10)
        ttk.Button(button_frame, text="Delete Selected User", command=delete_selected).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Close", command=top.destroy).pack(side="left", padx=5)


# Launches the HR Manager application - displays login window first, then main window on successful authentication
def main():
    root = HRApp()
    login = LoginWindow(root)
    root.wait_window(login)
    if not login.result:
        root.destroy()
        return
    root.deiconify()  # Show main window after successful login
    root.update_user_label()
    root.mainloop()

main()

