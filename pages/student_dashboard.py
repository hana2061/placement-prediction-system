import streamlit as st
import db
import ml_model
import pandas as pd

def get_latest_student_data():
    """Syncs the student data in session state with the database."""
    if st.session_state.username:
        st.session_state.student_data = db.get_student(st.session_state.username)

def show_dashboard():
    # Make sure details are fresh
    get_latest_student_data()
    student = st.session_state.student_data
    
    if not student:
        st.warning("No student profile details found. Please contact the administrator.")
        return
        
    st.markdown(f"<h2 style='margin-bottom: 0px;'>Student Dashboard</h2>", unsafe_allow_html=True)
    st.markdown(f"<p style='color: #64748b; font-size: 14px;'>{student['name']} • Roll No: {student['roll_no']}</p>", unsafe_allow_html=True)
    st.write("---")
    
    # Retrieve prediction history to show latest probability
    history = db.get_prediction_history(student['roll_no'])
    latest_prob_str = "N/A"
    latest_prob_val = None
    if history:
        latest_prob_val = history[0]['placement_probability']
        latest_prob_str = f"{int(latest_prob_val * 100)}%"

    # 4 Horizontal Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-title">Placement Probability</div>
            <div class="metric-value">{latest_prob_str}</div>
            <div class="metric-subtitle">Based on latest prediction</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-title">CGPA</div>
            <div class="metric-value">{student['cgpa']:.2f}</div>
            <div class="metric-subtitle">Current CGPA</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-title">Aptitude Score</div>
            <div class="metric-value">{student['aptitude_score']}/100</div>
            <div class="metric-subtitle">Mock Assessment Score</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-title">Programming Skill</div>
            <div class="metric-value">{student['programming_skill']:.1f}/5.0</div>
            <div class="metric-subtitle">Technical Competency</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("<br>", unsafe_allow_html=True)
    
    # 2 columns for Latest Prediction & Profile Summary
    left_col, right_col = st.columns(2)
    with left_col:
        st.markdown('<div class="custom-card" style="height: 100%;">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Latest Prediction</div>', unsafe_allow_html=True)
        
        if latest_prob_val is not None:
            percentage = int(latest_prob_val * 100)
            
            # Determine placement readiness class label
            if percentage >= 75:
                readiness = "Strong placement readiness"
                status_color = "#16a34a" # Green
                status_text = "Likely to be Placed"
            elif percentage >= 50:
                readiness = "Moderate placement readiness"
                status_color = "#eab308" # Yellow
                status_text = "Likely to be Placed"
            else:
                readiness = "Needs improvement"
                status_color = "#dc2626" # Red
                status_text = "Unlikely to be Placed"
                
            st.markdown(f"""
            <div style="margin-top: 16px;">
                <h1 style="font-size: 54px; margin: 0; color: {status_color}; font-weight: 800;">{percentage}%</h1>
                <p style="font-size: 18px; font-weight: 700; color: {status_color}; margin-top: 8px; margin-bottom: 4px;">{status_text}</p>
                <p style="color: #64748b; font-size: 14px;">{readiness}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="padding: 20px 0; color: #64748b;">
                No prediction history found. Go to the <b>Placement Prediction</b> page to generate a prediction.
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with right_col:
        st.markdown('<div class="custom-card" style="height: 100%;">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Profile Summary</div>', unsafe_allow_html=True)
        
        # Display student profile details
        st.markdown(f"""
        <table style="width: 100%; border-collapse: collapse; margin-top: 8px;">
            <tr style="border-bottom: 1px solid #f1f5f9;">
                <td style="padding: 8px 0; color: #64748b; font-weight: 500;">Certifications</td>
                <td style="padding: 8px 0; text-align: right; font-weight: 600; color: #1e293b;">{student['certifications']}</td>
            </tr>
            <tr style="border-bottom: 1px solid #f1f5f9;">
                <td style="padding: 8px 0; color: #64748b; font-weight: 500;">Internships</td>
                <td style="padding: 8px 0; text-align: right; font-weight: 600; color: #1e293b;">{student['internships']}</td>
            </tr>
            <tr style="border-bottom: 1px solid #f1f5f9;">
                <td style="padding: 8px 0; color: #64748b; font-weight: 500;">Projects</td>
                <td style="padding: 8px 0; text-align: right; font-weight: 600; color: #1e293b;">{student['projects']}</td>
            </tr>
            <tr style="border-bottom: 1px solid #f1f5f9;">
                <td style="padding: 8px 0; color: #64748b; font-weight: 500;">SSC Marks (10th)</td>
                <td style="padding: 8px 0; text-align: right; font-weight: 600; color: #1e293b;">{student['ssc_marks']:.1f}%</td>
            </tr>
            <tr style="border-bottom: 1px solid #f1f5f9;">
                <td style="padding: 8px 0; color: #64748b; font-weight: 500;">HSC Marks (12th)</td>
                <td style="padding: 8px 0; text-align: right; font-weight: 600; color: #1e293b;">{student['hsc_marks']:.1f}%</td>
            </tr>
        </table>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

def show_profile():
    get_latest_student_data()
    student = st.session_state.student_data
    
    if not student:
        st.warning("No student profile details found.")
        return
        
    st.markdown("<h2>My Profile</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 14px;'>View your profile and academic information stored in the system.</p>", unsafe_allow_html=True)
    st.write("---")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title" style="border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; margin-bottom: 16px;">Academic Information</div>', unsafe_allow_html=True)
        st.write(f"**Full Name:** {student['name']}")
        st.write(f"**Roll Number:** {student['roll_no']}")
        st.write(f"**User ID:** {student['user_id']}")
        st.write(f"**CGPA:** {student['cgpa']:.2f}")
        st.write(f"**10th Percentage (SSC):** {student['ssc_marks']:.1f}%")
        st.write(f"**12th Percentage (HSC):** {student['hsc_marks']:.1f}%")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col2:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title" style="border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; margin-bottom: 16px;">Skills / Other Information</div>', unsafe_allow_html=True)
        st.write(f"**Internships Done:** {student['internships']}")
        st.write(f"**Projects Completed:** {student['projects']}")
        st.write(f"**Certifications Earned:** {student['certifications']}")
        st.write(f"**Aptitude Test Score:** {student['aptitude_score']} / 100")
        st.write(f"**Programming Skill Rating:** {student['programming_skill']:.1f} / 5.0")
        st.markdown('</div>', unsafe_allow_html=True)

def show_predict():
    get_latest_student_data()
    student = st.session_state.student_data
    
    if not student:
        st.warning("No student profile details found.")
        return
        
    st.markdown("<h2>Placement Prediction</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 14px;'>Enter or review the features used by the ML model to generate your placement prediction.</p>", unsafe_allow_html=True)
    st.write("---")
    
    # We will wrap the inputs inside a form so users can update their profile features
    with st.form("prediction_form"):
        st.markdown("<h4 style='color: #1e3a8a; margin-bottom: 12px;'>Academic Information</h4>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            cgpa = st.number_input("CGPA", min_value=0.0, max_value=10.0, value=float(student['cgpa']), step=0.01)
        with c2:
            ssc_marks = st.number_input("10th Percentage (SSC)", min_value=0.0, max_value=100.0, value=float(student['ssc_marks']), step=0.1)
        with c3:
            hsc_marks = st.number_input("12th Percentage (HSC)", min_value=0.0, max_value=100.0, value=float(student['hsc_marks']), step=0.1)
            
        st.markdown("<h4 style='color: #1e3a8a; margin-top: 16px; margin-bottom: 12px;'>Skills & Experience</h4>", unsafe_allow_html=True)
        s1, s2, s3 = st.columns(3)
        with s1:
            aptitude_score = st.number_input("Aptitude Test Score (0-100)", min_value=0, max_value=100, value=int(student['aptitude_score']), step=1)
        with s2:
            programming_skill = st.number_input("Programming Skill Rating (1.0 - 5.0)", min_value=1.0, max_value=5.0, value=float(student['programming_skill']), step=0.1)
        with s3:
            certifications = st.number_input("Certifications Count", min_value=0, max_value=20, value=int(student['certifications']), step=1)
            
        s4, s5 = st.columns(2)
        with s4:
            internships = st.number_input("Internships Done", min_value=0, max_value=10, value=int(student['internships']), step=1)
        with s5:
            projects = st.number_input("Projects Completed", min_value=0, max_value=10, value=int(student['projects']), step=1)
            
        st.write("<br>", unsafe_allow_html=True)
        submit_btn = st.form_submit_button("Generate Placement Prediction", type="primary", use_container_width=True)
        
    if submit_btn:
        # 1. Update features in SQLite database first
        success, msg = db.update_student_features(
            student['user_id'], cgpa, internships, projects, certifications,
            aptitude_score, programming_skill, ssc_marks, hsc_marks
        )
        
        if success:
            # Re-fetch updated details
            get_latest_student_data()
            updated_student = st.session_state.student_data
            
            # 2. Run prediction using the pre-loaded ML model
            if st.session_state.model:
                try:
                    prob, pred = ml_model.predict_placement(st.session_state.model, updated_student)
                    
                    # 3. Store result in SQLite database
                    db_saved = db.add_prediction(updated_student['roll_no'], prob)
                    
                    # 4. Display result in a structured container
                    st.write("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
                    
                    percentage = int(prob * 100)
                    if percentage >= 75:
                        status_color = "#16a34a" # Green
                        status_text = "Likely to be Placed"
                        readiness = "Strong placement readiness"
                    elif percentage >= 50:
                        status_color = "#eab308" # Yellow
                        status_text = "Likely to be Placed"
                        readiness = "Moderate placement readiness"
                    else:
                        status_color = "#dc2626" # Red
                        status_text = "Unlikely to be Placed"
                        readiness = "Needs improvement"
                        
                    st.markdown(f"""
                    <div style="text-align: center; padding: 12px 0;">
                        <h4 style="color: #64748b; margin-bottom: 8px;">Placement Probability</h4>
                        <h1 style="font-size: 64px; color: {status_color}; margin: 0; font-weight: 800;">{percentage}%</h1>
                        <h3 style="color: {status_color}; margin-top: 12px; margin-bottom: 4px; font-weight: 700;">Prediction: {status_text}</h3>
                        <p style="color: #64748b; font-size: 14px;">{readiness}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                    st.success("Placement prediction computed and stored successfully!")
                except Exception as ex:
                    st.error(f"Error executing prediction: {ex}")
            else:
                st.error("Error: ML model is not loaded. Please contact the administrator.")
        else:
            st.error(f"Failed to update profile: {msg}")

def show_history():
    get_latest_student_data()
    student = st.session_state.student_data
    
    if not student:
        st.warning("No student profile details found.")
        return
        
    st.markdown("<h2>Prediction History</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 14px;'>Track how your predicted placement probability changes over time.</p>", unsafe_allow_html=True)
    st.write("---")
    
    history = db.get_prediction_history(student['roll_no'])
    
    if not history:
        st.info("No prediction history available yet. Generate a prediction first!")
        return
        
    # Render line chart trend
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Probability Trend</div>', unsafe_allow_html=True)
    
    # Sort history chronological for line chart plotting
    df_hist = pd.DataFrame(history)
    df_hist['probability_pct'] = df_hist['placement_probability'] * 100
    df_plot = df_hist.iloc[::-1].copy() # Oldest to newest
    
    # Display line chart
    st.line_chart(df_plot.set_index('predicted_at')['probability_pct'])
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Render table list
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Recent Predictions</div>', unsafe_allow_html=True)
    
    # Format table for presentation
    records = []
    for row in history:
        prob_pct = int(row['placement_probability'] * 100)
        
        if prob_pct >= 75:
            status = "Strong"
            readiness = "Likely to be Placed"
        elif prob_pct >= 50:
            status = "Good"
            readiness = "Likely to be Placed"
        else:
            status = "Needs Work"
            readiness = "Unlikely to be Placed"
            
        records.append({
            "Date & Time": row['predicted_at'],
            "Probability": f"{prob_pct}%",
            "Readiness": status,
            "Result": readiness
        })
        
    st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)
