from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os
import json
import tempfile
from resume_scorer import calculate_resume_quality_score, is_supported_file_type

app = Flask(__name__)
CORS(app)

# Configuration for file uploads
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global variables for ML model and data
model = None
vectorizer = None
label_encoders = {}
scaler = None
internship_data = None

def load_and_preprocess_data():
    """Load and preprocess the internship data"""
    global internship_data, label_encoders, vectorizer, scaler
    
    # Load the dataset
    internship_data = pd.read_csv('data/internships_dataset.csv')
    
    # Initialize label encoders
    categorical_columns = ['sector', 'location', 'education_level']
    for col in categorical_columns:
        le = LabelEncoder()
        internship_data[f'{col}_encoded'] = le.fit_transform(internship_data[col])
        label_encoders[col] = le
    
    # Create skill vectors using TF-IDF
    # First, preprocess skills by replacing | with space
    processed_skills = internship_data['required_skills'].str.replace('|', ' ')
    vectorizer = TfidfVectorizer(lowercase=True, max_features=1000)
    skill_vectors = vectorizer.fit_transform(processed_skills)
    
    # Create feature matrix for training
    feature_columns = ['sector_encoded', 'location_encoded', 'education_level_encoded', 'duration_months', 'stipend']
    numeric_features = internship_data[feature_columns].values
    
    # Combine numeric features with skill vectors
    from scipy.sparse import hstack
    combined_features = hstack([numeric_features, skill_vectors])
    
    # Scale numeric features
    scaler = StandardScaler()
    internship_data['scaled_features'] = list(scaler.fit_transform(numeric_features))
    
    return combined_features

def train_recommendation_model():
    """Train the recommendation model"""
    global model
    
    # Load and preprocess data
    features = load_and_preprocess_data()
    
    # Create dummy target variable (in real scenario, this would be user preferences)
    # For now, we'll use sector as a proxy for what users might prefer
    target = internship_data['sector_encoded'].values
    
    # Train Random Forest model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(features, target, test_size=0.2, random_state=42)
    model.fit(X_train, y_train)
    
    print("Model trained successfully!")
    return model

def get_user_preferences_vector(education, skills, sector_preference, location_preference):
    """Convert user preferences to feature vector"""
    # Encode categorical variables
    try:
        education_encoded = label_encoders['education_level'].transform([education])[0]
    except:
        education_encoded = 0  # Default value for unknown education
    
    try:
        sector_encoded = label_encoders['sector'].transform([sector_preference])[0]
    except:
        sector_encoded = 0  # Default value for unknown sector
    
    try:
        location_encoded = label_encoders['location'].transform([location_preference])[0]
    except:
        location_encoded = 0  # Default value for unknown location
    
    # Create skill vector
    user_skills = ' '.join(skills) if isinstance(skills, list) else skills
    try:
        skill_vector = vectorizer.transform([user_skills])
    except:
        skill_vector = vectorizer.transform([''])
    
    # Create numeric feature vector (using average values for duration and stipend)
    avg_duration = internship_data['duration_months'].mean()
    avg_stipend = internship_data['stipend'].mean()
    
    numeric_features = np.array([[sector_encoded, location_encoded, education_encoded, avg_duration, avg_stipend]])
    
    # Combine features
    from scipy.sparse import hstack
    combined_vector = hstack([numeric_features, skill_vector])
    
    return combined_vector, skill_vector

def calculate_similarity_scores(user_vector, user_skills_vector, user_prefs):
    """Calculate similarity scores between user preferences and internships"""
    scores = []
    
    for idx, row in internship_data.iterrows():
        score = 0
        
        # Skill similarity (most important factor)
        internship_skills = row['required_skills'].replace('|', ' ')
        internship_skill_vector = vectorizer.transform([internship_skills])
        skill_similarity = cosine_similarity(user_skills_vector, internship_skill_vector)[0][0]
        score += skill_similarity * 0.4
        
        # Location preference
        if row['location'].lower() == user_prefs.get('location', '').lower():
            score += 0.25
        
        # Sector preference
        if row['sector'].lower() == user_prefs.get('sector_interest', '').lower():
            score += 0.2
        
        # Education level match
        if row['education_level'].lower() == user_prefs.get('education', '').lower():
            score += 0.1
        
        # Stipend bonus (higher stipend gets slight preference)
        normalized_stipend = row['stipend'] / internship_data['stipend'].max()
        score += normalized_stipend * 0.05
        
        scores.append((idx, score))
    
    # Sort by score and return top recommendations
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[:5]

