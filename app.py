import os
import requests
import fitz  # PyMuPDF
from flask import Flask, request, jsonify, render_template
import json
from datetime import datetime
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import bleach
from config import get_config
from PIL import Image
import pytesseract
import io
from urllib.parse import urlparse
from uuid import uuid4

# Load environment variables
load_dotenv()

# Get configuration
config = get_config()

# Configuration
UPLOAD_FOLDER = config.UPLOAD_FOLDER
OUTPUT_FOLDER = config.OUTPUT_FOLDER

# Create directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(config.LOG_FOLDER, exist_ok=True)

# Ollama configuration
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL', 'http://localhost:11434/api/generate')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3')
OLLAMA_TIMEOUT = int(os.getenv('OLLAMA_TIMEOUT', '120'))

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH

# Set secret key
app.config['SECRET_KEY'] = config.SECRET_KEY

# Initialize rate limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)
limiter.init_app(app)

# API key for authentication
API_KEY = config.API_KEY

def verify_api_key(request_api_key):
    """Verify API key with constant-time comparison to prevent timing attacks"""
    if not request_api_key:
        return False
    
    # Use constant-time comparison to prevent timing attacks
    import hmac
    return hmac.compare_digest(request_api_key, API_KEY)

def log_incoming(message):
    """Log to incoming.log with timestamp"""
    timestamp = datetime.now().strftime("%d %b %Y, %H:%M")
    with open(os.path.join(config.LOG_FOLDER, 'incoming.log'), 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")

def log_outgoing(message):
    """Log to outgoing.log with timestamp"""
    timestamp = datetime.now().strftime("%d %b %Y, %H:%M")
    with open(os.path.join(config.LOG_FOLDER, 'outgoing.log'), 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")

def check_and_rename_log_file(log_file, backup_file):
    """Check and rotate log files"""
    # Prepend log folder to file paths
    log_file = os.path.join(config.LOG_FOLDER, log_file)
    backup_file = os.path.join(config.LOG_FOLDER, backup_file)
    
    size_limit = 500 * 1024
    if os.path.exists(log_file):
        file_size = os.path.getsize(log_file)
        if file_size > size_limit:
            try:
                os.rename(log_file, backup_file)
                print(f"Rotated '{log_file}' to '{backup_file}'")
            except OSError as e:
                print(f"Error rotating log file: {e}")

def count_words(text):
    """Count words in text"""
    return len(text.split()) if text else 0

def extract_text_from_pdf(pdf_path):
    """Extract text from PDF with OCR fallback for image-based PDFs"""
    extracted_text = ""
    try:
        doc = fitz.open(pdf_path)
        log_incoming(f"Processing PDF with {len(doc)} pages.")

        for page_num, page in enumerate(doc):
            page_text = page.get_text()
            if page_text.strip():
                extracted_text += page_text + "\n"
                log_incoming(f"Page {page_num + 1}: Extracted text directly.")
            else:
                log_incoming(f"Page {page_num + 1}: No text found, attempting OCR.")
                # Try OCR as fallback
                try:
                    pix = page.get_pixmap()
                    img_data = pix.tobytes("png")
                    image = Image.open(io.BytesIO(img_data))
                    ocr_text = pytesseract.image_to_string(image)
                    if ocr_text.strip():
                        extracted_text += ocr_text + "\n"
                        log_incoming(f"Page {page_num + 1}: Extracted text via OCR.")
                    else:
                        log_incoming(f"Page {page_num + 1}: OCR did not yield any text.")
                except Exception as ocr_error:
                    log_incoming(f"Error during OCR on page {page_num + 1}: {ocr_error}")
        doc.close()
    except Exception as e:
        log_incoming(f"Error processing PDF: {e}")
        return None
    return extracted_text

def cleanup_temp_file(file_path):
    """Safely remove temporary file"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            log_incoming(f"Cleaned up temporary file: {file_path}")
    except Exception as e:
        log_incoming(f"Error cleaning up file {file_path}: {e}")

def summarize_text(text_content):
    """Generate simple summary"""
    if not text_content or not text_content.strip():
        return "No content to summarize"
    words = text_content.split()
    if len(words) > config.SUMMARY_WORD_LIMIT:
        summary = " ".join(words[:config.SUMMARY_PREFIX_WORDS]) + " ... " + " ".join(words[-config.SUMMARY_SUFFIX_WORDS:])
    else:
        summary = " ".join(words)
    return summary

def summarize_text_with_llama3(text_content):
    """Generate AI-powered summary using Ollama Llama3"""
    if not text_content or not text_content.strip():
        log_incoming("Cannot summarize empty content.")
        return "No content to summarize"

    log_incoming("Sending content to Ollama for summarization...")
    try:
        payload = {
            "model": OLLAMA_MODEL,
            "prompt": f"Please provide a concise summary of the following text:\n\n---\n\n{text_content}\n\n---\n\nSummary:",
            "stream": False
        }
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=OLLAMA_TIMEOUT)
        response.raise_for_status()
        summary = response.json().get('response', '').strip()
        log_incoming("Successfully received summary from Ollama.")
        return summary
    except requests.exceptions.Timeout as e:
        log_incoming(f"Timeout connecting to Ollama API: {e}")
        log_incoming("Falling back to simple summarization due to Ollama timeout.")
        return summarize_text(text_content)
    except requests.exceptions.ConnectionError as e:
        log_incoming(f"Connection error with Ollama API: {e}")
        log_incoming("Falling back to simple summarization due to Ollama connection error.")
        return summarize_text(text_content)
    except requests.exceptions.RequestException as e:
        log_incoming(f"Error connecting to Ollama API: {e}")
        log_incoming("Falling back to simple summarization due to Ollama request error.")
        return summarize_text(text_content)
    except Exception as e:
        log_incoming(f"An unexpected error occurred during summarization: {e}")
        log_incoming("Falling back to simple summarization due to unexpected error.")
        return summarize_text(text_content)

def save_summary_to_file(documentID, output_data):
    """Save summary data to JSON file"""
    output_filename = f"{documentID}.json"
    output_path = os.path.join(config.OUTPUT_FOLDER, output_filename)
    log_incoming(f"writing to {documentID}.json")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=4)
    log_incoming(f"done writing {documentID}.json")
    return output_path

def allowed_pdf_file(filename):
    """Return True when the uploaded filename has a PDF extension."""
    return bool(filename and filename.lower().endswith('.pdf'))

def is_valid_url(url):
    """Validate callback URLs before saving them for outbound processing."""
    parsed = urlparse(url)
    return parsed.scheme in {'http', 'https'} and bool(parsed.netloc)

@app.route('/summarize', methods=['POST'])
@limiter.limit("10 per minute")
def summarize_pdf_endpoint():
    """Main endpoint"""
    timestamp = datetime.now().strftime("%d %b %Y, %H:%M")
    log_incoming("script started")
    log_incoming(f"script started at {timestamp}")
    
    try:
        # API key verification with constant-time comparison
        api_key = request.headers.get('X-API-Key') or request.args.get('api_key')
        if not verify_api_key(api_key):
            log_incoming("Invalid API key")
            return jsonify({'error': 'Invalid API key'}), 401

        if 'file' not in request.files:
            log_incoming("No file part in request")
            return jsonify({"error": "No file part in request"}), 400

        file = request.files['file']
        if file.filename == '':
            log_incoming("No file selected")
            return jsonify({"error": "No file selected"}), 400

        if file and allowed_pdf_file(file.filename):
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid4().hex}_{filename}"
            pdf_path = os.path.join(UPLOAD_FOLDER, unique_filename)
            
            file.save(pdf_path)
            log_incoming(f"File '{filename}' uploaded successfully as '{unique_filename}'.")

            extracted_content = extract_text_from_pdf(pdf_path)
            if not extracted_content:
                # Clean up the uploaded file on error
                cleanup_temp_file(pdf_path)
                log_incoming("Could not extract text from PDF")
                return jsonify({"error": "Could not extract text"}), 500

            extracted_words = count_words(extracted_content)
            log_incoming(f"data extracted: {extracted_words} words")

            # Use AI-powered summarization with Ollama
            summary = summarize_text_with_llama3(extracted_content)
            summary_words = count_words(summary) if summary else 0
            log_incoming(f"summary returns with summary: {summary_words} words")

            # Clean up the uploaded file after processing
            cleanup_temp_file(pdf_path)

            # Get form parameters with sanitization (all parameters are now required)
            documentID = bleach.clean(request.form.get("documentID", "").strip())
            apiFunction = bleach.clean(request.form.get("apiFunction", "").strip())
            dataSearchField = bleach.clean(request.form.get("dataSearchField", "").strip())
            dataField = bleach.clean(request.form.get("dataField", "").strip())

            # Validate required parameters
            if not documentID or not apiFunction or not dataSearchField or not dataField:
                log_incoming("Missing required form parameters")
                return jsonify({"error": "Missing required form parameters: documentID, apiFunction, dataSearchField, and dataField are all required"}), 400

            if not is_valid_url(apiFunction):
                log_incoming("Invalid apiFunction URL")
                return jsonify({"error": "apiFunction must be a valid http or https URL"}), 400

            # Create output data
            output_data = {
                "documentID": documentID,
                "DataSearchField": dataSearchField,
                "DataField": dataField,
                "apiFunction": apiFunction,
                "summary": summary
            }

            # Save to file
            output_path = save_summary_to_file(documentID, output_data)

            # Check log file sizes
            check_and_rename_log_file('incoming.log', 'incomingBk.log')
            check_and_rename_log_file('outgoing.log', 'outgoingBk.log')

            return jsonify({
                "message": "File processed successfully.",
                "documentID": documentID,
                "summary_file": output_path,
                "summary_content": summary,
            })

        else:
            log_incoming("Invalid file type - only PDF files are accepted")
            return jsonify({"error": "Invalid file type - only PDF files are accepted"}), 400
            
    except Exception as e:
        log_incoming(f"Error processing request: {e}")
        return jsonify({"error": "Processing failed"}), 500

@app.route('/test-save', methods=['POST'])
def test_save_endpoint():
    """
    Test endpoint to save dummy data to a JSON file for testing purposes.
    Accepts parameters via form-data or query string.
    """
    # API key verification with constant-time comparison
    api_key = request.headers.get('X-API-Key') or request.args.get('api_key') or request.form.get('api_key')
    if not verify_api_key(api_key):
        log_incoming("Invalid API key for test-save endpoint")
        return jsonify({'error': 'Invalid API key'}), 401
    
    # Get parameters from form-data or query string
    apiFunction = request.form.get("apiFunction") or request.args.get("apiFunction")
    documentID = request.form.get("documentID") or request.args.get("documentID")
    dataSearchField = request.form.get("dataSearchField") or request.args.get("dataSearchField")
    dataField = request.form.get("dataField") or request.args.get("dataField")
    summary = request.form.get("summary") or request.args.get("summary", "This is a test summary for testing purposes.")

    # Validate required parameters
    if not apiFunction:
        return jsonify({"error": "Missing apiFunction parameter"}), 400
    if not documentID:
        return jsonify({"error": "Missing documentID parameter"}), 400
    if not dataSearchField:
        return jsonify({"error": "Missing dataSearchField parameter"}), 400
    if not dataField:
        return jsonify({"error": "Missing dataField parameter"}), 400

    # Create output JSON data
    output_data = {
        "documentID": documentID,
        "DataSearchField": dataSearchField,
        "DataField": dataField,
        "apiFunction": apiFunction,
        "summary": summary
    }

    # Save to file using helper function
    try:
        output_path = save_summary_to_file(documentID, output_data)
        
        return jsonify({
            "message": "Test data saved successfully.",
            "output_file": output_path,
            "data": output_data
        })
    except Exception as e:
        log_incoming(f"Error saving test data: {e}")
        return jsonify({"error": "Failed to save test data."}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    try:
        # Check if required directories exist
        required_dirs = [UPLOAD_FOLDER, config.OUTPUT_FOLDER, config.LOG_FOLDER]
        dir_status = {}
        for directory in required_dirs:
            dir_status[directory] = os.path.exists(directory)
        
        # Check if we can write to directories
        write_test = {}
        for directory in required_dirs:
            if os.path.exists(directory):
                try:
                    test_file = os.path.join(directory, '.write_test')
                    with open(test_file, 'w') as f:
                        f.write('test')
                    os.remove(test_file)
                    write_test[directory] = True
                except:
                    write_test[directory] = False
            else:
                write_test[directory] = False
        
        return jsonify({
            "status": "healthy",
            "directories": dir_status,
            "write_permissions": write_test,
            "environment": config.FLASK_ENV
        })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500

@app.route('/')
def home():
    """Render the browser-based upload interface."""
    return render_template('index.html')

if __name__ == '__main__':
    print(f"=== PDF Summarization API ===")
    print(f"Environment: {config.FLASK_ENV}")
    # Don't expose API key in production
    if config.FLASK_ENV == 'development':
        print(f"API Key: {API_KEY}")
    else:
        print("API Key: [REDACTED IN PRODUCTION]")
    print("Starting server on http://localhost:5001")
    print("⚠️  IMPORTANT: Use http:// not https://")
    # Run without HTTPS enforcement
    app.run(host='127.0.0.1', port=5001, debug=config.DEBUG)