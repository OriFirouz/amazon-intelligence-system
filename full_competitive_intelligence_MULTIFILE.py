#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🚀 FULL COMPETITIVE INTELLIGENCE SYSTEM - MULTI-FILE VERSION
מערכת אינטליגנציה תחרותית מלאה - תמיכה בריבוי קבצים
"""

from flask import Flask, request, jsonify, send_file, render_template_string
from flask_socketio import SocketIO, emit
import pandas as pd
import json
import os
import sys
import time
import threading
from datetime import datetime
from bs4 import BeautifulSoup
import requests
from PIL import Image
import pytesseract
import io
import base64
import re
import numpy as np
import zipfile

# Selenium imports
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import undetected_chromedriver as uc

# Google Gemini AI
import google.generativeai as genai

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import Topics Extractor V2 (enhanced version)
try:
    from final_working_extractor_fixed_v2 import FinalWorkingExtractorV2 as FinalWorkingExtractor
    print("✅ Using enhanced V2 extractor")
except ImportError:
    from final_working_extractor import FinalWorkingExtractor
    print("⚠️ Using original extractor")

# Initialize Flask and SocketIO
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024  # 200MB for multiple files
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variables
GEMINI_API_KEY = "AIzaSyCjpqQexHI7SsSqsvrYOdZj6_98n2TMKZ0"
genai.configure(api_key=GEMINI_API_KEY)

# Use correct Gemini model
try:
    model = genai.GenerativeModel('gemini-pro-latest')
    print("✅ Using gemini-pro-latest")
except Exception as e:
    print(f"⚠️ Gemini AI not available: {e}")
    model = None

# Login status
logged_in = False
extractor_instance = None  # Global extractor instance - reused for all files!
processed_files = {}  # Store processed files: {original_filename: enriched_filename}

# HTML Template - UPDATED for multi-file support
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html dir="rtl" lang="he">
<head>
    <meta charset="UTF-8">
    <title>Amazon Competitive Intelligence - Multi-File</title>
    <script src="https://cdn.socket.io/4.5.0/socket.io.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
        }
        
        h1 {
            color: #764ba2;
            text-align: center;
            margin-bottom: 10px;
            font-size: 2.5em;
        }
        
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
            font-size: 1.2em;
        }
        
        .login-section {
            background: #f8f9fa;
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 30px;
            text-align: center;
        }
        
        .login-section.logged-in {
            background: #d4edda;
            border: 2px solid #28a745;
        }
        
        .button {
            background: #28a745;
            color: white;
            border: none;
            padding: 15px 40px;
            border-radius: 25px;
            font-size: 18px;
            cursor: pointer;
            margin: 10px;
            transition: all 0.3s ease;
        }
        
        .button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(0,0,0,0.2);
        }
        
        .upload-section {
            background: #f8f9fa;
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 30px;
            opacity: 0.5;
            pointer-events: none;
            transition: all 0.3s ease;
        }
        
        .upload-section.active {
            opacity: 1;
            pointer-events: all;
        }
        
        .upload-box {
            border: 3px dashed #667eea;
            border-radius: 15px;
            padding: 40px;
            text-align: center;
            margin: 20px 0;
            transition: all 0.3s ease;
        }
        
        .upload-box:hover {
            background: rgba(102, 126, 234, 0.05);
            border-color: #764ba2;
        }
        
        .upload-box.dragover {
            background: rgba(102, 126, 234, 0.1);
            border-color: #764ba2;
        }
        
        input[type="file"] {
            display: none;
        }
        
        .file-label {
            display: inline-block;
            padding: 12px 30px;
            background: #667eea;
            color: white;
            border-radius: 25px;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .file-label:hover {
            background: #764ba2;
        }
        
        .files-list {
            margin-top: 20px;
            text-align: right;
            max-height: 300px;
            overflow-y: auto;
        }
        
        .file-item {
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-radius: 10px;
            border: 2px solid #e9ecef;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .file-item.processing {
            border-color: #667eea;
            background: rgba(102, 126, 234, 0.05);
        }
        
        .file-item.completed {
            border-color: #28a745;
            background: rgba(40, 167, 69, 0.05);
        }
        
        .file-info-text {
            flex: 1;
        }
        
        .file-remove {
            background: #dc3545;
            color: white;
            border: none;
            padding: 5px 15px;
            border-radius: 15px;
            cursor: pointer;
            margin-left: 10px;
        }
        
        .file-download {
            background: #28a745;
            color: white;
            border: none;
            padding: 8px 20px;
            border-radius: 15px;
            cursor: pointer;
            margin-left: 10px;
        }
        
        .process-button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 20px 60px;
            border-radius: 30px;
            font-size: 20px;
            cursor: pointer;
            margin: 20px auto;
            display: block;
            transition: all 0.3s ease;
        }
        
        .process-button:hover:not(:disabled) {
            transform: translateY(-3px);
            box-shadow: 0 15px 30px rgba(0,0,0,0.3);
        }
        
        .process-button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .progress-section {
            display: none;
            margin-top: 30px;
        }
        
        .progress-section.active {
            display: block;
        }
        
        .current-file-info {
            text-align: center;
            font-size: 1.2em;
            color: #667eea;
            margin-bottom: 20px;
            font-weight: bold;
        }
        
        .progress-bar {
            background: #e9ecef;
            border-radius: 25px;
            height: 30px;
            overflow: hidden;
            margin: 20px 0;
        }
        
        .progress-fill {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            height: 100%;
            width: 0%;
            transition: width 0.5s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
        }
        
        .status-message {
            text-align: center;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 10px;
            margin: 10px 0;
        }
        
        .spinner {
            border: 5px solid #f3f3f3;
            border-top: 5px solid #667eea;
            border-radius: 50%;
            width: 60px;
            height: 60px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .results-section {
            display: none;
            margin-top: 30px;
            padding: 30px;
            background: #d4edda;
            border-radius: 15px;
        }
        
        .results-section.show {
            display: block;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
        
        .stat-number {
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
        }
        
        .stat-label {
            color: #666;
            margin-top: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Amazon Intelligence System</h1>
        <p class="subtitle">מערכת עיבוד ריבוי קבצים - Multi-File Processing</p>
        
        <!-- Login Section -->
        <div class="login-section" id="loginSection">
            <h2>🔐 שלב 1: התחברות ל-Seller Central</h2>
            <p>התחבר פעם אחת ועבד כמה קבצים שתרצה!</p>
            <button class="button" onclick="openSellerCentral()">
                פתח Seller Central בחלון חדש
            </button>
            <button class="button" id="confirmLoginBtn" style="display: none;" onclick="confirmLogin()">
                ✅ התחברתי - המשך
            </button>
            <div id="loginStatus"></div>
        </div>
        
        <!-- Upload Section -->
        <div class="upload-section" id="uploadSection">
            <h2>📤 שלב 2: העלאת קבצים (יכול להעלות מספר קבצים!)</h2>
            
            <div class="upload-box" id="dropZone">
                <div style="font-size: 3em;">📁</div>
                <h3>גרור קבצי CSV לכאן</h3>
                <p>או</p>
                <label for="fileInput" class="file-label">בחר קבצים (אפשר מספר)</label>
                <input type="file" id="fileInput" accept=".csv" multiple>
            </div>
            
            <div class="files-list" id="filesList"></div>
            
            <button class="process-button" id="processBtn" disabled onclick="startProcessing()">
                🚀 התחל עיבוד כל הקבצים
            </button>
        </div>
        
        <!-- Progress Section -->
        <div class="progress-section" id="progressSection">
            <div class="current-file-info" id="currentFileInfo"></div>
            <h2>⚙️ מעבד קבצים...</h2>
            <div class="progress-bar">
                <div class="progress-fill" id="progressBar">0%</div>
            </div>
            <div class="status-message" id="statusMessage">מתחיל עיבוד...</div>
            <div class="spinner"></div>
        </div>
        
        <!-- Results Section -->
        <div class="results-section" id="resultsSection">
            <h2>✅ כל הקבצים עובדו בהצלחה!</h2>
            <div class="stats-grid" id="statsGrid"></div>
            <div id="downloadLinks"></div>
        </div>
    </div>
    
    <script>
        const socket = io();
        let selectedFiles = [];
        let processedFilesData = {};
        
        socket.on('connect', function() {
            console.log('Connected to server');
        });
        
        socket.on('progress_update', function(data) {
            updateProgress(data.progress, data.message, data.current_file);
        });
        
        socket.on('file_completed', function(data) {
            markFileCompleted(data.filename, data.enriched_filename);
        });
        
        socket.on('all_files_completed', function(data) {
            showResults(data);
        });
        
        const dropZone = document.getElementById('dropZone');
        const fileInput = document.getElementById('fileInput');
        
        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        });
        
        dropZone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
        });
        
        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
            handleFiles(e.dataTransfer.files);
        });
        
        fileInput.addEventListener('change', (e) => {
            handleFiles(e.target.files);
        });
        
        function handleFiles(files) {
            for (let file of files) {
                if (file.type === 'text/csv' || file.name.endsWith('.csv')) {
                    selectedFiles.push(file);
                }
            }
            displayFilesList();
            
            if (selectedFiles.length > 0 && document.getElementById('loginSection').classList.contains('logged-in')) {
                document.getElementById('processBtn').disabled = false;
            }
        }
        
        function displayFilesList() {
            const filesList = document.getElementById('filesList');
            filesList.innerHTML = '<h3>קבצים להעלאה (' + selectedFiles.length + '):</h3>';
            
            selectedFiles.forEach((file, index) => {
                const fileItem = document.createElement('div');
                fileItem.className = 'file-item';
                fileItem.id = 'file-' + index;
                fileItem.innerHTML = `
                    <div class="file-info-text">
                        <strong>${file.name}</strong><br>
                        גודל: ${formatFileSize(file.size)}
                    </div>
                    <button class="file-remove" onclick="removeFile(${index})">הסר</button>
                `;
                filesList.appendChild(fileItem);
            });
        }
        
        function removeFile(index) {
            selectedFiles.splice(index, 1);
            displayFilesList();
            
            if (selectedFiles.length === 0) {
                document.getElementById('processBtn').disabled = true;
            }
        }
        
        function formatFileSize(bytes) {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
        }
        
        function openSellerCentral() {
            window.open('https://sellercentral.amazon.com/', '_blank');
            document.getElementById('confirmLoginBtn').style.display = 'inline-block';
            document.getElementById('loginStatus').innerHTML = 
                '<p style="color: orange; margin-top: 20px;">⏳ ממתין לאישור התחברות...</p>';
        }
        
        function confirmLogin() {
            fetch('/confirm_login', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'}
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    document.getElementById('loginSection').classList.add('logged-in');
                    document.getElementById('loginStatus').innerHTML = 
                        '<p style="color: green; margin-top: 20px;">✅ מחובר בהצלחה! Session פעיל לכל הקבצים</p>';
                    document.getElementById('uploadSection').classList.add('active');
                    
                    if (selectedFiles.length > 0) {
                        document.getElementById('processBtn').disabled = false;
                    }
                }
            });
        }
        
        function startProcessing() {
            if (selectedFiles.length === 0) {
                alert('אנא בחר לפחות קובץ אחד');
                return;
            }
            
            document.getElementById('progressSection').classList.add('active');
            document.getElementById('processBtn').disabled = true;
            
            // Process files one by one
            processNextFile(0);
        }
        
        function processNextFile(index) {
            if (index >= selectedFiles.length) {
                return; // All done
            }
            
            const file = selectedFiles[index];
            const fileItem = document.getElementById('file-' + index);
            fileItem.classList.add('processing');
            
            document.getElementById('currentFileInfo').textContent = 
                `מעבד קובץ ${index + 1} מתוך ${selectedFiles.length}: ${file.name}`;
            
            const formData = new FormData();
            formData.append('file', file);
            formData.append('file_index', index);
            formData.append('total_files', selectedFiles.length);
            
            fetch('/process_single_file', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    processedFilesData[file.name] = data;
                    fileItem.classList.remove('processing');
                    fileItem.classList.add('completed');
                    
                    // Add download button
                    const downloadBtn = document.createElement('button');
                    downloadBtn.className = 'file-download';
                    downloadBtn.textContent = '💾 הורד';
                    downloadBtn.onclick = () => downloadFile(data.enriched_filename);
                    fileItem.querySelector('.file-info-text').appendChild(downloadBtn);
                    
                    // Process next file
                    processNextFile(index + 1);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('שגיאה בעיבוד ' + file.name);
            });
        }
        
        function updateProgress(progress, message, currentFile) {
            document.getElementById('progressBar').style.width = progress + '%';
            document.getElementById('progressBar').textContent = progress + '%';
            document.getElementById('statusMessage').textContent = message;
            if (currentFile) {
                document.getElementById('currentFileInfo').textContent = 'מעבד: ' + currentFile;
            }
        }
        
        function markFileCompleted(filename, enrichedFilename) {
            console.log('File completed:', filename);
        }
        
        function showResults(data) {
            document.getElementById('progressSection').classList.remove('active');
            document.getElementById('resultsSection').classList.add('show');
            
            // Display stats
            const statsGrid = document.getElementById('statsGrid');
            statsGrid.innerHTML = `
                <div class="stat-card">
                    <div class="stat-number">${data.total_files}</div>
                    <div class="stat-label">קבצים עובדו</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${data.total_asins}</div>
                    <div class="stat-label">ASINs סה"כ</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${data.total_topics}</div>
                    <div class="stat-label">Topics שחולצו</div>
                </div>
            `;
        }
        
        function downloadFile(filename) {
            window.location.href = '/download/' + filename;
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    """Main page"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/confirm_login', methods=['POST'])
def confirm_login():
    """Confirm user has logged in to Seller Central - ONCE for all files"""
    global logged_in, extractor_instance
    logged_in = True
    
    # Initialize extractor ONCE
    if not extractor_instance:
        extractor_instance = FinalWorkingExtractor()
        extractor_instance.start_driver()
        extractor_instance.driver.get("https://sellercentral.amazon.com/")
        print("✅ Extractor initialized - will be reused for all files!")
    
    socketio.emit('login_confirmed', {'success': True})
    return jsonify({'success': True, 'message': 'Login confirmed - session active'})

