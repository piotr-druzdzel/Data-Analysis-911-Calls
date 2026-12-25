from __future__ import annotations

import zipfile
from pathlib import Path

import numpy as np
import pytest
import shapefile

from calls911 import (
    centroid,
    contains,
    feed_name,
    locate,
    outline,
    read_municipalities,
    read_population,
)

# Two unit squares side by side, the right one with a square hole in its middle.
LEFT = [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)]
RIGHT = [(1.0, 0.0), (1.0, 1.0), (2.0, 1.0), (2.0, 0.0), (1.0, 0.0)]
HOLE = [(1.4, 0.4), (1.6, 0.4), (1.6, 0.6), (1.4, 0.6), (1.4, 0.4)]


@pytest.fixture
def boundaries(tmp_path: Path) -> Path:
    """A zipped shapefile in the Census layout with two municipalities in county 091."""
    base = tmp_path / "cousub"
    with shapefile.Writer(str(base), shapeType=shapefile.POLYGON) as writer:
        writer.field("COUNTYFP", "C", size=3)
        writer.field("NAMELSAD", "C", size=100)
        writer.poly([LEFT])
        writer.record("091", "Hatfield borough")
        writer.poly([RIGHT, HOLE])
        writer.record("091", "Lower Merion township")
        writer.poly([[(5.0, 5.0), (5.0, 6.0), (6.0, 6.0), (5.0, 5.0)]])
        writer.record("017", "Bensalem township")
    archive = tmp_path / "cousub.zip"
    with zipfile.ZipFile(archive, "w") as handle:
        for suffix in (".shp", ".shx", ".dbf"):
            handle.write(base.with_suffix(suffix), f"cousub{suffix}")
    return archive


@pytest.mark.parametrize(
    ("census", "feed"),
    [
        ("Lower Merion township", "LOWER MERION"),
        ("Norristown borough", "NORRISTOWN"),
        ("Telford borough (pt.)", "TELFORD"),
        ("Hatfield township", "HATFIELD TOWNSHIP"),
        ("Hatfield borough", "HATFIELD BORO"),
    ],
)
def test_feed_name_spells_a_census_name_the_way_the_feed_does(census: str, feed: str) -> None:
    assert feed_name(census) == feed


def test_read_municipalities_keeps_one_county_and_every_ring(boundaries: Path) -> None:
    municipalities = read_municipalities(boundaries, county_fips="091")

    assert sorted(municipalities) == ["HATFIELD BORO", "LOWER MERION"]
    assert len(municipalities["LOWER MERION"]) == 2


def test_read_municipalities_of_an_unknown_county_is_an_error(boundaries: Path) -> None:
    with pytest.raises(ValueError, match="no municipality"):
        read_municipalities(boundaries, county_fips="999")


def test_contains_respects_holes() -> None:
    rings = [np.array(RIGHT), np.array(HOLE)]

    inside = contains(rings, np.array([1.2, 1.5, 0.5]), np.array([0.5, 0.5, 0.5]))

    assert inside.tolist() == [True, False, False]


def test_locate_names_the_municipality_of_each_point_or_none(boundaries: Path) -> None:
    municipalities = read_municipalities(boundaries, county_fips="091")

    found = locate(municipalities, np.array([0.5, 1.8, 1.5, 9.0]), np.array([0.5, 0.2, 0.5, 9.0]))

    assert found.iloc[0] == "HATFIELD BORO"
    assert found.iloc[1] == "LOWER MERION"
    assert found.iloc[2:].isna().all()  # in the hole, and far away


def test_centroid_is_the_centre_of_the_largest_ring() -> None:
    small = np.array([(10.0, 10.0), (10.0, 10.1), (10.1, 10.1), (10.1, 10.0), (10.0, 10.0)])

    assert centroid([small, np.array(LEFT)]) == pytest.approx((0.5, 0.5))


def test_outline_keeps_only_the_outer_border(boundaries: Path) -> None:
    municipalities = read_municipalities(boundaries, county_fips="091")
    # Without the hole, the outer border of two squares side by side is six unit segments.
    municipalities["LOWER MERION"] = municipalities["LOWER MERION"][:1]

    segments = outline(municipalities)

    assert len(segments) == 6
    shared = {(1.0, 0.0), (1.0, 1.0)}
    assert all({tuple(point) for point in segment} != shared for segment in segments)


def test_read_population_averages_the_years_of_one_county(tmp_path: Path) -> None:
    path = tmp_path / "sub-est.csv"
    path.write_text(
        "SUMLEV,STATE,COUNTY,NAME,POPESTIMATE2016,POPESTIMATE2017\n"
        "050,42,091,Montgomery County,1000,1100\n"
        "061,42,091,Hatfield borough,100,200\n"
        "071,42,091,Hatfield borough,100,200\n"
        "061,42,091,Lower Merion township,900,900\n"
        "061,42,017,Bensalem township,5,5\n",
        encoding="latin-1",
    )

    population = read_population(path, "091", [2016, 2017])

    assert population.to_dict() == {"HATFIELD BORO": 150.0, "LOWER MERION": 900.0}
