# DOCUVEX API

FastAPI REST server for the DOCUVEX document-to-Markdown conversion engine.

## Overview

This package wraps the `docuvex-core` conversion engine behind an async REST API
with a job queue for non-blocking conversion of large files.

## Installation

```bash
pip install -e docuvex-api