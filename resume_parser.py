import re
import PyPDF2
import docx
import spacy
from typing import Dict, List, Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ResumeParser:
    def __init__(self):
        """Initialize the resume parser with NLP model and predefined patterns."""
        try:
            # Load spaCy model (download with: python -m spacy download en_core_web_sm)
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Common skills database (expandable)
        self.common_skills = {
            'programming': ['python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin'],
            'web': ['html', 'css', 'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'express', 'next.js'],
            'database': ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'sqlite', 'oracle', 'dynamodb'],
            'cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins'],
            'data_science': ['pandas', 'numpy', 'matplotlib', 'seaborn', 'tensorflow', 'pytorch', 'scikit-learn', 'tableau'],
            'tools': ['git', 'jira', 'confluence', 'slack', 'figma', 'photoshop', 'illustrator', 'excel']
        }
        
        # Flatten skills for easy searching
        self.all_skills = []
        for category in self.common_skills.values():
            self.all_skills.extend(category)
        
        # Education patterns
        self.education_patterns = {
            'bachelor': [r'bachelor', r'b\.?tech', r'b\.?e\.?', r'b\.?s\.?', r'b\.?a\.?', r'b\.?com', r'undergraduate'],
            'master': [r'master', r'm\.?tech', r'm\.?s\.?', r'm\.?a\.?', r'm\.?com', r'mba', r'graduate'],
            'phd': [r'ph\.?d', r'doctorate', r'doctoral'],
            'diploma': [r'diploma', r'certificate']
        }
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            return ""
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            return ""
    
    def extract_text_from_file(self, file_path: str, file_type: str) -> str:
        """Extract text from resume file based on file type."""
        if file_type.lower() == 'pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_type.lower() in ['docx', 'doc']:
            return self.extract_text_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def extract_contact_info(self, text: str) -> Dict[str, Optional[str]]:
        """Extract contact information from resume text."""
        contact_info = {
            'email': None,
            'phone': None,
            'linkedin': None,
            'github': None
        }
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            contact_info['email'] = email_match.group()
        
        # Phone pattern (various formats)
        phone_patterns = [
            r'[\+]?[\d\s\-\(\)]{10,}',  # Generic phone pattern
            r'[\+]?[1-9][0-9]{9,14}',   # International format
        ]
        for pattern in phone_patterns:
            phone_match = re.search(pattern, text)
            if phone_match:
                contact_info['phone'] = phone_match.group().strip()
                break
        
        # LinkedIn profile
        linkedin_pattern = r'linkedin\.com/in/[\w\-]+'
        linkedin_match = re.search(linkedin_pattern, text.lower())
        if linkedin_match:
            contact_info['linkedin'] = linkedin_match.group()
        
        # GitHub profile
        github_pattern = r'github\.com/[\w\-]+'
        github_match = re.search(github_pattern, text.lower())
        if github_match:
            contact_info['github'] = github_match.group()
        
        return contact_info
    
    def extract_skills(self, text: str) -> List[str]:
        """Extract skills from resume text."""
        text_lower = text.lower()
        found_skills = []
        
        # Look for skills in the text
        for skill in self.all_skills:
            if skill.lower() in text_lower:
                # Use word boundaries to avoid partial matches
                pattern = r'\b' + re.escape(skill.lower()) + r'\b'
                if re.search(pattern, text_lower):
                    found_skills.append(skill.title())
        
        # Remove duplicates and sort
        found_skills = sorted(list(set(found_skills)))
        
        # If using spaCy, also extract entities that might be skills
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'PRODUCT'] and len(ent.text) > 2:
                    # Check if it might be a technology/skill
                    potential_skill = ent.text.strip()
                    if potential_skill.lower() not in [s.lower() for s in found_skills]:
                        found_skills.append(potential_skill)
        
        return found_skills[:20]  # Limit to top 20 skills
    
    def extract_education(self, text: str) -> Dict[str, Optional[str]]:
        """Extract education information from resume text."""
        education_info = {
            'level': None,
            'degree': None,
            'institution': None,
            'graduation_year': None
        }
        
        text_lower = text.lower()
        
        # Find education level
        for level, patterns in self.education_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    education_info['level'] = level.title()
                    break
            if education_info['level']:
                break
        
        # Extract graduation year (4-digit number between 1990-2030)
        year_pattern = r'\b(19[9][0-9]|20[0-3][0-9])\b'
        years = re.findall(year_pattern, text)
        if years:
            education_info['graduation_year'] = max(years)  # Most recent year
        
        # Try to extract degree and institution using NLP if available
        if self.nlp:
            doc = self.nlp(text)
            institutions = []
            for ent in doc.ents:
                if ent.label_ == 'ORG' and any(word in ent.text.lower() for word in ['university', 'college', 'institute']):
                    institutions.append(ent.text)
            
            if institutions:
                education_info['institution'] = institutions[0]  # Take the first one
        
        return education_info
    
    def extract_experience(self, text: str) -> List[Dict[str, str]]:
        """Extract work experience from resume text."""
        experiences = []
        
        if self.nlp:
            doc = self.nlp(text)
            
            # Look for organizations that might be companies
            organizations = [ent.text for ent in doc.ents if ent.label_ == 'ORG']
            
            # Look for date ranges
            date_patterns = [
                r'\b\d{4}\s*-\s*\d{4}\b',  # 2020-2023
                r'\b\d{4}\s*-\s*present\b',  # 2020-present
                r'\b[A-Za-z]+\s+\d{4}\s*-\s*[A-Za-z]+\s+\d{4}\b',  # Jan 2020 - Dec 2023
            ]
            
            dates = []
            for pattern in date_patterns:
                dates.extend(re.findall(pattern, text, re.IGNORECASE))
            
            # Create basic experience entries
            for i, org in enumerate(organizations[:3]):  # Limit to 3 experiences
                experience = {
                    'company': org,
                    'duration': dates[i] if i < len(dates) else 'Not specified',
                    'position': 'Position not specified'
                }
                experiences.append(experience)
        
        return experiences
    
    def parse_resume(self, file_path: str, file_type: str) -> Dict:
        """Parse resume and extract all relevant information."""
        try:
            # Extract text
            text = self.extract_text_from_file(file_path, file_type)
            
            if not text.strip():
                return {'error': 'Could not extract text from resume'}
            
            # Extract all information
            contact_info = self.extract_contact_info(text)
            skills = self.extract_skills(text)
            education = self.extract_education(text)
            experience = self.extract_experience(text)
            
            # Determine education level for recommendation system
            education_level = 'Bachelor'  # Default
            if education['level']:
                level_mapping = {
                    'diploma': 'Diploma',
                    'bachelor': 'Bachelor',
                    'master': 'Master',
                    'phd': 'PhD'
                }
                education_level = level_mapping.get(education['level'].lower(), 'Bachelor')
            
            # Prepare response
            parsed_data = {
                'success': True,
                'contact_info': contact_info,
                'skills': skills,
                'education': {
                    'level': education_level,
                    'details': education
                },
                'experience': experience,
                'raw_text_preview': text[:500] + '...' if len(text) > 500 else text,
                'parsing_stats': {
                    'text_length': len(text),
                    'skills_found': len(skills),
                    'experiences_found': len(experience)
                }
            }
            
            return parsed_data
            
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
            return {'error': f'Failed to parse resume: {str(e)}'}

# Helper function to get supported file types
def get_supported_file_types():
    return ['pdf', 'docx', 'doc']

# Helper function to validate file type
def is_supported_file_type(filename: str) -> bool:
    if not filename:
        return False
    
    file_extension = filename.lower().split('.')[-1]
    return file_extension in get_supported_file_types()