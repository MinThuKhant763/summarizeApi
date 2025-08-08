# PDF Summarization API

A Flask-based API for extracting text from PDF documents and generating concise summaries.

## Features

- PDF text extraction using PyMuPDF
- Simple text summarization
- RESTful API endpoints
- File upload and processing
- JSON output generation
- Rate limiting for security
- Environment-based configuration
- Input sanitization
- Comprehensive logging

## Prerequisites

- Python 3.7+
- pip (Python package installer)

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

The server will start on `http://localhost:5001`.

### API Endpoints

#### POST /summarize

Process a PDF file and generate a summary.

**Headers:**
- `X-API-Key`: Your API key (required)

**Form Data:**
- `file`: PDF file to process (required)
- `documentID`: Document identifier (optional, auto-generated if not provided)
- `apiFunction`: API endpoint for saving the summary (optional)
- `dataSearchField`: Field name for document ID in the save API (optional)
- `dataField`: Field name for summary content in the save API (optional)

**Response:**
```json
{
  "message": "File processed successfully.",
  "documentID": "doc_1234567890",
  "summary_file": "summaries/doc_1234567890.json",
  "summary_content": "This is a summary of the PDF content..."
}
```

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

## Testing

To test the API, you can use curl:

```bash
# Upload a PDF file and generate summary
curl -X POST \
  -H "X-API-Key: your-api-key" \
  -F "file=@path/to/your/document.pdf" \
  -F "documentID=doc123" \
  http://localhost:5001/summarize
```

## License

This project is licensed under the MIT License.