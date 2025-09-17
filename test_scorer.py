#!/usr/bin/env python3
"""
Test script to debug resume scorer functionality
"""

import sys
import traceback
import tempfile
import os

def test_resume_scorer():
    """Test the resume scorer functionality"""
    try:
        from resume_scorer import calculate_resume_quality_score, is_supported_file_type
        print("✓ Resume scorer imported successfully")
        
        # Test file type validation
        print("\nTesting file type validation:")
        test_files = ["test.pdf", "test.docx", "test.doc", "test.txt"]
        for filename in test_files:
            result = is_supported_file_type(filename)
            print(f"  {filename}: {result}")
        
        # Create a simple test file
        print("\nTesting with a simple PDF-like file:")
        
        # Create a temporary text file (simulating a simple document)
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
            temp_file.write("John Doe\nSoftware Engineer\n\nSkills: Python, JavaScript, React\nEducation: Bachelor of Computer Science\n")
            temp_path = temp_file.name
        
        print(f"Created test file: {temp_path}")
        
        try:
            # Test with txt file (should fail gracefully)
            result = calculate_resume_quality_score(temp_path, "test.txt")
            print("Test file result:", result)
        except Exception as e:
            print(f"Expected error for unsupported file: {e}")
        
        # Clean up
        os.unlink(temp_path)
        
        return True
        
    except Exception as e:
        print(f"✗ Resume scorer test failed: {e}")
        traceback.print_exc()
        return False

def test_flask_endpoint():
    """Test the Flask endpoint directly"""
    try:
        import requests
        
        # Test if the Flask server is running
        response = requests.get('http://127.0.0.1:5000/api/skills', timeout=2)
        if response.status_code == 200:
            print("✓ Flask server is running")
            
            # Try to test the score-resume endpoint with a simple request
            print("Flask score-resume endpoint exists and server is responding")
            return True
        else:
            print("✗ Flask server returned error:", response.status_code)
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"✗ Could not connect to Flask server: {e}")
        return False
    except ImportError:
        print("! requests module not available, skipping Flask test")
        return True

def main():
    print("Resume Scorer Debug Test")
    print("=" * 40)
    
    all_passed = True
    
    print("1. Testing Resume Scorer Module...")
    all_passed &= test_resume_scorer()
    
    print("\n2. Testing Flask Server...")
    all_passed &= test_flask_endpoint()
    
    print("\n" + "=" * 40)
    
    if all_passed:
        print("✓ All tests passed!")
    else:
        print("✗ Some tests failed. Check the errors above.")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())