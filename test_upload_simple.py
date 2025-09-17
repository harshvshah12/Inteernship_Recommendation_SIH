#!/usr/bin/env python3
"""
Simple test to verify CORS and upload functionality
"""
import requests
import os

def test_cors():
    """Test CORS configuration"""
    print("🔍 Testing CORS configuration...")
    
    try:
        response = requests.options('http://localhost:5000/api/score-resume', timeout=5)
        print(f"OPTIONS request status: {response.status_code}")
        print(f"CORS headers: {dict(response.headers)}")
        
        cors_origin = response.headers.get('Access-Control-Allow-Origin')
        cors_methods = response.headers.get('Access-Control-Allow-Methods')
        
        if cors_origin:
            print(f"✅ CORS Origin: {cors_origin}")
        else:
            print("❌ No CORS Origin header found")
            
        if cors_methods:
            print(f"✅ CORS Methods: {cors_methods}")
        else:
            print("❌ No CORS Methods header found")
            
        return response.status_code == 200
        
    except Exception as e:
        print(f"❌ CORS test failed: {e}")
        return False

def test_file_upload():
    """Test file upload with specific PDF"""
    pdf_path = r"C:\Users\AKSHIT\Downloads\Samika Lomte Resume (1).pdf"
    
    print(f"🔍 Testing file upload with: {pdf_path}")
    
    if not os.path.exists(pdf_path):
        print(f"❌ File not found: {pdf_path}")
        return False
        
    file_size = os.path.getsize(pdf_path)
    print(f"📁 File size: {file_size} bytes ({file_size / 1024:.1f} KB)")
    
    try:
        with open(pdf_path, 'rb') as f:
            files = {'resume': ('Samika Lomte Resume (1).pdf', f, 'application/pdf')}
            
            print("📤 Sending POST request...")
            response = requests.post(
                'http://localhost:5000/api/score-resume',
                files=files,
                timeout=30
            )
            
            print(f"📥 Response status: {response.status_code}")
            print(f"📥 Response headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Success! Score: {data.get('score')}% ({data.get('quality_level')})")
                return True
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                print(f"Response body: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ Upload test failed: {e}")
        return False

def main():
    print("🧪 FLASK UPLOAD TESTING")
    print("=" * 40)
    
    # Test CORS first
    cors_ok = test_cors()
    print()
    
    # Test file upload
    upload_ok = test_file_upload()
    print()
    
    print("=" * 40)
    print("📋 RESULTS:")
    print(f"CORS Configuration: {'✅ OK' if cors_ok else '❌ FAILED'}")
    print(f"File Upload: {'✅ OK' if upload_ok else '❌ FAILED'}")
    
    if cors_ok and upload_ok:
        print("\n🎉 Everything is working!")
        print("The issue might be browser-specific or cache-related.")
        print("Try:")
        print("1. Hard refresh (Ctrl+Shift+R)")
        print("2. Clear browser cache")
        print("3. Try a different browser")
    else:
        print("\n🔧 Issues found. Check the error messages above.")

if __name__ == "__main__":
    main()