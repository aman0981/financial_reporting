# tests/test_dashboard_html.py
from fastapi.testclient import TestClient
import pytest
from motor.motor_asyncio import AsyncIOMotorDatabase

HTML_SAMPLE = """
<table id="transactions">
  <thead>
    <tr>
      <th>Date</th><th>Description</th><th>Category</th><th>Amount</th><th>Currency</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>2025-11-01</td><td>Amazon Purchase</td><td>Shopping</td><td>-59.99</td><td>USD</td></tr>
    <tr><td>2025-11-02</td><td>Salary</td><td>Income</td><td>3500.00</td><td>USD</td></tr>
  </tbody>
</table>
"""

@pytest.mark.asyncio
async def test_html_upload_and_mongo_save(client: TestClient, test_mongo_db: AsyncIOMotorDatabase):
    # Simulate login by setting session directly
    with client as c:
        with c.session_transaction() as sess:
            sess["user_email"] = "html@test.com"

        resp = c.post("/upload", data={"html_text": HTML_SAMPLE})
        assert resp.status_code == 200
        data = resp.json()

        assert data["row_count"] == 2
        assert data["total_amount"] == pytest.approx(3440.01, rel=1e-2)

        # Mongo verification
        doc = await test_mongo_db["responses"].find_one({"user_email": "html@test.com"})
        assert doc is not None
        assert doc["input_type"] == "html"
        assert doc["response"]["row_count"] == 2
