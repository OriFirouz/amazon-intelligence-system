#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🔐 LOGIN FIX FOR AMAZON INTELLIGENCE SYSTEM
תיקון מערכת ההתחברות - עם אישור אמיתי
"""

from flask import Flask, request, jsonify, render_template_string
from flask_socketio import SocketIO
import time
from datetime import datetime
import sys
import os

# Add path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the extractor
from final_working_extractor import FinalWorkingExtractor

# Initialize Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = 'amazon-login-fix-2025'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global state - מצב המערכת
system_state = {
    'browser_opened': False,      # האם הדפדפן נפתח
    'login_confirmed': False,      # האם המשתמש אישר התחברות  
    'extractor_instance': None,   # אובייקט ה-extractor
    'ready_to_process': False     # האם מוכן לעיבוד
}

# HTML Template עם תיקון התהליך
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html dir="rtl" lang="he">
<head>
    <meta charset="UTF-8">
    <title>🔐 Amazon Login System - Fixed</title>
    <script src="https://cdn.socket.io/4.5.0/socket.io.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .login-container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
            max-width: 600px;
            width: 100%;
        }
        
        h1 {
            color: #764ba2;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2em;
        }
        
        .step {
            background: #f8f9fa;
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
            border: 2px solid #dee2e6;
            transition: all 0.3s ease;
        }
        
        .step.active {
            border-color: #667eea;
            background: linear-gradient(135deg, #f0f3ff 0%, #e8ecff 100%);
        }
        
        .step.completed {
            border-color: #28a745;
            background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        }
        
        .step-number {
            display: inline-block;
            width: 30px;
            height: 30px;
            background: #667eea;
            color: white;
            border-radius: 50%;
            text-align: center;
            line-height: 30px;
            font-weight: bold;
            margin-left: 10px;
        }
        
        .step.completed .step-number {
            background: #28a745;
        }
        
        .step-title {
            font-size: 1.2em;
            font-weight: bold;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
        }
        
        .step-content {
            margin-right: 40px;
        }
        
        .button {
            padding: 12px 30px;
            border-radius: 25px;
            border: none;
            font-size: 16px;
            cursor: pointer;
            transition: all 0.3s ease;
            margin: 5px;
            display: inline-block;
        }
        
        .button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .button-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        .button-primary:hover:not(:disabled) {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(118, 75, 162, 0.4);
        }
        
        .button-success {
            background: linear-gradient(135deg, #28a745 0%, #34ce57 100%);
            color: white;
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0% { box-shadow: 0 0 0 0 rgba(40, 167, 69, 0.4); }
            70% { box-shadow: 0 0 0 10px rgba(40, 167, 69, 0); }
            100% { box-shadow: 0 0 0 0 rgba(40, 167, 69, 0); }
        }
        
        .button-warning {
            background: linear-gradient(135deg, #ffc107 0%, #ffdb4d 100%);
            color: #333;
        }
        
        .status-message {
            padding: 10px 15px;
            border-radius: 10px;
            margin-top: 15px;
            display: none;
        }
        
        .status-message.show {
            display: block;
        }
        
        .status-info {
            background: #d1ecf1;
            border: 1px solid #bee5eb;
            color: #0c5460;
        }
        
        .status-success {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
        }
        
        .status-warning {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
        }
        
        .status-error {
            background: #f8d7da;
            border: 1px solid #f5c6cb;
            color: #721c24;
        }
        
        .icon {
            font-size: 1.5em;
            margin-left: 5px;
        }
        
        .spinner {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid #f3f3f3;
            border-top: 3px solid #667eea;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin-left: 10px;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .check-icon {
            color: #28a745;
            font-size: 1.2em;
        }
        
        .instructions {
            background: #f0f3ff;
            border-right: 4px solid #667eea;
            padding: 15px;
            border-radius: 5px;
            margin: 15px 0;
        }
        
        .instructions h3 {
            color: #667eea;
            margin-bottom: 10px;
        }
        
        .instructions ol {
            margin-right: 20px;
        }
        
        .instructions li {
            margin-bottom: 8px;
            line-height: 1.5;
        }
        
        .warning-box {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 10px;
            padding: 15px;
            margin: 15px 0;
            display: none;
        }
        
        .warning-box.show {
            display: block;
        }
        
        #continueSection {
            display: none;
            margin-top: 20px;
            padding: 20px;
            background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
            border-radius: 15px;
            text-align: center;
        }
        
        #continueSection.show {
            display: block;
            animation: slideIn 0.3s ease;
        }
        
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(-10px); }
            to { opacity: 1; transform: translateY(0); }
        }
    </style>
</head>
<body>
    <div class="login-container">
        <h1>🔐 התחברות ל-Amazon Seller Central</h1>
        
        <!-- Step 1: Open Browser -->
        <div class="step" id="step1">
            <div class="step-title">
                <span class="step-number">1</span>
                פתיחת דפדפן עם Seller Central
            </div>
            <div class="step-content">
                <p>לחץ על הכפתור למטה כדי לפתוח דפדפן אוטומטי עם Seller Central</p>
                
                <button class="button button-primary" onclick="openBrowser()" id="openBrowserBtn">
                    <span class="icon">🌐</span>
                    פתח דפדפן אוטומטי
                </button>
                
                <div class="status-message status-info" id="browserStatus">
                    <span class="spinner"></span>
                    פותח דפדפן...
                </div>
            </div>
        </div>
        
        <!-- Step 2: Login Instructions -->
        <div class="step" id="step2">
            <div class="step-title">
                <span class="step-number">2</span>
                התחבר לחשבון שלך
            </div>
            <div class="step-content">
                <div class="instructions" id="loginInstructions" style="display: none;">
                    <h3>📝 הוראות התחברות:</h3>
                    <ol>
                        <li>בדפדפן שנפתח, הכנס את שם המשתמש והסיסמה שלך</li>
                        <li>אם יש דו-שלבי (2FA), הזן את הקוד</li>
                        <li>המתן שהעמוד הראשי של Seller Central ייטען</li>
                        <li>וודא שאתה רואה את Dashboard</li>
                    </ol>
                </div>
                
                <div class="warning-box" id="loginWarning">
                    <strong>⚠️ חשוב:</strong> אל תסגור את הדפדפן! המערכת תשתמש בו לאורך כל התהליך.
                </div>
                
                <div id="loginButtons" style="display: none; text-align: center; margin-top: 20px;">
                    <button class="button button-success" onclick="confirmLogin()" id="confirmLoginBtn">
                        <span class="icon">✅</span>
                        התחברתי בהצלחה
                    </button>
                    
                    <button class="button button-warning" onclick="retryLogin()" id="retryLoginBtn">
                        <span class="icon">🔄</span>
                        נסה שוב
                    </button>
                </div>
                
                <div class="status-message status-success" id="loginSuccess">
                    <span class="check-icon">✅</span>
                    התחברת בהצלחה!
                </div>
            </div>
        </div>
        
        <!-- Step 3: Verify Connection -->
        <div class="step" id="step3">
            <div class="step-title">
                <span class="step-number">3</span>
                אימות החיבור
            </div>
            <div class="step-content">
                <p id="verifyText">ממתין לאישור התחברות...</p>
                
                <button class="button button-primary" onclick="verifyConnection()" id="verifyBtn" style="display: none;">
                    <span class="icon">🔍</span>
                    בדוק חיבור
                </button>
                
                <div class="status-message status-info" id="verifyStatus">
                    בודק חיבור ל-Seller Central...
                </div>
                
                <div class="status-message status-success" id="verifySuccess">
                    <span class="check-icon">✅</span>
                    החיבור אומת בהצלחה! אתה מחובר ל-Seller Central.
                </div>
            </div>
        </div>
        
        <!-- Continue Section -->
        <div id="continueSection">
            <h2>🎉 מצוין! אתה מוכן להתחיל</h2>
            <p>המערכת מוכנה לעיבוד נתונים מ-Seller Central</p>
            
            <button class="button button-success" onclick="proceedToMain()" style="font-size: 18px; padding: 15px 40px;">
                <span class="icon">🚀</span>
                המשך למערכת הראשית
            </button>
        </div>
        
        <!-- Debug Info -->
        <div style="margin-top: 30px; padding: 15px; background: #f8f9fa; border-radius: 10px; font-size: 12px; color: #6c757d;">
            <strong>מצב מערכת:</strong>
            <span id="debugInfo">ממתין לפעולה...</span>
        </div>
    </div>
    
    <script>
        const socket = io();
        
        // System state
        let state = {
            browserOpened: false,
            loginConfirmed: false,
            connectionVerified: false
        };
        
        // Socket listeners
        socket.on('connect', function() {
            console.log('Connected to server');
            updateDebug('מחובר לשרת');
        });
        
        socket.on('browser_opened', function(data) {
            console.log('Browser opened:', data);
            if (data.success) {
                state.browserOpened = true;
                document.getElementById('step1').classList.add('completed');
                document.getElementById('browserStatus').style.display = 'none';
                
                // Show step 2
                document.getElementById('loginInstructions').style.display = 'block';
                document.getElementById('loginWarning').classList.add('show');
                document.getElementById('loginButtons').style.display = 'block';
                document.getElementById('step2').classList.add('active');
                
                updateDebug('דפדפן נפתח - ממתין להתחברות');
            }
        });
        
        socket.on('login_confirmed', function(data) {
            if (data.success) {
                state.loginConfirmed = true;
                document.getElementById('step2').classList.remove('active');
                document.getElementById('step2').classList.add('completed');
                document.getElementById('loginSuccess').classList.add('show');
                document.getElementById('loginButtons').style.display = 'none';
                
                // Auto verify after 2 seconds
                setTimeout(function() {
                    verifyConnection();
                }, 2000);
            }
        });
        
        socket.on('connection_verified', function(data) {
            if (data.success) {
                state.connectionVerified = true;
                document.getElementById('step3').classList.add('completed');
                document.getElementById('verifyStatus').style.display = 'none';
                document.getElementById('verifySuccess').classList.add('show');
                document.getElementById('verifyBtn').style.display = 'none';
                
                // Show continue section
                document.getElementById('continueSection').classList.add('show');
                
                updateDebug('✅ מוכן לעבודה - כל המערכות פועלות');
            }
        });
        
        // Functions
        function openBrowser() {
            const btn = document.getElementById('openBrowserBtn');
            btn.disabled = true;
            btn.textContent = 'פותח...';
            
            document.getElementById('browserStatus').classList.add('show');
            
            fetch('/open_browser', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'}
            })
            .then(response => response.json())
            .then(data => {
                if (!data.success) {
                    throw new Error(data.message);
                }
            })
            .catch(error => {
                alert('שגיאה בפתיחת דפדפן: ' + error.message);
                btn.disabled = false;
                btn.innerHTML = '<span class="icon">🌐</span> פתח דפדפן אוטומטי';
                document.getElementById('browserStatus').style.display = 'none';
            });
        }
        
        function confirmLogin() {
            const btn = document.getElementById('confirmLoginBtn');
            btn.disabled = true;
            
            updateDebug('מאשר התחברות...');
            
            fetch('/confirm_login', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'}
            })
            .then(response => response.json())
            .then(data => {
                if (!data.success) {
                    throw new Error(data.message);
                }
            })
            .catch(error => {
                alert('שגיאה: ' + error.message);
                btn.disabled = false;
            });
        }
        
        function retryLogin() {
            // Reload page in browser
            fetch('/retry_login', {
                method: 'POST'
            });
            
            alert('הדף נטען מחדש בדפדפן. נסה להתחבר שוב.');
        }
        
        function verifyConnection() {
            document.getElementById('step3').classList.add('active');
            document.getElementById('verifyStatus').classList.add('show');
            document.getElementById('verifyText').textContent = 'מאמת חיבור...';
            
            fetch('/verify_connection', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'}
            })
            .then(response => response.json())
            .then(data => {
                if (!data.success) {
                    throw new Error('Connection verification failed');
                }
            })
            .catch(error => {
                document.getElementById('verifyStatus').classList.remove('show');
                document.getElementById('verifyBtn').style.display = 'inline-block';
                document.getElementById('verifyText').textContent = 'האימות נכשל. נסה שוב.';
            });
        }
        
        function proceedToMain() {
            // Save state to session
            sessionStorage.setItem('amazonLoginComplete', 'true');
            sessionStorage.setItem('loginTime', new Date().toISOString());
            
            // Redirect to main system
            window.location.href = 'http://localhost:5001';
        }
        
        function updateDebug(message) {
            document.getElementById('debugInfo').textContent = message + ' | ' + new Date().toLocaleTimeString('he-IL');
        }
    </script>
</body>
</html>
'''

# Routes - rest of code identical to artifact above...
# [Including all the routes from the original code]

@app.route('/')
def index():
    """Login page"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/open_browser', methods=['POST'])
