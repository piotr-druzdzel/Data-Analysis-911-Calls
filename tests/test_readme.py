"""The numbers quoted in the README must be the ones the notebook last wrote to results/."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
SUMMARY: dict[str, Any] = json.loads((ROOT / "results" / "summary.json").read_text())


def count(value: float) -> str:
    return f"{round(value):,}"


def percent(value: float) -> str:
    return f"{abs(value):.0%}"


def expected() -> list[str]:
    s = SUMMARY
    quotes = [
        count(s["records"]["raw"]),
        count(s["records"]["duplicates"]),
        count(s["records"]["neighbouring_counties"]),
        count(s["records"]["no_municipality"]),
        count(s["records"]["analysed"]),
        count(s["incidents"]["count"]),
        count(s["incidents"]["extra_records"]),
        f"{percent(s['incidents']['crashes_with_several_categories'])} of crashes",
        f"{s['gaps']['count']} times",
        f"{s['gaps']['longest_hours']} hours on {s['gaps']['longest_day']}",
        count(s["coordinates"]["outside_county"]),
        count(s["coordinates"]["at_fallback"]),
        f"{percent(s['coordinates']['in_named_municipality'])} of the remaining points",
        f"{percent(s['coordinates']['top25_points_share'])} of the mappable records",
        f"{s['rhythm']['ems_low']} an hour at {s['rhythm']['ems_low_hour']:02d}:00",
        f"{s['rhythm']['ems_peak']} at {s['rhythm']['ems_peak_hour']:02d}:00",
        f"{s['rhythm']['ems_midnight_weekend']} calls at 00:00 against "
        f"{s['rhythm']['ems_midnight_weekday']}",
        f"{s['rhythm']['traffic_morning']} an hour at {s['rhythm']['traffic_morning_hour']:02d}:00",
        f"{s['rhythm']['traffic_peak']} at {s['rhythm']['traffic_peak_hour']}:00",
        f"there are already {s['rhythm']['traffic_friday_15']}, against "
        f"{s['rhythm']['traffic_mon_thu_15']}",
        f"peaks at {s['rhythm']['traffic_weekend_peak']}",
        f"about {s['rhythm']['fire_peak']:.0f} an hour",
        f"{s['days_over_double']} days",
        f"{s['snow_day']['hour_11']} in the 11:00 hour to {s['snow_day']['hour_12']} in the 12:00",
        f"by {percent(s['years']['ems_growth'])}, faster than the population "
        f"({percent(s['years']['population_growth'])})",
        f"rise by {percent(s['clock_change']['evening_change'])}",
        f"fall by {percent(s['clock_change']['morning_change'])}",
        f"falls by just {percent(s['clock_change']['whole_day_change'])}",
        f"from {percent(s['clock_change']['evening_range'][0])} to "
        f"{percent(s['clock_change']['evening_range'][1])}",
        f"traffic calls fell by {percent(s['lockdown']['six_weeks_change']['Traffic'])}",
        f"EMS calls by {percent(s['lockdown']['six_weeks_change']['EMS'])}",
        f"fire calls by {percent(s['lockdown']['six_weeks_change']['Fire'])}",
        f"at {percent(s['lockdown']['traffic_lowest_week'])} of normal",
        f"back at {percent(s['lockdown']['traffic_last_week'])}, "
        f"EMS at {percent(s['lockdown']['ems_last_week'])}",
        f"{percent(s['expressways']['share_of_traffic'])} of them are on six expressways",
        f"averages {s['per_resident']['county']:.0f} EMS calls",
        f"Among the {s['per_resident']['large_municipalities']} municipalities",
        f"{s['per_resident']['top_to_bottom']} times as frequent",
        count(s["busiest_address"]["calls"]),
        f"{count(s['per_resident']['highest_small']['population'])} residents, would top it at "
        f"{s['per_resident']['highest_small']['rate']:.0f}",
    ]
    for value in s["busiest_address"]["types"].values():
        quotes.append(f"({count(value)})")
    top, bottom = s["per_resident"]["top"], s["per_resident"]["bottom"][-1]
    quotes += [
        f"from {bottom['rate']:.0f} in {bottom['name']} "
        f"to {top[0]['rate']:.0f} in {top[0]['name']}",
        f"{top[1]['name']} ({top[1]['rate']:.0f}) and {top[2]['name']} ({top[2]['rate']:.0f})",
        f"in {top[0]['name']} as in {bottom['name']}",
    ]
    for row in s["events"]:
        quotes.append(f"| {row['day']} | [{row['event']}](")
        quotes.append(
            f"| {count(row['calls'])} | {row['typical']} | {row['ratio']} | {row['main types']} |"
        )
    for year, row in s["years"]["table"].items():
        quotes.append(
            f"| {year} | {count(row['EMS'])} | {count(row['Traffic'])} | {count(row['Fire'])} | "
            f"{count(row['Population'])} | {row['EMS per 1,000 residents']} |"
        )
    ems, traffic, fire = (s["seasons"][category] for category in ("EMS", "Traffic", "Fire"))
    quotes += [
        f"({ems['high_month']}, {ems['high']} a day) has {percent(ems['swing'])} more calls "
        f"than the quietest ({ems['low_month']}, {ems['low']})",
        f"swing by {percent(traffic['swing'])}, from {traffic['low']} a day in "
        f"{traffic['low_month']} to {traffic['high']} in {traffic['high_month']}",
        f"peak in {fire['high_month']}, {percent(fire['swing'])} above {fire['low_month']}",
    ]
    return quotes


@pytest.mark.parametrize("quote", expected())
def test_the_readme_quotes_the_notebook(quote: str) -> None:
    assert quote in README


def test_the_share_of_fire_alarms_is_two_in_five() -> None:
    assert round(SUMMARY["fire_alarm_share"] * 5) == 2
    assert "two in five of them automatic fire alarms" in README
