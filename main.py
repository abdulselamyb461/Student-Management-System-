import customtkinter as ctk
from tkinter import messagebox
import sqlite3
import hashlib
import json

from student import (
    create_student,
    get_all_students,
    find_students,
    edit_student,
    remove_student,
    get_total_students,
    get_total_departments,
    create_course_result,
    get_all_course_results,
    edit_course_result,
    remove_course_result,
    get_total_courses,
    get_average_student_score
)


# ==============================================
# APPLICATION SETTINGS
# ==============================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Student Management System")
app.geometry("1100x750")
app.minsize(900, 650)
app.withdraw()


# ==============================================
# PASSWORD SETTINGS
# ==============================================

SETTINGS_FILE = "sms_settings.json"

DEFAULT_PASSWORD_HASH = hashlib.sha256(
    "12345".encode()
).hexdigest()

ADMIN_RESET_CODE = "SMS2026"


def load_password_hash():
    try:
        with open(SETTINGS_FILE, "r") as file:
            settings = json.load(file)

        return settings.get(
            "password_hash",
            DEFAULT_PASSWORD_HASH
        )

    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_PASSWORD_HASH


current_password_hash = load_password_hash()


def save_new_password(new_password):
    global current_password_hash

    current_password_hash = hashlib.sha256(
        new_password.encode()
    ).hexdigest()

    with open(SETTINGS_FILE, "w") as file:
        json.dump(
            {"password_hash": current_password_hash},
            file
        )


# ==============================================
# GLOBAL VARIABLES
# ==============================================

selected_id = None

table_widgets = []


# ==============================================
# FORGOT PASSWORD
# ==============================================

def forgot_password_window():
    reset_window = ctk.CTkToplevel(login_window)
    reset_window.title("Forgot Password")
    reset_window.geometry("400x350")
    reset_window.resizable(False, False)

    ctk.CTkLabel(
        reset_window,
        text="RESET PASSWORD",
        font=("Arial", 22, "bold")
    ).pack(pady=20)

    code_entry = ctk.CTkEntry(
        reset_window,
        placeholder_text="Admin Reset Code",
        width=280
    )
    code_entry.pack(pady=10)

    new_password_entry = ctk.CTkEntry(
        reset_window,
        placeholder_text="New Password",
        show="*",
        width=280
    )
    new_password_entry.pack(pady=10)

    confirm_entry = ctk.CTkEntry(
        reset_window,
        placeholder_text="Confirm New Password",
        show="*",
        width=280
    )
    confirm_entry.pack(pady=10)

    def reset_password():
        code = code_entry.get()
        new_password = new_password_entry.get()
        confirm_password = confirm_entry.get()

        if code != ADMIN_RESET_CODE:
            messagebox.showerror(
                "Error",
                "Incorrect admin reset code!",
                parent=reset_window
            )
            return

        if not new_password or not confirm_password:
            messagebox.showerror(
                "Error",
                "Please fill in all password fields!",
                parent=reset_window
            )
            return

        if len(new_password) < 5:
            messagebox.showerror(
                "Error",
                "Password must contain at least 5 characters!",
                parent=reset_window
            )
            return

        if new_password != confirm_password:
            messagebox.showerror(
                "Error",
                "Passwords do not match!",
                parent=reset_window
            )
            return

        try:
            save_new_password(new_password)

            messagebox.showinfo(
                "Success",
                "Password reset successfully!",
                parent=reset_window
            )

            reset_window.destroy()

        except OSError as error:
            messagebox.showerror(
                "File Error",
                str(error),
                parent=reset_window
            )

    ctk.CTkButton(
        reset_window,
        text="RESET PASSWORD",
        width=280,
        command=reset_password
    ).pack(pady=20)


# ==============================================
# LOGIN
# ==============================================

