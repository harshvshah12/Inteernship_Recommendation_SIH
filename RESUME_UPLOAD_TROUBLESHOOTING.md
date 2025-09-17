# Resume Upload Troubleshooting Guide

## Overview
The internship recommendation system now includes enhanced error handling and debugging capabilities for resume uploads. This guide helps resolve common issues.

## ✅ System Status
Based on testing, the resume scoring system is working correctly:
- ✓ Resume scorer module functions properly
- ✓ Flask API endpoint `/api/score-resume` responds correctly  
- ✓ Error handling provides specific error messages
- ✓ Frontend displays backend error messages properly

## 🔍 Common Issues and Solutions

### 1. "Failed to analyze resume" Error
**Possible Causes:**
- File is not a valid PDF, DOC, or DOCX format
- File is corrupted or damaged
- File is too small (less than reasonable content)
- File is password-protected
- File has unusual formatting that prevents reading

**Solutions:**
- Ensure the file is a valid PDF, DOC, or DOCX document
- Try saving the document in a different format
- Check that the file opens correctly in other applications
- Remove password protection if present
- Ensure the file has substantial text content

### 2. "Unsupported file type" Error
**Cause:** File extension is not PDF, DOC, or DOCX

**Solution:** 
- Save your resume as PDF (recommended), DOC, or DOCX format
- Check that the file extension matches the actual file format

### 3. "Resume file is too large" Error
**Cause:** File size exceeds 16MB limit

**Solution:**
- Compress the PDF or reduce image quality
- Remove unnecessary images or graphics
- Split multi-document files

### 4. "Resume file is empty" Error
**Cause:** File has no readable content

**Solution:**
- Ensure the document contains text content
- Check that the file isn't just images without OCR text
- Verify the document saved correctly

### 5. "Password protected file" Error
**Cause:** PDF or DOC file requires a password

**Solution:**
- Remove password protection before uploading
- Save as a new unprotected document

## 🧪 Testing Your Resume Files

### Method 1: Use the Debug Script
```bash
python test_resume_scoring.py
```
This will test the system and help identify issues.

### Method 2: Test API Directly
You can test the API endpoint using curl:
```bash
curl -X POST -F "resume=@your_resume.pdf" http://localhost:5000/api/score-resume
```

### Method 3: Check File Properties
Verify your resume file:
- **Size**: Should be 0.1MB - 5MB for optimal scoring
- **Pages**: 1-3 pages recommended  
- **Content**: Should contain readable text, not just images
- **Format**: Must be actual PDF/DOC/DOCX, not renamed text files

## 📊 Understanding Resume Quality Scores

The system evaluates resumes on:

1. **File Format (15%)**: PDF scores highest, then DOCX, then DOC
2. **File Size (15%)**: 0.1-5MB is optimal
3. **Page Count (25%)**: 1-3 pages ideal (2 pages optimal)
4. **Content Length (30%)**: Sufficient text content for the page count
5. **Structure (15%)**: Document has readable content and good organization

### Score Ranges:
- **85-100%**: Excellent - Provides maximum boost to recommendations
- **75-84%**: Good - Provides moderate boost to recommendations  
- **60-74%**: Fair - Provides small boost to recommendations
- **Below 60%**: Needs Improvement - Minimal impact on recommendations

## 🛠️ Debugging Steps

### Step 1: Check Flask App Logs
Run the Flask app and look for debug messages:
```bash
python app.py
```
Upload a resume and check for `[DEBUG]` messages in the console.

### Step 2: Verify File Upload
Check that:
- Flask app is running on localhost:5000
- Upload folder exists and is writable
- File size is within limits

### Step 3: Test Different Files
Try uploading:
- A simple PDF created from Word
- A DOCX file with basic formatting
- Files of different sizes

### Step 4: Check Browser Console
Open browser Developer Tools (F12) and check for JavaScript errors during upload.

## 📋 Best Practices for Resume Files

### ✅ Recommended:
- PDF format saved from Word/Google Docs
- 1-2 pages in length
- Clear section headers (Education, Skills, Experience)
- Readable fonts and formatting
- File size 0.5-2MB
- Descriptive filename

### ❌ Avoid:
- Scanned images without OCR text
- Password-protected files
- Files with only images/graphics
- Extremely large files (>5MB)
- Files with unusual fonts or formatting
- Corrupted or damaged files

## 🔧 Advanced Troubleshooting

If issues persist:

1. **Check Python Dependencies:**
   ```bash
   pip install PyPDF2 python-docx flask werkzeug
   ```

2. **Verify File System Permissions:**
   - Ensure upload folder is writable
   - Check that temporary files can be created

3. **Test with Known Good File:**
   - Create a simple resume in Word
   - Save as PDF
   - Test upload

4. **Check for Antivirus Interference:**
   - Some antivirus software blocks file uploads
   - Temporarily disable or add exception

## 📞 Still Having Issues?

If problems continue after following this guide:

1. Run the test script: `python test_resume_scoring.py`
2. Check the specific error message from the enhanced error handling
3. Verify the Flask app debug logs
4. Try uploading a different resume file format

The system now provides detailed error messages that should help identify the specific issue with resume uploads.