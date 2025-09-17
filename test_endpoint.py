#!/usr/bin/env python3
"""
Test the exact Flask endpoint functionality
"""

import tempfile
import os
from resume_scorer import calculate_resume_quality_score

def create_test_pdf():
    """Create a minimal test file to simulate a resume"""
    # Create a simple text file that we'll pretend is a PDF for testing
    content = """John Doe
Software Developer

Education:
Bachelor of Science in Computer Science
University of Technology, 2020

Skills:
- Python
- JavaScript  
- React
- Node.js
- SQL

Experience:
Software Developer at Tech Corp (2020-2023)
- Developed web applications
- Worked with databases
- Collaborated with teams

Contact:
john.doe@email.com
(555) 123-4567
"""
    
    # Save as a temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as temp_file:
        temp_file.write(content)
        return temp_file.name

def test_direct_scoring():
    """Test the scoring function directly"""
    print("Testing resume scorer directly...")
    
    # Create test file
    test_file = create_test_pdf()
    print(f"Created test file: {test_file}")
    
    try:
        # Test with supported file types
        test_cases = [
            ("test_resume.pdf", "PDF"),
            ("test_resume.docx", "DOCX"), 
            ("test_resume.doc", "DOC"),
            ("test_resume.txt", "TXT (should fail)")
        ]
        
        for filename, description in test_cases:
            print(f"\nTesting {description}:")
            try:
                result = calculate_resume_quality_score(test_file, filename)
                if result['success']:
                    print(f"  ✓ Success! Score: {result['score']}% ({result['quality_level']})")
                    print(f"  Document info: {result.get('document_info', 'N/A')}")
                else:
                    print(f"  ✗ Failed: {result['error']}")
            except Exception as e:
                print(f"  ✗ Exception: {e}")
    
    finally:
        # Clean up
        if os.path.exists(test_file):
            os.unlink(test_file)
            print(f"\nCleaned up test file: {test_file}")

def test_flask_endpoint():
    """Test the actual Flask endpoint"""
    print("\nTesting Flask endpoint...")
    
    try:
        import requests
        
        # Create a test file for upload
        test_content = "John Doe\nSoftware Engineer\nSkills: Python, JavaScript\nEducation: Bachelor's Degree"
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.pdf', delete=False, encoding='utf-8') as temp_file:
            temp_file.write(test_content)
            temp_file_path = temp_file.name
        
        print(f"Created test file for upload: {temp_file_path}")
        
        # Test the endpoint
        with open(temp_file_path, 'rb') as f:
            files = {'resume': ('test_resume.pdf', f, 'application/pdf')}
            
            response = requests.post('http://127.0.0.1:5000/api/score-resume', files=files, timeout=10)
            
            print(f"Response status: {response.status_code}")
            print(f"Response content: {response.text}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    print(f"✓ Endpoint test successful! Score: {data['score']}%")
                else:
                    print(f"✗ Endpoint returned error: {data.get('error')}")
            else:
                print(f"✗ HTTP error: {response.status_code}")
        
        # Clean up
        os.unlink(temp_file_path)
        
    except ImportError:
        print("requests module not available, skipping endpoint test")
    except Exception as e:
        print(f"Endpoint test failed: {e}")

if __name__ == "__main__":
    print("Resume Scorer Endpoint Test")
    print("=" * 40)
    
    test_direct_scoring()
    test_flask_endpoint()
    
    print("\n" + "=" * 40)
    print("Test completed!")