# Scraping functions (same as before - no changes)
def scrape_amazon_with_selenium(asin):
    """Scrape Amazon data using Selenium"""
    try:
        print(f"🌐 Scraping {asin} with Selenium...")
        options = uc.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
        options.add_argument('--headless')
        
        driver = uc.Chrome(options=options)
        driver.implicitly_wait(10)
        
        url = f"https://www.amazon.com/dp/{asin}"
        driver.get(url)
        time.sleep(3)
        
        result = {'title': '', 'bullets': [], 'main_image': ''}
        
        try:
            title_element = driver.find_element(By.ID, 'productTitle')
            result['title'] = title_element.text.strip()
        except:
            pass
        
        try:
            bullets = []
            feature_div = driver.find_element(By.ID, 'feature-bullets')
            bullet_elements = feature_div.find_elements(By.CSS_SELECTOR, 'span.a-list-item')
            for bullet in bullet_elements:
                text = bullet.text.strip()
                if text and not text.startswith('Make sure'):
                    bullets.append(text)
            result['bullets'] = bullets[:5]
        except:
            pass
        
        try:
            img_element = driver.find_element(By.ID, 'landingImage')
            result['main_image'] = img_element.get_attribute('src')
        except:
            pass
        
        driver.quit()
        return result
    except Exception as e:
        print(f"  ❌ Selenium error: {e}")
        if 'driver' in locals():
            driver.quit()
        return None

