import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3

# Q2: DATA EXPLORATION AND VISUALIZATION 

st.title("ESE - 2647213")
st.header("Student Performance Dashboard")

# Read dataset
df = pd.read_csv("StudentPerformanceFactors.csv")

st.subheader("1. Overall Student Statistics")

col1, col2, col3 = st.columns(3)
col1.metric("Average Exam Score", round(df["Exam_Score"].mean(), 2))
col2.metric("Average Attendance", round(df["Attendance"].mean(), 2))
col3.metric("Average Study Hours", round(df["Hours_Studied"].mean(), 2))

# Filters
st.sidebar.header("Student Filters")

gender = st.sidebar.multiselect(
    "Gender", df["Gender"].dropna().unique(),
    default=list(df["Gender"].dropna().unique())
)
parent = st.sidebar.multiselect(
    "Parental Involvement", df["Parental_Involvement"].dropna().unique(),
    default=list(df["Parental_Involvement"].dropna().unique())
)
resources = st.sidebar.multiselect(
    "Access to Resources", df["Access_to_Resources"].dropna().unique(),
    default=list(df["Access_to_Resources"].dropna().unique())
)
motivation = st.sidebar.multiselect(
    "Motivation Level", df["Motivation_Level"].dropna().unique(),
    default=list(df["Motivation_Level"].dropna().unique())
)

# Apply filters
filtered = df[
    (df["Gender"].isin(gender)) &
    (df["Parental_Involvement"].isin(parent)) &
    (df["Access_to_Resources"].isin(resources)) &
    (df["Motivation_Level"].isin(motivation))
].copy()

st.write("Number of Filtered Students:", len(filtered))
st.subheader("Filtered Student Records")
st.dataframe(filtered)

# Bar chart
st.subheader("2. Average Exam Score Based on Gender")
gender_score = filtered.groupby("Gender")["Exam_Score"].mean()
fig, ax = plt.subplots()
ax.bar(gender_score.index, gender_score.values)
ax.set_xlabel("Gender")
ax.set_ylabel("Average Exam Score")
st.pyplot(fig)
plt.close(fig)

# Pie chart
st.subheader("3. Student Performance Categories")
filtered["Performance"] = pd.cut(
    filtered["Exam_Score"],
    bins=[0, 40, 60, 80, 100],
    labels=["Low", "Average", "Good", "Excellent"],
    include_lowest=True
)
performance = filtered["Performance"].value_counts()

if len(performance) > 0:
    fig, ax = plt.subplots()
    ax.pie(performance, labels=performance.index, autopct="%1.1f%%")
    st.pyplot(fig)
    plt.close(fig)
else:
    st.write("No data available for the selected filters.")

# Histogram
st.subheader("4. Distribution of Exam Scores")
fig, ax = plt.subplots()
ax.hist(filtered["Exam_Score"], bins=10, edgecolor="black")
ax.set_xlabel("Exam Score")
ax.set_ylabel("Number of Students")
st.pyplot(fig)
plt.close(fig)

# Scatter plot
st.subheader("5. Study Hours vs Exam Scores")
fig, ax = plt.subplots()
ax.scatter(filtered["Hours_Studied"], filtered["Exam_Score"])
ax.set_xlabel("Hours Studied")
ax.set_ylabel("Exam Score")
st.pyplot(fig)
plt.close(fig)

# Comparison table
st.subheader("6. Average Exam Score by Parental Involvement")
comparison = filtered.groupby("Parental_Involvement")["Exam_Score"].mean().reset_index()
st.dataframe(comparison)

# Download filtered records
st.subheader("7. Download Filtered Records")
csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download CSV",
    data=csv,
    file_name="filtered_students.csv",
    mime="text/csv"
)


# Q3: DATABASE PROGRAMMING AND GUI

st.header("Student Database Management")

# 1. Connection
con = sqlite3.connect("student_performance.db")
cur = con.cursor()

# Create table 
cur.execute("""
CREATE TABLE IF NOT EXISTS student (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    gender TEXT,
    exam_score REAL,
    attendance REAL,
    hours_studied REAL,
    parental_involvement TEXT,
    access_to_resources TEXT,
    motivation_level TEXT
)
""")
con.commit()

# Import CSV records into database
st.subheader("1. Import CSV Data")

if st.button("Import Student Data"):
    cur.execute("DELETE FROM student")
    for i, row in df.iterrows():
        cur.execute("""
            INSERT INTO student
            (name, gender, exam_score, attendance, hours_studied,
             parental_involvement, access_to_resources, motivation_level)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "Student " + str(i + 1),
            row["Gender"],
            row["Exam_Score"],
            row["Attendance"],
            row["Hours_Studied"],
            row["Parental_Involvement"],
            row["Access_to_Resources"],
            row["Motivation_Level"]
        ))
    con.commit()
    st.success("Student records imported successfully!")

# Display records
st.subheader("2. View Student Records")
records = pd.read_sql_query("SELECT * FROM student", con)
st.dataframe(records)

# Search by ID
st.subheader("3. Search Student by ID")
search_id = st.number_input("Enter Student ID", min_value=1, step=1, key="search_id")

if st.button("Search Student"):
    result = pd.read_sql_query(
        "SELECT * FROM student WHERE id = ?",
        con, params=(search_id,)
    )
    st.dataframe(result)
    if result.empty:
        st.warning("Student ID not found.")

# Add student
st.subheader("4. Add Student")
name = st.text_input("Student Name", key="add_name")
new_gender = st.selectbox("Gender", ["Male", "Female"], key="add_gender")
new_score = st.number_input("Exam Score", min_value=0.0, max_value=100.0, key="add_score")
new_attendance = st.number_input("Attendance", min_value=0.0, max_value=100.0, key="add_attendance")
new_hours = st.number_input("Hours Studied", min_value=0.0, key="add_hours")
new_parent = st.selectbox("Parental Involvement", ["Low", "Medium", "High"], key="add_parent")
new_resources = st.selectbox("Access to Resources", ["Low", "Medium", "High"], key="add_resources")
new_motivation = st.selectbox("Motivation Level", ["Low", "Medium", "High"], key="add_motivation")

if st.button("Add Student"):
    cur.execute("""
        INSERT INTO student
        (name, gender, exam_score, attendance, hours_studied,
         parental_involvement, access_to_resources, motivation_level)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, new_gender, new_score, new_attendance, new_hours,
          new_parent, new_resources, new_motivation))
    con.commit()
    st.success("Student added successfully!")

# Update student
st.subheader("5. Update Student Exam Score")
update_id = st.number_input("Student ID to Update", min_value=1, step=1, key="update_id")
updated_score = st.number_input("New Exam Score", min_value=0.0, max_value=100.0, key="updated_score")

if st.button("Update Student"):
    cur.execute(
        "UPDATE student SET exam_score = ? WHERE id = ?",
        (updated_score, update_id)
    )
    con.commit()
    if cur.rowcount > 0:
        st.success("Student updated successfully!")
    else:
        st.warning("Student ID not found.")

# Delete student
st.subheader("6. Delete Student")
delete_id = st.number_input("Student ID to Delete", min_value=1, step=1, key="delete_id")

if st.button("Delete Student"):
    cur.execute("DELETE FROM student WHERE id = ?", (delete_id,))
    con.commit()
    if cur.rowcount > 0:
        st.success("Student deleted successfully!")
    else:
        st.warning("Student ID not found.")

con.close()
