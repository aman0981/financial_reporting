# src/app/services/dashboard_service.py
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
import pandas as pd
from io import StringIO

class DashboardService:
    """
    Service for parsing uploaded financial data (HTML tables, CSV files)
    and returning cleaned, structured objects or DataFrames.
    """

    # ---------- HTML PARSING ----------

    def parse_financial_html(self, html_text: str) -> List[Dict]:
        """
        Parse an HTML table of financial transactions into a list of dicts.
        Expected columns: Date, Description, Category, Amount, Currency.
        """
        soup = BeautifulSoup(html_text, "html.parser")

        # Find first table or table with specific id
        table = soup.find("table", {"id": "transactions"}) or soup.find("table")
        if not table:
            return []

        # Extract header names
        headers = []
        thead = table.find("thead")
        if thead:
            header_cells = thead.find_all("th")
            headers = [h.get_text(strip=True) for h in header_cells]

        # Fallback: try first row as header if no <thead>
        if not headers:
            first_row = table.find("tr")
            if first_row:
                headers = [cell.get_text(strip=True) for cell in first_row.find_all(["th", "td"])]

        # Normalize header names to our canonical keys
        normalized_headers = [self._normalize_header(h) for h in headers]

        # Extract body rows
        rows_data: List[Dict] = []
        tbody = table.find("tbody") or table
        for tr in tbody.find_all("tr"):
            cells = tr.find_all("td")
            if not cells:
                continue

            values = [c.get_text(strip=True) for c in cells]
            # Pad or trim to match header length
            if len(values) < len(normalized_headers):
                values += [None] * (len(normalized_headers) - len(values))
            elif len(values) > len(normalized_headers):
                values = values[: len(normalized_headers)]

            row_dict = dict(zip(normalized_headers, values))
            # Post-process amount as float if present
            if "amount" in row_dict and row_dict["amount"] not in (None, ""):
                try:
                    row_dict["amount"] = float(row_dict["amount"].replace(",", ""))
                except ValueError:
                    row_dict["amount"] = None
            rows_data.append(row_dict)

        return rows_data

    def _normalize_header(self, header: str) -> str:
        """
        Map human-readable headers to normalized internal keys.
        E.g., 'Transaction Date' -> 'date'
        """
        h = header.strip().lower()
        if "date" in h:
            return "date"
        if "desc" in h:
            return "description"
        if "category" in h:
            return "category"
        if "amount" in h or "amt" in h or "value" in h:
            return "amount"
        if "currency" in h or "curr" in h:
            return "currency"
        return h.replace(" ", "_")

    # ---------- CSV PARSING WITH PANDAS ----------

    def parse_financial_csv(
        self,
        csv_text: str,
        date_column: str = "date",
        amount_column: str = "amount",
    ) -> pd.DataFrame:
        """
        Parse a CSV string containing financial data into a cleaned pandas DataFrame.

        - Parses dates.
        - Converts amount to numeric.
        - Strips whitespace from string columns.
        """
        # Read CSV from text using StringIO
        df = pd.read_csv(StringIO(csv_text))

        # Standardize column names (lowercase, strip, replace spaces)
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

        # Parse date column, if present
        if date_column in df.columns:
            df[date_column] = pd.to_datetime(df[date_column], errors="coerce")

        # Convert amount to numeric, if present
        if amount_column in df.columns:
            df[amount_column] = (
                df[amount_column]
                .astype(str)
                .str.replace(",", "")
                .str.strip()
            )
            df[amount_column] = pd.to_numeric(df[amount_column], errors="coerce")

        # Strip whitespace from object columns
        for col in df.select_dtypes(include=["object"]).columns:
            df[col] = df[col].astype(str).str.strip()

        # Optionally drop rows with no date or amount
        if date_column in df.columns and amount_column in df.columns:
            df = df.dropna(subset=[date_column, amount_column])

        return df
