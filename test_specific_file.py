#!/usr/bin/env python3
"""
Test script to debug the specific Samika Lomte Resume PDF file
"""

import os
import sys
import requests
from pathlib import Path

def test_specific_pdf():
    """Test the specific PDF file through the Flask API"""
    pdf_path = r"C:\Users\AKSHIT\Downloads\Samika Lomte Resume (1).pdf"
    
    print("=" * 60)
    print("TESTING SPECIFIC PDF FILE")
    print("=" * 60)
    
    # Check if file exists
    if not os.path.exists(pdf_path):
        print(f"❌ File not found: {pdf_path}")
        return False
    
    # Get file info
    file_size = os.path.getsize(pdf_path)
    print(f"📁 File: {pdf_path}")
    print(f"📊 Size: {file_size} bytes ({file_size / (1024*1024):.2f} MB)")
    
    # Test direct scoring first
    print("\n🔍 Testing direct resume scoring...")
    try:
        from resume_scorer import calculate_resume_quality_score
        result = calculate_resume_quality_score(pdf_path, "Samika Lomte Resume (1).pdf")
        print(f"✅ Direct scoring result: {result}")
        if result.get('success'):
            print(f"   Score: {result.get('score')}%")
            print(f"   Quality: {result.get('quality_level')}")
        else:
            print(f"   Error: {result.get('error')}")
    except Exception as e:
        print(f"❌ Direct scoring failed: {e}")
        return False
    
    # Test Flask API
    print("\n🌐 Testing Flask API endpoint...")
    url = "http://localhost:5000/api/score-resume"
    
    try:
        with open(pdf_path, 'rb') as f:
            files = {'resume': ('Samika Lomte Resume (1).pdf', f, 'application/pdf')}
            
            print(f"📤 Sending request to: {url}")
            response = requests.post(url, files=files, timeout=30)
            
            print(f"📥 Response status: {response.status_code}")
            print(f"📥 Response headers: {dict(response.headers)}")
            print(f"📥 Response content: {response.text}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    print("✅ Flask API test successful!")
                    print(f"   Score: {data.get('score')}%")
                    print(f"   Quality Level: {data.get('quality_level')}")
                    return True
                else:
                    print(f"❌ Flask API returned error: {data.get('error')}")
                    return False
            else:
                print(f"❌ Flask API call failed with status {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to Flask server.")
        print("   Make sure the Flask app is running: python app.py")
        return False
    except Exception as e:
        print(f"❌ Flask API test failed: {e}")
        return False

def check_flask_server():
    """Check if Flask server is running"""
    print("\n🔍 Checking Flask server...")
    try:
        response = requests.get("http://localhost:5000/", timeout=5)
        if response.status_code == 200:
            print("✅ Flask server is running")
            return True
        else:
            print(f"⚠️ Flask server responded with status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Flask server is not running or not accessible")
        print("   Start it with: python app.py")
        return False
    except Exception as e:
        print(f"❌ Error checking Flask server: {e}")
        return False

def main():
    """Run the test"""
    print("TESTING SAMIKA LOMTE RESUME PDF")
    print("=" * 60)
    
    # Check Flask server first
    server_running = check_flask_server()
    
    # Test the specific PDF
    test_result = test_specific_pdf()
    
    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)
    print(f"Flask server running: {'✅ YES' if server_running else '❌ NO'}")
    print(f"PDF file test: {'✅ PASS' if test_result else '❌ FAIL'}")
    
    if not server_running:
        print("\n💡 RECOMMENDATION:")
        print("   Start the Flask server first: python app.py")
        print("   Then run this test again.")
    elif test_result:
        print("\n🎉 SUCCESS:")
        print("   The PDF file works perfectly!")
        print("   If you're still getting errors in the web interface,")
        print("   check the browser console for JavaScript errors.")
    else:
        print("\n🔍 TROUBLESHOOTING:")
        print("   The PDF file has issues. Check the error messages above.")

if __name__ == "__main__":
    main()