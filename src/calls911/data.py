"""Download, verify and read the data.

Every file is downloaded once from its official source, checked against a SHA-256 hash and
cached under ``data/``. A file that does not match its hash is never used: if the source
changes, the analysis stops instead of silently giving different numbers.
"""

from __future__ import annotations

import hashlib
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

# Kaggle dataset "Emergency - 911 Calls" (mchirico/montcoalert), version 32, the last one.
CALLS_URL = (
    "https://www.kaggle.com/api/v1/datasets/download/mchirico/montcoalert?datasetVersionNumber=32"
)
CALLS_SHA256 = "bfa958a33e2d9e60d1e5e22a76d6e75f69415311cbb3013b71040bb22c374a9c"

# US Census Bureau: 2024 cartographic boundaries of Pennsylvania's county subdivisions
# (the municipalities), and the Vintage 2019 population estimates of the same units.
MUNICIPALITIES_URL = "https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_42_cousub_500k.zip"
MUNICIPALITIES_SHA256 = "0243bc6c3e7a80d7a4a56f3beed12e1e45a3f6f8c9420ba520d3df0235f1d04a"
POPULATION_URL = (
    "https://www2.census.gov/programs-surveys/popest/datasets/2010-2019/cities/totals/"
    "sub-est2019_42.csv"
)
POPULATION_SHA256 = "2a28ed893f6baf344f0ee1ffc4ba8b08bfc5c5418e090038566ca32929c6edc9"

CATEGORIES = ("EMS", "Fire", "Traffic")


def sha256(path: Path) -> str:
    """The SHA-256 hash of a file, read in chunks so that large files fit in memory."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _download(url: str, destination: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "data-analysis-911-calls"})
    with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as out:
        shutil.copyfileobj(response, out)


def fetch(url: str, destination: Path, expected_sha256: str, member: str | None = None) -> Path:
    """Return ``destination``, downloading it first if it is missing.

    With ``member``, the URL serves a zip archive and ``destination`` is that one file
    extracted from it. Either way the file must match ``expected_sha256``, or nothing is
    written and a ``ValueError`` is raised.
    """
    if destination.exists():
        if sha256(destination) != expected_sha256:
            raise ValueError(f"{destination} does not match its SHA-256; delete it to re-download")
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as scratch:
        downloaded = Path(scratch) / "download"
        _download(url, downloaded)
        candidate = downloaded
        if member is not None:
            with zipfile.ZipFile(downloaded) as archive:
                candidate = Path(archive.extract(member, Path(scratch) / "extracted"))
        actual = sha256(candidate)
        if actual != expected_sha256:
            raise ValueError(f"{url} has SHA-256 {actual}, expected {expected_sha256}")
        shutil.move(candidate, destination)
    return destination


def split_title(title: pd.Series) -> pd.DataFrame:
    """Split the feed's title, e.g. ``"Traffic: VEHICLE ACCIDENT -"``, into category and type.

    Traffic titles end in a dash that the other categories do not have; it is removed so that
    the same type is spelled the same way in every category.
    """
    parts = title.str.split(":", n=1, expand=True)
    if parts.shape[1] != 2 or parts[1].isna().any():
        raise ValueError("every title must look like 'Category: TYPE'")
    kind = parts[1].str.strip().str.removesuffix("-").str.strip()
    return pd.DataFrame({"category": parts[0].str.strip(), "type": kind}, index=title.index)


def read_calls(path: Path) -> pd.DataFrame:
    """Read the feed as published, with tidy column names and a parsed timestamp.

    Only the constant column ``e`` (always 1) is dropped. ``description`` repeats the other
    columns and adds the dispatching station; it is kept so that two calls count as
    duplicates only if they agree on that too. Cleaning is a separate, counted step.
    """
    raw = pd.read_csv(
        path, dtype={"zip": "string", "twp": "string", "addr": "string", "desc": "string"}
    )
    calls = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(raw["timeStamp"], format="%Y-%m-%d %H:%M:%S"),
            "municipality": raw["twp"],
            "address": raw["addr"],
            "zip": raw["zip"],
            "lat": raw["lat"],
            "lng": raw["lng"],
            "title": raw["title"],
            "description": raw["desc"],
        }
    )
    return calls.join(split_title(raw["title"]))
