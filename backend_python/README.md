# Justice Gang Compliance Agents - Python Backend

AI-powered compliance analysis backend converted from TypeScript to Python using FastAPI and LangChain.

## Features

- **FastAPI** web framework with automatic OpenAPI documentation
- **LangChain** integration for AI-powered compliance analysis
- **OpenAI GPT-4** for intelligent regulatory assessment
- **Supabase** database integration
- **File upload support** for documents (PDF, DOCX, TXT, MD)
- **Async/await** throughout for high performance
- **Comprehensive error handling** and logging
- **CORS middleware** for web app integration

## Quick Start

**Prerequisties**
Before you start, ensure you have `python3.11.5` installed. Any later version will not work.

Clone the repo if you have not already.

```
git clone https://github.com/dominicddl/JusticeGang
```

Ensure that you are working with a virtual environment, or have a conda environment set up. If not, please create one in the backend folder using the following command

```bash
python -m venv venv
```

Then, activate it.

```
source venv/bin/activate
```

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment:**

   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

3. **Run the server:**

   ```bash
   python run.py
   ```

4. **Access the API:**
   - Health check: http://localhost:8000/api/health
   - API documentation: http://localhost:8000/docs
   - Compliance analysis: http://localhost:8000/api/compliance

## API Endpoints

### Health Check

- `GET /api/health` - Service health status

### Github Compliance Analysis

- `POST /api/github/analyse` - Analyze code for compliance requirements
- `GET /api/github/analyse-pr` - Analyse a Github PR for compliance requirements

### Chat Analysis

- `POST /api/chat/message` - Analyse chat messages for any compliance requirements
- `POST /api/chat/upload` - Analyse an uploaded document for any compliance requirements

## Environment Variables

| Variable                    | Description          | Default                  |
| --------------------------- | -------------------- | ------------------------ |
| `PORT`                      | Server port          | `8000`                   |
| `HOST`                      | Server host          | `0.0.0.0`                |
| `ENVIRONMENT`               | Environment mode     | `development`            |
| `ALLOWED_ORIGINS`           | CORS allowed origins | `http://localhost:3000`  |
| `OPENAI_API_KEY`            | OpenAI API key       | Required for AI analysis |
| `SUPABASE_URL`              | Supabase project URL | Required for database    |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase service key | Required for database    |
| `MAX_FILE_SIZE_MB`          | Max upload file size | `10`                     |
| `MAX_FILES`                 | Max files per upload | `5`                      |

## File Upload Support

The API supports uploading documents for analysis:

- **PDF files** (.pdf)
- **Word documents** (.docx, .doc)
- **Text files** (.txt)
- **Markdown files** (.md)

Maximum file size: 10MB per file, 5 files per request.

## Development

### Project Structure

```
backend_python/
├── src/
│   ├── agents/
│   │   └── compliance_agent.py    # AI compliance analysis agent
│   ├── routes/
│   │   ├── health.py              # Health check endpoints
│   │   └── compliance.py          # Compliance analysis endpoints
│   ├── types/
│   │   └── compliance.py          # Pydantic models and types
│   ├── utils/
│   │   ├── document_processor.py  # Document processing utilities
│   │   ├── supabase.py            # Database client
│   │   └── validation.py          # Input validation utilities
│   └── main.py                    # FastAPI application
├── requirements.txt               # Python dependencies
├── run.py                        # Startup script
├── .env.example                  # Environment variables template
└── README.md                     # This file
```

### Running in Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env

# Run with auto-reload
python run.py
```

### API Documentation

FastAPI automatically generates interactive API documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Migration from TypeScript

This Python backend is a direct conversion of the original TypeScript/Express backend with the following improvements:

- **Type Safety**: Pydantic models provide runtime type validation
- **Auto Documentation**: FastAPI generates OpenAPI specs automatically
- **Async Performance**: Native async/await throughout the stack
- **Modern Python**: Uses latest Python features and best practices
- **Error Handling**: Comprehensive exception handling and logging

### Key Differences

1. **Framework**: Express.js → FastAPI
2. **Language**: TypeScript → Python
3. **AI Library**: LangChain JS → LangChain Python
4. **Validation**: Zod → Pydantic
5. **File Handling**: Multer → FastAPI UploadFile
6. **Type System**: TypeScript interfaces → Pydantic models

## License

MIT License - see original project for details.
