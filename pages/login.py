import streamlit as st
import db

def show():
    # Vertical spacer
    st.write("<br><br>", unsafe_allow_html=True)
    
    # Centered layout using columns
    left_spacer, center_col, right_spacer = st.columns([1, 1.5, 1])
    
    with center_col:
        # Wrap everything in a card div
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        
        st.markdown("<h2 style='margin-bottom: 4px; font-weight: 700; color: #1e293b;'>Welcome back</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color: #64748b; font-size: 14px; margin-bottom: 24px;'>Sign in to continue to your placement dashboard.</p>", unsafe_allow_html=True)
        
        # User ID / Email input
        username = st.text_input("User ID / Email", placeholder="e.g. hana.abbasi")
        
        # Password input
        password = st.text_input("Password", type="password", placeholder="••••••••••••")
        
        # Role text indicator
        st.markdown("<p style='font-size: 13px; color: #475569; font-weight: 500; margin-top: 12px; margin-bottom: 16px;'>Role: Student / Administrator</p>", unsafe_allow_html=True)
        
        # Login Button
        if st.button("Login", use_container_width=True, type="primary"):
            if not username.strip() or not password:
                st.error("Error: Please enter both User ID and Password.")
            else:
                user_id = username.strip()
                role = db.verify_login(user_id, password)
                if role:
                    st.session_state.logged_in = True
                    st.session_state.username = user_id
                    st.session_state.role = role
                    if role == "student":
                        st.session_state.student_data = db.get_student(user_id)
                    st.success("Login successful! Loading dashboard...")
                    st.rerun()
                else:
                    st.error("Error: Invalid credentials. Please try again.")
                    
        st.markdown('</div>', unsafe_allow_html=True)
