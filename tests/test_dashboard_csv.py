# tests/test_dashboard_csv.py
from fastapi.testclient import TestClient
import io
import pytest
from motor.motor_asyncio import AsyncIOMotorDatabase

CSV_SAMPLE = """date,description,category,amount,currency
2025-11-01,Amazon Purchase,Shopping,-59.99,USD
2025-11-02,Salary,Income,3500.00,USD
"""

@pytest.mark.asyncio
async def test_csv_upload_and_mongo_save(client: TestClient, test_mongo_db: AsyncIOMotorDatabase):
    file_bytes = io.BytesIO(CSV_SAMPLE.encode("utf-8"))

    with client as c:
        with c.session_transaction() as sess:
            sess["user_email"] = "csv@test.com"

        resp = c.post(
            "/upload",
            files={"file": ("sample.csv", file_bytes, "text/csv")},
        )
        assert resp.status_code == 200
        data = resp.json()

        assert data["rows"] == 2
        assert "total_by_category" in data
        assert "Income" in data["total_by_category"]

        doc = await test_mongo_db["responses"].find_one({"user_email": "csv@test.com"})
        assert doc is not None
        assert doc["input_type"] == "csv"
        assert doc["response"]["rows"] == 2
