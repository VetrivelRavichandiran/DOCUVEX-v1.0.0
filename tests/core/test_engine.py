# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Tests for the DOCUVEX core conversion engine."""

import io
import json
import pytest

from docuvex_core import Docuvex, StreamInfo
from docuvex_core._exceptions import ConversionError, UnsupportedFormatError


@pytest.fixture
def engine():
    return Docuvex()


class TestPlainTextConverter:
    def test_converts_text(self, engine):
        r = engine.convert(
            io.BytesIO(b"Hello world"),
            stream_info=StreamInfo(extension=".txt"),
        )
        assert "Hello world" in r.markdown
        assert r.converter_used == "PlainTextConverter"

    def test_normalises_line_endings(self, engine):
        r = engine.convert(
            io.BytesIO(b"line1\r\nline2\r\rline3"),
            stream_info=StreamInfo(extension=".txt"),
        )
        assert "\r" not in r.markdown

    def test_collapses_blank_lines(self, engine):
        r = engine.convert(
            io.BytesIO(b"a\n\n\n\n\nb"),
            stream_info=StreamInfo(extension=".txt"),
        )
        assert r.markdown.count("\n\n\n") == 0


class TestCsvConverter:
    def test_converts_csv_to_table(self, engine):
        csv = b"name,age\nAlice,30\nBob,25\n"
        r = engine.convert(
            io.BytesIO(csv), stream_info=StreamInfo(extension=".csv")
        )
        assert "| name | age |" in r.markdown
        assert "| Alice | 30 |" in r.markdown
        assert r.metadata["rows"] == 2
        assert r.metadata["columns"] == 2


class TestJsonConverter:
    def test_converts_json(self, engine):
        data = {"name": "DOCUVEX", "version": 1}
        r = engine.convert(
            io.BytesIO(json.dumps(data).encode()),
            stream_info=StreamInfo(extension=".json"),
        )
        assert "```json" in r.markdown
        assert "DOCUVEX" in r.markdown

    def test_invalid_json_falls_back_to_text(self, engine):
        # Invalid JSON gracefully falls back to plain text conversion
        r = engine.convert(
            io.BytesIO(b"{invalid json"),
            stream_info=StreamInfo(extension=".json"),
        )
        # Should not raise; returns text content
        assert "{invalid json" in r.markdown


class TestXmlConverter:
    def test_converts_xml(self, engine):
        xml = b'<?xml version="1.0"?><root><item>hello</item></root>'
        r = engine.convert(
            io.BytesIO(xml), stream_info=StreamInfo(extension=".xml")
        )
        assert "root" in r.markdown
        assert "hello" in r.markdown


class TestHtmlConverter:
    def test_converts_html(self, engine):
        html = (
            b"<html><head><title>Doc</title></head>"
            b"<body><h1>Title</h1><p>Para</p><ul><li>A</li></ul></body></html>"
        )
        r = engine.convert(
            io.BytesIO(html), stream_info=StreamInfo(extension=".html")
        )
        assert r.converter_used == "HtmlConverter"
        assert "# Title" in r.markdown
        assert "- A" in r.markdown


class TestEngineRouting:
    def test_selects_specific_converter(self, engine):
        """CSV should be selected over plain text."""
        csv = b"a,b\n1,2\n"
        r = engine.convert(
            io.BytesIO(csv), stream_info=StreamInfo(extension=".csv")
        )
        assert r.converter_used == "CsvConverter"

    def test_unsupported_format_raises(self, engine):
        with pytest.raises(ConversionError):
            engine.convert(
                io.BytesIO(b"\x00\x01\x02binary"),
                stream_info=StreamInfo(extension=".xyz"),
            )

    def test_list_converters(self, engine):
        converters = engine.list_converters()
        assert len(converters) >= 10
        names = [c["name"] for c in converters]
        assert "PdfConverter" in names
        assert "DocxConverter" in names

    def test_convert_local(self, engine, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("hello from file")
        r = engine.convert_local(str(f))
        assert "hello from file" in r.markdown
        assert r.title == "test.txt"

    def test_missing_file_raises(self, engine):
        with pytest.raises(UnsupportedFormatError):
            engine.convert_local("/nonexistent/file.txt")
