<<<<<<< HEAD
# DOCUVEX — Professional Document Intelligence

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab.svg)
![Node](https://img.shields.io/badge/Node-20%2B-339933.svg)
![Tests](https://img.shields.io/badge/tests-25%20passing-brightgreen.svg)

> Enterprise-grade document-to-Markdown conversion for LLM pipelines and text analysis.

DOCUVEX is a full-stack document intelligence platform that extracts text, tables, headings, lists, and metadata from PDFs, Word documents, PowerPoint slides, Excel spreadsheets, images, HTML pages, and more — outputting clean, structure-preserving Markdown ready for LLM ingestion or human consumption.

## Why DOCUVEX?

- **High-fidelity conversion** — preserves document structure (headings, tables, lists, links, metadata)
- **12+ format converters** — PDF, DOCX, PPTX, XLSX, CSV, JSON, XML, HTML, images, ZIP, plain text, YouTube transcripts
- **Async job queue** — non-blocking conversion of large files with progress tracking
- **Production REST API** — FastAPI backend with OpenAPI docs, CORS, and health checks
- **Premium web UI** — React + TypeScript + Tailwind with drag-and-drop upload and live results
- **Security-first** — private host blocking, configurable upload limits, sandboxed conversion
- **Extensible architecture** — register custom converters and plugins with a clean plugin API
- **LLM-ready output** — optimized Markdown for downstream AI/ML pipelines

## Architecture

```
DOCUVEX/
├── docuvex-core/     # Conversion engine (Python package)
├── docuvex-api/      # FastAPI REST server + async job queue
├── docuvex-web/      # React + TypeScript frontend
├── tests/            # Engine + API test suite (25 tests)
├── Dockerfile        # Multi-stage production build
└── docker-compose.yml # One-command deployment
```

| Layer | Tech | Purpose |
|-------|------|---------|
| Core | Python 3.10+ | Format detection, converters, Markdown output |
| API | FastAPI, Uvicorn | REST endpoints, async job queue, file upload |
| Web | React 18, TypeScript, Vite, Tailwind | Drag-and-drop UI, live results, history |
| Queue | Threaded worker pool | Non-blocking conversion of large files |

## Quick Start

### Option 1: Docker (recommended)

```bash
docker compose up -d
# API: http://localhost:8000
# Web UI: http://localhost:8000 (served by API)
```

### Option 2: Local development

```bash
# Install core engine
pip install -e docuvex-core[all]

# Install API server
pip install -e docuvex-api

# Install frontend
cd docuvex-web && npm install && npm run dev

# Start API server (in another terminal)
cd docuvex-api && uvicorn docuvex_api:app --reload
```

Open http://localhost:3000 for the web UI (dev proxy) or http://127.0.0.1:8000 for the API.

## Usage

### Python SDK

```python
from docuvex_core import Docuvex, StreamInfo

engine = Docuvex()

# Convert a local file
result = engine.convert_local("report.pdf")
print(result.markdown)
print(result.metadata)  # {'pages': 5, 'tables': 2, ...}

# Convert from URL
result = engine.convert_url("https://example.com/article")

# Convert YouTube transcript
result = engine.convert_url("https://www.youtube.com/watch?v=...")

# Convert raw stream
import io
result = engine.convert_stream(
    io.BytesIO(b"# Hello"),
    stream_info=StreamInfo(extension=".md")
)
```

### REST API

```bash
# Convert text synchronously
curl -X POST http://localhost:8000/convert/text \
  -H "Content-Type: application/json" \
  -d '{"source_type":"text","source":"# Hello"}'

# Upload a file (async job)
curl -X POST http://localhost:8000/convert/upload \
  -F "file=@report.pdf"

# Poll job status
curl http://localhost:8000/convert/jobs/{job_id}

# Download result
curl http://localhost:8000/convert/output/{job_id} -o output.md
```

Full API docs: http://localhost:8000/docs

### Web UI

1. Open http://localhost:8000 (or http://localhost:3000 in dev)
2. Drag a file, paste a URL, or enter text
3. View the Markdown output with metadata, copy, or download

## Supported Formats

| Format | Extension | Converter | Metadata |
|--------|-----------|-----------|----------|
| PDF | `.pdf` | PdfConverter | pages, tables, author |
| Word | `.docx` | DocxConverter | headings, lists, tables |
| PowerPoint | `.pptx` | PptxConverter | slides, notes |
| Excel | `.xlsx` | XlsxConverter | sheets, rows, columns |
| CSV | `.csv` | CsvConverter | rows, columns |
| JSON | `.json` | JsonConverter | keys, structure |
| XML | `.xml` | XmlConverter | root, elements |
| HTML | `.html` | HtmlConverter | links, images |
| Images | `.jpg`, `.png` | ImageConverter | EXIF, optional caption |
| ZIP | `.zip` | ZipConverter | entries |
| YouTube | URL | YouTubeConverter | transcript, duration |
| Text | `.txt`, `.md` | PlainTextConverter | charset |

## Configuration

Set environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `DOCUVEX_HOST` | `0.0.0.0` | Bind address |
| `DOCUVEX_PORT` | `8000` | Port |
| `DOCUVEX_UPLOAD_DIR` | `./uploads` | Upload storage |
| `DOCUVEX_OUTPUT_DIR` | `./outputs` | Output storage |
| `DOCUVEX_MAX_UPLOAD_MB` | `50` | Max upload size |
| `DOCUVEX_ALLOW_REMOTE` | `true` | Allow URL conversion |
| `DOCUVEX_ENABLE_LLM_CAPTION` | `false` | Enable image captioning |
| `DOCUVEX_LLM_MODEL` | — | LLM model for captions |
| `DOCUVEX_MAX_CONCURRENT_JOBS` | `4` | Worker pool size |

## Testing

```bash
# Run all tests
pytest

# Core engine tests only
pytest tests/core/

# API tests only
pytest tests/api/
```

## Extending

Register a custom converter:

```python
from docuvex_core import Docuvex, DocumentConverter, ConversionResult, StreamInfo

class MyConverter(DocumentConverter):
    @property
    def name(self) -> str:
        return "MyConverter"

    def accepts(self, file_stream, stream_info: StreamInfo) -> bool:
        return stream_info.extension == ".myext"

    def convert(self, file_stream, stream_info: StreamInfo, **options) -> ConversionResult:
        return ConversionResult(markdown="...", title=stream_info.filename)

engine = Docuvex()
engine.register(MyConverter(), priority=0.0, formats=(".myext",))
```

## Security

- Private/loopback hosts are blocked for remote fetching (SSRF protection)
- Configurable upload size limits prevent DoS
- Conversion runs with the privileges of the server process — run in a sandbox for untrusted input
- No authentication by default — add your own in front of the API for public deployment

## License

MIT — see [LICENSE](LICENSE).

DOCUVEX is an original, independently developed document intelligence platform.
=======
# DOCUVEX-v1.0.0
Turn any document into LLM-ready Markdown — with fidelity. DOCUVEX extracts text, tables, headings, lists &amp; metadata from 12+ formats and outputs clean Markdown, powered by a FastAPI backend and a premium React UI.
>>>>>>> 57c0920a48ad06ae97a462a48100d2c30d7893b7