def create_login_window():
    global login_window

    login_window = ctk.CTkToplevel(app)
    login_window.title("Student Management System - Login")
    login_window.geometry("420x480")
    login_window.resizable(False, False)

    def close_login():
        app.destroy()

    def login():
        username = username_entry.get().strip()
        password = password_entry.get()

        password_hash = hashlib.sha256(
            password.encode()
        ).hexdigest()

        if (
            username == "SMS"
            and password_hash == current_password_hash
        ):
            messagebox.showinfo(
                "Login Successful",
                "Welcome to Student Management System!",
                parent=login_window
            )

            login_window.destroy()
            app.deiconify()
            refresh_table()

        else:
            messagebox.showerror(
                "Login Failed",
                "Incorrect username or password!",
                parent=login_window
            )

            password_entry.delete(0, "end")

    ctk.CTkLabel(
        login_window,
        text="STUDENT MANAGEMENT SYSTEM",
        font=("Arial", 20, "bold")
    ).pack(pady=(45, 15))

    ctk.CTkLabel(
        login_window,
        text="Welcome Back!",
        font=("Arial", 24, "bold")
    ).pack(pady=10)

    ctk.CTkLabel(
        login_window,
        text="Please login to continue",
        font=("Arial", 13)
    ).pack(pady=5)

    username_entry = ctk.CTkEntry(
        login_window,
        placeholder_text="Username",
        width=280,
        height=40
    )
    username_entry.pack(pady=15)

    password_entry = ctk.CTkEntry(
        login_window,
        placeholder_text="Password",
        show="*",
        width=280,
        height=40
    )
    password_entry.pack(pady=10)

    def toggle_password():
        if password_entry.cget("show") == "*":
            password_entry.configure(show="")
            show_password_button.configure(text="Hide")
        else:
            password_entry.configure(show="*")
            show_password_button.configure(text="Show")

    show_password_button = ctk.CTkButton(
        login_window,
        text="Show",
        width=80,
        command=toggle_password
    )
    show_password_button.pack(pady=5)

    ctk.CTkButton(
        login_window,
        text="LOGIN",
        width=280,
        height=40,
        command=login
    ).pack(pady=25)

    ctk.CTkButton(
        login_window,
        text="Forgot Password?",
        width=150,
        fg_color="transparent",
        text_color="blue",
        hover_color="#E5E5E5",
        command=forgot_password_window
    ).pack(pady=5)

    login_window.bind(
        "<Return>",
        lambda event: login()
    )

    login_window.protocol(
        "WM_DELETE_WINDOW",
        close_login
    )

    login_window.focus_force()


# ==============================================
# CHANGE PASSWORD
# ==============================================

def change_password_window():
    password_window = ctk.CTkToplevel(app)
    password_window.title("Change Password")
    password_window.geometry("400x420")
    password_window.resizable(False, False)

    password_window.transient(app)
    password_window.grab_set()

    ctk.CTkLabel(
        password_window,
        text="CHANGE PASSWORD",
        font=("Arial", 22, "bold")
    ).pack(pady=20)

    old_password_entry = ctk.CTkEntry(
        password_window,
        placeholder_text="Current Password",
        show="*",
        width=280
    )
    old_password_entry.pack(pady=10)

    new_password_entry = ctk.CTkEntry(
        password_window,
        placeholder_text="New Password",
        show="*",
        width=280
    )
    new_password_entry.pack(pady=10)

    confirm_password_entry = ctk.CTkEntry(
        password_window,
        placeholder_text="Confirm New Password",
        show="*",
        width=280
    )
    confirm_password_entry.pack(pady=10)

    def save_password():
        old_password = old_password_entry.get()
        new_password = new_password_entry.get()
        confirm_password = confirm_password_entry.get()

        old_hash = hashlib.sha256(
            old_password.encode()
        ).hexdigest()

        if old_hash != current_password_hash:
            messagebox.showerror(
                "Error",
                "Current password is incorrect!",
                parent=password_window
            )
            return

        if not new_password or not confirm_password:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all password fields.",
                parent=password_window
            )
            return

        if len(new_password) < 5:
            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 5 characters.",
                parent=password_window
            )
            return

        if new_password != confirm_password:
            messagebox.showerror(
                "Password Error",
                "New passwords do not match!",
                parent=password_window
            )
            return

        if new_password == old_password:
            messagebox.showwarning(
                "Password Error",
                "Choose a different new password.",
                parent=password_window
            )
            return

        try:
            save_new_password(new_password)

            messagebox.showinfo(
                "Success",
                "Password changed successfully!",
                parent=password_window
            )

            password_window.destroy()

        except OSError as error:
            messagebox.showerror(
                "File Error",
                str(error),
                parent=password_window
            )

    ctk.CTkButton(
        password_window,
        text="Save Password",
        width=280,
        height=40,
        command=save_password
    ).pack(pady=25)