def scrape_amazon_with_requests(asin):
    """Fallback scraping"""
    try:
        url = f"https://www.amazon.com/dp/{asin}"
        headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        result = {'title': '', 'bullets': [], 'main_image': ''}
        
        title = soup.find('span', {'id': 'productTitle'})
        if title:
            result['title'] = title.text.strip()
        
        bullets = []
        feature_div = soup.find('div', {'id': 'feature-bullets'})
        if feature_div:
            for span in feature_div.find_all('span', {'class': 'a-list-item'}):
                text = span.text.strip()
                if text and not text.startswith('Make sure'):
                    bullets.append(text)
        result['bullets'] = bullets[:5]
        
        img = soup.find('img', {'id': 'landingImage'})
        if img:
            result['main_image'] = img.get('src', '')
        
        return result
    except:
        return None

def scrape_amazon_data(asin):
    """Main scraping with fallback"""
    result = scrape_amazon_with_selenium(asin)
    if not result or not result.get('title'):
        result = scrape_amazon_with_requests(asin)
    if not result or not result.get('title'):
        result = {'title': f'[Title not available]', 'bullets': [], 'main_image': ''}
    return result

def analyze_with_gemini(text_data):
    """Analyze with Gemini AI"""
    if not model:
        return {"marketing_claims": [], "key_attributes": [], "competitive_advantages": []}
    try:
        prompt = f"""
        Analyze this Amazon product and extract:
        1. Marketing Claims
        2. Key Attributes  
        3. Competitive Advantages
        
        Title: {text_data.get('title', '')}
        Bullets: {json.dumps(text_data.get('bullets', []))}
        
        Return ONLY valid JSON:
        {{"marketing_claims": ["..."], "key_attributes": ["..."], "competitive_advantages": ["..."]}}
        """
        response = model.generate_content(prompt)
        text = response.text.strip().replace('```json', '').replace('```', '').strip()
        try:
            return json.loads(text)
        except:
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
    except:
        pass
    return {"marketing_claims": [], "key_attributes": [], "competitive_advantages": []}

