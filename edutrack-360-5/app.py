import streamlit as st
import pandas as pd
import os
import google.generativeai as genai
from dotenv import load_dotenv
import uuid

# 1. Setup & Config
load_dotenv()
st.set_page_config(page_title="EduTrack 360", page_icon="🎓", layout="wide")

# Configure Gemini
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

# 2. Session State Initialization
if 'students' not in st.session_state:
    st.session_state.students = [
        {
            "id": "101",
            "name": "Alex Johnson",
            "grade": "10th Grade",
            "email": "alex.j@school.edu",
            "attendance": 95,
            "gpa": 3.8,
            "performance": "Excellent",
            "skills": ["Python", "Mathematics", "Public Speaking"],
            "avatar": "https://picsum.photos/seed/alex/200/200",
            "projects": []
        }
    ]

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_role = None
    st.session_state.user_id = None

# 3. Authentication Logic
def login():
    st.title("🔐 EduTrack 360 Login")
    
    with st.container():
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            role = st.selectbox("Login as", ["Student", "Teacher", "Admin"])
            
            if st.button("Login", use_container_width=True):
                # Simple hardcoded auth for demo
                if role == "Admin" and username == "admin" and password == "admin123":
                    st.session_state.logged_in = True
                    st.session_state.user_role = "Admin"
                elif role == "Teacher" and username == "teacher" and password == "teacher123":
                    st.session_state.logged_in = True
                    st.session_state.user_role = "Teacher"
                elif role == "Student" and username == "student" and password == "student123":
                    st.session_state.logged_in = True
                    st.session_state.user_role = "Student"
                    st.session_state.user_id = "101" # Mapping to Alex for demo
                else:
                    st.error("Invalid credentials")

def logout():
    st.session_state.logged_in = False
    st.session_state.user_role = None
    st.session_state.user_id = None
    st.rerun()

# 4. Interfaces
def admin_interface():
    st.title("🛠️ Admin Dashboard")
    st.subheader("Manage Students")
    
    with st.expander("➕ Add New Student ID"):
        new_id = st.text_input("Student ID")
        new_name = st.text_input("Full Name")
        new_grade = st.selectbox("Grade", ["9th Grade", "10th Grade", "11th Grade", "12th Grade"])
        if st.button("Register Student"):
            if new_id and new_name:
                new_student = {
                    "id": new_id,
                    "name": new_name,
                    "grade": new_grade,
                    "email": f"{new_name.lower().replace(' ', '.')}@school.edu",
                    "attendance": 0,
                    "gpa": 0.0,
                    "performance": "Average",
                    "skills": [],
                    "avatar": f"https://picsum.photos/seed/{new_id}/200/200",
                    "projects": []
                }
                st.session_state.students.append(new_student)
                st.success(f"Student {new_name} (ID: {new_id}) added successfully!")
            else:
                st.warning("Please provide both ID and Name.")

    st.subheader("Current Students")
    st.table(pd.DataFrame(st.session_state.students)[["id", "name", "grade", "email"]])

def teacher_interface():
    st.title("👨‍🏫 Teacher Dashboard")
    
    # Student Selection
    search = st.sidebar.text_input("🔍 Search Students")
    filtered_students = [s for s in st.session_state.students if search.lower() in s['name'].lower()]
    
    if not filtered_students:
        st.warning("No students found.")
        return

    selected_student_name = st.sidebar.selectbox("Select Student", [s['name'] for s in filtered_students])
    student = next(s for s in st.session_state.students if s['name'] == selected_student_name)
    
    display_student_profile(student, can_edit=True)

def student_interface():
    st.title("🎓 My Portfolio")
    student = next(s for s in st.session_state.students if s['id'] == st.session_state.user_id)
    display_student_profile(student, can_edit=False)

def display_student_profile(student, can_edit=False):
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Profile Header
        h1, h2 = st.columns([1, 4])
        with h1:
            st.image(student['avatar'], width=120)
        with h2:
            st.header(student['name'])
            st.write(f"ID: {student['id']} | {student['grade']}")
            st.write(f"Email: {student['email']}")
        
        st.markdown("---")
        # Stats
        s1, s2, s3 = st.columns(3)
        s1.metric("GPA", student['gpa'])
        s2.metric("Attendance", f"{student['attendance']}%")
        s3.metric("Projects", len(student['projects']))
        
        if can_edit:
            st.subheader("Update Performance")
            new_gpa = st.slider("GPA", 0.0, 4.0, float(student['gpa']))
            new_att = st.slider("Attendance %", 0, 100, int(student['attendance']))
            if st.button("Save Changes"):
                student['gpa'] = new_gpa
                student['attendance'] = new_att
                st.success("Data updated!")

    with col2:
        st.subheader("AI Assistant")
        if st.button("✨ Generate Summary"):
            if api_key:
                with st.spinner("Analyzing..."):
                    model = genai.GenerativeModel('gemini-1.5-flash')
                    res = model.generate_content(f"Summarize student {student['name']} with GPA {student['gpa']}.")
                    st.markdown(res.text)
            else:
                st.error("API Key missing")
        
        st.markdown("---")
        st.subheader("Advisor Chat")
        chat_input = st.chat_input("Ask about performance...")
        if chat_input:
            st.write(f"You: {chat_input}")
            st.write("AI: Thinking...") # Simplified for demo

# 5. Main App Routing
if not st.session_state.logged_in:
    login()
else:
    st.sidebar.success(f"Logged in as {st.session_state.user_role}")
    if st.sidebar.button("Logout"):
        logout()
    
    if st.session_state.user_role == "Admin":
        admin_interface()
    elif st.session_state.user_role == "Teacher":
        teacher_interface()
    elif st.session_state.user_role == "Student":
        student_interface()
