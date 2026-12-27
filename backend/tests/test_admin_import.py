import json
from pathlib import Path

import pytest

from truerole.engine.collectors.base import FetchError
from truerole.engine.events_sources.admin_import import AdminImportCollector, main, read_import

FIXTURES = Path(__file__).parent / "fixtures"
GOOD = {
    "type": "internship",
    "title": "Backend Intern",
    "organization": "Example Labs",
    "apply_url": "https://example.com/jobs/1",
}
HACK = GOOD | {"type": "hackathon"}
HEADER = "type,title,organization,apply_url"
LINE = "internship,Intern,Example Labs,https://example.com/{}"


def write(folder: Path, content: object, name: str = "in.json") -> Path:
    path = folder / name
    path.write_text(content if isinstance(content, str) else json.dumps(content), "utf-8")
    return path


def test_csv_rows_become_listings_with_untouched_payload() -> None:
    result = read_import(FIXTURES / "admin_import.csv")
    assert result.rejected == []
    job, hack, bare = result.listings
    assert {i.source_key for i in result.listings} == {"admin_import"}
    assert job.payload["locations"] == "Bengaluru; Pune"
    assert (hack.external_id, hack.payload["prizes"]) == ("hack-1", "Trophies, swag")
    assert bare.payload["deadline"] == ""  # not stated stays not stated


def test_json_rows_become_listings(tmp_path) -> None:
    row = GOOD | {"grad_years": [2027], "locations": ["Pune"], "min_pay": None}
    [listing] = read_import(write(tmp_path, [row])).listings
    assert listing.payload == row


def test_id_without_external_id_is_stable_and_follows_the_url(tmp_path) -> None:
    def ids(*rows: dict) -> list[str]:
        return [i.external_id for i in read_import(write(tmp_path, list(rows))).listings]

    other = GOOD | {"apply_url": "https://example.com/jobs/2"}
    assert ids(GOOD, other) == ids(GOOD | {"title": "Renamed"}, other)
    assert len(set(ids(GOOD, other))) == 2


@pytest.mark.parametrize(
    ("row", "reason"),
    [
        ({k: v for k, v in GOOD.items() if k != "title"}, "title: Field required"),
        (GOOD | {"title": "  "}, "title: Field required"),
        (GOOD | {"type": "job"}, "type: "),
        (GOOD | {"apply_url": "javascript:alert(1)"}, "apply_url: "),
        (GOOD | {"apply_url": "example.com"}, "apply_url: "),
        (GOOD | {"stipend": "1"}, "stipend: "),
        (GOOD | {"deadline": "31/01/2027"}, "deadline: use YYYY-MM-DD"),
        (GOOD | {"deadline": "2027"}, "deadline: use YYYY-MM-DD"),
        (GOOD | {"deadline": 2027}, "deadline: use YYYY-MM-DD"),
        (GOOD | {"deadline": "2027-02-30"}, "deadline: "),
        (GOOD | {"grad_years": "27"}, "grad_years.0: "),
        (GOOD | {"min_pay": "-1"}, "min_pay: "),
        (GOOD | {"min_pay": "nan"}, "min_pay: "),
        (GOOD | {"min_pay": "20k"}, "min_pay: "),
        (GOOD | {"min_pay": 5, "max_pay": 1}, "min_pay is more than max_pay"),
        (GOOD | {"prizes": "Cash"}, "only for hackathons and competitions: prizes"),
        (HACK | {"deadline": "2027-01-31"}, "use registration_deadline"),
        (HACK | {"team_size_min": 4, "team_size_max": 2}, "team_size_min is more than"),
        (
            HACK | {"starts_at": "2027-01-16T09:00:00+05:30", "ends_at": "2027-01-15"},
            "starts_at is after ends_at",
        ),
        ("text", "not an object"),
    ],
)
def test_a_bad_row_is_rejected_with_its_reason_and_keeps_the_others(tmp_path, row, reason) -> None:
    other = GOOD | {"apply_url": "https://example.com/other"}
    result = read_import(write(tmp_path, [row, other]))
    assert [i.payload for i in result.listings] == [other]
    [bad] = result.rejected
    assert bad.row == 1
    assert bad.reasons[0].startswith(reason)


