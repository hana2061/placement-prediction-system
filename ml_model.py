import pickle
import pandas as pd
import streamlit as st

@st.cache_resource
def load_model():
    """Loads the pre-trained Logistic Regression model from file and caches it."""
    model_path = "model.pkl"
    try:
        with open(model_path, "rb") as f:
            model = pickle.load(f)
        
        # Patch compatibility between scikit-learn version 1.8.0 (pickled) and 1.5.2 (local)
        if not hasattr(model, 'multi_class'):
            model.multi_class = 'deprecated'
            
        return model
    except Exception as e:
        st.error(f"Failed to load ML model: {e}")
        return None

def predict_placement(model, student_record):
    """
    Takes the loaded model and a dictionary of student features.
    Builds the feature vector in the exact training order, runs prediction,
    and returns (probability, status).
    """
    if model is None:
        raise ValueError("ML model is not loaded.")
        
    # Map dictionary values to correct training feature names and order
    feature_names = [
        'StudentID', 
        'CGPA', 
        'Internships', 
        'Projects', 
        'Certifications', 
        'AptitudeTestScore', 
        'programingSkillsRating', 
        'SSC_Marks', 
        'HSC_Marks'
    ]
    
    # Construct the input data row in the exact order:
    # StudentID, CGPA, Internships, Projects, Certifications, AptitudeTestScore, programingSkillsRating, SSC_Marks, HSC_Marks
    row = [
        int(student_record.get('id', 1)),                    # StudentID (defaults to 1 if not saved yet)
        float(student_record.get('cgpa', 0.0)),              # CGPA
        int(student_record.get('internships', 0)),           # Internships
        int(student_record.get('projects', 0)),              # Projects
        int(student_record.get('certifications', 0)),        # Certifications
        int(student_record.get('aptitude_score', 0)),        # AptitudeTestScore
        float(student_record.get('programming_skill', 0.0)),    # programingSkillsRating
        float(student_record.get('ssc_marks', 0.0)),         # SSC_Marks (10th marks)
        float(student_record.get('hsc_marks', 0.0))          # HSC_Marks (12th marks)
    ]
    
    # Create pandas DataFrame with columns matching the training features
    df = pd.DataFrame([row], columns=feature_names)
    
    # Predict probability of placement (class 1)
    probabilities = model.predict_proba(df)[0]
    placement_probability = float(probabilities[1])
    
    # Predict binary status (0 or 1)
    status = int(model.predict(df)[0])
    
    return placement_probability, status
