# Mental Health Questionnaire Model Integration for Streamlit
import joblib
import pandas as pd
import numpy as np
import streamlit as st
from sklearn.preprocessing import LabelEncoder
import os

class QuestionnairePredictor:
    def __init__(self):
        """Initialize the predictor by loading model components"""
        try:
            # Load model components
            self.model = joblib.load("models/mental_health_random_forest_model.pkl")
            self.scaler = joblib.load("models/scaler.pkl") 
            self.categorical_imputer = joblib.load("models/categorical_imputer.pkl")
            self.model_info = joblib.load("models/model_info.pkl")
            
        except Exception as e:
            st.error(f"❌ Error loading questionnaire model: {e}")
            st.error("Please ensure the Random Forest model file is in the models/ directory")
            raise e
    
    def preprocess_questionnaire_responses(self, responses):
        """Preprocess questionnaire responses to match model training format"""
        df = pd.DataFrame([responses])
        
        # Fill missing columns with defaults
        default_values = {
            'Age': 30, 'Income': 50000, 'Number of Children': 0,
            'Gender': 'Male', 'Marital Status': 'Single', 'Education Level': 'Bachelor',
            'Employment Status': 'Employed', 'Urban/Rural': 'Urban',
            'Family History of Schizophrenia': 'No', 'Family History of Depression': 'No',
            'History of Substance Abuse': 'No', 'History of Mental Illness': 'No',
            'Social Isolation Level': 'Low', 'Sleep Patterns': 'Normal',
            'Smoking Status': 'Never', 'Physical Activity Level': 'Moderate',
            'Dietary Habits': 'Average', 'Substance Use': 'None',
            'Chronic Medical Conditions': 'None', 'Alcohol Consumption': 'None'
        }
        
        for col, default_val in default_values.items():
            if col not in df.columns:
                df[col] = default_val
        
        # Handle missing values for categorical columns
        categorical_cols_with_nan = ['Substance Use', 'Chronic Medical Conditions', 'Alcohol Consumption']
        existing_cols = [col for col in categorical_cols_with_nan if col in df.columns]
        if existing_cols:
            df[existing_cols] = self.categorical_imputer.transform(df[existing_cols])
        
        # One-Hot Encoding for categorical columns
        categorical_cols = ['Gender', 'Marital Status', 'Employment Status', 'Urban/Rural',
                           'Family History of Schizophrenia', 'Family History of Depression', 
                           'History of Substance Abuse', 'History of Mental Illness', 'Substance Use',
                           'Chronic Medical Conditions', 'Alcohol Consumption']
        
        existing_categorical = [col for col in categorical_cols if col in df.columns]
        if existing_categorical:
            df = pd.get_dummies(df, columns=existing_categorical, drop_first=True)
        
        # Label Encoding for ordinal columns
        ordinal_cols = ['Education Level', 'Social Isolation Level', 'Sleep Patterns',
                       'Smoking Status', 'Physical Activity Level', 'Dietary Habits']
        
        le = LabelEncoder()
        for col in ordinal_cols:
            if col in df.columns:
                df[col] = le.fit_transform(df[col])
        
        # Scale numerical features
        numerical_cols = ['Age', 'Income', 'Number of Children']
        existing_numerical = [col for col in numerical_cols if col in df.columns]
        if existing_numerical:
            df[existing_numerical] = self.scaler.transform(df[existing_numerical])
        
        # Align columns with training data
        training_columns = self.model_info['feature_columns']
        for col in training_columns:
            if col not in df.columns:
                df[col] = 0
        
        df = df.reindex(columns=training_columns, fill_value=0)
        return df
    
    def predict(self, responses):
        """Make prediction based on questionnaire responses"""
        try:
            processed_data = self.preprocess_questionnaire_responses(responses)
            prediction = self.model.predict(processed_data)[0]
            probabilities = self.model.predict_proba(processed_data)[0]
            
            classes = self.model_info['target_classes']
            prob_dict = {classes[i]: float(probabilities[i]) for i in range(len(classes))}
            confidence = float(np.max(probabilities))
            
            return {
                'condition': prediction,
                'confidence': confidence,
                'all_probabilities': prob_dict,
                'model_accuracy': self.model_info['model_accuracy']
            }
        except Exception as e:
            st.error(f"❌ Error making prediction: {e}")
            return None

def get_condition_explanation(condition):
    """Return detailed explanation for each predicted condition"""
    explanations = {
        'None': {
            'title': '✅ Low Risk Assessment',
            'description': 'Based on your responses, our AI model indicates a low risk for the assessed mental health conditions.',
            'color': 'success',
            'recommendations': [
                '🎯 Continue maintaining your current healthy lifestyle habits',
                '🤝 Stay connected with friends and family for emotional support',
                '💪 Keep up regular exercise and maintain good sleep hygiene',
                '🔄 Consider periodic mental health check-ins as part of wellness routine'
            ]
        },
        'Depression': {
            'title': '🌧️ Depression Risk Indicated',
            'description': 'Your responses suggest factors that may be associated with depression risk. This is an assessment tool and not a diagnosis.',
            'color': 'warning',
            'recommendations': [
                '👨‍⚕️ Consider speaking with a mental health professional for proper evaluation',
                '💬 Reach out to trusted friends, family members, or support groups',
                '🏃‍♀️ Focus on regular physical exercise, which can help improve mood',
                '😴 Prioritize consistent sleep schedule and good sleep hygiene',
                '📞 Contact mental health helplines if you need immediate support'
            ]
        },
        'Schizophrenia': {
            'title': '🧠 Schizophrenia Risk Factors Identified',
            'description': 'Your responses indicate some factors associated with schizophrenia risk. Professional evaluation is important.',
            'color': 'info',
            'recommendations': [
                '🏥 Consult with a mental health professional or psychiatrist promptly',
                '👪 Discuss your family history and concerns with healthcare providers',
                '📋 Maintain regular medical check-ups and health monitoring',
                '🚨 Seek immediate professional help if experiencing concerning symptoms'
            ]
        },
        'Both': {
            'title': '⚠️ Multiple Risk Factors Detected',
            'description': 'Your responses suggest risk factors for multiple mental health conditions. Professional assessment is strongly recommended.',
            'color': 'error',
            'recommendations': [
                '🏥 Seek comprehensive mental health evaluation from qualified professionals',
                '📋 Consider getting a complete mental health screening and assessment',
                '🤝 Maintain strong connections with family, friends, and support networks',
                '📅 Schedule regular follow-up appointments with healthcare providers'
            ]
        }
    }
    return explanations.get(condition, explanations['None'])

@st.cache_resource
def get_predictor():
    """Cached function to load the predictor once"""
    return QuestionnairePredictor()