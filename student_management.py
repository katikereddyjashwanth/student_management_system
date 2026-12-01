
import streamlit as st
import sqlite3
import pandas as pd

# Database connection
conn = sqlite3.connect("students.db", check_same_thread=False)
cursor = conn.cursor()

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    course TEXT,
    email TEXT
)
""")
conn.commit()

st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Management System")
st.write("Manage student records easily.")

# Sidebar menu
menu = st.sidebar.selectbox(
    "Select Option",
    ["Dashboard", "Add Student", "View Students",
     "Search Student", "Update Student", "Delete Student"]
)

# Dashboard
if menu == "Dashboard":
    st.header("Dashboard")

    cursor.execute("SELECT COUNT(*) FROM students")
    total = cursor.fetchone()[0]

    col1, col2 = st.columns(2)
    col1.metric("Total Students", total)
    col2.metric("Database", "Connected")

    st.success("Student Management System is ready!")

# Add Student
elif menu == "Add Student":
    st.header("➕ Add New Student")

    with st.form("add_form"):
        name = st.text_input("Student Name")
        age = st.number_input("Age", min_value=1, max_value=100, value=18)
        course = st.selectbox(
            "Course",
            ["MCA", "BCA", "BSc", "BCom", "BTech", "Other"]
        )
        email = st.text_input("Email Address")

        submit = st.form_submit_button("Add Student")

        if submit:
            if name.strip():
                cursor.execute(
                    "INSERT INTO students (name, age, course, email) VALUES (?, ?, ?, ?)",
                    (name.strip(), age, course, email.strip())
                )
                conn.commit()
                st.success("Student added successfully!")
            else:
                st.error("Please enter student name.")

# View Students
elif menu == "View Students":
    st.header("📋 All Students")

    df = pd.read_sql_query("SELECT * FROM students", conn)

    if not df.empty:
        st.dataframe(df, use_container_width=True)
        st.download_button(
            "Download Student Data",
            df.to_csv(index=False),
            "students.csv",
            "text/csv"
        )
    else:
        st.info("No students found.")

# Search Student
elif menu == "Search Student":
    st.header("🔍 Search Student")

    keyword = st.text_input("Enter student name")

    if keyword:
        df = pd.read_sql_query(
            "SELECT * FROM students WHERE name LIKE ?",
            conn,
            params=(f"%{keyword}%",)
        )

        if not df.empty:
            st.dataframe(df, use_container_width=True)
        else:
            st.warning("No matching students found.")

# Update Student
elif menu == "Update Student":
    st.header("✏️ Update Student")

    cursor.execute("SELECT id, name FROM students")
    students = cursor.fetchall()

    if students:
        selected = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x[0]} - {x[1]}"
        )

        student_id = selected[0]

        cursor.execute(
            "SELECT name, age, course, email FROM students WHERE id=?",
            (student_id,)
        )
        old = cursor.fetchone()

        with st.form("update_form"):
            name = st.text_input("Name", value=old[0])
            age = st.number_input(
                "Age", min_value=1, max_value=100, value=old[1]
            )
            course = st.selectbox(
                "Course",
                ["MCA", "BCA", "BSc", "BCom", "BTech", "Other"],
                index=["MCA", "BCA", "BSc", "BCom", "BTech", "Other"].index(old[2])
            )
            email = st.text_input("Email", value=old[3])

            if st.form_submit_button("Update Student"):
                if name.strip():
                    cursor.execute("""
                        UPDATE students
                        SET name=?, age=?, course=?, email=?
                        WHERE id=?
                    """, (name.strip(), age, course, email.strip(), student_id))
                    conn.commit()
                    st.success("Student updated successfully!")
                else:
                    st.error("Name cannot be empty.")
    else:
        st.info("No students available to update.")

# Delete Student
elif menu == "Delete Student":
    st.header("🗑️ Delete Student")

    cursor.execute("SELECT id, name FROM students")
    students = cursor.fetchall()

    if students:
        selected = st.selectbox(
            "Select Student to Delete",
            students,
            format_func=lambda x: f"{x[0]} - {x[1]}"
        )

        st.warning("This action cannot be undone.")

        if st.button("Delete Student"):
            cursor.execute(
                "DELETE FROM students WHERE id=?",
                (selected[0],)
            )
            conn.commit()
            st.success("Student deleted successfully!")
            st.rerun()
    else:
        st.info("No students available.")

conn.close()