# ==============================================
# LOGOUT
# ==============================================

def logout():
    app.withdraw()
    create_login_window()


# ==============================================
# COURSE RESULTS WINDOW
# ==============================================

def course_results_window():
    window = ctk.CTkToplevel(app)
    window.title("Course & Results Management")
    window.geometry("1050x650")
    window.minsize(850, 550)
    window.transient(app)

    selected_result_id = None
    result_table_widgets = []

    ctk.CTkLabel(
        window,
        text="COURSE & RESULTS MANAGEMENT",
        font=("Arial", 23, "bold")
    ).pack(pady=15)

    form = ctk.CTkFrame(window)
    form.pack(fill="x", padx=20, pady=10)

    student_entry = ctk.CTkEntry(
        form,
        placeholder_text="Student ID"
    )
    student_entry.grid(row=0, column=0, padx=8, pady=8)

    code_entry = ctk.CTkEntry(
        form,
        placeholder_text="Course Code"
    )
    code_entry.grid(row=0, column=1, padx=8, pady=8)

    name_entry = ctk.CTkEntry(
        form,
        placeholder_text="Course Name"
    )
    name_entry.grid(row=0, column=2, padx=8, pady=8)

    score_entry = ctk.CTkEntry(
        form,
        placeholder_text="Score (0-100)"
    )
    score_entry.grid(row=1, column=0, padx=8, pady=8)

    credit_entry = ctk.CTkEntry(
        form,
        placeholder_text="Credit Hours"
    )
    credit_entry.grid(row=1, column=1, padx=8, pady=8)

    semester_entry = ctk.CTkEntry(
        form,
        placeholder_text="Semester"
    )
    semester_entry.grid(row=1, column=2, padx=8, pady=8)

    result_label = ctk.CTkLabel(
        form,
        text="Grade and status are calculated automatically.",
        font=("Arial", 12)
    )
    result_label.grid(
        row=2,
        column=0,
        columnspan=3,
        pady=8
    )

    table = ctk.CTkScrollableFrame(
        window,
        label_text="Course Results"
    )
    table.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    headers = [
        "Result ID", "Student ID", "Course Code",
        "Course", "Score", "Grade", "Status",
        "Credits", "Semester", "Select"
    ]

    for col, heading in enumerate(headers):
        ctk.CTkLabel(
            table,
            text=heading,
            font=("Arial", 11, "bold")
        ).grid(row=0, column=col, padx=5, pady=8)

    def clear_form():
        nonlocal selected_result_id

        selected_result_id = None

        for entry in (
            student_entry,
            code_entry,
            name_entry,
            score_entry,
            credit_entry,
            semester_entry
        ):
            entry.delete(0, "end")

        result_label.configure(
            text="Grade and status are calculated automatically."
        )

    def refresh_results():
        for widget in result_table_widgets:
            widget.destroy()

        result_table_widgets.clear()

        results = get_all_course_results()

        for row_number, result in enumerate(results, start=1):

            (
                result_id, student_id, code, name,
                score, grade, status, credits, semester
            ) = result

            values = [
                result_id, student_id, code, name,
                score, grade, status, credits, semester
            ]

            for col, value in enumerate(values):
                label = ctk.CTkLabel(
                    table,
                    text=str(value),
                    font=("Arial", 10)
                )

                label.grid(
                    row=row_number,
                    column=col,
                    padx=5,
                    pady=6
                )

                result_table_widgets.append(label)

            select_button = ctk.CTkButton(
                table,
                text="Select",
                width=55,
                command=lambda r=result: select_result(r)
            )

            select_button.grid(
                row=row_number,
                column=9,
                padx=4,
                pady=4
            )

            result_table_widgets.append(select_button)

    def select_result(result):
        nonlocal selected_result_id

        clear_form()
        selected_result_id = result[0]

        student_entry.insert(0, result[1])
        code_entry.insert(0, result[2])
        name_entry.insert(0, result[3])
        score_entry.insert(0, str(result[4]))
        credit_entry.insert(0, str(result[7]))
        semester_entry.insert(0, result[8])

        result_label.configure(
            text=f"Grade: {result[5]} | Status: {result[6]}"
        )

    def save_result():
        student_id = student_entry.get().strip()
        code = code_entry.get().strip()
        name = name_entry.get().strip()
        score_text = score_entry.get().strip()
        credits_text = credit_entry.get().strip()
        semester = semester_entry.get().strip()

        if not all([
            student_id, code, name,
            score_text, credits_text, semester
        ]):
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all fields.",
                parent=window
            )
            return

        try:
            score = float(score_text)
            credits = int(credits_text)

            if not 0 <= score <= 100:
                raise ValueError(
                    "Score must be between 0 and 100."
                )

            if credits <= 0:
                raise ValueError(
                    "Credit hours must be greater than zero."
                )

            student_ids = {
                str(student[0])
                for student in get_all_students()
            }

            if student_id not in student_ids:
                messagebox.showerror(
                    "Student Not Found",
                    "Enter an existing Student ID.",
                    parent=window
                )
                return

            result = (
                student_id,
                code,
                name,
                score,
                credits,
                semester
            )

            if selected_result_id is None:
                create_course_result(result)

                messagebox.showinfo(
                    "Success",
                    "Course result added successfully!",
                    parent=window
                )

            else:
                edit_course_result(
                    selected_result_id,
                    result
                )

                messagebox.showinfo(
                    "Success",
                    "Course result updated successfully!",
                    parent=window
                )

            clear_form()
            refresh_results()
            update_dashboard()

        except ValueError as error:
            messagebox.showerror(
                "Invalid Input",
                str(error),
                parent=window
            )

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Course",
                "This student already has this course in this semester.",
                parent=window
            )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=window
            )

    def delete_result():
        if selected_result_id is None:
            messagebox.showwarning(
                "No Selection",
                "Select a result first.",
                parent=window
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Delete this course result?",
            parent=window
        )

        if confirm:
            try:
                remove_course_result(selected_result_id)

                clear_form()
                refresh_results()
                update_dashboard()

                messagebox.showinfo(
                    "Success",
                    "Course result deleted.",
                    parent=window
                )

            except sqlite3.Error as error:
                messagebox.showerror(
                    "Database Error",
                    str(error),
                    parent=window
                )

    buttons = ctk.CTkFrame(window)
    buttons.pack(pady=10)

    ctk.CTkButton(
        buttons,
        text="Save Result",
        command=save_result
    ).pack(side="left", padx=5)

    ctk.CTkButton(
        buttons,
        text="Delete Result",
        fg_color="#C0392B",
        command=delete_result
    ).pack(side="left", padx=5)

    ctk.CTkButton(
        buttons,
        text="Clear",
        command=clear_form
    ).pack(side="left", padx=5)

    refresh_results()


