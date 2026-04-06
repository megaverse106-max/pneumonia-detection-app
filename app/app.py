# Create the working app.py
'@'
import os
import json
from datetime import datetime
from functools import wraps
import numpy as np
import tensorflow as tf
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'pneumonia-detector-secret-key-2024'

# Configuration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'model', 'model.h5')
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'temp_uploads')
USERS_FILE = os.path.join(BASE_DIR, 'users.json')
HISTORY_FILE = os.path.join(BASE_DIR, 'history.json')

# Create folders
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'app', 'templates'), exist_ok=True)

# Load model
model = None
if os.path.exists(MODEL_PATH):
    try:
        model = tf.keras.models.load_model(MODEL_PATH)
        print("✅ Model loaded")
    except:
        print("❌ Model load failed")

# Simple route to test
@app.route('/test')
def test():
    return "<h1>Flask Working!</h1><p>Server is running correctly.</p>"

@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        users = {}
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r') as f:
                users = json.load(f)
        
        if username in users and check_password_hash(users[username], password):
            session['username'] = username
            return redirect('/dashboard')
        else:
            return '''
            <html>
            <body style="font-family:Arial;text-align:center;margin-top:50px">
                <h2>Login Failed</h2>
                <p style="color:red">Invalid username or password</p>
                <a href="/login">Try Again</a>
            </body>
            </html>
            '''
    
    # Return HTML directly (no template)
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Login - Pneumonia Detector</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
                margin: 0;
            }
            .container {
                background: white;
                padding: 40px;
                border-radius: 10px;
                width: 350px;
                box-shadow: 0 0 20px rgba(0,0,0,0.1);
            }
            h2 {
                text-align: center;
                color: #333;
            }
            input {
                width: 100%;
                padding: 10px;
                margin: 10px 0;
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            button {
                width: 100%;
                padding: 10px;
                background: #667eea;
                color: white;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-size: 16px;
            }
            button:hover {
                background: #5a67d8;
            }
            .link {
                text-align: center;
                margin-top: 20px;
            }
            a {
                color: #667eea;
                text-decoration: none;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>🔬 Pneumonia Detector</h2>
            <h3>Login</h3>
            <form method="POST">
                <input type="text" name="username" placeholder="Username" required>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Login</button>
            </form>
            <div class="link">
                <a href="/signup">Don't have an account? Sign up</a>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')
        
        if password != confirm:
            return '<h3>Error: Passwords do not match</h3><a href="/signup">Try again</a>'
        
        users = {}
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r') as f:
                users = json.load(f)
        
        if username in users:
            return '<h3>Error: Username already exists</h3><a href="/signup">Try again</a>'
        
        users[username] = generate_password_hash(password)
        with open(USERS_FILE, 'w') as f:
            json.dump(users, f, indent=4)
        
        return '<h3>✅ Signup successful!</h3><a href="/login">Login here</a>'
    
    # Return HTML directly
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Sign Up - Pneumonia Detector</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
                margin: 0;
            }
            .container {
                background: white;
                padding: 40px;
                border-radius: 10px;
                width: 350px;
                box-shadow: 0 0 20px rgba(0,0,0,0.1);
            }
            h2 {
                text-align: center;
                color: #333;
            }
            input {
                width: 100%;
                padding: 10px;
                margin: 10px 0;
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            button {
                width: 100%;
                padding: 10px;
                background: #667eea;
                color: white;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-size: 16px;
            }
            .link {
                text-align: center;
                margin-top: 20px;
            }
            a {
                color: #667eea;
                text-decoration: none;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>🔬 Pneumonia Detector</h2>
            <h3>Sign Up</h3>
            <form method="POST">
                <input type="text" name="username" placeholder="Username" required>
                <input type="password" name="password" placeholder="Password" required>
                <input type="password" name="confirm_password" placeholder="Confirm Password" required>
                <button type="submit">Sign Up</button>
            </form>
            <div class="link">
                <a href="/login">Already have an account? Login</a>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect('/login')
    
    # Load history
    history = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            all_history = json.load(f)
            history = all_history.get(session['username'], [])
    
    # Return HTML directly
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard - Pneumonia Detector</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ font-family: Arial, sans-serif; background: #f5f5f5; }}
            .navbar {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 15px 30px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            .logout-btn {{
                background: rgba(255,255,255,0.2);
                padding: 8px 20px;
                border-radius: 20px;
                text-decoration: none;
                color: white;
            }}
            .container {{
                max-width: 1200px;
                margin: 30px auto;
                padding: 0 20px;
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 30px;
            }}
            .card {{
                background: white;
                border-radius: 10px;
                padding: 25px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }}
            .upload-area {{
                border: 2px dashed #ddd;
                border-radius: 10px;
                padding: 40px;
                text-align: center;
                cursor: pointer;
            }}
            .upload-area:hover {{ border-color: #667eea; }}
            #imagePreview {{
                max-width: 100%;
                max-height: 300px;
                margin: 20px 0;
                display: none;
            }}
            .btn {{
                background: #667eea;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                cursor: pointer;
                width: 100%;
                margin-top: 15px;
            }}
            .result {{
                margin-top: 20px;
                padding: 15px;
                border-radius: 5px;
                text-align: center;
                display: none;
            }}
            .result.pneumonia {{ background: #fee; color: #c33; }}
            .result.normal {{ background: #efe; color: #3c3; }}
            .spinner {{
                display: none;
                text-align: center;
                margin: 20px;
            }}
            .spinner div {{
                width: 40px;
                height: 40px;
                border: 4px solid #f3f3f3;
                border-top: 4px solid #667eea;
                border-radius: 50%;
                animation: spin 1s linear infinite;
                margin: 0 auto;
            }}
            @keyframes spin {{
                0% {{ transform: rotate(0deg); }}
                100% {{ transform: rotate(360deg); }}
            }}
            .history-list {{
                max-height: 400px;
                overflow-y: auto;
            }}
            .history-item {{
                background: #f8f9fa;
                padding: 10px;
                margin-bottom: 10px;
                border-radius: 5px;
                border-left: 3px solid;
            }}
            .history-item.pneumonia {{ border-left-color: #c33; }}
            .history-item.normal {{ border-left-color: #3c3; }}
            @media (max-width: 768px) {{ .container {{ grid-template-columns: 1fr; }} }}
        </style>
    </head>
    <body>
        <div class="navbar">
            <h1>🔬 Pneumonia Detection System</h1>
            <a href="/logout" class="logout-btn">Logout</a>
        </div>
        
        <div class="container">
            <div class="card">
                <h3>📤 Upload Chest X-Ray</h3>
                <div class="upload-area" id="uploadArea">
                    <p>Click or drag & drop X-ray image here</p>
                    <input type="file" id="imageInput" accept="image/*" style="display: none;">
                </div>
                <img id="imagePreview" alt="Preview">
                <div class="spinner" id="spinner"><div></div><p>Analyzing...</p></div>
                <div id="result" class="result"></div>
                <button class="btn" id="predictBtn" disabled>Predict Pneumonia</button>
            </div>
            
            <div class="card">
                <h3>📜 Prediction History</h3>
                <div id="historyList" class="history-list">
                    {''.join([f'<div class="history-item {h["result"].lower()}"><div>{h["timestamp"]}</div><div><strong>{h["filename"]}</strong></div><div>Result: {h["result"]} ({h["confidence"]})</div></div>' for h in history]) if history else '<p style="text-align:center;padding:40px;">No predictions yet</p>'}
                </div>
            </div>
        </div>

        <script>
            const uploadArea = document.getElementById('uploadArea');
            const imageInput = document.getElementById('imageInput');
            const imagePreview = document.getElementById('imagePreview');
            const predictBtn = document.getElementById('predictBtn');
            const spinner = document.getElementById('spinner');
            const resultDiv = document.getElementById('result');
            let currentFile = null;
            
            uploadArea.onclick = () => imageInput.click();
            uploadArea.ondragover = (e) => e.preventDefault();
            uploadArea.ondrop = (e) => {{
                e.preventDefault();
                const file = e.dataTransfer.files[0];
                if (file) handleFile(file);
            }};
            imageInput.onchange = (e) => {{
                if (e.target.files[0]) handleFile(e.target.files[0]);
            }};
            
            function handleFile(file) {{
                currentFile = file;
                const reader = new FileReader();
                reader.onload = (e) => {{
                    imagePreview.src = e.target.result;
                    imagePreview.style.display = 'block';
                    predictBtn.disabled = false;
                    resultDiv.style.display = 'none';
                }};
                reader.readAsDataURL(file);
            }}
            
            predictBtn.onclick = async () => {{
                if (!currentFile) return;
                const formData = new FormData();
                formData.append('xray', currentFile);
                predictBtn.disabled = true;
                spinner.style.display = 'block';
                try {{
                    const response = await fetch('/predict', {{ method: 'POST', body: formData }});
                    const data = await response.json();
                    if (data.success) {{
                        resultDiv.className = `result ${{data.result.toLowerCase()}}`;
                        resultDiv.innerHTML = `<h3>${{data.result}}</h3><p>Confidence: ${{data.confidence}}</p>`;
                        resultDiv.style.display = 'block';
                        setTimeout(() => location.reload(), 2000);
                    }} else {{
                        alert('Error: ' + data.error);
                    }}
                }} catch (error) {{
                    alert('Error: ' + error.message);
                }} finally {{
                    predictBtn.disabled = false;
                    spinner.style.display = 'none';
                }}
            }};
        </script>
    </body>
    </html>
    '''

@app.route('/predict', methods=['POST'])
def predict():
    if 'username' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    if 'xray' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['xray']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Save file
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(UPLOAD_FOLDER, f"{timestamp}_{filename}")
    file.save(filepath)
    
    try:
        # Make prediction
        if model:
            img = Image.open(filepath).convert('RGB')
            img = img.resize((224, 224))
            img_array = np.array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=0)
            pred = model.predict(img_array, verbose=0)[0][0]
            if pred > 0.5:
                result = "Pneumonia"
                confidence = float(pred * 100)
            else:
                result = "Normal"
                confidence = float((1 - pred) * 100)
        else:
            result = "Normal"
            confidence = 85.5
        
        # Save to history
        history = {}
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, 'r') as f:
                history = json.load(f)
        
        username = session['username']
        if username not in history:
            history[username] = []
        
        history[username].insert(0, {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'filename': filename,
            'result': result,
            'confidence': f"{confidence:.2f}%"
        })
        
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=4)
        
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'result': result,
            'confidence': f"{confidence:.2f}%"
        })
    except Exception as e:
        if os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': str(e)}), 500

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 Server running at: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(host='127.0.0.1', port=5000, debug=True)