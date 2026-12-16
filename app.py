
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Student Marks Analyzer",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Marks Analyzer")
st.write("Student Academic Performance Management System")

FILE = "student_data.csv"

# ---------------- LOAD DATA ----------------

@st.cache_data
def load_data():
    if os.path.exists(FILE):
        return pd.read_csv(FILE)
    return pd.DataFrame(columns=[
        "Student_ID", "Name", "Gender", "Age", "City",
        "Department", "Year", "Attendance_Percentage",
        "Study_Hours_Per_Day", "Assignment_Score",
        "Internal_Marks", "Exam_Marks", "CGPA",
        "Internet_Access", "Extracurricular_Activities",
        "Fees_Status", "Placement_Status", "Performance"
    ])

df = load_data()

# ---------------- SIDEBAR ----------------

st.sidebar.title("Navigation")

choice = st.sidebar.radio(
    "Select Option",
    ["Home", "Add Student", "Student Dashboard", "Class Analysis"]
)

# ---------------- HOME ----------------

if choice == "Home":

    st.subheader("Overall Student Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Students", len(df))

    if len(df) > 0:
        c2.metric("Average CGPA", round(df["CGPA"].mean(), 2))
        c3.metric(
            "Average Attendance",
            str(round(df["Attendance_Percentage"].mean(), 2)) + "%"
        )
    else:
        c2.metric("Average CGPA", "0")
        c3.metric("Average Attendance", "0%")

    st.subheader("Student Records")
    st.dataframe(df, use_container_width=True)

# ---------------- ADD STUDENT ----------------

elif choice == "Add Student":

    st.subheader("Add New Student")

    with st.form("student_form"):

        col1, col2 = st.columns(2)

        with col1:
            sid = st.text_input("Student ID")
            name = st.text_input("Student Name")
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            age = st.number_input("Age", 15, 60, 20)
            city = st.text_input("City")
            department = st.text_input("Department")
            year = st.selectbox("Year", ["1st Year", "2nd Year", "3rd Year", "4th Year"])

        with col2:
            attendance = st.number_input("Attendance (%)", 0.0, 100.0)
            study = st.number_input("Study Hours Per Day", 0.0, 24.0)
            assignment = st.number_input("Assignment Marks", 0.0, 100.0)
            internal = st.number_input("Internal Marks", 0.0, 100.0)
            exam = st.number_input("Exam Marks", 0.0, 100.0)
            cgpa = st.number_input("CGPA", 0.0, 10.0)

            internet = st.selectbox("Internet Access", ["Yes", "No"])
            activities = st.selectbox("Extracurricular Activities", ["Yes", "No"])
            fees = st.selectbox("Fees Status", ["Paid", "Pending"])
            placement = st.selectbox("Placement Status", ["Placed", "Not Placed"])

        submitted = st.form_submit_button("Save Student")

        if submitted:

            if not sid.strip() or not name.strip():
                st.error("Student ID and Name are required.")

            elif sid in df["Student_ID"].astype(str).values:
                st.error("Student ID already exists.")

            else:

                if cgpa >= 8:
                    performance = "Excellent"
                elif cgpa >= 7:
                    performance = "Good"
                elif cgpa >= 5:
                    performance = "Average"
                else:
                    performance = "Needs Improvement"

                new_student = {
                    "Student_ID": sid,
                    "Name": name,
                    "Gender": gender,
                    "Age": age,
                    "City": city,
                    "Department": department,
                    "Year": year,
                    "Attendance_Percentage": attendance,
                    "Study_Hours_Per_Day": study,
                    "Assignment_Score": assignment,
                    "Internal_Marks": internal,
                    "Exam_Marks": exam,
                    "CGPA": cgpa,
                    "Internet_Access": internet,
                    "Extracurricular_Activities": activities,
                    "Fees_Status": fees,
                    "Placement_Status": placement,
                    "Performance": performance
                }

                updated_df = pd.concat(
                    [df, pd.DataFrame([new_student])],
                    ignore_index=True
                )

                updated_df.to_csv(FILE, index=False)

                st.success("Student added successfully!")
                st.cache_data.clear()
                st.rerun()

# ---------------- STUDENT DASHBOARD ----------------

elif choice == "Student Dashboard":

    st.subheader("Individual Student Dashboard")

    if len(df) == 0:
        st.warning("No student records available.")

    else:

        search_name = st.text_input("Enter Student Name or Student ID")

        if search_name:

            result = df[
                (df["Name"].astype(str).str.lower() == search_name.strip().lower()) |
                (df["Student_ID"].astype(str).str.lower() == search_name.strip().lower())
            ]

            if len(result) > 0:

                student = result.iloc[0]

                st.success("Student Record Found!")

                st.subheader(student["Name"])

                a, b, c = st.columns(3)

                a.metric("Student ID", student["Student_ID"])
                b.metric("CGPA", student["CGPA"])
                c.metric("Attendance", str(student["Attendance_Percentage"]) + "%")

                st.divider()

                st.subheader("Personal and Academic Details")

                st.dataframe(
                    result.T.rename(columns={result.index[0]: "Details"}),
                    use_container_width=True
                )

                st.subheader("Marks Analysis")

                marks = pd.Series({
                    "Assignment": student["Assignment_Score"],
                    "Internal": student["Internal_Marks"],
                    "Exam": student["Exam_Marks"]
                })

                fig, ax = plt.subplots(figsize=(8, 4))

                marks.plot(kind="bar", ax=ax)

                ax.set_ylabel("Marks")
                ax.set_title("Student Marks Comparison")
                ax.set_ylim(0, 100)

                st.pyplot(fig)
                plt.close(fig)

                st.subheader("Performance Result")

                st.info("Performance: " + str(student["Performance"]))

            else:
                st.error("Student not found. Check the name or ID.")

# ---------------- CLASS ANALYSIS ----------------

elif choice == "Class Analysis":

    st.subheader("Overall Class Performance Analysis")

    if len(df) > 0:

        col1, col2 = st.columns(2)

        col1.metric("Class Average CGPA", round(df["CGPA"].mean(), 2))

        col2.metric(
            "Average Exam Marks",
            round(df["Exam_Marks"].mean(), 2)
        )

        st.subheader("Top 5 Students")

        top_students = df.nlargest(5, "CGPA")[["Name", "CGPA"]]

        st.dataframe(top_students, use_container_width=True)

        st.subheader("Performance Distribution")

        fig, ax = plt.subplots()

        df["Performance"].value_counts().plot(
            kind="pie",
            autopct="%1.1f%%",
            ax=ax
        )

        ax.set_ylabel("")
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("CGPA Distribution")

        fig, ax = plt.subplots()

        df["CGPA"].plot(kind="hist", bins=10, ax=ax)

        ax.set_xlabel("CGPA")
        ax.set_title("Student CGPA Distribution")

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.warning("No student data available.")