def calculate_similarity_scores_enhanced(user_vector, user_skills_vector, user_prefs):
    """Enhanced similarity calculation with resume quality score integration"""
    scores = []
    is_resume_based = user_prefs.get('data_source') == 'resume'
    resume_quality_score = user_prefs.get('resume_quality_score', 0) / 100.0  # Normalize to 0-1
    
    for idx, row in internship_data.iterrows():
        score = 0
        
        # Skill similarity
        internship_skills = row['required_skills'].replace('|', ' ')
        internship_skill_vector = vectorizer.transform([internship_skills])
        skill_similarity = cosine_similarity(user_skills_vector, internship_skill_vector)[0][0]
        
        if is_resume_based:
            # Adjust skill weight based on resume quality
            base_skill_weight = 0.35
            skill_weight = base_skill_weight + (resume_quality_score * 0.15)  # Up to 0.5 total
            score += skill_similarity * skill_weight
        else:
            score += skill_similarity * 0.4
        
        # Location preference
        location_weight = 0.18 if is_resume_based else 0.25
        if row['location'].lower() == user_prefs.get('location', '').lower():
            score += location_weight
        
        # Sector preference
        sector_weight = 0.18 if is_resume_based else 0.2
        if row['sector'].lower() == user_prefs.get('sector_interest', '').lower():
            score += sector_weight
        
        # Education level match
        education_weight = 0.12 if is_resume_based else 0.1
        if row['education_level'].lower() == user_prefs.get('education', '').lower():
            score += education_weight
        
        # Stipend bonus
        normalized_stipend = row['stipend'] / internship_data['stipend'].max()
        stipend_weight = 0.05
        score += normalized_stipend * stipend_weight
        
        # Resume quality bonus (only for resume-based recommendations)
        if is_resume_based and resume_quality_score > 0:
            # High-quality resumes get a bonus that improves match scores across the board
            quality_bonus = resume_quality_score * 0.12  # Up to 12% bonus for excellent resumes
            score += quality_bonus
            
            # Additional bonus for exact skill matches (quality-weighted)
            user_skills = user_prefs.get('skills', [])
            internship_skills_list = row['required_skills'].split('|')
            exact_matches = len(set([s.lower().strip() for s in user_skills]) & 
                               set([s.lower().strip() for s in internship_skills_list]))
            
            if exact_matches > 0:
                # Bonus scales with both matches and resume quality
                match_bonus = min(exact_matches * 0.03 * (1 + resume_quality_score), 0.08)
                score += match_bonus
        
        scores.append((idx, score))
    
    # Sort by score and return top recommendations
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[:5]

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/test-upload')
def test_upload():
    """Serve the test upload page for debugging"""
    with open('test_upload.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/debug')
def debug_upload():
    """Serve the debug upload page"""
    with open('debug_upload.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/api/recommend', methods=['POST'])
def recommend():
    """API endpoint for getting internship recommendations"""
    try:
        data = request.json
        
        # Extract user preferences
        education = data.get('education', 'Bachelor')
        skills = data.get('skills', [])
        sector_interest = data.get('sector_interest', 'Technology')
        location = data.get('location', 'Mumbai')
        
        # Check if resume quality score is provided
        resume_quality_score = data.get('resume_quality_score', 0)
        has_resume = resume_quality_score > 0
        
        user_prefs = {
            'education': education,
            'skills': skills,
            'sector_interest': sector_interest,
            'location': location,
            'resume_quality_score': resume_quality_score
        }
        
        if has_resume:
            user_prefs['data_source'] = 'resume'
        
        # Get user vector and calculate recommendations
        user_vector, user_skills_vector = get_user_preferences_vector(education, skills, sector_interest, location)
        
        # Use enhanced calculation if resume is provided, otherwise use standard
        if has_resume:
            top_recommendations = calculate_similarity_scores_enhanced(user_vector, user_skills_vector, user_prefs)
        else:
            top_recommendations = calculate_similarity_scores(user_vector, user_skills_vector, user_prefs)
        
        # Format recommendations
        recommendations = []
        for idx, score in top_recommendations:
            row = internship_data.iloc[idx]
            recommendation = {
                'company': row['company'],
                'position': row['position'],
                'sector': row['sector'],
                'location': row['location'],
                'required_skills': row['required_skills'].split('|'),
                'education_level': row['education_level'],
                'duration_months': int(row['duration_months']),
                'stipend': int(row['stipend']),
                'description': row['description'],
                'application_deadline': row['application_deadline'],
                'match_score': round(score * 100, 1)
            }
            recommendations.append(recommendation)
        
        response_data = {
            'success': True,
            'recommendations': recommendations,
            'user_preferences': user_prefs
        }
        
        # Add resume quality info if provided
        if has_resume:
            response_data['resume_info'] = {
                'quality_score': resume_quality_score,
                'quality_level': get_quality_level(resume_quality_score),
                'boost_applied': True
            }
        
        return jsonify(response_data)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def get_quality_level(score):
    """Get quality level based on score"""
    if score >= 85:
        return "Excellent"
    elif score >= 75:
        return "Good"
    elif score >= 60:
        return "Fair"
    else:
        return "Needs Improvement"

