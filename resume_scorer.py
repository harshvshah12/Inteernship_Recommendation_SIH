#!/usr/bin/env python3
"""
Resume Quality Scorer - Evaluates resume files and assigns quality scores
without parsing content, focusing on file characteristics and format.
"""

import os
import PyPDF2
import docx
from typing import Dict, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ResumeScorer:
    def __init__(self):
        """Initialize the resume scorer with scoring criteria."""
        self.max_score = 100
        
        # Scoring weights (should total to 1.0)
        self.weights = {
            'file_format': 0.15,      # Professional format (PDF preferred)
            'file_size': 0.15,        # Reasonable file size (not too small/large)
            'page_count': 0.25,       # Appropriate length (1-3 pages ideal)
            'content_length': 0.30,   # Sufficient content without being excessive
            'structure': 0.15         # Basic document structure quality
        }
    
    def get_supported_file_types(self):
        """Get list of supported file types."""
        return ['pdf', 'docx', 'doc']
    
    def is_supported_file_type(self, filename: str) -> bool:
        """Check if file type is supported."""
        if not filename:
            return False
        
        file_extension = filename.lower().split('.')[-1]
        return file_extension in self.get_supported_file_types()
    
    def score_file_format(self, filename: str) -> float:
        """Score based on file format (PDF preferred, then DOCX, then DOC)."""
        if not filename:
            return 0.0
        
        extension = filename.lower().split('.')[-1]
        format_scores = {
            'pdf': 1.0,    # Most professional format
            'docx': 0.8,   # Modern Word format
            'doc': 0.6     # Older Word format
        }
        
        return format_scores.get(extension, 0.0)
    
    def score_file_size(self, file_path: str) -> float:
        """Score based on file size (too small or too large is penalized)."""
        try:
            file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
            
            # Ideal range: 0.1MB to 5MB
            if 0.1 <= file_size_mb <= 5.0:
                return 1.0
            elif 0.05 <= file_size_mb < 0.1:
                return 0.7  # Too small
            elif 5.0 < file_size_mb <= 10.0:
                return 0.8  # A bit large but acceptable
            elif file_size_mb > 10.0:
                return 0.3  # Too large
            else:
                return 0.2  # Extremely small
                
        except Exception as e:
            logger.warning(f"Could not get file size: {e}")
            return 0.5  # Neutral score if can't determine
    
    def get_pdf_info(self, file_path: str) -> Dict:
        """Extract basic info from PDF file."""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                page_count = len(pdf_reader.pages)
                
                # Estimate content by extracting text from first few pages
                text_content = ""
                pages_to_check = min(3, page_count)
                
                for i in range(pages_to_check):
                    try:
                        page_text = pdf_reader.pages[i].extract_text()
                        text_content += page_text
                    except Exception:
                        continue
                
                return {
                    'page_count': page_count,
                    'content_length': len(text_content.strip()),
                    'has_content': len(text_content.strip()) > 100
                }
        except Exception as e:
            logger.warning(f"Could not analyze PDF: {e}")
            return {'page_count': 1, 'content_length': 500, 'has_content': True}
    
    def get_docx_info(self, file_path: str) -> Dict:
        """Extract basic info from DOCX file."""
        try:
            doc = docx.Document(file_path)
            
            # Count paragraphs and estimate content
            paragraph_count = len(doc.paragraphs)
            text_content = ""
            
            for paragraph in doc.paragraphs[:50]:  # Check first 50 paragraphs
                text_content += paragraph.text + "\n"
            
            # Estimate pages (rough calculation: 500 chars per page)
            estimated_pages = max(1, len(text_content) // 500)
            
            return {
                'page_count': estimated_pages,
                'content_length': len(text_content.strip()),
                'has_content': len(text_content.strip()) > 100,
                'paragraph_count': paragraph_count
            }
        except Exception as e:
            logger.warning(f"Could not analyze DOCX: {e}")
            return {'page_count': 1, 'content_length': 500, 'has_content': True}
    
    def score_page_count(self, page_count: int) -> float:
        """Score based on page count (1-3 pages ideal for resume)."""
        if page_count == 1:
            return 0.9  # Good for entry-level
        elif page_count == 2:
            return 1.0  # Ideal length
        elif page_count == 3:
            return 0.85  # Still acceptable
        elif page_count == 4:
            return 0.6  # Getting too long
        else:
            return 0.3  # Too short or too long
    
    def score_content_length(self, content_length: int, page_count: int) -> float:
        """Score based on content length relative to page count."""
        if content_length == 0:
            return 0.0  # No readable content
        
        # Expected content per page (characters)
        expected_per_page = 800
        expected_total = expected_per_page * page_count
        
        # Calculate how close actual content is to expected
        ratio = content_length / expected_total if expected_total > 0 else 0
        
        if 0.5 <= ratio <= 1.5:
            return 1.0  # Good content density
        elif 0.3 <= ratio < 0.5:
            return 0.7  # Slightly sparse
        elif 1.5 < ratio <= 2.0:
            return 0.8  # Slightly dense
        elif ratio > 2.0:
            return 0.5  # Too dense
        else:
            return 0.3  # Too sparse
    
    def score_structure(self, doc_info: Dict) -> float:
        """Score document structure quality."""
        structure_score = 0.5  # Base score
        
        # Check if document has reasonable content
        if doc_info.get('has_content', False):
            structure_score += 0.3
        
        # Check content distribution
        content_length = doc_info.get('content_length', 0)
        page_count = doc_info.get('page_count', 1)
        
        if content_length > 200:  # Has substantial content
            structure_score += 0.2
        
        return min(1.0, structure_score)
    
    def calculate_resume_score(self, file_path: str, filename: str) -> Dict:
        """Calculate comprehensive resume quality score."""
        try:
            if not self.is_supported_file_type(filename):
                return {
                    'success': False,
                    'error': 'Unsupported file type. Please upload PDF, DOC, or DOCX files.',
                    'score': 0
                }
            
            # Check if file exists and has content
            if not os.path.exists(file_path):
                return {
                    'success': False,
                    'error': 'Resume file not found. Please try uploading again.',
                    'score': 0
                }
            
            file_size = os.path.getsize(file_path)
            if file_size == 0:
                return {
                    'success': False,
                    'error': 'Resume file is empty. Please check your file and try again.',
                    'score': 0
                }
            
            # Get file extension
            extension = filename.lower().split('.')[-1]
            
            # Extract document information
            if extension == 'pdf':
                doc_info = self.get_pdf_info(file_path)
            else:  # docx or doc
                doc_info = self.get_docx_info(file_path)
            
            # Calculate component scores
            scores = {
                'file_format': self.score_file_format(filename),
                'file_size': self.score_file_size(file_path),
                'page_count': self.score_page_count(doc_info['page_count']),
                'content_length': self.score_content_length(
                    doc_info['content_length'], 
                    doc_info['page_count']
                ),
                'structure': self.score_structure(doc_info)
            }
            
            # Calculate weighted total score
            total_score = sum(
                scores[component] * self.weights[component] 
                for component in scores
            )
            
            # Convert to percentage (0-100)
            final_score = int(total_score * 100)
            
            # Determine quality level
            if final_score >= 85:
                quality_level = "Excellent"
            elif final_score >= 75:
                quality_level = "Good"
            elif final_score >= 60:
                quality_level = "Fair"
            else:
                quality_level = "Needs Improvement"
            
            return {
                'success': True,
                'score': final_score,
                'quality_level': quality_level,
                'breakdown': scores,
                'document_info': {
                    'pages': doc_info['page_count'],
                    'file_size_mb': round(os.path.getsize(file_path) / (1024 * 1024), 2),
                    'format': extension.upper(),
                    'has_content': doc_info.get('has_content', False)
                },
                'recommendations': self.get_improvement_recommendations(scores, doc_info)
            }
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error calculating resume score: {error_msg}")
            
            # Provide more specific error messages based on common issues
            if 'password' in error_msg.lower() or 'decrypt' in error_msg.lower():
                error_detail = 'The resume file is password protected. Please upload an unprotected file.'
            elif 'corrupt' in error_msg.lower() or 'damaged' in error_msg.lower():
                error_detail = 'The resume file appears to be corrupted. Please try uploading a different file.'
            elif 'memory' in error_msg.lower():
                error_detail = 'The resume file is too large. Please try a smaller file (under 5MB).'
            elif 'format' in error_msg.lower() or 'read' in error_msg.lower():
                error_detail = 'Unable to read the file format. Please ensure it\'s a valid PDF or Word document.'
            elif 'empty' in error_msg.lower() or 'size' in error_msg.lower():
                error_detail = 'The resume file appears to be empty or too small. Please check your file.'
            else:
                error_detail = f'Failed to analyze resume: {error_msg}'
            
            return {
                'success': False,
                'error': error_detail,
                'score': 0
            }
    
    def get_improvement_recommendations(self, scores: Dict, doc_info: Dict) -> list:
        """Generate recommendations for improving resume quality."""
        recommendations = []
        
        if scores['file_format'] < 0.8:
            recommendations.append("Consider saving your resume as PDF for better compatibility")
        
        if scores['file_size'] < 0.7:
            recommendations.append("Resume file size seems unusual - ensure it contains proper content")
        
        if scores['page_count'] < 0.8:
            if doc_info['page_count'] > 3:
                recommendations.append("Consider condensing your resume to 2-3 pages for better readability")
            elif doc_info['page_count'] < 1:
                recommendations.append("Resume appears too short - consider adding more relevant details")
        
        if scores['content_length'] < 0.7:
            recommendations.append("Consider adding more detailed descriptions of your experience and skills")
        
        if scores['structure'] < 0.7:
            recommendations.append("Improve resume structure with clear sections and formatting")
        
        if not recommendations:
            recommendations.append("Your resume quality looks good!")
        
        return recommendations

# Helper functions for Flask integration
def calculate_resume_quality_score(file_path: str, filename: str) -> Dict:
    """Convenience function to calculate resume score."""
    scorer = ResumeScorer()
    return scorer.calculate_resume_score(file_path, filename)

def is_supported_file_type(filename: str) -> bool:
    """Check if file type is supported."""
    scorer = ResumeScorer()
    return scorer.is_supported_file_type(filename)