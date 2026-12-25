from __future__ import annotations

import pandas as pd
import pytest

from calls911 import around, daily_counts, hourly_rate, monthly_rate, unusual_days, weekly_against


def stamps(*values: str) -> pd.Series:
    return pd.Series(pd.to_datetime(list(values)))


def test_hourly_rate_divides_by_the_number_of_each_weekday() -> None:
    # 1-14 February 2016 holds every weekday twice. Three Monday calls at 08:xx give 1.5.
    calls = stamps("2016-02-01 08:10", "2016-02-01 08:50", "2016-02-08 08:30", "2016-02-06 23:59")

    rate = hourly_rate(calls, "2016-02-01", "2016-02-15")

    assert rate.shape == (7, 24)
    assert rate.loc["Mon", 8] == 1.5
    assert rate.loc["Sat", 23] == 0.5
    assert rate.to_numpy().sum() == 2.0  # four calls over two weeks


def test_hourly_rate_ignores_calls_outside_the_period() -> None:
    calls = stamps("2016-01-31 23:59", "2016-02-01 00:00", "2016-02-08 00:00")

    rate = hourly_rate(calls, "2016-02-01", "2016-02-08")

    assert rate.to_numpy().sum() == 1.0


def test_daily_counts_fill_days_without_calls_with_zero() -> None:
    counts = daily_counts(
        stamps("2016-01-01 10:00", "2016-01-03 23:00"), "2016-01-01", "2016-01-04"
    )

    assert counts.tolist() == [1, 0, 1]


def test_an_empty_period_is_refused() -> None:
    with pytest.raises(ValueError, match="at least one day"):
        daily_counts(stamps("2016-01-01"), "2016-01-02", "2016-01-02")


def test_unusual_days_compares_each_day_with_the_median_around_it() -> None:
    days = pd.date_range("2016-01-01", periods=11, freq="D")
    daily = pd.Series([10, 12, 10, 10, 10, 50, 10, 12, 10, 11, 10], index=days)

    table = unusual_days(daily, window=5)

    assert table.index[0] == days[5]
    assert table.loc[days[5], "typical"] == 10  # the storm does not raise its own baseline
    assert table.loc[days[5], "ratio"] == 5.0


@pytest.mark.parametrize("window", [2, 4, 1])
def test_unusual_days_needs_an_odd_window(window: int) -> None:
    with pytest.raises(ValueError, match="odd"):
        unusual_days(pd.Series([1.0, 2.0, 3.0]), window=window)


def test_monthly_rate_is_calls_per_day_of_each_month() -> None:
    calls = stamps(*["2017-02-10"] * 28, *["2017-03-01"] * 31)

    table = monthly_rate(calls, [2017])

    assert table.loc[2, 2017] == 1.0
    assert table.loc[3, 2017] == 1.0
    assert table.loc[4, 2017] == 0.0


def test_weekly_against_divides_by_the_median_of_the_same_week_in_other_years() -> None:
    def week(year: int, number: int, calls: int) -> list[str]:
        monday = pd.Timestamp.fromisocalendar(year, number, 1)
        return [str(monday + pd.Timedelta(hours=hour)) for hour in range(calls)]

    calls = stamps(
        *week(2017, 10, 10),
        *week(2018, 10, 100),  # a storm year: the median ignores it
        *week(2019, 10, 12),
        *week(2020, 10, 5),
        *week(2020, 11, 1),  # the data end inside week 11
    )

    ratio = weekly_against(calls, 2020, [2017, 2018, 2019])

    assert ratio.tolist() == [5 / 12]
    assert ratio.index[0] == pd.Timestamp("2020-03-02")


def test_around_compares_weekdays_before_and_after_a_date_without_excluded_days() -> None:
    # Sunday 6 November 2016. The week before: Mon 31 Oct to Fri 4 Nov. After: 7-11 Nov.
    calls = stamps(
        "2016-10-31 17:30",
        "2016-11-02 17:10",
        "2016-11-05 17:00",  # a Saturday: left out
        "2016-11-07 17:00",
        "2016-11-08 17:00",
        "2016-11-09 17:00",
        "2016-11-10 17:00",  # an excluded day
    )

    table = around(calls, ["2016-11-06"], days=7, exclude=[pd.Timestamp("2016-11-10")])

    assert table.loc[("2016-11-06", "before"), 17] == 2 / 5
    assert table.loc[("2016-11-06", "after"), 17] == 3 / 4
    assert table.to_numpy().sum() == pytest.approx(2 / 5 + 3 / 4)
