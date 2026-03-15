# Agentic Data Ingestion Template

An autonomous, multi-agent data ingestion system capable of handling diverse file formats with intelligent detection, validation, and transformation.

## Features

- **Tiered Detection**: Fast deterministic format detection with LLM fallback for ambiguous files
- **Multi-Agent Orchestration**: LangGraph-based state machine for complex workflows
- **Format Support**: CSV, JSON, Parquet, XLSX, XML, EDI, AL3, BAI2, PDF (OCR), and more
- **Security**: PII redaction, encryption at rest and in transit
- **Scalability**: Designed for 100k+ files/day with distributed processing
- **Auditability**: Complete reasoning chain logging for every ingestion job

## Quick Start

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .

# For development
pip install -e ".[dev]"
```

### Configuration

Create a `.env` file:

```env
# LLM Configuration
GOOGLE_API_KEY=your_api_key_here

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/ingestion_db

# Storage
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
S3_BUCKET_NAME=ingestion-files
```

### Running the API

```bash
uvicorn src.api.main:app --reload
```

## Architecture

See [blueprint_architecture.md](docs/blueprint_architecture.md) for detailed technical specifications.

## Project Structure

```
agentic-data-ingestion/
├── src/
│   ├── agents/          # Agent implementations
│   ├── extractors/      # Format-specific extractors
│   ├── orchestrator/    # LangGraph state machine
│   ├── api/            # FastAPI endpoints
│   └── utils/          # Shared utilities
├── tests/              # Test suite
└── docs/               # Documentation
```

## License

MIT
