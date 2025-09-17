# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Development Commands

### Setup and Installation
```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the Flask application
python app.py
```

### Testing and Development
```bash
# Test setup and dependencies
python test_setup.py

# Run the application in debug mode (default in app.py)
python app.py

# Access the application
# http://localhost:5000
```

### Resume Parsing Setup
```bash
# Install additional dependencies for resume parsing
pip install -r requirements.txt

# Download spaCy English model (required for NLP)
python -m spacy download en_core_web_sm

# Validate setup
python test_setup.py
```

### API Testing
```bash
# Test recommendation endpoint
curl -X POST http://localhost:5000/api/recommend \
  -H "Content-Type: application/json" \
  -d '{"education":"Bachelor","skills":["Python","JavaScript"],"sector_interest":"Technology","location":"Mumbai"}'

# Test data endpoints
curl http://localhost:5000/api/skills
curl http://localhost:5000/api/sectors  
curl http://localhost:5000/api/locations
```

## Architecture Overview

### Core ML Pipeline
The recommendation system uses a multi-stage approach combining:
- **Random Forest Classifier**: Primary ML model for pattern recognition
- **TF-IDF Vectorization**: Skill matching using text similarity
- **Weighted Scoring System**: Combines multiple factors with configurable weights:
  - Skill matching (40%) - Primary factor using cosine similarity
  - Location preference (25%) - Exact match bonus
  - Sector interest (20%) - Exact match bonus  
  - Education level (10%) - Exact match bonus
  - Stipend consideration (5%) - Normalized stipend score

### Data Flow
1. **Input Processing**: User preferences → feature vectors (categorical encoding + skill vectorization)
2. **Similarity Calculation**: User profile compared against all internships using hybrid approach
3. **Ranking**: Top 5 recommendations sorted by composite similarity score
4. **Response**: Formatted recommendations with match percentages

### Model Training Strategy
- Uses dummy target variable (sector encoding) for Random Forest training
- Combines numeric features with TF-IDF skill vectors using sparse matrix operations
- StandardScaler applied to numeric features for consistent scaling
- Model retrains on every application startup (no persistence)

## Key Components

### Flask Application (`app.py`)
- **Global ML Objects**: model, vectorizer, label_encoders, scaler stored as globals
- **Data Pipeline**: `load_and_preprocess_data()` handles CSV loading, encoding, and vectorization  
- **Feature Engineering**: `get_user_preferences_vector()` converts user input to ML-compatible format
- **Scoring Engine**: `calculate_similarity_scores()` implements weighted similarity algorithm
- **API Endpoints**: RESTful endpoints for recommendations and metadata

### Frontend (`templates/index.html`)
- **Multi-language Support**: English, Hindi, Tamil with client-side translation
- **Dynamic Skills Input**: Tag-based skill entry with real-time updates
- **Responsive Design**: Mobile-optimized layout with CSS Grid/Flexbox
- **API Integration**: JavaScript handles form submission and recommendation display

### Dataset (`data/internships_dataset.csv`)
- **40 internship records** across diverse sectors (Technology, Healthcare, Finance, etc.)
- **10 columns**: company, position, sector, location, required_skills (pipe-separated), education_level, duration_months, stipend, description, application_deadline
- **Skill Format**: Pipe-separated values (e.g., "Python|JavaScript|React")

## Technical Considerations

### Machine Learning Limitations
- **Cold Start**: No user historical data, relies on profile-based matching only
- **Training Data**: Uses sector as proxy target variable (not actual user preferences)
- **Model Persistence**: No saved models, retrains on each startup
- **Feature Engineering**: Hardcoded average values for duration/stipend in user vectors

### Scalability Notes  
- **In-Memory Processing**: All data loaded into pandas DataFrame on startup
- **Synchronous Processing**: No async processing for recommendations
- **No Caching**: Recommendations computed fresh for each request
- **Single-Process**: Standard Flask development server (not production-ready)

### Data Dependencies
- **Required CSV Structure**: Application expects exact column names and format
- **Skill Processing**: Pipe-separated skills converted to space-separated for TF-IDF
- **Categorical Encoding**: LabelEncoders require consistent categories across dataset

## File Structure Significance

```
├── app.py                    # Main application with ML pipeline & resume endpoints
├── resume_parser.py          # Resume parsing module with NLP capabilities
├── data/internships_dataset.csv  # Core dataset (40 internships)
├── templates/index.html      # Full-stack frontend with resume upload UI
├── requirements.txt          # Python dependencies including resume parsing libs
└── WARP.md                   # Development guidance (this file)
```

The monolithic structure keeps ML training, API serving, and frontend in single files, making it suitable for rapid prototyping but requiring refactoring for production scaling.

## Development Notes

### Adding New Internships
- Update `data/internships_dataset.csv` with same column structure
- Restart application to retrain model with new data
- Skills should be pipe-separated (e.g., "Skill1|Skill2|Skill3")

### Modifying Recommendation Logic  
- **Weight adjustments**: Modify constants in `calculate_similarity_scores()`
- **New features**: Add to feature matrix in `load_and_preprocess_data()`
- **Similarity metrics**: Update scoring logic in `calculate_similarity_scores()`

### Frontend Customization
- **Language support**: Add translations to `translations` object in HTML
- **UI styling**: CSS embedded in HTML template (lines 8-312)
- **API integration**: JavaScript handles all backend communication (lines 381-646)

## Resume Parsing Feature

### Architecture Overview
The resume parsing functionality will extend the current system to automatically extract user profile information from uploaded resume files (PDF/DOC/DOCX).

### Key Components
- **Resume Parser Module**: Uses PyPDF2/python-docx for file extraction + NLP for information parsing
- **File Upload Endpoint**: `/api/parse-resume` handles multipart file uploads
- **Profile Extraction**: Automatically identifies skills, education, experience, and contact information
- **Smart Integration**: Auto-populates form fields while allowing manual override

### Implementation Strategy
1. **Text Extraction**: Support PDF, DOC, DOCX formats using dedicated libraries
2. **Information Parsing**: Pattern matching + keyword extraction for structured data
3. **Skills Identification**: Cross-reference extracted text against known skills database
4. **Education Detection**: Parse degree levels, institutions, graduation dates
5. **Experience Analysis**: Extract work history, company names, role descriptions

### API Extensions
```bash
# Parse resume and extract profile information
curl -X POST http://localhost:5000/api/parse-resume \
  -F "resume=@path/to/resume.pdf"

# Get recommendations directly from resume
curl -X POST http://localhost:5000/api/recommend-from-resume \
  -F "resume=@path/to/resume.pdf" \
  -F "sector_interest=Technology" \
  -F "location=Mumbai"

# Response includes extracted profile data and recommendations
```

### Dependencies to Add
- `PyPDF2>=3.0.0` - PDF text extraction
- `python-docx>=0.8.11` - Word document parsing
- `spacy>=3.4.0` - NLP processing for entity recognition
- `Werkzeug>=2.2.0` - File upload handling (upgrade)

### Frontend Enhancements
- **Drag-and-drop upload area** with file type validation
- **Parsing progress indicator** for large files
- **Extracted data preview** before applying to form
- **Manual edit capability** for parsed information
