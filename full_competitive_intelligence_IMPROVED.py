#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🚀 FULL COMPETITIVE INTELLIGENCE SYSTEM - IMPROVED VERSION
מערכת אינטליגנציה תחרותית מלאה - גרסה משופרת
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
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variables
GEMINI_API_KEY = "AIzaSyCjpqQexHI7SsSqsvrYOdZj6_98n2TMKZ0"
genai.configure(api_key=GEMINI_API_KEY)

# ✅ FIXED: Use correct Gemini model - gemini-pro-latest
try:
    model = genai.GenerativeModel('gemini-pro-latest')
    print("✅ Using gemini-pro-latest")
except Exception as e:
    print(f"⚠️ Gemini AI not available: {e}")
    model = None

# Login status
logged_in = False
current_progress = 0
total_items = 0
extractor_instance = None  # Global extractor instance

# HTML Template (same as before)
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html dir="rtl" lang="he">
<head>
    <meta charset="UTF-8">
    <title>Amazon Competitive Intelligence System</title>
    <script src="https://cdn.socket.io/4.5.0/socket.io.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
        }
        
        h1 {
            color: #764ba2;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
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
        
        .login-button {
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
        
        .login-button:hover {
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
        
        .file-info {
            margin-top: 20px;
            padding: 15px;
            background: white;
            border-radius: 10px;
            display: none;
        }
        
        .file-info.show {
            display: block;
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
        
        .features {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }
        
        .feature-card {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 20px;
            border-radius: 15px;
            text-align: center;
            transition: transform 0.3s ease;
        }
        
        .feature-card:hover {
            transform: translateY(-5px);
        }
        
        .feature-icon {
            font-size: 2em;
            margin-bottom: 10px;
        }
        
        .feature-number {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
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
        
        .download-button {
            background: #28a745;
            color: white;
            border: none;
            padding: 15px 40px;
            border-radius: 25px;
            font-size: 18px;
            cursor: pointer;
            margin: 10px auto;
            display: block;
            transition: all 0.3s ease;
        }
        
        .download-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(0,0,0,0.2);
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Amazon Competitive Intelligence System</h1>
        
        <!-- Login Section -->
        <div class="login-section" id="loginSection">
            <h2>🔐 שלב 1: התחברות ל-Seller Central</h2>
            <p>יש להתחבר ל-Seller Central כדי לגשת לנתוני Topics</p>
            <button class="login-button" onclick="openSellerCentral()">
                פתח Seller Central בחלון חדש
            </button>
            <button class="login-button" id="confirmLoginBtn" style="display: none;" onclick="confirmLogin()">
                ✅ התחברתי - המשך
            </button>
            <div id="loginStatus"></div>
        </div>
        
        <!-- Upload Section -->
        <div class="upload-section" id="uploadSection">
            <h2>📤 שלב 2: העלאת קובץ Helium 10</h2>
            
            <div class="upload-box" id="dropZone">
                <div class="feature-icon">📁</div>
                <h3>גרור קובץ CSV לכאן</h3>
                <p>או</p>
                <label for="fileInput" class="file-label">בחר קובץ</label>
                <input type="file" id="fileInput" accept=".csv">
                
                <div class="file-info" id="fileInfo">
                    <strong>קובץ נבחר:</strong> <span id="fileName"></span><br>
                    <strong>גודל:</strong> <span id="fileSize"></span><br>
                    <strong>שורות:</strong> <span id="rowCount"></span>
                </div>
            </div>
            
            <button class="process-button" id="processBtn" disabled onclick="startProcessing()">
                🚀 התחל עיבוד מלא
            </button>
        </div>
        
        <!-- Features Display -->
        <div class="features">
            <div class="feature-card">
                <div class="feature-icon">📊</div>
                <div>גריפת נתונים</div>
                <div class="feature-number">Selenium</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🎯</div>
                <div>Topics</div>
                <div class="feature-number">100%</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🤖</div>
                <div>ניתוח AI</div>
                <div class="feature-number">Gemini Pro</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🖼️</div>
                <div>ניתוח תמונות</div>
                <div class="feature-number">OCR</div>
            </div>
        </div>
        
        <!-- Progress Section -->
        <div class="progress-section" id="progressSection">
            <h2>⚙️ מעבד נתונים...</h2>
            <div class="progress-bar">
                <div class="progress-fill" id="progressBar">0%</div>
            </div>
            <div class="status-message" id="statusMessage">מתחיל עיבוד...</div>
            <div class="spinner"></div>
        </div>
        
        <!-- Results Section -->
        <div class="results-section" id="resultsSection">
            <h2>✅ העיבוד הושלם בהצלחה!</h2>
            <div id="resultsInfo"></div>
            <button class="download-button" onclick="downloadResults()">
                💾 הורד קובץ מועשר
            </button>
        </div>
    </div>
    
    <script>
        // Initialize Socket.IO
        const socket = io();
        
        // Socket event listeners
        socket.on('connect', function() {
            console.log('Connected to server');
        });
        
        socket.on('progress_update', function(data) {
            updateProgress(data.progress, data.message);
        });
        
        socket.on('processing_complete', function(data) {
            showResults(data);
        });
        
        // File upload variables
        let selectedFile = null;
        let processedFileUrl = null;
        
        // Drag and drop functionality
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
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFile(files[0]);
            }
        });
        
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFile(e.target.files[0]);
            }
        });
        
        function handleFile(file) {
            if (file.type !== 'text/csv' && !file.name.endsWith('.csv')) {
                alert('אנא בחר קובץ CSV בלבד');
                return;
            }
            
            selectedFile = file;
            document.getElementById('fileName').textContent = file.name;
            document.getElementById('fileSize').textContent = formatFileSize(file.size);
            document.getElementById('fileInfo').classList.add('show');
            
            // Read file to count rows
            const reader = new FileReader();
            reader.onload = function(e) {
                const lines = e.target.result.split('\\n');
                document.getElementById('rowCount').textContent = lines.length - 1; // Minus header
            };
            reader.readAsText(file);
            
            // Enable process button if logged in
            if (document.getElementById('loginSection').classList.contains('logged-in')) {
                document.getElementById('processBtn').disabled = false;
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
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    document.getElementById('loginSection').classList.add('logged-in');
                    document.getElementById('loginStatus').innerHTML = 
                        '<p style="color: green; margin-top: 20px;">✅ מחובר בהצלחה!</p>';
                    document.getElementById('uploadSection').classList.add('active');
                    
                    // Enable process button if file is selected
                    if (selectedFile) {
                        document.getElementById('processBtn').disabled = false;
                    }
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('שגיאה באישור התחברות');
            });
        }
        
        function startProcessing() {
            if (!selectedFile) {
                alert('אנא בחר קובץ תחילה');
                return;
            }
            
            const formData = new FormData();
            formData.append('file', selectedFile);
            
            document.getElementById('progressSection').classList.add('active');
            document.getElementById('processBtn').disabled = true;
            
            fetch('/process', {
                method: 'POST',
                body: formData
            })
            .then(response => response.blob())
            .then(blob => {
                // Create download URL
                processedFileUrl = window.URL.createObjectURL(blob);
                showResults({
                    success: true,
                    filename: `ENRICHED_${new Date().toISOString().slice(0,10)}.csv`
                });
            })
            .catch(error => {
                console.error('Error:', error);
                alert('שגיאה בעיבוד הקובץ: ' + error);
                document.getElementById('progressSection').classList.remove('active');
                document.getElementById('processBtn').disabled = false;
            });
        }
        
        function updateProgress(progress, message) {
            document.getElementById('progressBar').style.width = progress + '%';
            document.getElementById('progressBar').textContent = progress + '%';
            document.getElementById('statusMessage').textContent = message;
        }
        
        function showResults(data) {
            document.getElementById('progressSection').classList.remove('active');
            document.getElementById('resultsSection').classList.add('show');
            
            if (data.stats) {
                document.getElementById('resultsInfo').innerHTML = `
                    <p><strong>ASINs שעובדו:</strong> ${data.stats.total_asins}</p>
                    <p><strong>Topics שחולצו:</strong> ${data.stats.total_topics}</p>
                    <p><strong>Positive Topics:</strong> ${data.stats.positive_topics}</p>
                    <p><strong>Negative Topics:</strong> ${data.stats.negative_topics}</p>
                `;
            }
        }
        
        function downloadResults() {
            if (processedFileUrl) {
                const a = document.createElement('a');
                a.href = processedFileUrl;
                a.download = `ENRICHED_${new Date().toISOString().slice(0,10)}.csv`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
            }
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
    """Confirm user has logged in to Seller Central"""
    global logged_in, extractor_instance
    logged_in = True
    
    # Initialize extractor once when logged in
    if not extractor_instance:
        extractor_instance = FinalWorkingExtractor()
        extractor_instance.start_driver()
        # Navigate to Seller Central
        extractor_instance.driver.get("https://sellercentral.amazon.com/")
        print("✅ Extractor initialized and ready")
    
    socketio.emit('login_confirmed', {'success': True})
    return jsonify({'success': True, 'message': 'Login confirmed'})

# ✅ IMPROVED: Selenium-based scraping function
def scrape_amazon_with_selenium(asin):
    """
    Scrape Amazon data using Selenium for better success rate
    """
    try:
        print(f"🌐 Scraping {asin} with Selenium...")
        
        # Setup Chrome options
        options = uc.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
        options.add_argument('--headless')  # Run in background
        
        # Create driver
        driver = uc.Chrome(options=options)
        driver.implicitly_wait(10)
        
        # Navigate to product page
        url = f"https://www.amazon.com/dp/{asin}"
        driver.get(url)
        time.sleep(3)
        
        result = {
            'title': '',
            'bullets': [],
            'main_image': ''
        }
        
        # Extract title
        try:
            title_element = driver.find_element(By.ID, 'productTitle')
            result['title'] = title_element.text.strip()
            print(f"  ✅ Title: {result['title'][:50]}...")
        except:
            print("  ⚠️ Title not found")
        
        # Extract bullets
        try:
            bullets = []
            feature_div = driver.find_element(By.ID, 'feature-bullets')
            bullet_elements = feature_div.find_elements(By.CSS_SELECTOR, 'span.a-list-item')
            
            for bullet in bullet_elements:
                text = bullet.text.strip()
                if text and not text.startswith('Make sure') and not text.startswith('Note:'):
                    bullets.append(text)
            
            if not bullets:
                # Try alternative selector
                bullet_elements = driver.find_elements(By.CSS_SELECTOR, 'ul.a-unordered-list.a-vertical.a-spacing-mini span.a-list-item')
                for bullet in bullet_elements:
                    text = bullet.text.strip()
                    if text:
                        bullets.append(text)
            
            result['bullets'] = bullets[:5]  # Take first 5
            print(f"  ✅ Bullets: {len(result['bullets'])} found")
        except:
            print("  ⚠️ Bullets not found")
        
        # Extract main image
        try:
            img_element = driver.find_element(By.ID, 'landingImage')
            result['main_image'] = img_element.get_attribute('src')
            print(f"  ✅ Image URL captured")
        except:
            try:
                img_element = driver.find_element(By.CSS_SELECTOR, '#imageBlock img')
                result['main_image'] = img_element.get_attribute('src')
                print(f"  ✅ Image URL captured (alt method)")
            except:
                print("  ⚠️ Image not found")
        
        driver.quit()
        return result
        
    except Exception as e:
        print(f"  ❌ Selenium scraping failed: {e}")
        if 'driver' in locals():
            driver.quit()
        return None

def scrape_amazon_with_requests(asin):
    """
    Fallback: Scrape with requests library
    """
    try:
        print(f"🌐 Scraping {asin} with requests (fallback)...")
        
        url = f"https://www.amazon.com/dp/{asin}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        result = {
            'title': '',
            'bullets': [],
            'main_image': ''
        }
        
        # Extract title
        title = soup.find('span', {'id': 'productTitle'})
        if title:
            result['title'] = title.text.strip()
        
        # Extract bullets
        bullets = []
        feature_div = soup.find('div', {'id': 'feature-bullets'})
        if feature_div:
            for span in feature_div.find_all('span', {'class': 'a-list-item'}):
                text = span.text.strip()
                if text and not text.startswith('Make sure'):
                    bullets.append(text)
        
        result['bullets'] = bullets[:5]
        
        # Extract main image
        img = soup.find('img', {'id': 'landingImage'})
        if img:
            result['main_image'] = img.get('src', '')
        
        return result
        
    except Exception as e:
        print(f"  ❌ Requests scraping failed: {e}")
        return None

