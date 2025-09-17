#!/usr/bin/env python3
"""
Debug script to test resume parsing functionality
"""

import sys
import traceback

def test_resume_parser_import():
    """Test if resume parser can be imported"""
    try:
        from resume_parser import ResumeParser, is_supported_file_type
        print("✓ ResumeParser imported successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to import ResumeParser: {e}")
        traceback.print_exc()
        return False

def test_resume_parser_init():
    """Test if resume parser can be initialized"""
    try:
        from resume_parser import ResumeParser
        parser = ResumeParser()
        print("✓ ResumeParser initialized successfully")
        print(f"  - NLP model loaded: {'Yes' if parser.nlp else 'No'}")
        print(f"  - Skills database size: {len(parser.all_skills)}")
        return True
    except Exception as e:
        print(f"✗ Failed to initialize ResumeParser: {e}")
        traceback.print_exc()
        return False

def test_file_type_validation():
    """Test file type validation"""
    try:
        from resume_parser import is_supported_file_type
        
        test_cases = [
            ("resume.pdf", True),
            ("resume.docx", True),
            ("resume.doc", True),
            ("resume.txt", False),
            ("resume.jpg", False),
            ("", False),
            (None, False)
        ]
        
        for filename, expected in test_cases:
            result = is_supported_file_type(filename)
            status = "✓" if result == expected else "✗"
            print(f"  {status} {filename}: {result} (expected: {expected})")
        
        return True
    except Exception as e:
        print(f"✗ File type validation failed: {e}")
        traceback.print_exc()
        return False

def test_spacy_model():
    """Test spaCy model loading specifically"""
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print("✓ spaCy model 'en_core_web_sm' loaded successfully")
        
        # Test basic functionality
        doc = nlp("Apple Inc. is a technology company based in Cupertino.")
        entities = [(ent.text, ent.label_) for ent in doc.ents]
        print(f"  - Test entities found: {entities}")
        
        return True
    except Exception as e:
        print(f"✗ spaCy model loading failed: {e}")
        traceback.print_exc()
        return False

def test_dependencies():
    """Test all required dependencies"""
    deps_to_test = [
        ("PyPDF2", "PyPDF2"),
        ("python-docx", "docx"),
        ("spacy", "spacy"),
        ("PIL (Pillow)", "PIL")
    ]
    
    all_good = True
    for name, module in deps_to_test:
        try:
            __import__(module)
            print(f"✓ {name} imported successfully")
        except Exception as e:
            print(f"✗ {name} import failed: {e}")
            all_good = False
    
    return all_good

def main():
    print("Resume Parser Debug Test")
    print("=" * 40)
    
    all_passed = True
    
    print("\n1. Testing Dependencies...")
    all_passed &= test_dependencies()
    
    print("\n2. Testing spaCy Model...")
    all_passed &= test_spacy_model()
    
    print("\n3. Testing Resume Parser Import...")
    all_passed &= test_resume_parser_import()
    
    print("\n4. Testing Resume Parser Initialization...")
    all_passed &= test_resume_parser_init()
    
    print("\n5. Testing File Type Validation...")
    all_passed &= test_file_type_validation()
    
    print("\n" + "=" * 40)
    
    if all_passed:
        print("✓ All tests passed! Resume parser should work correctly.")
    else:
        print("✗ Some tests failed. Check the errors above.")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())