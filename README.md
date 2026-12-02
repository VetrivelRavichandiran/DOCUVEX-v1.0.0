# \<p align="center">⚡ DOCUVEX\</p>

\<h3 align="center">   THE NEXT GENERATION OF DOCUMENT INTELLIGENCE \</h3>

\<p align="center">   \<strong>Transform Any Document Into Structured, AI-Ready Intelligence.\</strong> \</p>

\<p align="center">   From raw documents to structured knowledge — one powerful intelligence pipeline. \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/PLATFORM-DOCUMENT%20INTELLIGENCE-6366F1?style=for-the-badge](https://img.shields.io/badge/PLATFORM-DOCUMENT%20INTELLIGENCE-6366F1?style=for-the-badge)" />   \<img src="[https://img.shields.io/badge/AI-READY-8B5CF6?style=for-the-badge](https://img.shields.io/badge/AI-READY-8B5CF6?style=for-the-badge)" />   \<img src="[https://img.shields.io/badge/ARCHITECTURE-EXTENSIBLE-0891B2?style=for-the-badge](https://img.shields.io/badge/ARCHITECTURE-EXTENSIBLE-0891B2?style=for-the-badge)" /> \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square\&logo=fastapi\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Frontend-React-61DAFB?style=flat-square&logo=react&logoColor=black](https://img.shields.io/badge/Frontend-React-61DAFB?style=flat-square\&logo=react\&logoColor=black)" />   \<img src="[https://img.shields.io/badge/Language-TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white](https://img.shields.io/badge/Language-TypeScript-3178C6?style=flat-square\&logo=typescript\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Output-Structured%20Markdown-111827?style=flat-square](https://img.shields.io/badge/Output-Structured%20Markdown-111827?style=flat-square)" /> \</p>

---

\<p align="center">
&#x20; \<strong>12+ FORMATS\</strong> \&nbsp; ◆ \&nbsp;
&#x20; \<strong>ASYNC PROCESSING\</strong> \&nbsp; ◆ \&nbsp;
&#x20; \<strong>LLM-READY OUTPUT\</strong>
\</p>

---

## 🚀 Overview

**DOCUVEX** is a full-stack document intelligence platform designed to eliminate the complexity of extracting meaningful information from heterogeneous digital documents.

Traditional document conversion often produces fragmented text, broken tables, inconsistent formatting, and disconnected content. DOCUVEX addresses this challenge through a unified conversion architecture that transforms diverse document types into clean, structured, and machine-readable Markdown.

From research papers and business reports to spreadsheets, presentations, images, and online content, DOCUVEX provides a centralized pipeline for converting unstructured information into content that both humans and AI systems can understand.

**One platform. Multiple formats. Structured intelligence.**

---

## ✨ Core Capabilities

| Capability | Description |
|---|---|
| 🎯 Structure Preservation | Retains headings, paragraphs, tables, lists, links, and metadata |
| 📚 Multi-Format Intelligence | Supports 12+ document and content formats |
| ⚡ Asynchronous Processing | Non-blocking conversion with job progress tracking |
| 🤖 LLM-Ready Output | Generates structured Markdown for AI ingestion |
| 🔌 Extensible Architecture | Supports custom converters through a plugin interface |
| 🔒 Security-First Processing | SSRF protection, upload restrictions, and sandboxed conversion |
| 🚀 REST API | FastAPI-powered endpoints with OpenAPI documentation |
| 🎨 Modern Web Interface | React, TypeScript, and Tailwind-powered user experience |

---

## 🧠 How DOCUVEX Works

DOCUVEX follows a unified processing pipeline that transforms different input sources into a consistent output format.

```mermaid
flowchart TD
    A["📂 Document Input"] --> B["🔍 Format Detection"]
    B --> C["⚙️ Converter Selection"]
    C --> D["📄 Content Extraction"]
    D --> E["🧩 Structure Preservation"]
    E --> F["📝 Markdown Generation"]
    F --> G["🤖 LLM-Ready Output"]

    H["📊 PDF / DOCX / PPTX"] --> A
    I["📈 XLSX / CSV / JSON"] --> A
    J["🌐 HTML / XML / ZIP"] --> A
    K["🖼️ Images / YouTube / Text"] --> A

    style A fill:#312e81,color:#fff
    style G fill:#065f46,color:#fff
    style E fill:#4338ca,color:#fff
```

### Processing Lifecycle

1. **Input Acquisition** — Accept documents through the web interface or API.
2. **Format Recognition** — Identify the input type and select the appropriate converter.
3. **Content Extraction** — Extract text, tables, headings, lists, and available metadata.
4. **Structure Normalization** — Organize extracted information into a consistent representation.
5. **Markdown Generation** — Produce readable, structure-preserving Markdown.
6. **Output Delivery** — Make the converted content available for downstream applications.

---

## 📚 Supported Formats

DOCUVEX provides a unified interface for processing a broad range of document and content formats.

| Category | Supported Formats |
|---|---|
| 📕 Documents | PDF, DOCX, TXT |
| 📊 Presentations | PPTX |
| 📈 Spreadsheets | XLSX, CSV |
| 🧾 Structured Data | JSON, XML |
| 🌐 Web Content | HTML |
| 🖼️ Visual Content | Images |
| 📦 Archives | ZIP |
| 🎬 Online Media | YouTube |

**12+ supported format and content categories**, with an extensible architecture for additional converters.

---

## 🏗️ System Architecture

DOCUVEX combines a modern frontend, an API-driven backend, and an extensible conversion engine.

```mermaid
flowchart TB
    subgraph CLIENT["PRESENTATION LAYER"]
        UI["React + TypeScript"]
        UX["Drag & Drop Interface"]
        UI --- UX
    end

    subgraph API["API LAYER"]
        FAST["FastAPI Backend"]
        DOCS["OpenAPI Documentation"]
        HEALTH["Health Checks"]
        FAST --- DOCS
        FAST --- HEALTH
    end

    subgraph ENGINE["PROCESSING ENGINE"]
        QUEUE["Async Job Queue"]
        ROUTER["Format Router"]
        PLUGINS["Converter Plugins"]
        NORMAL["Content Normalization"]
        QUEUE --> ROUTER
        ROUTER --> PLUGINS
        PLUGINS --> NORMAL
    end

    subgraph OUTPUT["OUTPUT LAYER"]
        MD["Structured Markdown"]
        AI["LLM / AI Pipelines"]
        HUMAN["Human-Readable Content"]
        MD --> AI
        MD --> HUMAN
    end

    CLIENT --> API
    API --> ENGINE
    ENGINE --> OUTPUT

    style CLIENT fill:#172554,color:#fff
    style API fill:#164e63,color:#fff
    style ENGINE fill:#312e81,color:#fff
    style OUTPUT fill:#14532d,color:#fff
```

### Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Frontend | React | Interactive user interface |
| Language | TypeScript | Type-safe frontend development |
| Styling | Tailwind CSS | Responsive visual design |
| Backend | FastAPI | API services and request handling |
| API Documentation | OpenAPI | Interactive API documentation |
| Processing | Asynchronous Job Queue | Background conversion workflows |
| Conversion | Modular Converter System | Multi-format document extraction |
| Output | Markdown | Structured and portable content |

---

## ⚡ Asynchronous Processing Engine

Large document conversion tasks should not block the user interface.

DOCUVEX incorporates an asynchronous job-processing workflow to support non-blocking conversion and progress tracking.

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as FastAPI
    participant Q as Job Queue
    participant C as Converter
    participant O as Output

    U->>F: Upload Document
    F->>A: Submit Conversion Request
    A->>Q: Create Processing Job
    Q-->>A: Job Accepted
    A-->>F: Return Job Information

    Q->>C: Execute Conversion
    C->>C: Extract and Normalize
    C->>O: Generate Markdown

    F->>A: Request Job Progress
    A-->>F: Return Job Status
    F->>U: Display Result
```

---

## 🤖 Designed for the AI Era

DOCUVEX is built around an important requirement of modern AI systems:

**AI applications need structured information, not fragmented document text.**

Its Markdown-based output makes extracted content suitable for integration into workflows such as:

- Retrieval-Augmented Generation (RAG).
- Large Language Model (LLM) ingestion.
- AI-powered document understanding.
- Knowledge base construction.
- Semantic search and indexing.
- Automated document analysis.
- Research and information extraction pipelines.

### From Documents to AI-Ready Knowledge

```mermaid
flowchart LR
    A["📁 Raw Documents"] --> B["⚡ DOCUVEX"]
    B --> C["📝 Clean Markdown"]
    C --> D["🧠 Embedding Models"]
    D --> E["🗄️ Vector Database"]
    E --> F["🤖 RAG Applications"]

    style B fill:#4338ca,color:#fff
    style F fill:#065f46,color:#fff
```

DOCUVEX provides the document conversion foundation for these workflows; embedding generation and vector database integration can be implemented by downstream applications.

---

## 🔐 Security & Reliability

Document processing requires careful handling of potentially untrusted input.

DOCUVEX incorporates security-oriented mechanisms, including:

- **SSRF Protection:** Protection against server-side request forgery.
- **Upload Restrictions:** Configurable upload size limits.
- **Sandboxed Conversion:** Isolated conversion processing.
- **API Health Checks:** Endpoints for service health monitoring.
- **Controlled Processing:** Structured handling of conversion jobs.

---

## 🔌 Extensible Converter Architecture

DOCUVEX is designed to evolve beyond its initial set of supported formats.

Its modular converter architecture allows developers to extend document processing capabilities without redesigning the entire platform.

```mermaid
flowchart TD
    A["DOCUVEX Core"] --> B["Converter Registry"]

    B --> C["PDF Converter"]
    B --> D["Office Converter"]
    B --> E["Spreadsheet Converter"]
    B --> F["Web Converter"]
    B --> G["Custom Converter"]

    C --> H["Unified Markdown Output"]
    D --> H
    E --> H
    F --> H
    G --> H

    style A fill:#312e81,color:#fff
    style B fill:#4338ca,color:#fff
    style H fill:#065f46,color:#fff
```

Developers can use the converter extension approach to introduce additional input formats and specialized extraction workflows.

---

## 🎨 User Experience

DOCUVEX includes a modern web interface designed to make document conversion accessible without requiring users to interact directly with command-line tools.

Key interface capabilities include:

- Drag-and-drop document uploading.
- Simplified conversion workflows.
- Conversion progress visibility.
- Structured Markdown output.
- API-driven processing.

---

## 🛠️ Installation & Setup

Clone the repository:

```bash
git clone <YOUR_REPOSITORY_URL>
cd DOCUVEX
```

### Backend Setup

```bash
cd backend

python -m venv venv
```

Activate the environment:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend using your project's FastAPI entry point:

```bash
uvicorn main:app --reload
```

### Frontend Setup

```bash
cd frontend

npm install
npm run dev
```

> **Note:** Adjust the directory names and FastAPI entry-point module to match your repository structure if they differ.

---

## 📡 API Documentation

DOCUVEX exposes REST API capabilities through its FastAPI backend.

When the backend is running, access:

| Resource | Endpoint |
|---|---|
| Interactive API Documentation | `/docs` |
| Alternative API Documentation | `/redoc` |
| OpenAPI Schema | `/openapi.json` |
| Health Check | `/health` |

---

## 🌍 Potential Applications

DOCUVEX can serve as a foundation for a variety of intelligent information-processing systems.

| Domain | Application |
|---|---|
| 🏢 Enterprise | Internal document intelligence |
| 🎓 Education | Research paper extraction |
| ⚖️ Legal | Document content processing |
| 🏥 Healthcare | Structured medical document extraction |
| 🔬 Research | Scientific literature processing |
| 🤖 AI Engineering | RAG and LLM data preparation |
| 📊 Business Intelligence | Spreadsheet and report extraction |

---

## 🚀 Project Vision

The long-term vision of DOCUVEX is to become a unified document intelligence infrastructure that bridges the gap between unstructured digital content and machine-readable knowledge.

By combining multi-format extraction, structure preservation, asynchronous processing, and extensible conversion architecture, DOCUVEX aims to simplify how applications consume and understand information.

**Documents are everywhere. Intelligence should be accessible everywhere.**

---

## 👨‍💻 Development & Contributions

DOCUVEX is designed with modularity and extensibility in mind.

Potential contribution areas include:

- Additional document converters.
- Improved extraction fidelity.
- Advanced table and layout preservation.
- Multilingual document processing.
- Performance optimization.
- AI-oriented document preprocessing.
- API and integration enhancements.

Contributions, ideas, and technical feedback are welcome.

---

<p align="center">
  <strong>DOCUVEX</strong>
  <br/>
  <em>Every Document. One Intelligence Pipeline.</em>
  <br/><br/>
  Built for structured information. Engineered for intelligent applications.
</p>
