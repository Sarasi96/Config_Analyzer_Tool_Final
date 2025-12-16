from flask import Flask, request, render_template, jsonify, send_file, session, redirect, url_for, send_from_directory
from functools import wraps
import os
import tempfile
import zipfile
import uuid
import shutil
import sqlite3
from werkzeug.utils import secure_filename
from ifs_xml_analyzer import IFSConfigurationAnalyzer
from report_generator import ReportGenerator
import json
import yaml
from datetime import datetime
import auth
from rule_refiner import refine_and_validate_rule

app = Flask(__name__, static_folder='static/dist', static_url_path='')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production-please')

# Initialize components
analyzer = IFSConfigurationAnalyzer()
report_generator = ReportGenerator()

# Allowed file extensions - XML files for IFS configuration
ALLOWED_EXTENSIONS = {'xml'}

# Store extracted zip file sessions
extracted_sessions = {}

# ============================================================================
# DATABASE FUNCTIONS
# ============================================================================

def init_analysis_db():
    """Initialize the analyzer.db database with analyses table"""
    try:
        conn = sqlite3.connect('analyzer.db')
        cursor = conn.cursor()
        
        # Create analyses table if it doesn't exist
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                config_type TEXT,
                total_issues INTEGER DEFAULT 0,
                high_severity INTEGER DEFAULT 0,
                medium_severity INTEGER DEFAULT 0,
                low_severity INTEGER DEFAULT 0,
                analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✓ Analysis database initialized")
    except Exception as e:
        print(f"ERROR initializing analysis database: {e}")