def scrape_amazon_data(asin):
    """
    Main scraping function with Selenium primary and requests fallback
    """
    # Try Selenium first
    result = scrape_amazon_with_selenium(asin)
    
    # If failed, try requests
    if not result or not result.get('title'):
        print("  🔄 Trying fallback method...")
        result = scrape_amazon_with_requests(asin)
    
    # Final check and defaults
    if not result or not result.get('title'):
        print(f"  ⚠️ Could not scrape {asin}, using defaults")
        result = {
            'title': f'[Title not available for {asin}]',
            'bullets': [],
            'main_image': ''
        }
    
    return result

def analyze_with_gemini(text_data):
    """Analyze text with Gemini AI"""
    if not model:
        print("⚠️ Gemini model not available")
        return None
        
    try:
        prompt = f"""
        Analyze this Amazon product listing and extract:
        1. Marketing Claims (unique selling points)
        2. Key Attributes (main features)
        3. Competitive Advantages
        
        Product Title: {text_data.get('title', '')}
        Bullets: {json.dumps(text_data.get('bullets', []))}
        
        Return ONLY valid JSON in this exact format:
        {{
            "marketing_claims": ["claim1", "claim2"],
            "key_attributes": ["attr1", "attr2"],
            "competitive_advantages": ["adv1", "adv2"]
        }}
        """
        
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # Remove markdown code blocks if present
        text = text.replace('```json', '').replace('```', '').strip()
        
        # Try to parse JSON
        try:
            return json.loads(text)
        except:
            # Try to extract JSON from text
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                print("⚠️ Could not parse Gemini response")
                return {
                    "marketing_claims": [],
                    "key_attributes": [],
                    "competitive_advantages": []
                }
    except Exception as e:
        print(f"Gemini error: {e}")
        return {
            "marketing_claims": [],
            "key_attributes": [],
            "competitive_advantages": []
        }

