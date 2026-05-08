# Intelligent Document Extraction Platform

Python-based document extraction platform for:
- Aadhaar Card
- Driving Licence
- Passport
- Invoice

It uses OCR + LLM-assisted extraction, template-based field mapping, configurable output fields, and stores extracted results in a database.

## Tech Stack
- Backend: FastAPI
- OCR: Tesseract (adapter-based; can be swapped)
- LLM: OpenAI/Azure/local OpenAI-compatible endpoint
- Database: PostgreSQL-ready (default local SQLite for quick start)
- ORM: SQLAlchemy
- UI: Streamlit
- Logging: structlog with aspect-style logging decorator
- Validation: Pydantic
- DI: dependency-injector
- Config: pydantic-settings
- Testing: pytest

## Quick Start
1. Create virtual environment and install dependencies:
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Copy environment file:
```powershell
copy .env.example .env
```

3. Run FastAPI backend:
```powershell
uvicorn app.main:app --reload
```

4. Run Streamlit UI (new terminal):
```powershell
streamlit run streamlit_app.py
```

## API Endpoints
- `POST /documents/extract` (multipart: `file`, `document_type`, optional `output_fields`)
- `GET /documents/{document_id}`
- `GET /health`

## Notes
- For OCR, ensure Tesseract is installed on your machine and available in `PATH` (or set `TESSERACT_CMD` in `.env`).
- For LLM extraction, set `LLM_PROVIDER` and credentials in `.env`.