def save_analysis_to_db(filename, analysis, user_id=None):
    """Save an analysis record to the database"""
    try:
        conn = sqlite3.connect('analyzer.db')
        cursor = conn.cursor()
        
        summary = analysis.get('summary', {})
        
        cursor.execute('''
            INSERT INTO analyses (filename, config_type, total_issues, high_severity, medium_severity, low_severity, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            filename,
            analysis.get('config_type', 'Unknown'),
            summary.get('total_issues', 0),
            summary.get('high_severity', 0),
            summary.get('medium_severity', 0),
            summary.get('low_severity', 0),
            user_id
        ))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"ERROR saving analysis to database: {e}")
        return False

# Initialize database on startup
init_analysis_db()

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ============================================================================
# AUTHENTICATION DECORATORS
# ============================================================================

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'session_token' not in session:
            return redirect(url_for('login', next=request.url))
        
        user = auth.validate_session(session['session_token'])
        if not user:
            session.clear()
            return redirect(url_for('login', next=request.url))
        
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'session_token' not in session:
            return redirect(url_for('login'))
        
        user = auth.validate_session(session['session_token'])
        if not user:
            session.clear()
            return redirect(url_for('login'))
        
        if user['role'] != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get current logged in user or None"""
    if 'session_token' in session:
        return auth.validate_session(session['session_token'])
    return None

# ============================================================================
# AUTHENTICATION ROUTES
# ============================================================================

@app.route('/login', methods=['POST'])
def login():
    """Login API endpoint"""
    username = request.form.get('username')
    password = request.form.get('password')
    
    user = auth.authenticate(username, password)
    
    if user:
        # Create session
        token = auth.create_session(user['id'])
        session['session_token'] = token
        session['user'] = user
        
        return jsonify({'success': True, 'user': user})
    else:
        return jsonify({'error': 'Invalid username or password'}), 401

@app.route('/register', methods=['POST'])
def register():
    """User registration API endpoint"""
    username = request.form.get('username')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')
    
    # Validation
    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400
    
    if password != confirm_password:
        return jsonify({'error': 'Passwords do not match'}), 400
    
    if len(password) < 4:
        return jsonify({'error': 'Password must be at least 4 characters long'}), 400
    
    if len(username) < 3:
        return jsonify({'error': 'Username must be at least 3 characters long'}), 400
    
    try:
        # Create user with 'user' role by default
        user_id = auth.create_user(username, password, role='user')
        
        # Auto-login after registration
        user = auth.get_user_by_id(user_id)
        if user:
            token = auth.create_session(user['id'])
            session['session_token'] = token
            session['user'] = user
            
            return jsonify({'success': True, 'user': user})
        else:
            return jsonify({'error': 'Registration successful but login failed'}), 500
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500

@app.route('/logout')
def logout():
    """Logout current user"""
    if 'session_token' in session:
        auth.delete_session(session['session_token'])
    
    session.clear()
    return jsonify({'success': True})

@app.route('/api/current-user')
def current_user_api():
    """Get current logged in user"""
    user = get_current_user()
    if user:
        return jsonify(user)
    return jsonify({'error': 'Not logged in'}), 401

# Profile page is now handled by React
# Remove the profile route as React will handle it

# ============================================================================
# MAIN ROUTES
# ============================================================================

# Index page is now handled by React
# The root route is handled by serve_react() function

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and analysis - supports multiple files"""
    try:
        # Support both 'file' (single) and 'files' (multiple) for backward compatibility
        files = request.files.getlist('files')
        if not files or len(files) == 0:
            # Fallback to single file for backward compatibility
            single_file = request.files.get('file')
            if single_file and single_file.filename != '':
                files = [single_file]
            else:
                return jsonify({'error': 'No files provided'}), 400
        
        analyses = []
        reports = []
        
        for file in files:
            if file.filename == '':
                continue
            
            original_filename = file.filename
            file_ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'no extension'
            
            if not allowed_file(original_filename):
                # Skip invalid files but continue with others
                continue
            
            try:
                # Read file content
                content = file.read().decode('utf-8')
                filename = secure_filename(file.filename)
                
                # Analyze configuration
                analysis = analyzer.analyze_configuration(filename, content)
                
                # Save analysis to database
                user_id = session.get('user_id') if session.get('user_id') else None
                save_analysis_to_db(filename, analysis, user_id)
                
                # Generate HTML report
                html_report = report_generator.generate_html_report(analysis, content)
                
                # Save report to temporary file with a simpler name
                import uuid
                report_id = str(uuid.uuid4())[:8]
                temp_filename = f"report_{report_id}.html"
                temp_file_path = os.path.join(tempfile.gettempdir(), temp_filename)
                
                with open(temp_file_path, 'w', encoding='utf-8') as f:
                    f.write(html_report)
                
                analyses.append(analysis)
                reports.append({
                    'report_path': temp_filename,
                    'filename': filename
                })
                
            except UnicodeDecodeError:
                # Skip files with encoding issues but continue with others
                continue
            except Exception as e:
                # Log error but continue with other files
                print(f"Error analyzing {original_filename}: {str(e)}")
                continue
        
        if len(analyses) == 0:
            return jsonify({'error': 'No valid files were processed. Please check file types and encoding.'}), 400
        
        # For single file, maintain backward compatibility
        if len(analyses) == 1:
            return jsonify({
                'success': True,
                'analysis': analyses[0],  # Single analysis for backward compatibility
                'analyses': analyses,  # Array of all analyses
                'report_path': reports[0]['report_path'],  # Single report path for backward compatibility
                'reports': reports  # Array of all reports
            })
        else:
            return jsonify({
                'success': True,
                'analyses': analyses,
                'reports': reports
            })
        
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/report/<report_filename>')
def view_report(report_filename):
    """Serve the generated HTML report"""
    try:
        # Construct the full path to the temporary file
        temp_file_path = os.path.join(tempfile.gettempdir(), report_filename)
        
        # Check if file exists
        if os.path.exists(temp_file_path):
            return send_file(temp_file_path, as_attachment=False, mimetype='text/html')
        else:
            return jsonify({'error': f'Report not found: {report_filename}'}), 404
    except Exception as e:
        return jsonify({'error': f'Error serving report: {str(e)}'}), 500

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for direct configuration analysis"""
    try:
        data = request.get_json()
        if not data or 'code' not in data:
            return jsonify({'error': 'Configuration content required'}), 400
        
        code = data['code']
        filename = data.get('filename', 'config.json')
        config_type = data.get('config_type', None)
        
        # Analyze configuration
        analysis = analyzer.analyze_configuration(filename, code)
        
        return jsonify({
            'success': True,
            'analysis': analysis
        })
        
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/upload-zip', methods=['POST'])
def upload_zip():
    """Handle zip file upload and extraction"""
    try:
        if 'zipfile' not in request.files:
            return jsonify({'error': 'No zip file provided'}), 400
        
        zip_file = request.files['zipfile']
        if zip_file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check if it's a zip file
        if not zip_file.filename.lower().endswith('.zip'):
            return jsonify({'error': 'File must be a zip file'}), 400
        
        # Create a unique session ID
        session_id = str(uuid.uuid4())
        
        # Create temporary directory for extraction
        extract_dir = os.path.join(tempfile.gettempdir(), f'zip_extract_{session_id}')
        os.makedirs(extract_dir, exist_ok=True)
        
        # Save zip file temporarily
        zip_path = os.path.join(tempfile.gettempdir(), f'upload_{session_id}.zip')
        zip_file.save(zip_path)
        
        # Extract zip file
        extracted_files = []
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Get list of all files in zip
                file_list = zip_ref.namelist()
                
                # Extract all files
                zip_ref.extractall(extract_dir)
                
                # Process extracted files - collect all files and categorize
                all_files = []
                xml_files = []
                
                for root, dirs, files in os.walk(extract_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        # Get relative path from extract_dir
                        rel_path = os.path.relpath(file_path, extract_dir)
                        file_size = os.path.getsize(file_path)
                        
                        file_ext = os.path.splitext(file)[1].lower()
                        is_xml = file_ext == '.xml'
                        
                        file_info = {
                            'name': file,
                            'path': rel_path,
                            'full_path': file_path,
                            'size': file_size,
                            'size_formatted': format_file_size(file_size),
                            'extension': file_ext,
                            'is_xml': is_xml
                        }
                        
                        all_files.append(file_info)
                        if is_xml:
                            xml_files.append(file_info)
                
                # Use all files for display (can be filtered in UI)
                extracted_files = all_files
        except zipfile.BadZipFile:
            # Clean up
            shutil.rmtree(extract_dir, ignore_errors=True)
            os.remove(zip_path)
            return jsonify({'error': 'Invalid zip file'}), 400
        
        # Store session information
        extracted_sessions[session_id] = {
            'extract_dir': extract_dir,
            'zip_path': zip_path,
            'files': extracted_files,
            'xml_files': xml_files,
            'created_at': os.path.getctime(extract_dir)
        }
        
        # Debug: Print extracted file paths
        print(f"\n=== Extracted {len(extracted_files)} files ===")
        for f in extracted_files[:10]:  # Print first 10 files
            print(f"  Name: {f['name']}")
            print(f"  Path: {f['path']}")
            print(f"  Is XML: {f['is_xml']}")
            print(f"  ---")
        if len(extracted_files) > 10:
            print(f"  ... and {len(extracted_files) - 10} more files")
        print("=" * 40 + "\n")
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'file_count': len(extracted_files),
            'xml_file_count': len(xml_files),
            'files': extracted_files,
            'xml_files': xml_files
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to process zip file: {str(e)}'}), 500

# Files list page is now handled by React
# API endpoint can be created if needed

@app.route('/files/<session_id>/<path:file_path>')
def view_file_content(session_id, file_path):
    """View content of a specific extracted file"""
    if session_id not in extracted_sessions:
        return jsonify({'error': 'Session not found'}), 404
    
    session = extracted_sessions[session_id]
    
    # Normalize path separators (convert backslashes to forward slashes)
    file_path = file_path.replace('\\', '/')
    
    full_path = os.path.join(session['extract_dir'], file_path)
    
    # Debug logging
    print(f"DEBUG - View File:")
    print(f"  Session ID: {session_id}")
    print(f"  Requested path: {file_path}")
    print(f"  Extract dir: {session['extract_dir']}")
    print(f"  Full path: {full_path}")
    print(f"  File exists: {os.path.exists(full_path)}")
    print(f"  Is file: {os.path.isfile(full_path) if os.path.exists(full_path) else 'N/A'}")
    
    # List files in directory for debugging
    if os.path.exists(session['extract_dir']):
        print(f"  Files in extract_dir:")
        for root, dirs, files in os.walk(session['extract_dir']):
            for f in files:
                rel = os.path.relpath(os.path.join(root, f), session['extract_dir'])
                print(f"    - {rel}")
    
    # Security check - ensure file is within extract_dir
    if not os.path.abspath(full_path).startswith(os.path.abspath(session['extract_dir'])):
        return jsonify({'error': 'Invalid file path'}), 400
    
    if not os.path.exists(full_path):
        return jsonify({'error': f'File not found: {file_path}'}), 404
    
    if not os.path.isfile(full_path):
        return jsonify({'error': f'Path is not a file: {file_path}'}), 404
    
    try:
        # Try to read as text
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return jsonify({
            'success': True,
            'filename': os.path.basename(file_path),
            'path': file_path,
            'content': content
        })
    except UnicodeDecodeError:
        # Binary file
        return jsonify({
            'success': True,
            'filename': os.path.basename(file_path),
            'path': file_path,
            'content': None,
            'binary': True,
            'message': 'This is a binary file and cannot be displayed as text.'
        })
    except Exception as e:
        return jsonify({'error': f'Failed to read file: {str(e)}'}), 500

@app.route('/analyze-zip', methods=['POST'])
def analyze_zip():
    """Handle zip file upload, extraction, and analyze all XML files"""
    try:
        if 'zipfile' not in request.files:
            return jsonify({'error': 'No zip file provided'}), 400
        
        zip_file = request.files['zipfile']
        if zip_file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check if it's a zip file
        if not zip_file.filename.lower().endswith('.zip'):
            return jsonify({'error': 'File must be a zip file'}), 400
        
        # Create a unique session ID
        session_id = str(uuid.uuid4())
        
        # Create temporary directory for extraction
        extract_dir = os.path.join(tempfile.gettempdir(), f'zip_extract_{session_id}')
        os.makedirs(extract_dir, exist_ok=True)
        
        # Save zip file temporarily
        zip_path = os.path.join(tempfile.gettempdir(), f'upload_{session_id}.zip')
        zip_file.save(zip_path)
        
        # Extract zip file and find XML files
        xml_files = []
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Extract all files
                zip_ref.extractall(extract_dir)
                
                # Find all XML files
                for root, dirs, files in os.walk(extract_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        file_ext = os.path.splitext(file)[1].lower()
                        
                        if file_ext == '.xml':
                            rel_path = os.path.relpath(file_path, extract_dir)
                            # Normalize path separators for cross-platform compatibility
                            rel_path = rel_path.replace('\\', '/')
                            xml_files.append({
                                'name': file,
                                'path': rel_path,
                                'full_path': file_path
                            })
        except zipfile.BadZipFile:
            # Clean up
            shutil.rmtree(extract_dir, ignore_errors=True)
            os.remove(zip_path)
            return jsonify({'error': 'Invalid zip file'}), 400
        
        if not xml_files:
            # Clean up
            shutil.rmtree(extract_dir, ignore_errors=True)
            os.remove(zip_path)
            return jsonify({'error': 'No XML files found in the zip archive'}), 400
        
        # Analyze all XML files
        analyses = []
        user_id = session.get('user_id') if session.get('user_id') else None
        
        for xml_file in xml_files:
            try:
                # Read file content
                with open(xml_file['full_path'], 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Analyze configuration
                analysis = analyzer.analyze_configuration(xml_file['name'], content)
                analysis['file_path'] = xml_file['path']
                analysis['file_name'] = xml_file['name']
                analyses.append(analysis)
                
                # Save each analysis to database
                save_analysis_to_db(xml_file['name'], analysis, user_id)
                
            except UnicodeDecodeError:
                # Skip files with encoding issues
                continue
            except Exception as e:
                # Log error but continue with other files
                print(f"Error analyzing {xml_file['name']}: {str(e)}")
                continue
        
        if not analyses:
            # Clean up
            shutil.rmtree(extract_dir, ignore_errors=True)
            os.remove(zip_path)
            return jsonify({'error': 'Failed to analyze any XML files. Please check file encoding.'}), 400
        
        # Generate combined HTML report
        html_report = report_generator.generate_combined_html_report(analyses)
        
        # Save report to temporary file
        report_id = str(uuid.uuid4())[:8]
        temp_filename = f"combined_report_{report_id}.html"
        temp_file_path = os.path.join(tempfile.gettempdir(), temp_filename)
        
        with open(temp_file_path, 'w', encoding='utf-8') as f:
            f.write(html_report)
        
        # Clean up extracted files (optional - you might want to keep them for a while)
        # shutil.rmtree(extract_dir, ignore_errors=True)
        # os.remove(zip_path)
        
        return jsonify({
            'success': True,
            'report_path': temp_filename,
            'xml_count': len(xml_files),
            'analyzed_count': len(analyses),
            'analyses': analyses
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to analyze zip file: {str(e)}'}), 500

@app.route('/analyze-file/<session_id>/<path:file_path>')
def analyze_file(session_id, file_path):
    """Analyze a specific extracted file and generate report"""
    try:
        if session_id not in extracted_sessions:
            return jsonify({'error': 'Session not found'}), 404
        
        session = extracted_sessions[session_id]
        
        # Normalize path separators
        original_file_path = file_path
        file_path = file_path.replace('\\', '/')
        
        full_path = os.path.join(session['extract_dir'], file_path)
        
        # Debug logging
        print(f"\n{'='*60}")
        print(f"DEBUG - Analyze File Request:")
        print(f"  Session ID: {session_id}")
        print(f"  Original path from URL: {original_file_path}")
        print(f"  Normalized path: {file_path}")
        print(f"  Extract dir: {session['extract_dir']}")
        print(f"  Full path constructed: {full_path}")
        print(f"  File exists: {os.path.exists(full_path)}")
        
        # List all files in extract directory for debugging
        print(f"\n  All files in extract directory:")
        for root, dirs, files in os.walk(session['extract_dir']):
            for f in files:
                file_full = os.path.join(root, f)
                rel = os.path.relpath(file_full, session['extract_dir'])
                print(f"    - {rel}")
                if f.lower() in file_path.lower() or file_path.lower() in rel.lower():
                    print(f"      ^ POTENTIAL MATCH for: {file_path}")
        print(f"{'='*60}\n")
        
        # Security check - ensure file is within extract_dir
        if not os.path.abspath(full_path).startswith(os.path.abspath(session['extract_dir'])):
            return jsonify({'error': 'Invalid file path'}), 400
        
        if not os.path.exists(full_path):
            return jsonify({'error': f'File not found: {file_path}'}), 404
        
        if not os.path.isfile(full_path):
            return jsonify({'error': f'Path is not a file: {file_path}'}), 404
        
        # Read file content
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            return jsonify({'error': 'Cannot analyze binary files'}), 400
        
        filename = os.path.basename(file_path)
        
        # Analyze the file
        analysis = analyzer.analyze_configuration(filename, content)
        
        # Generate HTML report
        html_report = report_generator.generate_html_report(analysis, content)
        
        # Save report to temporary file
        report_id = str(uuid.uuid4())[:8]
        temp_filename = f"report_{report_id}.html"
        temp_file_path = os.path.join(tempfile.gettempdir(), temp_filename)
        
        with open(temp_file_path, 'w', encoding='utf-8') as f:
            f.write(html_report)
        
        # Return the report URL
        return jsonify({
            'success': True,
            'report_url': f'/report/{temp_filename}',
            'analysis': analysis
        })
        
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if size_bytes == 0:
        return '0 Bytes'
    size_names = ['Bytes', 'KB', 'MB', 'GB']
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    return f'{size_bytes:.2f} {size_names[i]}'

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Configuration Analyzer Tool',
        'version': '1.0.0'
    })

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 16MB.'}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500

# ============================================================================
# RULES MANAGEMENT API
# ============================================================================

RULES_FILE = 'knowledge_base/rules/ifs_config_rules.yaml'

def load_rules_from_yaml():
    """Load rules from YAML file"""
    try:
        with open(RULES_FILE, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
            return data.get('rules', [])
    except Exception as e:
        print(f"Error loading rules: {e}")
        return []

def save_rules_to_yaml(rules):
    """Save rules to YAML file"""
    try:
        with open(RULES_FILE, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        data['rules'] = rules
        data['last_updated'] = datetime.now().strftime('%Y-%m-%d')
        
        with open(RULES_FILE, 'w', encoding='utf-8') as f:
            yaml.safe_dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
        
        return True
    except Exception as e:
        print(f"Error saving rules: {e}")
        return False


# Rules page is now handled by React
# The API endpoints for rules are still available below

# Category to Prefix Mapping
CATEGORY_PREFIX_MAP = {
    'configuration_packages': 'ACP',
    'custom_attributes': 'ATTR',
    'custom_events': 'EVT',
    'lobby': 'LOB',
    'quick_reports': 'REP',
    'workflows': 'WF',
    'workflow_validation': 'BPA',
    'performance': 'PERF',
    'configuration_best_practices': 'CFG'
}

def extract_existing_prefixes():
    """Extract all prefixes currently in use from existing rules"""
    rules = load_rules_from_yaml()
    prefixes = set(CATEGORY_PREFIX_MAP.values())
    
    # Extract prefixes from existing rule IDs (pattern: IFS-PREFIX-NUMBER)
    import re
    for rule in rules:
        rule_id = rule.get('id', '')
        match = re.match(r'IFS-([A-Z0-9]+)-\d+', rule_id)
        if match:
            prefixes.add(match.group(1))
    
    return prefixes

def generate_unique_prefix(category_name):
    """Generate a unique prefix from category name"""
    import re
    
    # Remove special characters and underscores, keep only letters
    cleaned = re.sub(r'[^a-zA-Z]', '', category_name)
    
    # Convert to uppercase
    cleaned = cleaned.upper()
    
    if not cleaned:
        return None
    
    # Get existing prefixes
    existing_prefixes = extract_existing_prefixes()
    
    # Try different strategies to create a unique prefix
    strategies = [
        cleaned[:3],  # First 3 letters
        cleaned[:4],  # First 4 letters
        cleaned[0] + cleaned[len(cleaned)//2] + cleaned[-1],  # First, middle, last
        cleaned[:2] + cleaned[-1],  # First 2 and last
    ]
    
    # Try base strategies
    for prefix in strategies:
        if len(prefix) >= 3 and prefix not in existing_prefixes:
            return prefix
    
    # If all strategies failed, try adding numbers
    base_prefix = cleaned[:3] if len(cleaned) >= 3 else cleaned
    for i in range(1, 100):
        prefix = f"{base_prefix[:3]}{i}" if len(base_prefix) >= 3 else f"{base_prefix}{i}"
        if len(prefix) <= 4 and prefix not in existing_prefixes:
            return prefix
    
    return None

@app.route('/api/rules/generate-prefix', methods=['GET'])
def generate_prefix():
    """Generate a unique prefix for a new category"""
    try:
        category_name = request.args.get('category_name', '')
        
        if not category_name:
            return jsonify({'error': 'Category name is required'}), 400
        
        # Normalize category name (convert to snake_case)
        import re
        normalized_category = re.sub(r'[^\w\s]', '', category_name.lower())
        normalized_category = re.sub(r'\s+', '_', normalized_category.strip())
        
        # Generate unique prefix
        prefix = generate_unique_prefix(category_name)
        
        if not prefix:
            return jsonify({'error': 'Could not generate unique prefix'}), 500
        
        return jsonify({
            'prefix': prefix,
            'category': normalized_category,
            'rule_id': f'IFS-{prefix}-001',
            'code': f'{prefix}-001'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/rules/next-id', methods=['GET'])
def get_next_rule_id():
    """Get the next rule ID for a given category"""
    try:
        category = request.args.get('category', '')
        
        if not category:
            return jsonify({'error': 'Category is required'}), 400
        
        # Get prefix for category
        prefix = CATEGORY_PREFIX_MAP.get(category)
        
        if not prefix:
            return jsonify({'error': f'Unknown category: {category}'}), 400
        
        # Load existing rules
        rules = load_rules_from_yaml()
        
        # Find highest sequence number for this prefix
        import re
        max_sequence = 0
        pattern = re.compile(rf'IFS-{re.escape(prefix)}-(\d+)')
        
        for rule in rules:
            rule_id = rule.get('id', '')
            match = pattern.match(rule_id)
            if match:
                sequence = int(match.group(1))
                max_sequence = max(max_sequence, sequence)
        
        # Next sequence number
        next_sequence = max_sequence + 1
        
        # Format with leading zeros
        next_rule_id = f'IFS-{prefix}-{next_sequence:03d}'
        next_code = f'{prefix}-{next_sequence:03d}'
        
        return jsonify({
            'rule_id': next_rule_id,
            'code': next_code,
            'prefix': prefix,
            'sequence': next_sequence
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/rules', methods=['GET'])
def get_rules():
    """Get all rules with statistics"""
    try:
        rules = load_rules_from_yaml()
        
        # Calculate statistics
        categories = {}
        severities = {}
        category_names = set()
        
        for rule in rules:
            category = rule.get('category', 'other')
            severity = rule.get('severity', 'info')
            
            category_names.add(category)
            categories[category] = categories.get(category, 0) + 1
            severities[severity] = severities.get(severity, 0) + 1
        
        # Format categories for dropdown
        category_list = []
        category_map = {
            'configuration_packages': 'Application Configuration Packages (ACP)',
            'custom_attributes': 'Custom Attributes/Fields',
            'custom_events': 'Custom Events',
            'lobby': 'Lobby Elements',
            'quick_reports': 'Quick Reports',
            'workflows': 'Workflows',
            'workflow_validation': 'Workflow (BPA) Validation',
            'performance': 'Performance Bottleneck Detection',
            'configuration_best_practices': 'Configuration Best Practices',
            'naming_conventions': 'Naming Conventions',
            'structure_requirements': 'Structure Requirements',
            'deprecated_features': 'Deprecated Features',
            'validation_rules': 'Validation Rules',
            'security_standards': 'Security Standards',
            'best_practices': 'Best Practices',
            'layering_principles': 'Layering Principles',
            'sql_quality': 'SQL Quality Standards'
        }
        
        # Define category order as in YAML file
        category_order = [
            'configuration_packages',
            'custom_attributes',
            'custom_events',
            'lobby',
            'quick_reports',
            'workflows',
            'workflow_validation',
            'performance',
            'configuration_best_practices'
        ]
        
        # Sort categories: first by defined order, then alphabetically for any others
        sorted_categories = sorted(category_names, key=lambda x: (
            category_order.index(x) if x in category_order else len(category_order),
            x
        ))
        
        for cat in sorted_categories:
            category_list.append({
                'id': cat,
                'name': category_map.get(cat, cat.replace('_', ' ').title())
            })
        
        return jsonify({
            'rules': rules,
            'total_rules': len(rules),
            'by_category': categories,
            'by_severity': severities,
            'categories': category_list,
            'recently_updated': sum(1 for r in rules if r.get('updated_date') == datetime.now().strftime('%Y-%m-%d'))
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def check_duplicate_description(new_rule, existing_rules):
    """
    Check if a new rule has a duplicate description in existing rules.
    
    Args:
        new_rule: The rule to check (refined rule dict)
        existing_rules: List of existing rules from YAML
    
    Returns:
        tuple: (is_duplicate, existing_rule_info)
            - is_duplicate (bool): True if duplicate found
            - existing_rule_info (dict): Info about the duplicate rule, or None
    """
    new_description = new_rule.get('description', '').strip()
    if not new_description:
        return False, None
    
    # Normalize description for comparison (lowercase, normalize whitespace)
    new_desc_normalized = ' '.join(new_description.lower().split())
    
    for existing_rule in existing_rules:
        existing_description = existing_rule.get('description', '').strip()
        if existing_description:
            existing_desc_normalized = ' '.join(existing_description.lower().split())
            
            # Exact match after normalization
            if existing_desc_normalized == new_desc_normalized:
                return True, {
                    'id': existing_rule.get('id'),
                    'name': existing_rule.get('name'),
                    'description': existing_rule.get('description')
                }
    
    return False, None

@app.route('/api/rules', methods=['POST'])
@admin_required
def add_rule():
    """Add a new rule (Admin only) - with automatic refinement"""
    try:
        rule_data = request.json
        
        # Refine and validate the rule
        is_valid, refined_rule, refinement_info = refine_and_validate_rule(rule_data)
        
        # If there are validation errors, return them
        if not is_valid:
            return jsonify({
                'error': 'Rule validation failed',
                'validation_errors': refinement_info['validation_errors'],
                'warnings': refinement_info['warnings']
            }), 400
        
        # Load existing rules
        rules = load_rules_from_yaml()
        
        # Check if rule ID already exists
        if any(r.get('id') == refined_rule.get('id') for r in rules):
            return jsonify({'error': f'Rule with ID {refined_rule["id"]} already exists'}), 400
        
        # Check for duplicate description
        is_duplicate, duplicate_info = check_duplicate_description(refined_rule, rules)
        if is_duplicate:
            return jsonify({
                'error': 'Duplicate rule detected',
                'message': f'A rule with the same description already exists',
                'details': {
                    'existing_rule_id': duplicate_info['id'],
                    'existing_rule_name': duplicate_info['name'],
                    'existing_rule_description': duplicate_info['description']
                }
            }), 400
        
        # Add refined rule
        rules.append(refined_rule)
        
        # Save to YAML
        if not save_rules_to_yaml(rules):
            return jsonify({'error': 'Failed to save rule'}), 500
        
        return jsonify({
            'message': 'Rule added successfully',
            'rule': refined_rule,
            'refinement': {
                'quality_score': refinement_info['quality_score'],
                'enhancements': refinement_info['enhancements'],
                'warnings': refinement_info['warnings'],
                'semantic_clarity_issues': refinement_info.get('semantic_clarity_issues', []),
                'applicability_warnings': refinement_info.get('applicability_warnings', []),
                'impact_analysis': refinement_info.get('impact_analysis', {})
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/rules/preview', methods=['POST'])
@admin_required
def preview_rule_refinement():
    """Preview how a rule will be refined without saving"""
    try:
        rule_data = request.json
        
        # Refine and validate the rule
        is_valid, refined_rule, refinement_info = refine_and_validate_rule(rule_data)
        
        return jsonify({
            'original': rule_data,
            'refined': refined_rule,
            'is_valid': is_valid,
            'validation_errors': refinement_info['validation_errors'],
            'warnings': refinement_info['warnings'],
            'enhancements': refinement_info['enhancements'],
            'quality_score': refinement_info['quality_score'],
            'semantic_clarity_issues': refinement_info.get('semantic_clarity_issues', []),
            'applicability_warnings': refinement_info.get('applicability_warnings', []),
            'impact_analysis': refinement_info.get('impact_analysis', {})
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/rules/<rule_id>', methods=['PUT'])
@admin_required
def update_rule(rule_id):
    """Update an existing rule (Admin only) - with automatic refinement"""
    try:
        rule_data = request.json
        
        # Refine and validate the rule
        is_valid, refined_rule, refinement_info = refine_and_validate_rule(rule_data)
        
        # If there are validation errors, return them
        if not is_valid:
            return jsonify({
                'error': 'Rule validation failed',
                'validation_errors': refinement_info['validation_errors'],
                'warnings': refinement_info['warnings']
            }), 400
        
        # Load existing rules
        rules = load_rules_from_yaml()
        
        # Find rule index
        rule_index = next((i for i, r in enumerate(rules) if r['id'] == rule_id), None)
        if rule_index is None:
            return jsonify({'error': f'Rule {rule_id} not found'}), 404
        
        # Keep original created date if it exists
        if 'created_date' in rules[rule_index]:
            refined_rule['created_date'] = rules[rule_index]['created_date']
        
        # Update rule with refined version
        rules[rule_index] = refined_rule
        
        # Save to YAML
        if not save_rules_to_yaml(rules):
            return jsonify({'error': 'Failed to update rule'}), 500
        
        return jsonify({
            'message': 'Rule updated successfully',
            'rule': refined_rule,
            'refinement': {
                'quality_score': refinement_info['quality_score'],
                'enhancements': refinement_info['enhancements'],
                'warnings': refinement_info['warnings'],
                'semantic_clarity_issues': refinement_info.get('semantic_clarity_issues', []),
                'applicability_warnings': refinement_info.get('applicability_warnings', []),
                'impact_analysis': refinement_info.get('impact_analysis', {})
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/rules/<rule_id>', methods=['DELETE'])
@admin_required
def delete_rule(rule_id):
    """Delete a rule (Admin only)"""
    try:
        # Load existing rules
        rules = load_rules_from_yaml()
        
        # Find and remove rule
        original_count = len(rules)
        rules = [r for r in rules if r['id'] != rule_id]
        
        if len(rules) == original_count:
            return jsonify({'error': f'Rule {rule_id} not found'}), 404
        
        # Save to YAML
        if not save_rules_to_yaml(rules):
            return jsonify({'error': 'Failed to delete rule'}), 500
        
        return jsonify({
            'message': 'Rule deleted successfully'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================================
# END RULES MANAGEMENT API
# ============================================================================

# ============================================================================
# ADMIN PANEL ROUTES
# ============================================================================

# Admin panel page is now handled by React
# The API endpoints for admin are still available below

@app.route('/api/admin/stats')
@admin_required
def admin_stats():
    """Get system statistics for admin panel"""
    try:
        # User stats
        user_stats = auth.get_user_stats()
        
        # Rules stats
        rules = load_rules_from_yaml()
        critical_rules = sum(1 for r in rules if r.get('severity') == 'critical')
        
        # Check if database file exists
        db_exists = os.path.exists('analyzer.db')
        analysis_count = 0
        
        if db_exists:
            try:
                import sqlite3
                conn = sqlite3.connect('analyzer.db')
                cursor = conn.cursor()
                # Check if analyses table exists
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='analyses'")
                if cursor.fetchone():
                    cursor.execute('SELECT COUNT(*) FROM analyses')
                    analysis_count = cursor.fetchone()[0]
                conn.close()
            except:
                pass
        
        stats = {
            'users': user_stats,
            'rules': {
                'total': len(rules),
                'critical': critical_rules
            },
            'system': {
                'analyses_run': analysis_count
            }
        }
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/users', methods=['GET'])
@admin_required
def admin_get_users():
    """Get all users"""
    try:
        users = auth.get_all_users()
        return jsonify({'users': users})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/users', methods=['POST'])
@admin_required
def admin_create_user():
    """Create a new user"""
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        role = data.get('role', 'user')
        
        if not username or not password:
            return jsonify({'error': 'Username and password required'}), 400
        
        user_id = auth.create_user(username, password, role)
        return jsonify({
            'message': 'User created successfully',
            'user_id': user_id
        })
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/users/<int:user_id>', methods=['PUT'])
@admin_required
def admin_update_user(user_id):
    """Update user information"""
    try:
        data = request.json
        username = data.get('username')
        role = data.get('role')
        
        auth.update_user(user_id, username=username, role=role)
        return jsonify({'message': 'User updated successfully'})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
@admin_required
def admin_delete_user(user_id):
    """Delete a user"""
    try:
        # Prevent deleting yourself
        current_user = get_current_user()
        if current_user['id'] == user_id:
            return jsonify({'error': 'Cannot delete your own account'}), 400
        
        auth.delete_user(user_id)
        return jsonify({'message': 'User deleted successfully'})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/users/<int:user_id>/password', methods=['POST'])
@admin_required
def admin_change_password(user_id):
    """Change user password"""
    try:
        data = request.json
        new_password = data.get('password')
        
        if not new_password:
            return jsonify({'error': 'New password required'}), 400
        
        auth.change_password(user_id, new_password)
        return jsonify({'message': 'Password changed successfully'})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/sessions', methods=['GET'])
@admin_required
def admin_get_sessions():
    """Get all active sessions"""
    try:
        sessions = auth.get_all_sessions()
        return jsonify({'sessions': sessions})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/sessions/<token>', methods=['DELETE'])
@admin_required
def admin_revoke_session(token):
    """Revoke a specific session"""
    try:
        # Prevent revoking your own session
        if session.get('session_token') == token:
            return jsonify({'error': 'Cannot revoke your own session'}), 400
        
        success = auth.revoke_session(token)
        if success:
            return jsonify({'message': 'Session revoked successfully'})
        else:
            return jsonify({'error': 'Session not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/sessions/user/<int:user_id>', methods=['DELETE'])
@admin_required
def admin_revoke_user_sessions(user_id):
    """Revoke all sessions for a user"""
    try:
        # Prevent revoking your own sessions
        current_user = get_current_user()
        if current_user['id'] == user_id:
            return jsonify({'error': 'Cannot revoke your own sessions'}), 400
        
        count = auth.revoke_all_user_sessions(user_id)
        return jsonify({
            'message': f'Revoked {count} session(s) successfully',
            'count': count
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================================
# END ADMIN PANEL ROUTES
# ============================================================================

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_react(path):
    """Serve React app for all routes not matched by API endpoints"""
    # Check if it's a request for a static file
    if path and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    # Otherwise, serve the React app
    return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    # Check if required environment variables are set
    required_vars = [
        'AZURE_OPENAI_ENDPOINT',
        'AZURE_OPENAI_API_KEY',
        'AZURE_OPENAI_DEPLOYMENT_NAME'
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"Warning: Missing environment variables: {', '.join(missing_vars)}")
        print("Please set these variables in your .env file or environment")
    
    app.run(debug=True, host='0.0.0.0', port=5004)