# ==============================================
# DASHBOARD FUNCTIONS
# ==============================================

def update_dashboard():
    total_students = get_total_students()
    total_departments = get_total_departments()
    total_courses = get_total_courses()
    average_score = get_average_student_score()

    total_students_label.configure(
        text=str(total_students)
    )

    total_departments_label.configure(
        text=str(total_departments)
    )

    total_courses_label.configure(
        text=str(total_courses)
    )

    average_score_label.configure(
        text=f"{average_score:.2f}%"
    )


# ==============================================
# CLEAR STUDENT FORM
# ==============================================

def clear_fields():
    global selected_id

    selected_id = None
    id_entry.configure(state="normal")

    for entry in (
        id_entry,
        name_entry,
        age_entry,
        department_entry,
        phone_entry
    ):
        entry.delete(0, "end")


# ==============================================
# REFRESH STUDENT TABLE
# ==============================================

def refresh_table(search=""):
    global table_widgets

    for widget in table_widgets:
        widget.destroy()

    table_widgets.clear()

    if search:
        students = find_students(search)
    else:
        students = get_all_students()

    headers = [
        "ID",
        "Name",
        "Age",
        "Department",
        "Phone",
        "Action"
    ]

    for column, header in enumerate(headers):
        label = ctk.CTkLabel(
            table_frame,
            text=header,
            font=("Arial", 13, "bold"),
            text_color="#1F2937"
        )

        label.grid(
            row=0,
            column=column,
            padx=8,
            pady=10,
            sticky="ew"
        )

        table_widgets.append(label)

    for row_number, student in enumerate(students, start=1):

        student_id, name, age, department, phone = student[:5]

        values = [
            student_id,
            name,
            age,
            department,
            phone if phone else "-"
        ]

        for column, value in enumerate(values):

            label = ctk.CTkLabel(
                table_frame,
                text=str(value),
                font=("Arial", 12)
            )

            label.grid(
                row=row_number,
                column=column,
                padx=8,
                pady=8,
                sticky="ew"
            )

            table_widgets.append(label)

        select_button = ctk.CTkButton(
            table_frame,
            text="Select",
            width=65,
            command=lambda s=student: select_student(s)
        )

        select_button.grid(
            row=row_number,
            column=5,
            padx=5,
            pady=5
        )

        table_widgets.append(select_button)

    update_dashboard()
    # ==============================================
