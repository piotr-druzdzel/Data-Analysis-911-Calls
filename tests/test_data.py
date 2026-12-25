from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from calls911 import data
from calls911.data import fetch, read_calls, sha256, split_title

FEED = """lat,lng,desc,zip,title,timeStamp,twp,addr,e
40.2978759,-75.5812935,REINDEER CT; Station 332;,19525,EMS: BACK PAINS/INJURY,\
2015-12-10 17:10:52,NEW HANOVER,REINDEER CT,1
40.1211818,-75.3519752,HAWS AVE; Station:STA27;,19401,Fire: GAS-ODOR/LEAK,\
2015-12-10 14:39:21,NORRISTOWN,HAWS AVE,1
40.0150463,-75.2996738,HAVERFORD STATION RD;,,Traffic: VEHICLE ACCIDENT -,\
2020-07-29 15:52:46,LOWER MERION,HAVERFORD STATION RD,1
"""


@pytest.fixture
def served(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> dict[str, bytes]:
    """Replace the network with a dictionary from URL to bytes."""
    pages: dict[str, bytes] = {}

    def download(url: str, destination: Path) -> None:
        destination.write_bytes(pages[url])

    monkeypatch.setattr(data, "_download", download)
    return pages


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def test_sha256_of_a_file(tmp_path: Path) -> None:
    path = tmp_path / "file.txt"
    path.write_bytes(b"911")

    assert sha256(path) == digest(b"911")


def test_fetch_downloads_a_file_that_matches_its_hash(
    served: dict[str, bytes], tmp_path: Path
) -> None:
    served["https://example.org/a.csv"] = b"a,b\n1,2\n"
    target = tmp_path / "cache" / "a.csv"

    assert fetch("https://example.org/a.csv", target, digest(b"a,b\n1,2\n")) == target
    assert target.read_bytes() == b"a,b\n1,2\n"


def test_fetch_refuses_a_download_with_the_wrong_hash_and_writes_nothing(
    served: dict[str, bytes], tmp_path: Path
) -> None:
    served["https://example.org/a.csv"] = b"changed"
    target = tmp_path / "a.csv"

    with pytest.raises(ValueError, match="SHA-256"):
        fetch("https://example.org/a.csv", target, digest(b"original"))
    assert not target.exists()


def test_fetch_extracts_one_member_of_a_zip_archive(
    served: dict[str, bytes], tmp_path: Path
) -> None:
    archive = tmp_path / "archive.zip"
    with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr("911.csv", FEED)
    served["https://example.org/archive.zip"] = archive.read_bytes()
    target = tmp_path / "data" / "911.csv"

    fetch("https://example.org/archive.zip", target, digest(FEED.encode()), member="911.csv")

    assert target.read_text() == FEED


def test_fetch_uses_the_cached_file_without_downloading(
    served: dict[str, bytes], tmp_path: Path
) -> None:
    target = tmp_path / "a.csv"
    target.write_bytes(b"cached")

    assert fetch("https://example.org/not-served", target, digest(b"cached")) == target


def test_fetch_refuses_a_cached_file_that_was_changed(tmp_path: Path) -> None:
    target = tmp_path / "a.csv"
    target.write_bytes(b"edited by hand")

    with pytest.raises(ValueError, match="delete it"):
        fetch("https://example.org/a.csv", target, digest(b"original"))


def test_split_title_separates_category_and_type_and_drops_the_traffic_dash() -> None:
    titles = pd.Series(["EMS: VEHICLE ACCIDENT", "Traffic: VEHICLE ACCIDENT -", "Fire: FIRE ALARM"])

    parts = split_title(titles)

    assert parts["category"].tolist() == ["EMS", "Traffic", "Fire"]
    assert parts["type"].tolist() == ["VEHICLE ACCIDENT", "VEHICLE ACCIDENT", "FIRE ALARM"]


def test_split_title_keeps_a_dash_inside_the_type() -> None:
    parts = split_title(pd.Series(["Fire: RESCUE - WATER", "Traffic: RESCUE - WATER -"]))

    assert parts["type"].tolist() == ["RESCUE - WATER", "RESCUE - WATER"]


def test_split_title_rejects_a_title_without_a_category() -> None:
    with pytest.raises(ValueError, match="Category: TYPE"):
        split_title(pd.Series(["EMS: FALL VICTIM", "NO CATEGORY"]))


def test_read_calls_tidies_the_feed(tmp_path: Path) -> None:
    path = tmp_path / "911.csv"
    path.write_text(FEED)

    calls = read_calls(path)

    assert len(calls) == 3
    assert "e" not in calls.columns
    assert calls["timestamp"].iloc[0] == pd.Timestamp("2015-12-10 17:10:52")
    assert calls["category"].tolist() == ["EMS", "Fire", "Traffic"]
    assert calls["type"].iloc[2] == "VEHICLE ACCIDENT"
    assert calls["zip"].iloc[0] == "19525"  # a code, not a number
    assert pd.isna(calls["zip"].iloc[2])