def analyze_image_with_ocr(image_url):
    """Analyze image with OCR and Gemini"""
    try:
        print(f"  🖼️ Analyzing image with OCR...")
        
        # Download image
        response = requests.get(image_url, timeout=10)
        img = Image.open(io.BytesIO(response.content))
        
        # OCR
        text = pytesseract.image_to_string(img)
        
        # Limit to 2000 characters
        text = text[:2000] if len(text) > 2000 else text
        
        if not text.strip():
            return "[No text found in image]"
        
        if model:
            # Analyze with Gemini
            prompt = f"""
            Extract key product information from this image text (max 3 bullet points):
            {text}
            
            Focus on: product features, benefits, specifications
            Be concise.
            """
            
            response = model.generate_content(prompt)
            return response.text[:500]  # Limit response
        else:
            return text[:500]  # Just return OCR text
        
    except Exception as e:
        print(f"  ⚠️ Image analysis error: {e}")
        return "[Image analysis failed]"

def extract_topics_for_asin(asin):
    """Extract topics using the working extractor - DO NOT MODIFY"""
    global extractor_instance
    
    try:
        if not extractor_instance:
            extractor_instance = FinalWorkingExtractor()
            extractor_instance.start_driver()
            extractor_instance.driver.get("https://sellercentral.amazon.com/")
            print("⏳ Please login to Seller Central...")
            time.sleep(15)
        
        # Process the ASIN
        results = extractor_instance.process_asin(asin)
        
        # Make topics count dynamic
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
        print(f"Topics extraction error for {asin}: {e}")
        return None