# SELECT STUDENT
# ==============================================

def select_student(student):
    global selected_id

    try:
        clear_fields()
        id_entry.configure(state="normal")

        selected_id = student[0]
        id_entry.insert(0, str(student[0]))
        name_entry.insert(0, str(student[1]))
        age_entry.insert(0, str(student[2]))
        department_entry.insert(0, str(student[3]))
        phone_entry.insert(0, str(student[4] or ""))

        # Keep the ID fixed while editing an existing student.
        id_entry.configure(state="disabled")
        print("Selected student:", selected_id)

    except Exception as error:
        try:
            id_entry.configure(state="normal")
        except Exception:
            pass

        messagebox.showerror(
            "Selection Error",
            f"Could not select this student:\n{error}",
            parent=app
        )


# ==============================================
# ADD STUDENT
# ==============================================

def add_student():
    student_id = id_entry.get().strip()
    name = name_entry.get().strip()
    age = age_entry.get().strip()
    department = department_entry.get().strip()
    phone = phone_entry.get().strip()

    if not student_id or not name or not age or not department:
        messagebox.showwarning(
            "Missing Information",
            "Please fill in all required fields.",
            parent=app
        )
        return

    try:
        age = int(age)

        if age <= 0:
            messagebox.showwarning(
                "Invalid Age",
                "Age must be greater than zero.",
                parent=app
            )
            return

        student = (
            student_id,
            name,
            age,
            department,
            phone,
            None
        )

        create_student(student)

        messagebox.showinfo(
            "Success",
            "Student added successfully!",
            parent=app
        )

        clear_fields()
        refresh_table()

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Please enter a valid number for age.",
            parent=app
        )

    except sqlite3.IntegrityError:
        messagebox.showerror(
            "Duplicate ID",
            "This student ID already exists.",
            parent=app
        )

    except sqlite3.Error as error:
        messagebox.showerror(
            "Database Error",
            str(error),
            parent=app
        )


# ==============================================
# UPDATE STUDENT
# ==============================================

def update_student():
    if selected_id is None:
        messagebox.showwarning(
            "No Selection",
            "Please select a student first.",
            parent=app
        )
        return

    name = name_entry.get().strip()
    age = age_entry.get().strip()
    department = department_entry.get().strip()
    phone = phone_entry.get().strip()

    if not name or not age or not department:
        messagebox.showwarning(
            "Missing Information",
            "Please fill in all required fields.",
            parent=app
        )
        return

    try:
        age = int(age)

        if age <= 0:
            messagebox.showwarning(
                "Invalid Age",
                "Age must be greater than zero.",
                parent=app
            )
            return

        student = (
            name,
            age,
            department,
            phone,
            None
        )

        edit_student(selected_id, student)

        messagebox.showinfo(
            "Success",
            "Student updated successfully!",
            parent=app
        )

        clear_fields()
        refresh_table()

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Please enter a valid number for age.",
            parent=app
        )

    except sqlite3.Error as error:
        messagebox.showerror(
            "Database Error",
            str(error),
            parent=app
        )


# ==============================================
# DELETE STUDENT
# ==============================================

