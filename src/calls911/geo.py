"""Where calls happen: municipal boundaries, points inside them, and residents per municipality."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd
import shapefile
from matplotlib.path import Path as Polygon

Rings = list[np.ndarray]

# The feed tells the borough and the township of Hatfield apart; every other name is the
# Census name in capitals, without "township" or "borough".
_FEED_NAMES = {"Hatfield township": "HATFIELD TOWNSHIP", "Hatfield borough": "HATFIELD BORO"}


def feed_name(census_name: str) -> str:
    """The municipality as the 911 feed spells it, from its Census name.

    ``"Lower Merion township"`` becomes ``"LOWER MERION"``; ``"Telford borough (pt.)"``,
    the part of Telford that lies in the county, becomes ``"TELFORD"``.
    """
    if census_name in _FEED_NAMES:
        return _FEED_NAMES[census_name]
    name = census_name.removesuffix(" (pt.)")
    for suffix in (" township", " borough"):
        name = name.removesuffix(suffix)
    return name.upper()


def read_municipalities(path: Path, county_fips: str) -> dict[str, Rings]:
    """The boundary rings of every municipality of one county, keyed by the feed's name.

    ``path`` is a Census cartographic boundary file of county subdivisions (a zipped
    shapefile). A municipality can have several rings: separate pieces, or holes.
    """
    municipalities: dict[str, Rings] = {}
    with shapefile.Reader(str(path)) as reader:
        for item in reader.iterShapeRecords():
            if item.record["COUNTYFP"] != county_fips:
                continue
            points = np.asarray(item.shape.points, dtype=float)
            bounds = [*item.shape.parts, len(points)]
            rings = [points[a:b] for a, b in pairwise(bounds)]
            municipalities[feed_name(item.record["NAMELSAD"])] = rings
    if not municipalities:
        raise ValueError(f"no municipality of county {county_fips} in {path}")
    return municipalities


def contains(rings: Rings, lng: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """Whether each point lies inside the area the rings enclose (even-odd rule, so holes work)."""
    points = np.column_stack([lng, lat])
    inside = np.zeros(len(points), dtype=bool)
    for ring in rings:
        inside ^= Polygon(ring).contains_points(points)
    return inside


def locate(municipalities: Mapping[str, Rings], lng: np.ndarray, lat: np.ndarray) -> pd.Series:
    """The municipality each point lies in, or missing for a point outside all of them."""
    found = pd.Series(pd.NA, index=range(len(lng)), dtype="string")
    for name, rings in municipalities.items():
        found[contains(rings, lng, lat)] = name
    return found


def centroid(rings: Rings) -> tuple[float, float]:
    """The centre of gravity of the largest ring: where to put a municipality's label."""

    def signed_area_and_centre(ring: np.ndarray) -> tuple[float, float, float]:
        x, y = ring[:, 0], ring[:, 1]
        cross = x * np.roll(y, -1) - np.roll(x, -1) * y
        area = cross.sum() / 2
        if area == 0:
            return 0.0, float(x.mean()), float(y.mean())
        cx = ((x + np.roll(x, -1)) * cross).sum() / (6 * area)
        cy = ((y + np.roll(y, -1)) * cross).sum() / (6 * area)
        return float(area), float(cx), float(cy)

    _, cx, cy = max((signed_area_and_centre(ring) for ring in rings), key=lambda a: abs(a[0]))
    return cx, cy


def outline(municipalities: Mapping[str, Rings]) -> list[np.ndarray]:
    """The segments of the outer border of all municipalities together, i.e. of the county.

    Neighbouring municipalities share their common border, so each inner segment appears
    twice and each segment of the outer border once. Returned as 2x2 arrays, ready for a
    matplotlib ``LineCollection``.
    """
    seen: dict[tuple[tuple[float, float], ...], int] = {}
    for rings in municipalities.values():
        for ring in rings:
            for start, end in pairwise(ring):
                key = tuple(
                    sorted([(float(start[0]), float(start[1])), (float(end[0]), float(end[1]))])
                )
                seen[key] = seen.get(key, 0) + 1
    return [np.array(segment) for segment, count in seen.items() if count == 1]


def read_population(path: Path, county_fips: str, years: Sequence[int]) -> pd.Series:
    """Mean resident population over ``years`` of each municipality of one county.

    ``path`` is a Census "SUB-EST" file of population estimates for one state. Its county
    subdivisions (summary level 061) are exactly the municipalities, keyed here by the
    feed's name.
    """
    table = pd.read_csv(path, dtype=str, encoding="latin-1")
    rows = table[(table["SUMLEV"] == "061") & (table["COUNTY"] == county_fips)]
    if rows.empty:
        raise ValueError(f"no municipality of county {county_fips} in {path}")
    columns = [f"POPESTIMATE{year}" for year in years]
    population = rows[columns].astype(int).mean(axis=1)
    population.index = pd.Index(rows["NAME"].map(feed_name), name="municipality")
    return population.rename("population")
