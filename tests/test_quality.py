from __future__ import annotations

import pandas as pd

from calls911 import clean, feed_gaps, incidents


def frame(rows: list[tuple[str, str | None, str, str]]) -> pd.DataFrame:
    """Calls with a timestamp, municipality, address and category."""
    return pd.DataFrame(
        {
            "timestamp": pd.to_datetime([row[0] for row in rows]),
            "municipality": pd.Series([row[1] for row in rows], dtype="string"),
            "address": pd.Series([row[2] for row in rows], dtype="string"),
            "category": [row[3] for row in rows],
        }
    )


def test_clean_counts_every_record_it_removes() -> None:
    calls = frame(
        [
            ("2016-01-01 10:00", "NORRISTOWN", "MAIN ST", "EMS"),
            ("2016-01-01 10:00", "NORRISTOWN", "MAIN ST", "EMS"),  # duplicate
            ("2016-01-01 11:00", "CHESTER COUNTY", "RT422", "Traffic"),  # mutual aid
            ("2016-01-01 12:00", None, "HIGH ST", "Fire"),  # no municipality
            ("2016-01-01 13:00", "POTTSTOWN", "HIGH ST", "Fire"),
        ]
    )

    kept, steps = clean(calls)

    assert kept["municipality"].tolist() == ["NORRISTOWN", "POTTSTOWN"]
    assert steps["records"].tolist() == [5, 1, 1, 1]
    assert steps["remaining"].tolist() == [5, 4, 3, 2]


def test_a_municipality_with_county_in_its_name_is_not_mutual_aid() -> None:
    kept, _ = clean(frame([("2016-01-01 10:00", "MONTGOMERY", "COUNTY LINE RD", "EMS")]))

    assert len(kept) == 1


def test_feed_gaps_lists_silences_longer_than_the_threshold_longest_first() -> None:
    stamps = pd.Series(
        pd.to_datetime(
            ["2016-01-01 00:00", "2016-01-01 01:00", "2016-01-01 04:00", "2016-01-01 09:00"]
        )
    ).sample(frac=1, random_state=0)  # the order of the input does not matter

    gaps = feed_gaps(stamps, longer_than="2h")

    assert gaps["length"].tolist() == [pd.Timedelta("5h"), pd.Timedelta("3h")]
    assert gaps.loc[0, "start"] == pd.Timestamp("2016-01-01 04:00")


def test_incidents_group_records_at_one_address_within_the_window() -> None:
    calls = frame(
        [
            ("2016-01-01 10:00", "ABINGTON", "YORK RD & RT611", "Traffic"),
            ("2016-01-01 10:05", "ABINGTON", "YORK RD & RT611", "EMS"),
            ("2016-01-01 10:18", "ABINGTON", "YORK RD & RT611", "Fire"),  # 13 min after the last
            ("2016-01-01 11:00", "ABINGTON", "YORK RD & RT611", "EMS"),  # a new incident
            ("2016-01-01 10:01", "CHELTENHAM", "YORK RD & RT611", "EMS"),  # another municipality
        ]
    ).iloc[[3, 0, 4, 2, 1]]  # shuffled: the numbering follows time, not the row order

    numbers = incidents(calls, window="15min")

    assert list(numbers.index) == list(calls.index)
    by_row = numbers.sort_index().tolist()
    assert by_row[0] == by_row[1] == by_row[2]
    assert len({by_row[0], by_row[3], by_row[4]}) == 3