@app.route('/api/skills')
def get_skills():
    """API endpoint to get all available skills"""
    try:
        all_skills = set()
        for skills_str in internship_data['required_skills']:
            skills = skills_str.split('|')
            all_skills.update([skill.strip() for skill in skills])
        
        return jsonify({
            'success': True,
            'skills': sorted(list(all_skills))
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/sectors')
def get_sectors():
    """API endpoint to get all available sectors"""
    try:
        sectors = internship_data['sector'].unique().tolist()
        return jsonify({
            'success': True,
            'sectors': sorted(sectors)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/locations')
def get_locations():
    """API endpoint to get all available locations"""
    try:
        locations = internship_data['location'].unique().tolist()
        return jsonify({
            'success': True,
            'locations': sorted(locations)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/score-resume', methods=['POST', 'OPTIONS'])
def score_resume():
    """API endpoint to score uploaded resume quality"""
    # Handle OPTIONS request for CORS preflight
    if request.method == 'OPTIONS':
        response = jsonify({'status': 'OK'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', '*')
        response.headers.add('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        return response
    
    try:
        print(f"[DEBUG] Resume scoring request received")
        print(f"[DEBUG] Request method: {request.method}")
        print(f"[DEBUG] Request files: {list(request.files.keys())}")
        print(f"[DEBUG] Request headers: {dict(request.headers)}")
        
        # Check if file is present in request
        if 'resume' not in request.files:
            print(f"[DEBUG] No resume file in request")
            return jsonify({
                'success': False,
                'error': 'No resume file provided'
            }), 400
        
        file = request.files['resume']
        print(f"[DEBUG] File received: {file.filename}, size: {file.content_length}")
        
        # Check if file was selected
        if file.filename == '':
            print(f"[DEBUG] Empty filename")
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Check file type
        if not is_supported_file_type(file.filename):
            return jsonify({
                'success': False,
                'error': 'Unsupported file type. Please upload PDF, DOC, or DOCX files.'
            }), 400
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        print(f"[DEBUG] Saving file to: {file_path}")
        file.save(file_path)
        
        print(f"[DEBUG] File saved, size on disk: {os.path.getsize(file_path) if os.path.exists(file_path) else 'File not found'}")
        
        try:
            # Score the resume
            print(f"[DEBUG] Starting resume scoring for file: {filename}")
            print(f"[DEBUG] File path: {file_path}")
            print(f"[DEBUG] File exists: {os.path.exists(file_path)}")
            
            score_data = calculate_resume_quality_score(file_path, filename)
            print(f"[DEBUG] Scoring completed: {score_data.get('success', False)}")
            
            if not score_data.get('success', False):
                print(f"[DEBUG] Scoring failed: {score_data.get('error', 'Unknown error')}")
            else:
                print(f"[DEBUG] Score: {score_data.get('score', 0)}% ({score_data.get('quality_level', 'Unknown')})")
            
            # Clean up temporary file
            os.remove(file_path)
            
            if not score_data.get('success', False):
                return jsonify({
                    'success': False,
                    'error': score_data.get('error', 'Unknown error occurred')
                }), 500
            
            response = jsonify(score_data)
            response.headers.add('Access-Control-Allow-Origin', '*')
            return response
            
        except Exception as e:
            # Clean up file in case of error
            if os.path.exists(file_path):
                os.remove(file_path)
            raise e
            
    except Exception as e:
        response = jsonify({
            'success': False,
            'error': f'Failed to process resume: {str(e)}'
        })
        response.headers.add('Access-Control-Allow-Origin', '*')
        return response, 500


if __name__ == '__main__':
    # Initialize the model on startup
    print("Loading data and training model...")
    train_recommendation_model()
    
    print("Application ready!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