@app.route('/process', methods=['POST'])
def process_file():
    """Process uploaded CSV file"""
    global extractor_instance
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read CSV
        df = pd.read_csv(file)
        
        if 'ASIN' not in df.columns:
            return jsonify({'error': 'File must contain ASIN column'}), 400
        
        # Clean data
        df = df.dropna(subset=['ASIN'])
        df['ASIN'] = df['ASIN'].astype(str).str.strip()
        
        total_items = len(df)
        results = []
        
        print(f"\n{'='*70}")
        print(f"🚀 Starting processing of {total_items} ASINs")
        print(f"{'='*70}\n")
        
        # Process each ASIN
        for idx, row in df.iterrows():
            asin = row['ASIN']
            progress = int((idx + 1) / total_items * 100)
            
            print(f"\n📦 [{idx+1}/{total_items}] Processing: {asin}")
            
            # Emit progress update
            socketio.emit('progress_update', {
                'progress': progress,
                'message': f'Processing ASIN {idx+1}/{total_items}: {asin}'
            })
            
            # Create result row - start with original data
            result = row.to_dict()
            
            # 1. Scrape Amazon data
            print("  🌐 Step 1: Scraping Amazon...")
            amazon_data = scrape_amazon_data(asin)
            
            if amazon_data:
                # ✅ FIXED: Ensure title and bullets are saved as strings
                result['title'] = str(amazon_data['title']) if amazon_data['title'] else ''
                result['bullets'] = json.dumps(amazon_data['bullets']) if amazon_data['bullets'] else '[]'
                result['main_image'] = str(amazon_data.get('main_image', ''))
                
                print(f"  ✅ Title: {result['title'][:50]}...")
                print(f"  ✅ Bullets: {len(amazon_data['bullets'])} items")
                
                # 2. Analyze with Gemini
                print("  🤖 Step 2: Analyzing with Gemini AI...")
                ai_analysis = analyze_with_gemini(amazon_data)
                
                if ai_analysis:
                    result['marketing_claims'] = json.dumps(ai_analysis.get('marketing_claims', []))
                    result['key_attributes'] = json.dumps(ai_analysis.get('key_attributes', []))
                    result['competitive_advantages'] = json.dumps(ai_analysis.get('competitive_advantages', []))
                    print(f"  ✅ AI Analysis complete")
                
                # 3. Analyze image
                if amazon_data.get('main_image'):
                    print("  🖼️ Step 3: OCR Image Analysis...")
                    image_text = analyze_image_with_ocr(amazon_data['main_image'])
                    result['image_analysis'] = str(image_text) if image_text else ''
                    print(f"  ✅ Image analyzed")
            
            # 4. Extract Topics (DO NOT MODIFY - this works!)
            print("  🎯 Step 4: Extracting Topics...")
            topics_data = extract_topics_for_asin(asin)
            
            if topics_data:
                result['positive_topics'] = json.dumps(topics_data['positive_topics'])
                result['negative_topics'] = json.dumps(topics_data['negative_topics'])
                result['total_topics'] = int(topics_data['total_topics'])
                result['positive_topics_count'] = int(topics_data['positive_count'])
                result['negative_topics_count'] = int(topics_data['negative_count'])
                print(f"  ✅ Topics: {topics_data['total_topics']} total ({topics_data['positive_count']} positive, {topics_data['negative_count']} negative)")
            
            results.append(result)
            print(f"  ✅ ASIN {asin} completed!\n")
            
            # Small delay between ASINs
            time.sleep(2)
        
        # Save results
        result_df = pd.DataFrame(results)
        
        # ✅ ENSURE all columns are proper types before saving
        for col in result_df.columns:
            if col in ['title', 'bullets', 'positive_topics', 'negative_topics', 
                      'marketing_claims', 'key_attributes', 'competitive_advantages', 
                      'image_analysis', 'main_image']:
                result_df[col] = result_df[col].astype(str)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f'COMPLETE_ANALYSIS_{timestamp}.csv'
        result_df.to_csv(output_file, index=False)
        
        print(f"\n{'='*70}")
        print(f"✅ Processing complete! File saved: {output_file}")
        print(f"{'='*70}\n")
        
        # Calculate statistics
        stats = {
            'total_asins': int(len(result_df)),
            'total_topics': int(result_df['total_topics'].sum()) if 'total_topics' in result_df.columns else 0,
            'positive_topics': int(result_df['positive_topics_count'].sum()) if 'positive_topics_count' in result_df.columns else 0,
            'negative_topics': int(result_df['negative_topics_count'].sum()) if 'negative_topics_count' in result_df.columns else 0
        }
        
        # Emit completion
        socketio.emit('processing_complete', {
            'success': True,
            'filename': output_file,
            'stats': stats
        })
        
        return send_file(output_file, 
                        mimetype='text/csv',
                        as_attachment=True,
                        download_name=output_file)
        
    except Exception as e:
        print(f"\n❌ Processing error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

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
    print("🚀 AMAZON INTELLIGENCE SYSTEM - IMPROVED VERSION")
    print("="*70)
    print("\n✅ Improvements:")
    print("  • Gemini Model: gemini-pro-latest (FIXED)")
    print("  • Scraping: Selenium primary + requests fallback (IMPROVED)")
    print("  • Title/Bullets: Forced string type (FIXED)")
    print("  • Topics: Enhanced extractor (WORKING)")
    print("  • OCR: Image analysis with Tesseract (WORKING)")
    print("  • AI Analysis: Gemini Pro latest (IMPROVED)")
    print("\n" + "="*70)
    print("\n🌐 Opening at: http://localhost:5001")
    print("\n💡 Instructions:")
    print("  1. Open: http://localhost:5001")
    print("  2. Click 'Open Seller Central' and login")
    print("  3. Click '✅ I'm logged in'")
    print("  4. Upload CSV with ASIN column")
    print("  5. Click '🚀 Start Full Processing'")
    print("  6. Wait for completion and download")
    print("\n" + "="*70 + "\n")
    
    # Run with SocketIO
    socketio.run(app, debug=True, host='0.0.0.0', port=5001)