def analyze_image_with_ocr(image_url):
    """OCR analysis"""
    try:
        response = requests.get(image_url, timeout=10)
        img = Image.open(io.BytesIO(response.content))
        text = pytesseract.image_to_string(img)[:2000]
        
        if model and text.strip():
            prompt = f"Extract key product info (max 3 points): {text}"
            response = model.generate_content(prompt)
            return response.text[:500]
        return text[:500]
    except:
        return "[Image analysis failed]"

def extract_topics_for_asin(asin):
    """Extract topics - DO NOT MODIFY"""
    global extractor_instance
    try:
        if not extractor_instance:
            return None
        
        results = extractor_instance.process_asin(asin)
        positive_count = len(results.get('positive_topics', []))
        negative_count = len(results.get('negative_topics', []))
        
        return {
            'positive_topics': results.get('positive_topics', []),
            'negative_topics': results.get('negative_topics', []),
            'total_topics': positive_count + negative_count,
            'positive_count': positive_count,
            'negative_count': negative_count
        }
    except Exception as e:
        print(f"Topics error: {e}")
        return None

@app.route('/process_single_file', methods=['POST'])
def process_single_file():
    """Process a single file - called multiple times"""
    global extractor_instance, processed_files
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file'}), 400
        
        file = request.files['file']
        file_index = int(request.form.get('file_index', 0))
        total_files = int(request.form.get('total_files', 1))
        
        print(f"\n{'='*70}")
        print(f"📂 Processing file {file_index + 1}/{total_files}: {file.filename}")
        print(f"{'='*70}\n")
        
        # Read CSV
        df = pd.read_csv(file)
        
        if 'ASIN' not in df.columns:
            return jsonify({'error': 'No ASIN column'}), 400
        
        df = df.dropna(subset=['ASIN'])
        df['ASIN'] = df['ASIN'].astype(str).str.strip()
        
        total_asins = len(df)
        results = []
        
        # Process each ASIN
        for idx, row in df.iterrows():
            asin = row['ASIN']
            progress = int((idx + 1) / total_asins * 100)
            
            print(f"\n📦 [{idx+1}/{total_asins}] {asin}")
            
            socketio.emit('progress_update', {
                'progress': progress,
                'message': f'ASIN {idx+1}/{total_asins}: {asin}',
                'current_file': file.filename
            })
            
            result = row.to_dict()
            
            # Scrape Amazon
            amazon_data = scrape_amazon_data(asin)
            if amazon_data:
                result['title'] = str(amazon_data['title'])
                result['bullets'] = json.dumps(amazon_data['bullets'])
                result['main_image'] = str(amazon_data.get('main_image', ''))
                
                # Gemini AI
                ai_analysis = analyze_with_gemini(amazon_data)
                if ai_analysis:
                    result['marketing_claims'] = json.dumps(ai_analysis.get('marketing_claims', []))
                    result['key_attributes'] = json.dumps(ai_analysis.get('key_attributes', []))
                    result['competitive_advantages'] = json.dumps(ai_analysis.get('competitive_advantages', []))
                
                # OCR
                if amazon_data.get('main_image'):
                    result['image_analysis'] = str(analyze_image_with_ocr(amazon_data['main_image']))
            
            # Topics
            topics_data = extract_topics_for_asin(asin)
            if topics_data:
                result['positive_topics'] = json.dumps(topics_data['positive_topics'])
                result['negative_topics'] = json.dumps(topics_data['negative_topics'])
                result['total_topics'] = int(topics_data['total_topics'])
                result['positive_topics_count'] = int(topics_data['positive_count'])
                result['negative_topics_count'] = int(topics_data['negative_count'])
            
            results.append(result)
            time.sleep(2)
        
        # Save file
        result_df = pd.DataFrame(results)
        for col in ['title', 'bullets', 'positive_topics', 'negative_topics', 
                   'marketing_claims', 'key_attributes', 'competitive_advantages', 
                   'image_analysis', 'main_image']:
            if col in result_df.columns:
                result_df[col] = result_df[col].astype(str)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        original_name = os.path.splitext(file.filename)[0]
        output_file = f'ENRICHED_{original_name}_{timestamp}.csv'
        result_df.to_csv(output_file, index=False)
        
        processed_files[file.filename] = output_file
        
        print(f"\n✅ File {file.filename} completed! Saved as: {output_file}\n")
        
        # Calculate stats
        stats = {
            'total_asins': len(result_df),
            'total_topics': int(result_df['total_topics'].sum()) if 'total_topics' in result_df.columns else 0,
        }
        
        socketio.emit('file_completed', {
            'filename': file.filename,
            'enriched_filename': output_file,
            'stats': stats
        })
        
        # Check if this was the last file
        if file_index == total_files - 1:
            all_stats = {
                'total_files': total_files,
                'total_asins': sum([pd.read_csv(f)['total_topics'].count() for f in processed_files.values()]),
                'total_topics': sum([pd.read_csv(f)['total_topics'].sum() for f in processed_files.values()])
            }
            socketio.emit('all_files_completed', all_stats)
        
        return jsonify({
            'success': True,
            'enriched_filename': output_file,
            'stats': stats
        })
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    """Download a specific enriched file"""
    try:
        return send_file(filename, 
                        mimetype='text/csv',
                        as_attachment=True,
                        download_name=filename)
    except:
        return jsonify({'error': 'File not found'}), 404

@app.route('/cleanup', methods=['POST'])
def cleanup():
    """Clean up resources"""
    global extractor_instance
    if extractor_instance and hasattr(extractor_instance, 'driver'):
        extractor_instance.driver.quit()
        extractor_instance = None
    return jsonify({'success': True})

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🚀 AMAZON INTELLIGENCE SYSTEM - MULTI-FILE VERSION")
    print("="*70)
    print("\n✨ New Features:")
    print("  • Upload multiple CSV files at once")
    print("  • Single Seller Central login for all files")
    print("  • Process files sequentially")
    print("  • Download each enriched file separately")
    print("  • Reuse browser session = faster processing!")
    print("\n" + "="*70)
    print("\n🌐 Opening at: http://localhost:5001")
    print("\n💡 Instructions:")
    print("  1. Open: http://localhost:5001")
    print("  2. Login to Seller Central ONCE")
    print("  3. Upload multiple CSV files (drag or select)")
    print("  4. Click 'Start Processing All Files'")
    print("  5. Download each enriched file when ready")
    print("\n" + "="*70 + "\n")
    
    socketio.run(app, debug=True, host='0.0.0.0', port=5001)
