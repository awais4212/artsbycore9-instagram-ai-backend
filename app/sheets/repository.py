import json
from urllib.parse import urlsplit

import gspread

from app.config import Settings
from app.sheets.models import COLUMNS, Lead

INSTAGRAM_COLUMN = COLUMNS.index("Instagram URL")
POST_COLUMN = COLUMNS.index("Post URL")


class SheetError(Exception):
    pass


def _path(url: str) -> str:
    """'https://www.instagram.com/abc/?x=1' and 'instagram.com/abc' give 'abc'."""
    url = url.strip()
    if not url:
        return ""
    if "://" not in url:
        url = "https://" + url
    return urlsplit(url).path.strip("/")


def _keys(instagram_url: str, post_url: str) -> set[str]:
    keys = set()
    if profile := _path(instagram_url).lower():  # usernames ignore case
        keys.add("profile:" + profile)
    if post := _path(post_url):  # post codes are case-sensitive
        keys.add("post:" + post)
    return keys


class LeadSheet:
    """Only ever adds rows, so edits made by the sales team are never touched."""

    def __init__(self, worksheet):
        self.worksheet = worksheet

    def ensure_header(self) -> None:
        header = self.worksheet.row_values(1)
        if not header:
            self.worksheet.update([COLUMNS], "A1")
        elif header != COLUMNS:
            raise SheetError(
                "Row 1 does not match the expected columns. Nothing was changed."
            )

    def add_leads(self, leads: list[Lead]) -> int:
        """Append leads that are not already there. Returns how many were added."""
        self.ensure_header()
        seen: set[str] = set()
        for row in self.worksheet.get_all_values()[1:]:
            row = row + [""] * (len(COLUMNS) - len(row))
            seen |= _keys(row[INSTAGRAM_COLUMN], row[POST_COLUMN])

        rows = []
        for lead in leads:
            keys = _keys(lead.instagram_url, lead.post_url)
            if keys & seen:
                continue
            seen |= keys
            rows.append(lead.to_row())

        if rows:
            # RAW stops captions that start with "=" from running as formulas.
            self.worksheet.append_rows(
                rows, value_input_option="RAW", table_range="A1"
            )
        return len(rows)


def open_lead_sheet(settings: Settings) -> LeadSheet:
    if not settings.google_sheet_id:
        raise SheetError("GOOGLE_SHEET_ID is not set")
    if settings.google_service_account_json:
        try:
            info = json.loads(settings.google_service_account_json.get_secret_value())
        except json.JSONDecodeError:
            # "from None" keeps the key text out of the error log.
            raise SheetError("GOOGLE_SERVICE_ACCOUNT_JSON is not valid JSON") from None
        client = gspread.service_account_from_dict(info)
    elif settings.google_service_account_file:
        client = gspread.service_account(filename=settings.google_service_account_file)
    else:
        raise SheetError("No Google service account is configured")

    book = client.open_by_key(settings.google_sheet_id)
    try:
        worksheet = book.worksheet(settings.google_worksheet_name)
    except gspread.WorksheetNotFound:
        worksheet = book.add_worksheet(
            settings.google_worksheet_name, rows=1000, cols=len(COLUMNS)
        )
    return LeadSheet(worksheet)
