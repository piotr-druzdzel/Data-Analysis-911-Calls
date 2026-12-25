"""Data-quality checks: what is removed before the analysis, and why, with a count for each."""

from __future__ import annotations

import pandas as pd


def clean(calls: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Remove exact duplicates, calls outside the county and calls without a municipality.

    The feed also logs calls its units answer in neighbouring counties (mutual aid). Their
    municipality reads e.g. ``"CHESTER COUNTY"``. They are not emergencies in Montgomery
    County, so they are removed with the duplicates and the rows without a municipality.

    Returns the cleaned calls and a table with one row per step: the step and how many
    records it removed, and how many remain after it.
    """
    steps: list[tuple[str, int]] = [("Records in the file", len(calls))]

    kept = calls.drop_duplicates()
    steps.append(("Exact duplicates", len(calls) - len(kept)))

    outside = kept["municipality"].str.endswith(" COUNTY").fillna(False).astype(bool)
    steps.append(("Calls in neighbouring counties", int(outside.sum())))
    kept = kept[~outside]

    missing = kept["municipality"].isna()
    steps.append(("No municipality", int(missing.sum())))
    kept = kept[~missing].reset_index(drop=True)

    table = pd.DataFrame(steps, columns=["step", "records"])
    removed = table["records"].iloc[1:].cumsum()
    table["remaining"] = [len(calls), *(len(calls) - removed)]
    return kept, table


def feed_gaps(timestamps: pd.Series, longer_than: str = "2h") -> pd.DataFrame:
    """Stretches of time without a single record, longest first.

    A county of 800,000 people never goes two hours without an emergency; a silence that
    long is an outage of the feed, not a quiet night.
    """
    ordered = timestamps.sort_values().reset_index(drop=True)
    gap = ordered.diff()
    long = gap > pd.Timedelta(longer_than)
    gaps = pd.DataFrame({"start": ordered.shift()[long], "end": ordered[long], "length": gap[long]})
    return gaps.sort_values("length", ascending=False).reset_index(drop=True)


def incidents(calls: pd.DataFrame, window: str = "15min") -> pd.Series:
    """Number the incidents: records at the same address less than ``window`` apart.

    One crash can be logged three times, as a Traffic, an EMS and a Fire call, when the
    dispatcher sends police, an ambulance and a fire engine. Records at the same address
    and municipality that follow each other within ``window`` get the same incident number.
    Returned in the order of ``calls``.
    """
    ordered = calls.sort_values(["municipality", "address", "timestamp"])
    same_place = (ordered["municipality"] == ordered["municipality"].shift()) & (
        ordered["address"] == ordered["address"].shift()
    )
    soon_after = ordered["timestamp"].diff() <= pd.Timedelta(window)
    number = (~(same_place & soon_after)).cumsum()
    return number.reindex(calls.index).rename("incident")
