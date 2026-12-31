"""Run with: python -m app.sheets.check"""

from app.config import get_settings
from app.sheets.repository import open_lead_sheet


def main() -> None:
    sheet = open_lead_sheet(get_settings())
    sheet.ensure_header()
    print("Connected. The column headings are in place.")


if __name__ == "__main__":
    main()
