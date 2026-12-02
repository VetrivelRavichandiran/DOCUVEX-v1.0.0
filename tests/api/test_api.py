# SPDX-FileCopyrightText: 2026 DOCUVEX Team
# SPDX-License-Identifier: MIT
"""Tests for the DOCUVEX FastAPI backend."""

import os
import pytest

os.environ.setdefault("DOCUVEX_UPLOAD_DIR", "/tmp/ml_test_uploads")
os.environ.setdefault("DOCUVEX_OUTPUT_DIR", "/tmp/ml_test_outputs")
os.makedirs("/tmp/ml_test_uploads", exist_ok=True)
os.makedirs("/tmp/ml_test_outputs", exist_ok=True)

from fastapi.testclient import TestClient
from docuvex_api import create_app


@pytest.fixture
def client():
    app = create_app()
    with TestClient(app) as c:
        yield c


class TestSystem:
    def test_health(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "ok"
        assert data["converters"] >= 10

    def test_root(self, client):
        r = client.get("/")
        assert r.status_code == 200
        assert "DOCUVEX" in r.json()["name"]

    def test_converters_list(self, client):
        r = client.get("/convert/converters")
        assert r.status_code == 200
        assert len(r.json()["converters"]) >= 10


class TestTextConversion:
    def test_convert_text(self, client):
        r = client.post(
            "/convert/text",
            json={"source_type": "text", "source": "# Hello\n\nWorld"},
        )
        assert r.status_code == 200
        data = r.json()
        assert "# Hello" in data["markdown"]
        assert data["converter_used"] == "PlainTextConverter"
        assert data["duration_ms"] >= 0

    def test_invalid_source_type(self, client):
        r = client.post(
            "/convert/text",
            json={"source_type": "bad", "source": "x"},
        )
        # Pydantic validation rejects the enum value
        assert r.status_code in (400, 422)


class TestUrlConversion:
    def test_submit_url_job(self, client):
        r = client.post(
            "/convert/url",
            json={"source_type": "url", "source": "https://example.com"},
        )
        assert r.status_code == 200
        job = r.json()
        assert job["status"] == "queued"
        assert "id" in job

    def test_get_job_result(self, client):
        r = client.post(
            "/convert/url",
            json={"source_type": "url", "source": "https://example.com"},
        )
        job_id = r.json()["id"]

        # Poll until complete
        for _ in range(20):
            r = client.get(f"/convert/jobs/{job_id}")
            status = r.json()["job"]["status"]
            if status in ("completed", "failed"):
                break
        assert r.status_code == 200
        assert status == "completed"
        assert "example" in (r.json()["markdown"] or "")

    def test_job_not_found(self, client):
        r = client.get("/convert/jobs/nonexistent-id")
        assert r.status_code == 404


class TestFileUpload:
    def test_upload_and_convert(self, client, tmp_path):
        # Create a test file
        test_file = tmp_path / "test.csv"
        test_file.write_text("a,b\n1,2\n")

        with open(test_file, "rb") as f:
            r = client.post(
                "/convert/upload",
                files={"file": (test_file.name, f, "text/csv")},
            )
        assert r.status_code == 200
        job_id = r.json()["id"]

        # Poll
        for _ in range(20):
            r = client.get(f"/convert/jobs/{job_id}")
            status = r.json()["job"]["status"]
            if status in ("completed", "failed"):
                break
        assert status == "completed"
        assert "| a | b |" in (r.json()["markdown"] or "")

    def test_output_download(self, client, tmp_path):
        test_file = tmp_path / "test.txt"
        test_file.write_text("download test")

        with open(test_file, "rb") as f:
            r = client.post(
                "/convert/upload",
                files={"file": (test_file.name, f, "text/plain")},
            )
        job_id = r.json()["id"]

        for _ in range(20):
            r = client.get(f"/convert/jobs/{job_id}")
            if r.json()["job"]["status"] == "completed":
                break

        r = client.get(f"/convert/output/{job_id}")
        assert r.status_code == 200
        assert "download test" in r.text


class TestJobManagement:
    def test_list_jobs(self, client):
        r = client.get("/convert/jobs")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_cancel_job(self, client):
        # Submit a URL job and cancel it immediately before it completes
        r = client.post(
            "/convert/url",
            json={"source_type": "url", "source": "https://example.com"},
        )
        job_id = r.json()["id"]
        r = client.post(f"/convert/jobs/{job_id}/cancel")
        # Cancel succeeds if queued/processing; 409 if already terminal
        assert r.status_code in (200, 409)
        if r.status_code == 200:
            assert r.json()["status"] == "cancelled"