def delete_student():
    if selected_id is None:
        messagebox.showwarning(
            "No Selection",
            "Please select a student first.",
            parent=app
        )
        return

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this student?",
        parent=app
    )

    if confirm:
        try:
            remove_student(selected_id)

            messagebox.showinfo(
                "Success",
                "Student deleted successfully!",
                parent=app
            )

            clear_fields()
            refresh_table()

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=app
            )


# ==============================================
# SEARCH STUDENTS
# ==============================================

def search_student():
    keyword = search_entry.get().strip()
    refresh_table(keyword)


def show_all_students():
    search_entry.delete(0, "end")
    refresh_table()


# ==============================================
# EXIT APPLICATION
# ==============================================

def exit_application():
    app.destroy()


# ==============================================
# ==============================================
# SIDEBAR
# ==============================================

sidebar = ctk.CTkFrame(
    app,
    width=200,
    corner_radius=0
)

sidebar.pack(
    side="left",
    fill="y"
)

sidebar.pack_propagate(False)

ctk.CTkLabel(
    sidebar,
    text="STUDENT\nMANAGEMENT",
    font=("Arial", 20, "bold")
).pack(pady=35)

ctk.CTkButton(
    sidebar,
    text="Dashboard",
    command=show_all_students
).pack(padx=20, pady=10)

ctk.CTkButton(
    sidebar,
    text="Logout",
    fg_color="#D97706",
    hover_color="#B45309",
    command=logout
).pack(padx=20, pady=10)

ctk.CTkButton(
    sidebar,
    text="Change Password",
    command=change_password_window
).pack(padx=20, pady=10)

ctk.CTkButton(
    sidebar,
    text="Courses & Results",
    command=course_results_window
).pack(padx=20, pady=10)

ctk.CTkButton(
    sidebar,
    text="Exit",
    fg_color="#C0392B",
    hover_color="#922B21",
    command=exit_application
).pack(
    side="bottom",
    padx=20,
    pady=25
)


# ==============================================
# MAIN CONTENT
# ==============================================

main_frame = ctk.CTkFrame(
    app,
    corner_radius=0
)

main_frame.pack(
    side="right",
    fill="both",
    expand=True,
    padx=15,
    pady=15
)

ctk.CTkLabel(
    main_frame,
    text="Student Management Dashboard",
    font=("Arial", 25, "bold")
).pack(
    anchor="w",
    padx=20,
    pady=12
)


# ==============================================
# DASHBOARD CARDS
# ==============================================

dashboard_frame = ctk.CTkFrame(main_frame)

dashboard_frame.pack(
    fill="x",
    padx=20,
    pady=8
)


# Total Students

total_students_card = ctk.CTkFrame(dashboard_frame)

total_students_card.pack(
    side="left",
    expand=True,
    fill="x",
    padx=10,
    pady=8
)

ctk.CTkLabel(
    total_students_card,
    text="Total Students",
    font=("Arial", 16)
).pack(pady=(12, 3))

total_students_label = ctk.CTkLabel(
    total_students_card,
    text="0",
    font=("Arial", 28, "bold")
)

total_students_label.pack(pady=(3, 12))


# Total Departments

total_departments_card = ctk.CTkFrame(dashboard_frame)

total_departments_card.pack(
    side="left",
    expand=True,
    fill="x",
    padx=10,
    pady=8
)

ctk.CTkLabel(
    total_departments_card,
    text="Total Departments",
    font=("Arial", 16)
).pack(pady=(12, 3))

total_departments_label = ctk.CTkLabel(
    total_departments_card,
    text="0",
    font=("Arial", 28, "bold")
)

total_departments_label.pack(pady=(3, 12))


# Total Courses

total_courses_card = ctk.CTkFrame(dashboard_frame)

total_courses_card.pack(
    side="left",
    expand=True,
    fill="x",
    padx=10,
    pady=8
)

ctk.CTkLabel(
    total_courses_card,
    text="Total Courses",
    font=("Arial", 16)
).pack(pady=(12, 3))

total_courses_label = ctk.CTkLabel(
    total_courses_card,
    text="0",
    font=("Arial", 28, "bold")
)

total_courses_label.pack(pady=(3, 12))


# Average Score

average_score_card = ctk.CTkFrame(dashboard_frame)

average_score_card.pack(
    side="left",
    expand=True,
    fill="x",
    padx=10,
    pady=8
)

