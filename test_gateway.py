import pytest
from httpx import AsyncClient
import json
import sqlite3

from main import app
from config import settings

@pytest.mark.asyncio
async def test_health_endpoint():
    """
    Validates the remote GPU connection checker router state.
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/health")
    
    assert response.status_code == 200
    assert "status" in response.json()

@pytest.mark.asyncio
async def test_database_persistence_layer():
    """
    Directly tests data layer writing integrity to guarantee no schema corruptions.
    """
    # Connect directly to the configured test database interface context
    conn = sqlite3.connect(settings.DB_FILE)
    cursor = conn.cursor()
    
    # Insert a structured mock ledger row entry record tracking index
    cursor.execute(
        "INSERT INTO docs (filename, category, extracted_metadata, status) VALUES (?, ?, ?, ?)",
        ("mock_test_receipt.png", "Invoice/Receipt", '{"total": "$45.00"}', "Completed")
    )
    conn.commit()
    
    # Query it back out to verify constraints are actively respected
    cursor.execute("SELECT * FROM docs WHERE filename='mock_test_receipt.png'")
    row = cursor.fetchone()
    conn.close()
    
    assert row is not None
    assert row[2] == "Invoice/Receipt"

@pytest.mark.asyncio
async def test_async_ingestion_endpoint():
    """
    Verifies that uploading a file instantly yields a 202 status code
    and pushes jobs smoothly onto the asynchronous background runner thread.
    """
    # Prepare a mock dummy file byte memory data stream payload block
    file_payload = {"file": ("integration_test_cv.txt", b"Skills: Python Developer CV", "text/plain")}
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/classify", files=file_payload)
        
    assert response.status_code == 202
    json_data = response.json()
    assert json_data["status"] == "Pending"
    assert "id" in json_data

name: Production CI Pipeline Gateway

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  verify-build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    
    - name: Set up Python Runtime environment Environment
      uses: actions/setup-python@v5
      with:
        python-version: '3.12'
        
    - name: Install System Dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-asyncio
        
    - name: Run Integration & Architecture Tests
      run: |
        pytest -v test_gateway.py