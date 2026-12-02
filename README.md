# DOCUVEX — Professional Document Intelligence

<div align="center">

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab.svg)
![Node](https://img.shields.io/badge/Node-20%2B-339933.svg)
![Tests](https://img.shields.io/badge/tests-25%20passing-brightgreen.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)
![React](https://img.shields.io/badge/React-18-61DAFB.svg)

**Enterprise-grade document-to-Markdown conversion for LLM pipelines and text analysis.**

[Features](#-features) • [Quick Start](#-quick-start) • [API](#-api) • [Contributing](CONTRIBUTING.md) • [License](LICENSE)

</div>

---

## 📖 What is DOCUVEX?

DOCUVEX is a full-stack document intelligence platform that extracts text, tables,
headings, lists, and metadata from **PDFs, Word documents, PowerPoint slides, Excel
spreadsheets, images, HTML pages, YouTube videos**, and more — outputting clean,
**structure-preserving Markdown** ready for LLM ingestion or human consumption.

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎯 **High-Fidelity Conversion** | Preserves document structure — headings, tables, lists, links, metadata |
| 📚 **12+ Format Converters** | PDF, DOCX, PPTX, XLSX, CSV, JSON, XML, HTML, images, ZIP, plain text, YouTube |
| ⚡ **Async Job Queue** | Non-blocking conversion of large files with progress tracking |
| 🚀 **Production REST API** | FastAPI backend with OpenAPI docs, CORS, and health checks |
| 🎨 **Premium Web UI** | React + TypeScript + Tailwind with drag-and-drop upload and live results |
| 🔒 **Security-First** | SSRF protection, configurable upload limits, sandboxed conversion |
| 🔌 **Extensible Architecture** | Register custom converters and plugins with a clean plugin API |
| 🤖 **LLM-Ready Output** | Optimized Markdown for downstream AI/ML pipelines |

## 🏗️ Architecture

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

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
docker compose up -d
# API: http://localhost:8000
# Web UI: http://localhost:8000 (served by API)
```

### Option 2: Local Development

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

Open **http://localhost:3000** for the web UI or **http://127.0.0.1:8000** for the API.

## 📚 Supported Formats

| Format | Extension | Metadata Extracted |
|--------|-----------|-------------------|
| PDF | `.pdf` | pages, tables, author |
| Word | `.docx` | headings, lists, tables |
| PowerPoint | `.pptx` | slides, notes |
| Excel | `.xlsx` | sheets, rows, columns |
| CSV | `.csv` | rows, columns |
| JSON | `.json` | keys, structure |
| XML | `.xml` | root, elements |
| HTML | `.html` | links, images |
| Images | `.jpg`, `.png` | EXIF, optional caption |
| ZIP | `.zip` | entries |
| YouTube | URL | transcript, duration |
| Text | `.txt`, `.md` | charset |

## 🔌 Python SDK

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
```

## 🌐 REST API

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

Full API docs: **http://localhost:8000/docs**

## 🧪 Testing

```bash
# Run all tests
pytest

# Core engine tests only
pytest tests/core/

# API tests only
pytest tests/api/
```

## 🔧 Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DOCUVEX_HOST` | `0.0.0.0` | Bind address |
| `DOCUVEX_PORT` | `8000` | Port |
| `DOCUVEX_UPLOAD_DIR` | `./uploads` | Upload storage |
| `DOCUVEX_OUTPUT_DIR` | `./outputs` | Output storage |
| `DOCUVEX_MAX_UPLOAD_MB` | `50` | Max upload size |
| `DOCUVEX_ALLOW_REMOTE` | `true` | Allow URL conversion |
| `DOCUVEX_MAX_CONCURRENT_JOBS` | `4` | Worker pool size |

See [.env.example](.env.example) for the full configuration template.

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) to get started.

## 🔒 Security

See [SECURITY.md](SECURITY.md) for our security policy and how to report vulnerabilities.

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

**Made with ❤️ by VetrivelRavichandiran**

⭐ Star this repo if you find DOCUVEX useful!

</div>
