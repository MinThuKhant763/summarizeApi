# PDF Summarization API

A Flask-based API for extracting text from PDF documents and generating concise summaries.

## Features

- PDF text extraction using PyMuPDF
- AI-powered text summarization with Ollama (Llama3) (optional)
- Fallback to simple text summarization when AI is unavailable
- RESTful API endpoints
- Browser-based web UI for manual PDF uploads
- File upload and processing
- JSON output generation
- Rate limiting for security
- Environment-based configuration
- Input sanitization
- Comprehensive logging

## Prerequisites

- Python 3.7+
- pip (Python package installer)
- Ollama (for AI-powered summarization, optional but recommended)

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd summary-api
   ```

2. Create a virtual environment (optional but recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

## AI Summarization with Ollama

The API uses Ollama with the Llama3 model for AI-powered text summarization. When Ollama is not available or times out, the API automatically falls back to a simple summarization method.

### Prerequisites for AI Summarization

1. Install Ollama from [https://ollama.com/](https://ollama.com/)
2. Pull the Llama3 model:
   ```bash
   ollama pull llama3
   ```
3. Start the Ollama service:
   ```bash
   ollama serve
   ```

### Fallback Mechanism

When Ollama is unavailable, the API automatically uses a simple summarization method:
- For documents with more than 50 words: First 25 words + last 15 words
- For smaller documents: Full text is returned

This ensures that the API always returns a summary, even when the AI component is temporarily unavailable.

### Timeout Handling

Large documents may take longer to process with Ollama. The API has a 120-second timeout for Ollama requests. For very large documents, consider increasing the client-side timeout to 150-180 seconds.


## Deploying to Vercel

This repository includes `vercel.json` so Vercel can run the Flask app with the Python serverless runtime. It also includes `.vercelignore` to keep local logs, generated summaries, uploads, and test PDFs out of deployments.

1. Install and log in to the Vercel CLI:
   ```bash
   npm i -g vercel
   vercel login
   ```
2. Configure required environment variables in the Vercel dashboard or CLI:
   ```bash
   vercel env add SECRET_KEY
   vercel env add API_KEY
   vercel env add FLASK_ENV
   ```
   Use `production` for `FLASK_ENV` in production deployments.
3. Deploy from the repository root:
   ```bash
   vercel --prod
   ```

### Vercel runtime notes

- Vercel serverless functions only provide durable write access during a request under `/tmp`. When `VERCEL` is present, uploads, summaries, and logs default to `/tmp/uploads`, `/tmp/summaries`, and `/tmp/logs`. Use durable storage if you need generated JSON files after the request completes.
- The hosted Vercel function cannot reach a local Ollama daemon at `localhost`. Set `OLLAMA_API_URL`, `OLLAMA_MODEL`, and `OLLAMA_TIMEOUT` to a reachable service if you want AI summaries in production; otherwise the app falls back to simple summarization.
- OCR requires the Tesseract system binary. Vercel installs Python packages from `requirements.txt`, but does not include the Tesseract binary by default, so scanned-image PDFs may need a custom OCR service.

## Configuration

Create a `.env` file with the following variables:

```env
SECRET_KEY=your-very-long-random-secret-key-here-change-this
API_KEY=your-production-api-key-here-change-this
FLASK_ENV=production
```

## Usage

### Starting the API Server

```bash
python3 app.py
```

The server will start on `http://localhost:5001`. Open that URL in your browser to use the web UI, or call the API directly.

### API Endpoints

#### GET /

Open the browser-based upload interface. The form accepts your API key, PDF, document ID, callback URL, and field names, then displays the generated summary after processing.

#### POST /summarize

Process a PDF file and generate a summary.

**Headers:**
- `X-API-Key`: Your API key (required)

**Form Data:**
- `file`: PDF file to process (required)
- `documentID`: Document identifier (required)
- `apiFunction`: API endpoint for saving the summary (required)
- `dataSearchField`: Field name for document ID in the save API (required)
- `dataField`: Field name for summary content in the save API (required)

**Response:**
```json
{
  "message": "File processed successfully.",
  "documentID": "doc_1234567890",
  "summary_file": "summaries/doc_1234567890.json",
  "summary_content": "This is a summary of the PDF content..."
}
```

**Note:** The `summary_content` field will contain either the AI-generated summary (if Ollama is available) or the fallback simple summary (if Ollama is unavailable or times out).

#### GET /health

Check the health status of the API.

**Response:**
```json
{
  "status": "healthy",
  "directories": {
    "uploads": true,
    "summaries": true,
    "logs": true
  },
  "write_permissions": {
    "uploads": true,
    "summaries": true,
    "logs": true
  },
  "environment": "production"
}
```

#### GET /

Get information about the API.

### Processing Summaries

To process generated summaries and send them to external APIs:

```bash
python3 process_summaries.py
```

### Setting up Logging

To initialize log directories and files:

```bash
python3 setup_logging.py
```

## Security

- API endpoints are protected with an API key
- Rate limiting is implemented (10 requests per minute)
- Input sanitization using bleach
- File type validation for uploads
- Secure filename handling

## File Structure

```
summary-api/
├── app.py              # Main Flask application
├── templates/          # Browser UI templates
├── static/             # Browser UI JavaScript and CSS
├── process_summaries.py # Summary processing script
├── simple_cron_job.py   # Simplified processing script
├── setup_logging.py     # Logging setup script
├── summary_processor.py # Shared processing logic
├── requirements.txt     # Python dependencies
├── .env                # Environment variables
├── .env.example        # Example environment file
├── uploads/            # Uploaded PDF files
├── summaries/          # Generated summaries
│   └── archivedData/   # Processed summaries
├── logs/               # Log files
└── README.md           # This file
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key for sessions | Required |
| `API_KEY` | API key for endpoint protection | Required |
| `FLASK_ENV` | Environment (development/production) | development |

## Logging

The application creates several log files:

- `logs/incoming.log`: Incoming request logs
- `logs/outgoing.log`: Outgoing response logs
- `logs/incoming_cron.log`: Cron job incoming logs
- `logs/outgoing_cron.log`: Cron job outgoing logs
- `logs/app.log`: General application logs

## Rate Limiting

The API implements rate limiting:

- Default: 100 requests per hour
- /summarize endpoint: 10 requests per minute

## Error Handling

The application includes comprehensive error handling:

- File upload errors
- PDF processing errors
- API call errors
- File system errors
- Validation errors
- Ollama connection errors with fallback to simple summarization

## Testing

To test the API, you can use curl:

```bash
# Upload a PDF file and generate summary (with increased timeout for large files)
curl -X POST \
  -H "X-API-Key: your-api-key" \
  -F "file=@path/to/your/document.pdf" \
  -F "documentID=doc123" \
  -F "apiFunction=https://httpbin.org/post" \
  -F "dataSearchField=documentId" \
  -F "dataField=summary" \
  --max-time 180 \
  http://localhost:5001/summarize
```

### Timeout Handling

For large PDF files (especially those requiring OCR), increase the client timeout:
- Small documents: 30-60 seconds
- Large documents: 150-180 seconds

The API has a 120-second timeout for Ollama requests. If Ollama times out, the fallback mechanism will provide a simple summary.

## License

This project is licensed under the MIT License.