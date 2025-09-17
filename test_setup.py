#!/usr/bin/env python3
"""
Test script to validate the setup of the resume parsing functionality.
Run this script to check if all dependencies are properly installed.
"""

import sys
import importlib
import os

def test_import(module_name, description):
    """Test if a module can be imported successfully."""
    try:
        importlib.import_module(module_name)
        print(f"✓ {description}: OK")
        return True
    except ImportError as e:
        print(f"✗ {description}: FAILED - {e}")
        return False

def test_spacy_model():
    """Test if spaCy model is available."""
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print("✓ spaCy English model: OK")
        return True
    except OSError:
        print("✗ spaCy English model: MISSING")
        print("  Install with: python -m spacy download en_core_web_sm")
        return False

def test_file_exists(file_path, description):
    """Test if a required file exists."""
    if os.path.exists(file_path):
        print(f"✓ {description}: OK")
        return True
    else:
        print(f"✗ {description}: MISSING")
        return False

def main():
    """Run all setup validation tests."""
    print("Testing Resume Parsing Setup...")
    print("=" * 40)
    
    all_passed = True
    
    # Test core Flask dependencies
    all_passed &= test_import("flask", "Flask")
    all_passed &= test_import("flask_cors", "Flask-CORS")
    all_passed &= test_import("werkzeug", "Werkzeug")
    
    # Test ML dependencies
    all_passed &= test_import("pandas", "Pandas")
    all_passed &= test_import("numpy", "NumPy")
    all_passed &= test_import("sklearn", "Scikit-learn")
    all_passed &= test_import("scipy", "SciPy")
    
    # Test resume parsing dependencies
    all_passed &= test_import("PyPDF2", "PyPDF2")
    all_passed &= test_import("docx", "python-docx")
    all_passed &= test_import("spacy", "spaCy")
    all_passed &= test_import("PIL", "Pillow")
    
    # Test spaCy model availability
    all_passed &= test_spacy_model()
    
    print("\n" + "=" * 40)
    print("Testing Required Files...")
    
    # Test required files
    current_dir = os.path.dirname(os.path.abspath(__file__))
    all_passed &= test_file_exists(os.path.join(current_dir, "app.py"), "Main application")
    all_passed &= test_file_exists(os.path.join(current_dir, "resume_parser.py"), "Resume parser module")
    all_passed &= test_file_exists(os.path.join(current_dir, "data", "internships_dataset.csv"), "Internship dataset")
    all_passed &= test_file_exists(os.path.join(current_dir, "templates", "index.html"), "Frontend template")
    all_passed &= test_file_exists(os.path.join(current_dir, "requirements.txt"), "Requirements file")
    
    print("\n" + "=" * 40)
    
    if all_passed:
        print("🎉 All tests passed! Your setup is ready.")
        print("\nTo start the application:")
        print("  python app.py")
        print("\nThen visit: http://localhost:5000")
    else:
        print("❌ Some tests failed. Please install missing dependencies:")
        print("  pip install -r requirements.txt")
        print("  python -m spacy download en_core_web_sm")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())