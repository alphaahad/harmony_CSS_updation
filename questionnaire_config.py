# Mental Health Questionnaire Configuration for Streamlit
import streamlit as st

# Questionnaire sections based on our Random Forest model
QUESTIONNAIRE_SECTIONS = {
    "personal_info": {
        "title": "👤 Personal Information",
        "questions": {
            "Age": {"question": "What is your age?", "type": "number", "min_value": 18, "max_value": 100},
            "Gender": {"question": "What is your gender?", "type": "selectbox", "options": ["Male", "Female", "Other"]},
            "Marital Status": {"question": "What is your marital status?", "type": "selectbox", "options": ["Single", "Married", "Divorced", "Widowed", "Separated"]},
            "Education Level": {"question": "What is your highest level of education?", "type": "selectbox", "options": ["High School", "Bachelor", "Master", "PhD", "Other"]},
            "Employment Status": {"question": "What is your current employment status?", "type": "selectbox", "options": ["Employed", "Unemployed", "Student", "Retired", "Self-employed"]},
            "Income": {"question": "What is your approximate annual income (in USD)?", "type": "number", "min_value": 0, "max_value": 500000},
            "Number of Children": {"question": "How many children do you have?", "type": "number", "min_value": 0, "max_value": 20}
        }
    },
    "living_environment": {
        "title": "🏠 Living Situation & Environment",
        "questions": {
            "Urban/Rural": {"question": "Do you live in an urban or rural area?", "type": "selectbox", "options": ["Urban", "Rural"]},
            "Social Isolation Level": {"question": "How would you rate your level of social isolation?", "type": "selectbox", "options": ["Low", "Moderate", "High"]}
        }
    },
    "family_history": {
        "title": "🧬 Family History",
        "questions": {
            "Family History of Schizophrenia": {"question": "Is there a family history of schizophrenia?", "type": "selectbox", "options": ["Yes", "No", "Unknown"]},
            "Family History of Depression": {"question": "Is there a family history of depression?", "type": "selectbox", "options": ["Yes", "No", "Unknown"]}
        }
    },
    "medical_history": {
        "title": "🏥 Personal Medical History",
        "questions": {
            "History of Mental Illness": {"question": "Have you ever been diagnosed with a mental health condition?", "type": "selectbox", "options": ["Yes", "No"]},
            "History of Substance Abuse": {"question": "Do you have a history of substance abuse?", "type": "selectbox", "options": ["Yes", "No"]},
            "Chronic Medical Conditions": {"question": "Do you have any chronic medical conditions?", "type": "selectbox", "options": ["None", "Diabetes", "Heart Disease", "Multiple", "Other"]}
        }
    },
    "lifestyle": {
        "title": "🌟 Lifestyle & Habits",
        "questions": {
            "Sleep Patterns": {"question": "How would you describe your sleep patterns?", "type": "selectbox", "options": ["Normal", "Poor", "Excellent", "Irregular"]},
            "Smoking Status": {"question": "What is your smoking status?", "type": "selectbox", "options": ["Never", "Former", "Current"]},
            "Physical Activity Level": {"question": "How would you rate your physical activity level?", "type": "selectbox", "options": ["Low", "Moderate", "High"]},
            "Dietary Habits": {"question": "How would you describe your dietary habits?", "type": "selectbox", "options": ["Poor", "Average", "Healthy", "Excellent"]},
            "Substance Use": {"question": "Do you use recreational substances?", "type": "selectbox", "options": ["None", "Occasional", "Regular", "Heavy"]},
            "Alcohol Consumption": {"question": "How would you describe your alcohol consumption?", "type": "selectbox", "options": ["None", "Light", "Moderate", "Heavy"]}
        }
    }
}

def render_question(section_key, question_key, question_config):
    """Render a single question using appropriate Streamlit widget"""
    state_key = f"assessment_{section_key}_{question_key}"
    current_value = st.session_state.get(state_key, None)
    
    if question_config["type"] == "number":
        value = st.number_input(
            question_config["question"],
            min_value=question_config.get("min_value", 0),
            max_value=question_config.get("max_value", 100),
            value=current_value if current_value is not None else question_config.get("min_value", 0),
            key=state_key
        )
    elif question_config["type"] == "selectbox":
        options = [""] + question_config["options"]
        default_index = 0
        if current_value and current_value in question_config["options"]:
            default_index = options.index(current_value)
        
        value = st.selectbox(question_config["question"], options, index=default_index, key=state_key)
        if value == "":
            value = None
    
    return value

def get_progress_percentage():
    """Calculate completion percentage"""
    total_questions = sum(len(section["questions"]) for section in QUESTIONNAIRE_SECTIONS.values())
    completed_questions = sum(1 for section_key, section in QUESTIONNAIRE_SECTIONS.items() 
                             for question_key in section["questions"].keys() 
                             if st.session_state.get(f"assessment_{section_key}_{question_key}") not in [None, "", 0])
    return (completed_questions / total_questions * 100) if total_questions > 0 else 0

def get_all_responses():
    """Get all questionnaire responses from session state"""
    responses = {}
    for section_key, section in QUESTIONNAIRE_SECTIONS.items():
        for question_key in section["questions"].keys():
            state_key = f"assessment_{section_key}_{question_key}"
            value = st.session_state.get(state_key)
            if value is not None and value != "":
                responses[question_key] = value
    return responses

def validate_required_fields():
    """Check if all required fields are completed"""
    missing_fields = []
    for section_key, section in QUESTIONNAIRE_SECTIONS.items():
        for question_key in section["questions"].keys():
            state_key = f"assessment_{section_key}_{question_key}"
            value = st.session_state.get(state_key)
            if value is None or value == "":
                missing_fields.append(question_key)
    return missing_fields

def clear_assessment_session():
    """Clear all assessment data from session state"""
    keys_to_remove = [key for key in st.session_state.keys() if key.startswith("assessment_")]
    for key in keys_to_remove:
        del st.session_state[key]
    
    if "assessment_step" in st.session_state:
        del st.session_state["assessment_step"]
    if "assessment_result" in st.session_state:
        del st.session_state["assessment_result"]