import streamlit as st
import db
import ml_model
import pandas as pd

def show_dashboard():
    st.markdown("<h2>Admin Dashboard</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 14px;'>System summary overview and high-level prediction statistics.</p>", unsafe_allow_html=True)
    st.write("---")
    
    # Query details
    students = db.get_all_students()
    total_students = len(students)
    
    students_with_pred = 0
    placed_count = 0
    
    for s in students:
        history = db.get_prediction_history(s['roll_no'])
        if history:
            students_with_pred += 1
            latest_prob = history[0]['placement_probability']
            if latest_prob >= 0.5:
                placed_count += 1
                
    placement_pct_str = "N/A"
    if students_with_pred > 0:
        placement_pct = (placed_count / students_with_pred) * 100
        placement_pct_str = f"{placement_pct:.1f}%"
        
    # Dashboard Cards
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-title">Total Students</div>
            <div class="metric-value">{total_students}</div>
            <div class="metric-subtitle">Registered student records</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-title">Students with Predictions</div>
            <div class="metric-value">{students_with_pred}</div>
            <div class="metric-subtitle">Students having history entries</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-title">Predicted Placement %</div>
            <div class="metric-value">{placement_pct_str}</div>
            <div class="metric-subtitle">Overall predicted placement rate</div>
        </div>
        """, unsafe_allow_html=True)

def show_management():
    st.markdown("<h2>Student Management</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 14px;'>Create new student profiles, view records directory, and delete student accounts.</p>", unsafe_allow_html=True)
    st.write("---")
    
    left_col, right_col = st.columns([2, 1])
    
    with left_col:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Create Student Account</div>', unsafe_allow_html=True)
        
        with st.form("create_student_form", clear_on_submit=True):
            st.markdown("<h5 style='color: #1e3a8a; margin-bottom: 12px;'>Account Details</h5>", unsafe_allow_html=True)
            ac1, ac2, ac3 = st.columns(3)
            with ac1:
                name = st.text_input("Student Name", placeholder="e.g. Hana Abbasi")
            with ac2:
                roll_no = st.text_input("Roll Number", placeholder="e.g. AIML-2024-001")
            with ac3:
                user_id = st.text_input("User ID / Username", placeholder="e.g. hana.abbasi")
                
            password = st.text_input("Password", type="password", placeholder="Login password")
            
            st.markdown("<h5 style='color: #1e3a8a; margin-top: 16px; margin-bottom: 12px;'>Academic Performance</h5>", unsafe_allow_html=True)
            ad1, ad2, ad3 = st.columns(3)
            with ad1:
                cgpa = st.number_input("CGPA", min_value=0.0, max_value=10.0, value=7.5, step=0.1)
            with ad2:
                ssc_marks = st.number_input("10th Percentage (SSC Marks)", min_value=0.0, max_value=100.0, value=70.0, step=0.1)
            with ad3:
                hsc_marks = st.number_input("12th Percentage (HSC Marks)", min_value=0.0, max_value=100.0, value=70.0, step=0.1)
                
            st.markdown("<h5 style='color: #1e3a8a; margin-top: 16px; margin-bottom: 12px;'>Skills & Certifications</h5>", unsafe_allow_html=True)
            se1, se2, se3 = st.columns(3)
            with se1:
                aptitude_score = st.number_input("Aptitude Score (0-100)", min_value=0, max_value=100, value=75, step=1)
            with se2:
                programming_skill = st.number_input("Programming Rating (1.0 - 5.0)", min_value=1.0, max_value=5.0, value=4.0, step=0.1)
            with se3:
                certifications = st.number_input("Certifications", min_value=0, max_value=10, value=1, step=1)
                
            se4, se5 = st.columns(2)
            with se4:
                internships = st.number_input("Internships Done", min_value=0, max_value=10, value=0, step=1)
            with se5:
                projects = st.number_input("Projects Completed", min_value=0, max_value=10, value=1, step=1)
                
            st.write("<br>", unsafe_allow_html=True)
            submit_btn = st.form_submit_button("Create Account", type="primary", use_container_width=True)
            
        if submit_btn:
            if not name.strip() or not roll_no.strip() or not user_id.strip() or not password:
                st.error("Error: All text fields (Name, Roll Number, User ID, Password) are required.")
            else:
                success, msg = db.create_student(
                    roll_no.strip(), user_id.strip(), password, name.strip(),
                    cgpa, internships, projects, certifications,
                    aptitude_score, programming_skill, ssc_marks, hsc_marks
                )
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with right_col:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Delete Student Account</div>', unsafe_allow_html=True)
        
        students = db.get_all_students()
        if not students:
            st.info("No registered students found.")
        else:
            student_options = {f"{s['name']} ({s['roll_no']})": s['user_id'] for s in students}
            selected_student_label = st.selectbox("Select Student to Delete", options=list(student_options.keys()))
            selected_user_id = student_options[selected_student_label]
            
            st.warning("Warning: Deleting this student will also delete their login details and prediction history.")
            if st.button("Delete Student", type="primary", use_container_width=True):
                success, msg = db.delete_student(selected_user_id)
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
        st.markdown('</div>', unsafe_allow_html=True)
        
    # Student records directory table
    st.write("<br>", unsafe_allow_html=True)
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Student Records</div>', unsafe_allow_html=True)
    
    students_data = db.get_all_students()
    if not students_data:
        st.info("No student records found in database.")
    else:
        df_display = pd.DataFrame(students_data)
        df_display = df_display.rename(columns={
            "roll_no": "Roll Number",
            "user_id": "User ID",
            "name": "Name",
            "cgpa": "CGPA",
            "ssc_marks": "10th %",
            "hsc_marks": "12th %",
            "aptitude_score": "Aptitude Score",
            "programming_skill": "Prog Rating",
            "internships": "Internships",
            "projects": "Projects",
            "certifications": "Certifications"
        })
        if "id" in df_display.columns:
            df_display = df_display.drop(columns=["id"])
            
        st.dataframe(df_display, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

def show_batch():
    st.markdown("<h2>Batch Prediction</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 14px;'>Run placement predictions for all student records in the system simultaneously.</p>", unsafe_allow_html=True)
    st.write("---")
    
    students = db.get_all_students()
    total_students = len(students)
    
    st.write(f"**Total Student Records:** {total_students}")
    
    if total_students == 0:
        st.info("No student records found. Create student accounts first under Student Management.")
        return
        
    if st.button("Run Batch Prediction", type="primary", use_container_width=True):
        if not st.session_state.model:
            st.error("Error: Machine learning model is not loaded.")
            return
            
        placed_count = 0
        results = []
        
        # Show progress
        progress_bar = st.progress(0.0)
        
        for index, student in enumerate(students):
            try:
                # Predict probability
                prob, pred = ml_model.predict_placement(st.session_state.model, student)
                
                # Save results to prediction_history table
                db.add_prediction(student['roll_no'], prob)
                
                if prob >= 0.5:
                    placed_count += 1
                    
                results.append({
                    "Roll Number": student['roll_no'],
                    "Name": student['name'],
                    "CGPA": student['cgpa'],
                    "Aptitude Score": student['aptitude_score'],
                    "Programming Rating": student['programming_skill'],
                    "Placement Probability": f"{int(prob * 100)}%",
                    "Prediction": "Likely to be Placed" if prob >= 0.5 else "Unlikely to be Placed"
                })
            except Exception as e:
                st.error(f"Error predicting for {student['name']} ({student['roll_no']}): {e}")
                
            progress_bar.progress((index + 1) / total_students)
            
        # Placement percentage
        placement_pct = (placed_count / total_students) * 100
        
        st.write("<br>", unsafe_allow_html=True)
        
        # Display overall percentage card
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="text-align: center; padding: 12px 0;">
            <div class="metric-title" style="font-size: 14px;">Overall Predicted Placement Percentage</div>
            <div class="metric-value" style="font-size: 54px; color: #16a34a; font-weight: 800; margin-top: 8px;">{placement_pct:.1f}%</div>
            <div style="color: #64748b; font-size: 14px; margin-top: 8px;">
                {placed_count} out of {total_students} students predicted as placed
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Display results table
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Batch Prediction Results</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(results), use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.success("Batch prediction execution and storage completed successfully!")
