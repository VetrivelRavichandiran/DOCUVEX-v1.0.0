# DOCUVEX Core

High-fidelity document-to-Markdown conversion engine powering the DOCUVEX platform.

DOCUVEX Core detects the input format (by extension, MIME type, magic bytes, or URL pattern), selects the best matching converter, and produces clean Markdown suitable for LLM pipelines or human consumption.

## Supported formats

| Format | Extension | Converter |
|--------|-----------|-----------|
| PDF | `.pdf` | `PdfConverter` (pdfplumber) |
| Word | `.docx` | `DocxConverter` (mammoth) |
| PowerPoint | `.pptx` | `PptxConverter` (python-pptx) |
| Excel | `.xlsx` | `XlsxConverter` (openpyxl) |
| CSV | `.csv` | `CsvConverter` |
| JSON | `.json` | `JsonConverter` |
| XML | `.xml` | `XmlConverter` |
| HTML | `.html`, `.htm` | `HtmlConverter` (BeautifulSoup + markdownify) |
| Images | `.jpg`, `.png`, … | `ImageConverter` (PIL + optional LLM caption) |
| ZIP | `.zip` | `ZipConverter` (iterates contents) |
| YouTube | URL | `YouTubeConverter` (transcript) |
| Plain text | `.txt`, `.md`, … | `PlainTextConverter` |

## Installation

```bash
# Core only (text, HTML, CSV, JSON, XML)
pip install docuvex-core

# With all binary format support
pip install "docuvex-core[all]"

# Individual format groups
pip install "docuvex-core[pdf,docx,pptx,xlsx]"
```

## Usage

### Python API

```python
from docuvex_core import DOCUVEX

engine = DOCUVEX()

# Convert a local file
result = engine.convert_local("report.pdf")
print(result.markdown)
print(result.title)
print(result.metadata)  # pages, tables, author, etc.

# Convert from a stream
with open("slides.pptx", "rb") as f:
    result = engine.convert_stream(f)

# Convert a URL
result = engine.convert_url("https://example.com/article")

# Convert a YouTube video transcript
result = engine.convert_url("https://www.youtube.com/watch?v=...")
```

### Optional LLM captioning for images

```python
from openai import OpenAI
from docuvex_core import DOCUVEX

engine = DOCUVEX(
    llm_client=OpenAI(),
    llm_model="gpt-4o",
    llm_prompt="Describe this image for technical documentation.",
)
result = engine.convert_local("diagram.png")
```

### Registering custom converters

```python
from docuvex_core import DOCUVEX, DocumentConverter, ConversionResult, StreamInfo

class MyConverter(DocumentConverter):
    @property
    def name(self) -> str:
        return "MyConverter"

    def accepts(self, file_stream, stream_info: StreamInfo) -> bool:
        return stream_info.extension == ".myext"

    def convert(self, file_stream, stream_info: StreamInfo, **options) -> ConversionResult:
        return ConversionResult(markdown="...", title=stream_info.filename)

engine = DOCUVEX()
engine.register(MyConverter(), priority=0.0, formats=(".myext",))
```

## Security

- Remote fetching is enabled by default; pass `allow_remote=False` to disable.
- Private/loopback hosts are blocked for `http`/`https` URLs.
- Prefer `convert_local()` when you only need local files.

## License

MIT — see [LICENSE](../../LICENSE).
