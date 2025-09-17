# Internship Recommendation System

A smart internship recommendation system that uses machine learning to match candidates with the most suitable internships based on their education, skills, sector interests, and location preferences.

## Features

- **Smart Matching**: Uses Random Forest ML algorithm with TF-IDF skill vectorization
- **User-Friendly Interface**: Simple, intuitive UI with minimal text and visual cues
- **Mobile Responsive**: Works seamlessly on mobile devices
- **Multi-Language Support**: Supports English, Hindi, and Tamil
- **Comprehensive Dataset**: 40+ fake internship listings across various sectors
- **Real-time Recommendations**: Get top 5 matching internships instantly
- **Match Scoring**: See how well each internship matches your profile

## Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript
- **ML Libraries**: scikit-learn, pandas, numpy
- **UI Framework**: Custom responsive CSS with Font Awesome icons

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd internship-recommendation-system
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Open your browser**
   Navigate to `http://localhost:5000`

## How It Works

1. **Input Your Details**: Enter your education level, skills, preferred sector, and location
2. **AI Analysis**: The ML model analyzes your profile using Random Forest algorithm
3. **Smart Matching**: System calculates similarity scores based on:
   - Skill matching (40% weight)
   - Location preference (25% weight) 
   - Sector interest (20% weight)
   - Education level (10% weight)
   - Stipend consideration (5% weight)
4. **Get Results**: Receive top 5 personalized internship recommendations

## Project Structure

```
internship-recommendation-system/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── data/
│   └── internships_dataset.csv  # Fake internship data
├── templates/
│   └── index.html        # Frontend template
└── README.md             # Project documentation
```

## Dataset

The system includes a comprehensive dataset with 40 internships across sectors including:
- Technology (Software Development, Data Science, AI, Cybersecurity)
- Healthcare & Biotechnology
- Finance & Consulting
- Education & Media
- Environment & Energy
- Social Work & NGO
- Creative & Design
- And many more...

## API Endpoints

- `GET /`: Main application page
- `POST /api/recommend`: Get internship recommendations
- `GET /api/skills`: Get all available skills
- `GET /api/sectors`: Get all available sectors  
- `GET /api/locations`: Get all available locations

## Future Enhancements

- User authentication and profile saving
- More advanced ML models (Neural Networks, SVM)
- Integration with real internship APIs
- Enhanced regional language support
- Application tracking system
- Company dashboard for posting internships

## Contributing

Feel free to fork this project and submit pull requests for any improvements.

## License

This project is open source and available under the [MIT License](LICENSE).