def test_every_reason_is_reported(tmp_path) -> None:
    [bad] = read_import(write(tmp_path, [GOOD | {"type": "x", "min_pay": "y"}])).rejected
    assert len(bad.reasons) == 2


def test_repeated_listing_is_rejected(tmp_path) -> None:
    result = read_import(write(tmp_path, [GOOD, GOOD]))
    assert len(result.listings) == 1
    assert (result.rejected[0].row, result.rejected[0].reasons) == (2, ["same listing as row 1"])


def test_csv_row_numbers_match_the_spreadsheet(tmp_path) -> None:
    lines = [HEADER, LINE.format(1), "", ",,,", "too,short", LINE.format(2) + ",extra"]
    result = read_import(write(tmp_path, "\n".join(lines), "in.csv"))
    assert len(result.listings) == 1
    assert [(r.row, r.reasons) for r in result.rejected] == [
        (5, ["wrong number of cells"]),
        (6, ["wrong number of cells"]),
    ]


def test_excel_byte_order_mark_is_accepted(tmp_path) -> None:
    path = write(tmp_path, f"\ufeff{HEADER}\r\n{LINE.format(1)}\r\n", "in.csv")
    assert len(read_import(path).listings) == 1


@pytest.mark.parametrize(("name", "content"), [("in.json", "[]"), ("in.csv", HEADER)])
def test_a_file_with_no_rows_is_a_success(tmp_path, name, content) -> None:
    result = read_import(write(tmp_path, content, name))
    assert (result.listings, result.rejected) == ([], [])


@pytest.mark.parametrize(
    ("name", "content", "message"),
    [
        ("in.csv", "", "missing columns"),
        ("in.csv", "type,title", "missing columns: apply_url, organization"),
        ("in.csv", f"{HEADER},deadine", "unknown columns: deadine"),
        ("in.csv", f"{HEADER},title", "repeated columns: title"),
        ("in.csv", f'{HEADER}\n"open', "invalid CSV"),
        ("in.json", "{", "invalid JSON"),
        ("in.json", "{}", "expected a JSON list"),
        ("in.xlsx", "", "expected a .csv or .json"),
    ],
)
def test_an_unreadable_file_raises(tmp_path, name, content, message) -> None:
    with pytest.raises(FetchError, match=message):
        read_import(write(tmp_path, content, name))


def test_missing_and_wrongly_encoded_files_raise(tmp_path) -> None:
    with pytest.raises(FetchError, match="cannot read"):
        read_import(tmp_path / "none.csv")
    (tmp_path / "bad.csv").write_bytes(b"\xff\xfe\x00")
    with pytest.raises(FetchError, match="cannot read"):
        read_import(tmp_path / "bad.csv")


def test_collector_returns_a_clean_file_and_fails_a_partial_one(tmp_path) -> None:
    assert len(AdminImportCollector(FIXTURES).fetch("admin_import.csv")) == 3
    write(tmp_path, [GOOD, {}])
    with pytest.raises(FetchError, match="rejected rows in in.json: 2"):
        AdminImportCollector(tmp_path).fetch("in.json")


@pytest.mark.parametrize("board", ["../in.json", "/etc/hosts", ""])
def test_collector_cannot_leave_its_folder(tmp_path, board) -> None:
    with pytest.raises(FetchError, match="invalid file name"):
        AdminImportCollector(tmp_path).fetch(board)


def test_command_reports_rows_and_exit_code(tmp_path, capsys) -> None:
    assert main([str(FIXTURES / "admin_import.csv")]) == 0
    assert "3 good, 0 rejected" in capsys.readouterr().out
    assert main([str(write(tmp_path, [GOOD, {}]))]) == 1
    assert "row 2: type: Field required" in capsys.readouterr().out
    assert main([str(tmp_path / "none.csv")]) == 1
    assert "cannot read" in capsys.readouterr().err
