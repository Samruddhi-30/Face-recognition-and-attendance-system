import streamlit as st
import subprocess
from database import init_database, get_attendance_records

st.set_page_config("Face Recognition & Attendance",page_icon="📸",layout="centered")

init_database()

st.title("Face Recognition & Attendance System")

st.header("Register New User")
name_input = st.text_input("Enter your name:")

if st.button("Start Registration", type="primary"):
    if not name_input:
        st.error("Please enter a name first!")
    else:
        with st.spinner("Opening registration window..."):
            result = subprocess.run(["python", "face_registration.py"], 
                                  input=name_input, 
                                  capture_output=True, 
                                  text=True)
            if result.stdout:
                st.text(result.stdout)
            if result.stderr:
                st.error(result.stderr)
        st.success("Registration completed!")

st.header("Mark Attendance")

if st.button("Mark Attendance", type="primary"):
    with st.spinner("Opening attendance window..."):
        result = subprocess.run(["python", "face_recognition_practice.py"], 
                              capture_output=True, 
                              text=True)
        if result.stdout:
            st.text(result.stdout)
        if result.stderr:
            st.error(result.stderr)
    st.success("Attendance marking completed!")

st.header("📊 Attendance Records")
    
records = get_attendance_records()

if len(records) == 0:
    st.info("No attendance records found.")
else:
    st.write(f"Total Records: {len(records)}")
    st.markdown("---")
    
    for name, date, punch_in, punch_out in records:
        with st.expander(f"{name} - {date}"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Punch In:** {punch_in if punch_in else 'N/A'}")
            with col2:
                st.write(f"**Punch Out:** {punch_out if punch_out else 'N/A'}")