ctk.CTkLabel(
    average_score_card,
    text="Average Score",
    font=("Arial", 16)
).pack(pady=(12, 3))

average_score_label = ctk.CTkLabel(
    average_score_card,
    text="0.00%",
    font=("Arial", 28, "bold")
)

average_score_label.pack(pady=(3, 12))


# ==============================================
# STUDENT FORM
# ==============================================

form_frame = ctk.CTkFrame(main_frame)

form_frame.pack(
    fill="x",
    padx=20,
    pady=8
)

ctk.CTkLabel(
    form_frame,
    text="Student Information",
    font=("Arial", 18, "bold")
).pack(pady=8)


# Input fields

input_frame = ctk.CTkFrame(
    form_frame,
    fg_color="transparent"
)

input_frame.pack(
    fill="x",
    padx=12
)

input_frame.grid_columnconfigure(0, weight=1)
input_frame.grid_columnconfigure(1, weight=1)


id_entry = ctk.CTkEntry(
    input_frame,
    placeholder_text="Student ID"
)

id_entry.grid(
    row=0,
    column=0,
    padx=6,
    pady=5,
    sticky="ew"
)


name_entry = ctk.CTkEntry(
    input_frame,
    placeholder_text="Student Name"
)

name_entry.grid(
    row=0,
    column=1,
    padx=6,
    pady=5,
    sticky="ew"
)


age_entry = ctk.CTkEntry(
    input_frame,
    placeholder_text="Age"
)

age_entry.grid(
    row=1,
    column=0,
    padx=6,
    pady=5,
    sticky="ew"
)


department_entry = ctk.CTkEntry(
    input_frame,
    placeholder_text="Department"
)

department_entry.grid(
    row=1,
    column=1,
    padx=6,
    pady=5,
    sticky="ew"
)


phone_entry = ctk.CTkEntry(
    input_frame,
    placeholder_text="Phone Number (Optional)"
)

phone_entry.grid(
    row=2,
    column=0,
    columnspan=2,
    padx=6,
    pady=5,
    sticky="ew"
)


# ==============================================
# STUDENT ACTION BUTTONS
# ==============================================

button_frame = ctk.CTkFrame(
    form_frame,
    fg_color="transparent"
)

button_frame.pack(pady=8)

ctk.CTkButton(
    button_frame,
    text="Add Student",
    command=add_student
).pack(side="left", padx=5)

ctk.CTkButton(
    button_frame,
    text="Update",
    command=update_student
).pack(side="left", padx=5)

ctk.CTkButton(
    button_frame,
    text="Delete",
    fg_color="#C0392B",
    hover_color="#922B21",
    command=delete_student
).pack(side="left", padx=5)

ctk.CTkButton(
    button_frame,
    text="Clear",
    fg_color="gray",
    command=clear_fields
).pack(side="left", padx=5)


# ==============================================
# SEARCH SECTION
# ==============================================

search_frame = ctk.CTkFrame(main_frame)

search_frame.pack(
    fill="x",
    padx=20,
    pady=8
)

search_entry = ctk.CTkEntry(
    search_frame,
    placeholder_text="Search by ID, name or department"
)

search_entry.pack(
    side="left",
    fill="x",
    expand=True,
    padx=10,
    pady=10
)

ctk.CTkButton(
    search_frame,
    text="Search",
    width=90,
    command=search_student
).pack(side="left", padx=5)

ctk.CTkButton(
    search_frame,
    text="Show All",
    width=90,
    command=show_all_students
).pack(side="left", padx=5)

search_entry.bind(
    "<Return>",
    lambda event: search_student()
)


# ==============================================
# STUDENT RECORDS TABLE
# ==============================================

table_frame = ctk.CTkScrollableFrame(
    main_frame,
    label_text="Student Records"
)

table_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=8
)

for column in range(6):
    table_frame.grid_columnconfigure(
        column,
        weight=1
    )


# ==============================================
# START APPLICATION
# ==============================================

try:
    refresh_table()
    create_login_window()

except sqlite3.Error as error:
    messagebox.showerror(
        "Database Error",
        str(error)
    )
    app.destroy()

app.protocol(
    "WM_DELETE_WINDOW",
    exit_application
)

app.mainloop()