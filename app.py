import streamlit as st
import db
import ml_model

# Page configuration
st.set_page_config(
    page_title="Placement Prediction System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
db.create_tables()
db.create_admin()

# Initialize session state variables
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = None
if "role" not in st.session_state:
    st.session_state.role = None
if "student_data" not in st.session_state:
    st.session_state.student_data = None
if "model" not in st.session_state:
    st.session_state.model = ml_model.load_model()

# Inject custom CSS styling for high-fidelity alignment with requirements
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background-color: #f8f9fa;
    }
    
    /* Navigation Sidebar Style */
    [data-testid="stSidebar"] {
        background-color: #111827 !important; /* Dark Slate Navy */
    }
    [data-testid="stSidebar"] * {
        color: #f1f5f9 !important;
    }
    [data-testid="stSidebarNav"] {
        padding-top: 2rem;
    }
    
    /* Navigation Group Headers styling */
    [data-testid="stSidebarNav"] div[dir="ltr"] {
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 12px !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
        padding-left: 16px !important;
        margin-top: 12px !important;
        margin-bottom: 6px !important;
    }
    
    /* Selection highlights in sidebar */
    [data-testid="stSidebarNav"] li a {
        background-color: transparent !important;
        border-radius: 8px !important;
        padding: 8px 16px !important;
        font-weight: 500 !important;
    }
    [data-testid="stSidebarNav"] li a[aria-current="page"] {
        background-color: #3b82f6 !important; /* Blue/purple primary accent */
        color: #ffffff !important;
    }
    
    /* White Card styling */
    .custom-card {
        background-color: #ffffff;
        padding: 24px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        margin-bottom: 20px;
    }
    
    /* Information Metrics inside Cards */
    .metric-container {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 2px rgba(0,0,0,0.02);
        display: flex;
        flex-direction: column;
        justify-content: center;
        height: 100%;
    }
    .metric-title {
        font-size: 13px;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        margin-bottom: 8px;
    }
    .metric-value {
        font-size: 32px;
        font-weight: 700;
        color: #1e293b; /* Deep Navy Blue */
    }
    .metric-subtitle {
        font-size: 13px;
        color: #64748b;
        margin-top: 4px;
    }
    /* Fix text/number input styling globally - dark background, light text */
    div[data-baseweb="input"] input,
    div[data-baseweb="select"] div,
    input[type="number"] {
        background-color: #0f172a !important;
        color: #ffffff !important;
        caret-color: #ffffff !important;
    }
    div[data-baseweb="input"] input::placeholder {
        color: #94a3b8 !important;
        opacity: 1 !important;
    }
    div[data-baseweb="input"] {
        background-color: #0f172a !important;
        border-radius: 8px;
    }
    div[data-baseweb="input"] svg {
        fill: #94a3b8 !important;
    }
</style>
""", unsafe_allow_html=True)

# Define callback functions for pages
def login_view():
    import pages.login
    pages.login.show()

def student_dashboard_view():
    import pages.student_dashboard
    pages.student_dashboard.show_dashboard()

def student_profile_view():
    import pages.student_dashboard
    pages.student_dashboard.show_profile()

def student_predict_view():
    import pages.student_dashboard
    pages.student_dashboard.show_predict()

def student_history_view():
    import pages.student_dashboard
    pages.student_dashboard.show_history()

def admin_dashboard_view():
    import pages.admin_dashboard
    pages.admin_dashboard.show_dashboard()

def admin_mgmt_view():
    import pages.admin_dashboard
    pages.admin_dashboard.show_management()

def admin_batch_view():
    import pages.admin_dashboard
    pages.admin_dashboard.show_batch()

def logout_action():
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.role = None
    st.session_state.student_data = None
    st.success("Logged out successfully.")
    st.rerun()

# Build dynamic navigation based on login status and role
if not st.session_state.logged_in:
    pages = [
        st.Page(login_view, title="Login", icon=":material/login:")
    ]
elif st.session_state.role == "student":
    pages = {
        "PREDICT": [
            st.Page(student_dashboard_view, title="Dashboard", icon=":material/dashboard:"),
            st.Page(student_profile_view, title="My Profile", icon=":material/person:"),
            st.Page(student_predict_view, title="Placement Prediction", icon=":material/online_prediction:"),
            st.Page(student_history_view, title="Prediction History", icon=":material/history:")
        ],
        "LOGOUT": [
            st.Page(logout_action, title="Logout", icon=":material/logout:")
        ]
    }
elif st.session_state.role == "admin":
    pages = {
        "ADMIN": [
            st.Page(admin_dashboard_view, title="Dashboard", icon=":material/dashboard:"),
            st.Page(admin_mgmt_view, title="Student Management", icon=":material/group:"),
            st.Page(admin_batch_view, title="Batch Prediction", icon=":material/batch_prediction:")
        ],
        "LOGOUT": [
            st.Page(logout_action, title="Logout", icon=":material/logout:")
        ]
    }

# Run navigation
pg = st.navigation(pages)
pg.run()
