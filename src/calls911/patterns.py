"""When calls happen: rates by hour and weekday, unusual days, and comparisons between years.

Counts are turned into rates (calls per hour, per day) before they are compared, because a
period never contains the same number of Mondays, Februaries or days of each kind.
"""

from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def _days(start: str, end: str) -> pd.DatetimeIndex:
    days = pd.date_range(start, end, freq="D", inclusive="left")
    if days.empty:
        raise ValueError("the period must contain at least one day")
    return days


def hourly_rate(timestamps: pd.Series, start: str, end: str) -> pd.DataFrame:
    """Average number of calls in each hour of each weekday, for calls in [start, end).

    Rows are the weekdays Mon to Sun, columns the hours 0 to 23. Each count is divided by
    the number of times that weekday occurs in the period.
    """
    days = _days(start, end)
    inside = timestamps[(timestamps >= days[0]) & (timestamps < days[-1] + pd.Timedelta("1D"))]
    counts = (
        pd.crosstab(inside.dt.day_of_week, inside.dt.hour)
        .reindex(index=range(7), columns=range(24), fill_value=0)
        .astype(float)
    )
    weekdays = pd.Series(days.day_of_week).value_counts().reindex(range(7), fill_value=0)
    rate = counts.div(weekdays, axis=0)
    rate.index = pd.Index(WEEKDAYS, name="weekday")
    rate.columns.name = "hour"
    return rate


def daily_counts(timestamps: pd.Series, start: str, end: str) -> pd.Series:
    """Number of calls on every day in [start, end), zero-filled."""
    days = _days(start, end)
    counts = timestamps.dt.normalize().value_counts()
    daily: pd.Series = counts.reindex(days, fill_value=0).rename("calls").rename_axis("day")
    return daily


def unusual_days(daily: pd.Series, window: int = 29) -> pd.DataFrame:
    """Each day's calls against a typical day around it: the centred rolling median.

    A median ignores the few extreme days inside its window, so a storm does not raise its
    own baseline. ``ratio`` is the day's count over that baseline, sorted from the highest.
    """
    if window < 3 or window % 2 == 0:
        raise ValueError("window must be an odd number of days, at least 3")
    baseline = daily.rolling(window, center=True, min_periods=window // 2 + 1).median()
    table = pd.DataFrame({"calls": daily, "typical": baseline, "ratio": daily / baseline})
    return table.dropna().sort_values("ratio", ascending=False)


def monthly_rate(timestamps: pd.Series, years: Iterable[int]) -> pd.DataFrame:
    """Average calls per day in each month of each year: rows are months 1-12, columns years."""
    columns = {}
    for year in years:
        daily = daily_counts(timestamps, f"{year}-01-01", f"{year + 1}-01-01")
        columns[year] = daily.groupby(pd.DatetimeIndex(daily.index).month).mean()
    table = pd.DataFrame(columns)
    table.index.name = "month"
    return table


def weekly_against(timestamps: pd.Series, year: int, baseline_years: Iterable[int]) -> pd.Series:
    """Calls in each ISO week of ``year`` relative to the same week in ``baseline_years``.

    The usual level of a week is its median over the baseline years, so that a storm in one
    of them does not set the bar. ISO weeks run from Monday to Sunday: every week compared
    holds each weekday exactly once. 1.0 means as many calls as usual, 0.5 half as many.
    Only complete weeks of ``year`` are returned.
    """
    iso = timestamps.dt.isocalendar()
    weekly = iso.groupby(["year", "week"]).size()
    baseline_years = list(baseline_years)
    baseline = weekly[weekly.index.get_level_values("year").isin(baseline_years)]
    usual = baseline.groupby(level="week").median()
    current = weekly.xs(year, level="year")
    last = timestamps.max()
    complete = [
        week
        for week in current.index
        if pd.Timestamp.fromisocalendar(year, int(week), 7) + pd.Timedelta("1D") <= last
    ]
    ratio = current.loc[complete] / usual.reindex(complete)
    ratio.index = pd.DatetimeIndex(
        [pd.Timestamp.fromisocalendar(year, int(week), 1) for week in complete], name="week"
    )
    named: pd.Series = ratio.rename(f"{year} against {min(baseline_years)}-{max(baseline_years)}")
    return named


def around(
    timestamps: pd.Series, dates: Iterable[str], days: int, exclude: Iterable[pd.Timestamp] = ()
) -> pd.DataFrame:
    """Average weekday calls per hour in the ``days`` before and after each date.

    Used for the clock change: the date itself and weekends are left out, and so are the
    days in ``exclude`` (e.g. storms), so that one bad evening does not decide the result.
    Returns one row per date and side ("before", "after"), one column per hour.
    """
    skip = set(pd.DatetimeIndex(list(exclude)).normalize())
    rows = {}
    for date in dates:
        change = pd.Timestamp(date)
        sides = {
            "before": pd.date_range(change - pd.Timedelta(days=days), periods=days, freq="D"),
            "after": pd.date_range(change + pd.Timedelta(days=1), periods=days, freq="D"),
        }
        for side, period in sides.items():
            chosen = [day for day in period if day.day_of_week < 5 and day not in skip]
            if not chosen:
                raise ValueError(f"no weekday left {side} {date}")
            inside = timestamps[timestamps.dt.normalize().isin(chosen)]
            per_hour = inside.dt.hour.value_counts().reindex(range(24), fill_value=0)
            rows[(date, side)] = per_hour / len(chosen)
    table = pd.DataFrame(rows).T
    table.index.names = ["date", "side"]
    table.columns.name = "hour"
    return table
