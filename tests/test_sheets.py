import pytest
from pydantic import ValidationError

from app.sheets.models import COLUMNS, Lead
from app.sheets.repository import LeadSheet, SheetError


class FakeWorksheet:
    def __init__(self, rows=None):
        self.rows = rows or []
        self.append_calls = 0

    def row_values(self, number):
        return self.rows[number - 1] if len(self.rows) >= number else []

    def get_all_values(self):
        return [list(r) for r in self.rows]

    def update(self, values, cell):
        self.rows[:1] = values

    def append_rows(self, rows, **options):
        assert options["value_input_option"] == "RAW"
        self.append_calls += 1
        self.rows.extend(rows)


def lead(**values):
    values.setdefault("lead_score", 70)
    return Lead(**values)


def test_header_is_written_once_and_rows_are_batched():
    ws = FakeWorksheet()
    added = LeadSheet(ws).add_leads(
        [lead(instagram_url="instagram.com/one"), lead(instagram_url="instagram.com/two")]
    )
    assert added == 2
    assert ws.rows[0] == COLUMNS
    assert ws.append_calls == 1


def test_duplicates_are_skipped_and_existing_rows_stay_untouched():
    existing = lead(instagram_url="https://www.instagram.com/Studio/").to_row()
    existing[-1] = "Contacted"
    ws = FakeWorksheet([COLUMNS, existing])
    added = LeadSheet(ws).add_leads(
        [
            lead(instagram_url="instagram.com/studio?hl=en"),
            lead(post_url="https://instagram.com/p/AbC/"),
            lead(post_url="https://instagram.com/p/AbC"),
        ]
    )
    assert added == 1
    assert ws.rows[1][-1] == "Contacted"


def test_wrong_header_changes_nothing():
    ws = FakeWorksheet([["Something", "else"]])
    with pytest.raises(SheetError):
        LeadSheet(ws).add_leads([lead(instagram_url="instagram.com/one")])
    assert ws.rows == [["Something", "else"]]


@pytest.mark.parametrize("values", [{"lead_score": 101, "post_url": "x"}, {"lead_score": 50}])
def test_bad_leads_are_rejected(values):
    with pytest.raises(ValidationError):
        Lead(**values)