def open_browser():
    """Step 1: Open browser with Seller Central"""
    try:
        # Initialize extractor if not exists
        if not system_state['extractor_instance']:
            print("🌐 Initializing browser...")
            system_state['extractor_instance'] = FinalWorkingExtractor()
            system_state['extractor_instance'].start_driver()
            
            # Navigate to Seller Central
            print("📍 Navigating to Seller Central...")
            system_state['extractor_instance'].driver.get("https://sellercentral.amazon.com/")
            
            system_state['browser_opened'] = True
            
            # Wait for page to load
            time.sleep(3)
            
            # Notify client
            socketio.emit('browser_opened', {'success': True})
            
            return jsonify({
                'success': True,
                'message': 'Browser opened successfully'
            })
        else:
            return jsonify({
                'success': True,
                'message': 'Browser already open'
            })
            
    except Exception as e:
        print(f"❌ Error opening browser: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/confirm_login', methods=['POST'])
def confirm_login():
    """Step 2: User confirms they logged in"""
    try:
        if not system_state['browser_opened']:
            return jsonify({
                'success': False,
                'message': 'Browser not opened yet'
            }), 400
            
        # Check if we're actually on Seller Central
        if system_state['extractor_instance']:
            current_url = system_state['extractor_instance'].driver.current_url
            print(f"📍 Current URL: {current_url}")
            
            # Basic check if we're logged in
            if 'sellercentral.amazon.com' in current_url:
                system_state['login_confirmed'] = True
                
                # Notify client
                socketio.emit('login_confirmed', {'success': True})
                
                return jsonify({
                    'success': True,
                    'message': 'Login confirmed',
                    'url': current_url
                })
            else:
                return jsonify({
                    'success': False,
                    'message': 'Not on Seller Central page'
                }), 400
        else:
            return jsonify({
                'success': False,
                'message': 'Browser not initialized'
            }), 400
            
    except Exception as e:
        print(f"❌ Error confirming login: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/verify_connection', methods=['POST'])
def verify_connection():
    """Step 3: Verify we can access Seller Central data"""
    try:
        if not system_state['login_confirmed']:
            return jsonify({
                'success': False,
                'message': 'Login not confirmed'
            }), 400
            
        # Try to access a protected page to verify login
        if system_state['extractor_instance']:
            driver = system_state['extractor_instance'].driver
            
            # Try to navigate to a page that requires login
            test_url = "https://sellercentral.amazon.com/home"
            driver.get(test_url)
            time.sleep(2)
            
            # Check if we stayed on the page (means we're logged in)
            current_url = driver.current_url
            
            if 'sellercentral.amazon.com' in current_url and 'signin' not in current_url:
                system_state['ready_to_process'] = True
                
                # Notify client
                socketio.emit('connection_verified', {'success': True})
                
                return jsonify({
                    'success': True,
                    'message': 'Connection verified successfully',
                    'ready': True
                })
            else:
                return jsonify({
                    'success': False,
                    'message': 'Not logged in properly'
                }), 400
                
    except Exception as e:
        print(f"❌ Error verifying connection: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/retry_login', methods=['POST'])
def retry_login():
    """Reload the login page in browser"""
    try:
        if system_state['extractor_instance']:
            system_state['extractor_instance'].driver.get("https://sellercentral.amazon.com/")
            return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/status')
def get_status():
    """Get current system status"""
    return jsonify({
        'browser_opened': system_state['browser_opened'],
        'login_confirmed': system_state['login_confirmed'],
        'ready_to_process': system_state['ready_to_process'],
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🔐 AMAZON LOGIN SYSTEM - FIXED VERSION")
    print("="*70)
    print("\n✨ This version includes:")
    print("  ✅ 3-Step login process")
    print("  ✅ Real confirmation buttons")
    print("  ✅ Browser state management")
    print("  ✅ Connection verification")
    print("\n" + "="*70)
    print("\n🌐 Starting at: http://localhost:5002")
    print("\n💡 Process:")
    print("  1. Open browser → 2. Login → 3. Confirm → 4. Verify")
    print("\n" + "="*70 + "\n")
    
    socketio.run(app, debug=True, host='0.0.0.0', port=5002)
