# tests/test_dashboard_service.py
from app.services.dashboard_service import DashboardService
import pandas as pd

service = DashboardService()

def test_parse_financial_html_basic():
    html = """
    <table id="transactions">
      <tr><th>Date</th><th>Description</th><th>Category</th><th>Amount</th><th>Currency</th></tr>
      <tr><td>2025-11-01</td><td>Amazon</td><td>Shopping</td><td>-59.99</td><td>USD</td></tr>
      <tr><td>2025-11-02</td><td>Salary</td><td>Income</td><td>3500</td><td>USD</td></tr>
    </table>
    """
    rows = service.parse_financial_html(html)
    assert len(rows) == 2
    assert rows[0]["date"] == "2025-11-01"
    assert rows[0]["amount"] == -59.99
    assert rows[1]["category"] == "Income"

def test_parse_financial_csv_basic():
    csv_text = """date,description,category,amount
2025-11-01,Amazon,Shopping,-59.99
2025-11-02,Salary,Income,3500
"""
    df = service.parse_financial_csv(csv_text)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert "date" in df.columns
    assert "amount" in df.columns
    assert df["amount"].iloc[0] == -59.99
