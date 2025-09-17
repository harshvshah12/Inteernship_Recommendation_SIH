#!/usr/bin/env python3
"""
Test script to debug resume scoring functionality
"""

import os
import sys
import requests
from pathlib import Path

# Add current directory to Python path
sys.path.insert(0, '.')

def test_resume_scorer_direct():
    """Test the resume scorer directly without Flask"""
    print("=" * 60)
    print("TESTING RESUME SCORER DIRECTLY")
    print("=" * 60)
    
    try:
        from resume_scorer import ResumeScorer
        
        # Create test file
        test_content = """# Test Resume

## John Doe
Email: john.doe@email.com
Phone: +1-234-567-8900

## Education
- Bachelor of Science in Computer Science
- University of Technology (2020-2024)

## Skills
- Python Programming
- Web Development
- JavaScript
- HTML/CSS
- Database Management

## Experience
### Software Development Intern
TechCorp Inc. (Summer 2023)
- Developed web applications using Python and JavaScript
- Worked on database optimization projects
- Collaborated with senior developers on code reviews

This is a test resume with sufficient content."""
        
        # Create test markdown file
        test_file_path = "test_resume_temp.txt"
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        print(f"Created test file: {test_file_path}")
        print(f"File size: {os.path.getsize(test_file_path)} bytes")
        
        # Test the scorer
        scorer = ResumeScorer()
        
        print(f"Testing file type support...")
        print(f"Supported types: {scorer.get_supported_file_types()}")
        print(f"Is 'test.txt' supported? {scorer.is_supported_file_type('test.txt')}")
        print(f"Is 'test.pdf' supported? {scorer.is_supported_file_type('test.pdf')}")
        print(f"Is 'test.docx' supported? {scorer.is_supported_file_type('test.docx')}")
        
        # Test scoring with txt file (should fail)
        print(f"\nTesting scoring with TXT file (should fail)...")
        result = scorer.calculate_resume_score(test_file_path, "test_resume.txt")
        print(f"Result: {result}")
        
        # Clean up
        os.remove(test_file_path)
        
        return True
        
    except Exception as e:
        print(f"Error in direct test: {e}")
        return False

def test_flask_api():
    """Test the Flask API endpoint"""
    print("\n" + "=" * 60)
    print("TESTING FLASK API ENDPOINT")
    print("=" * 60)
    
    try:
        # Create a simple test PDF-like file (won't actually be PDF, but has the extension)
        test_content = """This is a test resume file for API testing.
        
John Doe
Email: john.doe@email.com

Education: Bachelor of Science in Computer Science
Skills: Python, JavaScript, Web Development

Experience:
- Software Development Intern at TechCorp
- Built web applications and optimized databases
- Collaborated with development teams

This file contains enough content to test the resume scoring system."""
        
        test_file_path = "temp_test_resume.pdf"
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        print(f"Created test file: {test_file_path}")
        print(f"File size: {os.path.getsize(test_file_path)} bytes")
        
        # Test API call
        url = "http://localhost:5000/api/score-resume"
        
        print(f"Testing API endpoint: {url}")
        
        with open(test_file_path, 'rb') as f:
            files = {'resume': (test_file_path, f, 'application/pdf')}
            
            try:
                response = requests.post(url, files=files, timeout=10)
                print(f"Response status: {response.status_code}")
                print(f"Response content: {response.text}")
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('success'):
                        print("✓ API test successful!")
                        print(f"Score: {data.get('score')}")
                        print(f"Quality Level: {data.get('quality_level')}")
                    else:
                        print(f"✗ API returned error: {data.get('error')}")
                else:
                    print(f"✗ API call failed with status {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                print("✗ Could not connect to Flask server. Is it running on localhost:5000?")
            except Exception as e:
                print(f"✗ API test failed: {e}")
        
        # Clean up
        os.remove(test_file_path)
        
        return True
        
    except Exception as e:
        print(f"Error in API test: {e}")
        return False

def create_sample_pdf():
    """Create a sample PDF file for testing"""
    print("\n" + "=" * 60)
    print("CREATING SAMPLE PDF FOR TESTING")
    print("=" * 60)
    
    try:
        # Try to create a simple PDF using reportlab if available
        try:
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import letter
            
            pdf_path = "sample_resume.pdf"
            c = canvas.Canvas(pdf_path, pagesize=letter)
            width, height = letter
            
            # Add content to PDF
            c.drawString(72, height - 72, "JOHN DOE")
            c.drawString(72, height - 100, "Email: john.doe@email.com")
            c.drawString(72, height - 120, "Phone: +1-234-567-8900")
            
            c.drawString(72, height - 160, "EDUCATION:")
            c.drawString(72, height - 180, "Bachelor of Science in Computer Science")
            c.drawString(72, height - 200, "University of Technology (2020-2024)")
            
            c.drawString(72, height - 240, "SKILLS:")
            c.drawString(72, height - 260, "• Python Programming")
            c.drawString(72, height - 280, "• Web Development")
            c.drawString(72, height - 300, "• JavaScript")
            c.drawString(72, height - 320, "• Database Management")
            
            c.drawString(72, height - 360, "EXPERIENCE:")
            c.drawString(72, height - 380, "Software Development Intern")
            c.drawString(72, height - 400, "TechCorp Inc. (Summer 2023)")
            c.drawString(72, height - 420, "• Developed web applications using Python and JavaScript")
            c.drawString(72, height - 440, "• Worked on database optimization projects")
            c.drawString(72, height - 460, "• Collaborated with senior developers on code reviews")
            
            c.save()
            
            print(f"✓ Created sample PDF: {pdf_path}")
            print(f"File size: {os.path.getsize(pdf_path)} bytes")
            
            # Test this PDF with the scorer
            print("\nTesting the sample PDF...")
            from resume_scorer import calculate_resume_quality_score
            
            result = calculate_resume_quality_score(pdf_path, pdf_path)
            print(f"Scoring result: {result}")
            
            return pdf_path
            
        except ImportError:
            print("reportlab not available, cannot create PDF")
            return None
            
    except Exception as e:
        print(f"Error creating sample PDF: {e}")
        return None

def main():
    """Run all tests"""
    print("RESUME SCORING DEBUGGING TOOL")
    print("=" * 60)
    
    # Test 1: Direct scorer test
    test1_result = test_resume_scorer_direct()
    
    # Test 2: Create sample PDF if possible
    sample_pdf = create_sample_pdf()
    
    # Test 3: Flask API test
    test3_result = test_flask_api()
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Direct scorer test: {'✓ PASS' if test1_result else '✗ FAIL'}")
    print(f"Sample PDF creation: {'✓ PASS' if sample_pdf else '✗ FAIL'}")
    print(f"Flask API test: {'✓ PASS' if test3_result else '✗ FAIL'}")
    
    print("\nRECOMMendations:")
    print("1. Make sure Flask app is running: python app.py")
    print("2. Try uploading a valid PDF, DOC, or DOCX file")
    print("3. Check the browser console for detailed error messages")
    print("4. Check Flask app logs for debugging information")

if __name__ == "__main__":
    main()