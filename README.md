# When and where emergencies happen: 911 calls in Montgomery County, Pennsylvania

[![CI](https://github.com/piotr-druzdzel/Data-Analysis-911-Calls/actions/workflows/ci.yml/badge.svg)](https://github.com/piotr-druzdzel/Data-Analysis-911-Calls/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)

**663,522 emergency dispatches in four and a half years show the rhythm of a county of 830,000 people: when it calls for help, what breaks it, and where.**

![Two maps of Montgomery County. Left, EMS calls: dense clusters in Pottstown, Norristown, Lansdale and the south-eastern suburbs, with one large dot for a retirement community. Right, traffic calls: lines of dots that trace the expressways and main roads.](images/map.png)

The [notebook](emergency_calls.ipynb) analyses the public feed of ambulance (EMS), fire and traffic dispatches of Montgomery County, north-west of Philadelphia, from December 2015 to July 2020. It checks what the data can be trusted for, then follows the calls through the hours of the week, exceptional days, seasons, the spring of 2020 and the map.

## In short

- **EMS follows the waking day, traffic the commute.** On weekdays EMS calls climb from 3.4 an hour at 04:00 to 12.4 at 10:00. Traffic calls peak at 08:00 (10.1 an hour) and higher at 17:00 (13.9); on Fridays the evening rush starts earlier.
- **Weather makes the busiest days.** The nor'easter of 2 March 2018 brought 2,156 calls, 5.5 times a typical day. The five biggest events were all storms.
- **The clock change moves crashes into the dark.** In the four weeks after the clocks go back in November, crash calls in the evening rush rise by 20% and in the morning rush fall by 15%, while the daily total hardly changes.
- **The spring of 2020 halved the traffic.** In the six weeks after the stay-at-home order, traffic calls fell by 57% against the same weeks of 2016-2019, EMS calls by 13%.
- **Per resident, EMS calls are 4.4 times as frequent in Pottstown as in New Hanover**, among the 32 municipalities with at least 10,000 residents.

## 1. The rhythm of the week

![Three heatmaps of calls per hour by weekday and hour. EMS: high from 09:00 to 17:00 every day. Traffic: two weekday peaks, at 08:00 and 17:00, the Friday one starting earlier, and a flat midday hump at weekends. Fire: a daytime plateau.](images/rhythm.png)

Each cell is the average number of calls in that hour of that weekday, 2016 to 2019.

- **EMS** calls follow the waking day: from 3.4 an hour at 04:00 to 12.4 an hour at 10:00 on weekdays, and close to that until late afternoon. Weekends are quieter in the morning and busier around midnight (5.8 calls at 00:00 against 4.5 on weekdays).
- **Traffic** calls follow the commute: 10.1 an hour at 08:00 and 13.9 at 17:00 on weekdays. On Friday at 15:00 there are already 14.0, against 11.7 from Monday to Thursday. At weekends there is no rush hour, only a midday hump that peaks at 7.8.
- **Fire** calls, two in five of them automatic fire alarms, form a daytime plateau of about 4 an hour.

## 2. Storms make the busiest days

![Daily calls from December 2015 to July 2020 around a typical level of about 400; five spikes marked: the blizzard of January 2016, two nor'easters in March 2018, the snowstorm of November 2018 and the derecho of June 2020; a dip after the stay-at-home order of March 2020.](images/timeline.png)

Each day is compared with a typical day around it, the median of the 29 days centred on it, so that a storm does not raise its own baseline. In the whole period, 6 days had more than twice the usual number of calls. The strongest day of each of the five biggest events:

| Day | Event | Calls | Typical day | Ratio | Most frequent types |
|:---|:---|---:|---:|---:|:---|
| Fri 2 Mar 2018 | [Nor'easter (wind)](https://www.puc.pa.gov/press-release/2019/puc-issues-report-on-electric-outages-related-to-2018-winter-storms-riley-and-quinn) | 2,156 | 394 | 5.5 | road obstruction (643), vehicle accident (515), electrical fire outside (237) |
| Wed 3 Jun 2020 | [Derecho (thunderstorm winds)](https://www.weather.gov/phi/eventreview20200603) | 1,368 | 329 | 4.2 | road obstruction (477), electrical fire outside (206), vehicle accident (144) |
| Thu 15 Nov 2018 | [Early-season snowstorm](https://www.inquirer.com/philly/news/weather/philadelphia-snow-record-november-rare-1953-20181116.html) | 1,619 | 422 | 3.8 | disabled vehicle (801), vehicle accident (475), hazardous road conditions (41) |
| Wed 7 Mar 2018 | [Second nor'easter (snow)](https://www.puc.pa.gov/press-release/2019/puc-issues-report-on-electric-outages-related-to-2018-winter-storms-riley-and-quinn) | 913 | 392 | 2.3 | disabled vehicle (278), vehicle accident (181), road obstruction (117) |
| Sat 23 Jan 2016 | [Blizzard](https://www.weather.gov/media/phi/reports/01232016.pdf) | 871 | 409 | 2.1 | disabled vehicle (465), fire special service (102), vehicle accident (46) |

The days are found from the calls alone; the names come from weather reports. The calls tell the two kinds of storm apart: wind brings fallen trees on roads and burning wires, snow brings stranded and crashed cars. On 15 November 2018 the day turned within an hour: calls went from 35 in the 11:00 hour to 217 in the 12:00 hour.

## 3. Seasons, years and the clock change

![Average calls per day by month, 2016-2019. EMS is flat at 190 to 197; traffic varies from 125 in April to 156 in November; fire from 55 to 63.](images/seasons.png)

EMS calls hardly have seasons: the busiest month (October, 197 a day) has 4% more calls than the quietest (April, 190). Traffic calls swing by 25%, from 125 a day in April to 156 in November, and the years differ most in the months of the 2018 storms. Fire calls peak in July, 15% above April.

| Year | EMS | Traffic | Fire | Residents | EMS calls per 1,000 residents |
|---:|---:|---:|---:|---:|---:|
| 2016 | 68,472 | 49,585 | 21,233 | 819,791 | 83.5 |
| 2017 | 69,457 | 47,843 | 20,203 | 824,303 | 84.3 |
| 2018 | 70,960 | 54,668 | 22,716 | 826,924 | 85.8 |
| 2019 | 73,178 | 50,766 | 21,887 | 830,915 | 88.1 |

From 2016 to 2019, EMS calls grew by 7%, faster than the population (1%). Four years are too few to call that a trend with confidence.

![Weekday crash calls by hour, four weeks before and after the November clock change: after it, the 17:00 peak is much higher and the morning peak lower.](images/clock-change.png)

Why are October and November the busiest months for traffic? When the clocks go back on the first Sunday of November, the evening rush hour moves into the dark. Comparing weekday crash calls in the four weeks before and after the change (2016-2019 pooled, storm days left out), crashes between 16:00 and 19:00 rise by 20%, those between 06:00 and 09:00 fall by 15%, and the daily total falls by just 1%. The clock moves crashes rather than adding them. The morning fell in all four years, the evening rose in three of the four. With windows of two to four weeks the evening rise ranges from 14% to 22%; the weeks after the change are also later in autumn, so darkness is the likely, not a proven, cause.

## 4. The spring of 2020

![Weekly calls in 2020 as a percentage of the same week in 2016-2019. After the stay-at-home order of 23 March, traffic calls fall far below normal, EMS and fire calls less. A spike in June marks the derecho.](images/lockdown.png)

Each week of 2020 is compared with the median of the same week in 2016-2019. In the six weeks after Pennsylvania's stay-at-home order for the county (23 March to 3 May 2020), traffic calls fell by 57%, EMS calls by 13% and fire calls by 14%. In the quietest week traffic was at 33% of normal. By late July it was back at 80%, EMS at 93%.

## 5. Where, per resident

The map at the top shows every point the feed geocodes calls to. EMS calls cluster in the boroughs and the dense south-eastern suburbs. Traffic calls draw the road network itself: 11% of them are on six expressways (the Schuylkill Expressway, the Turnpike and its Northeast Extension, the Blue Route, US 422 and the 309 Expressway).

![Map of EMS calls per 1,000 residents a year by municipality: darkest in Pottstown (165), Norristown (155) and East Norriton (130), lightest in New Hanover (37).](images/per-resident.png)

Divided by population, the picture changes. The county averages 85 EMS calls per 1,000 residents a year. Among the 32 municipalities with at least 10,000 residents, the rate runs from 37 in New Hanover to 165 in Pottstown, followed by Norristown (155) and East Norriton (130). Rates per resident also show where people in need of care live together: the busiest address in the county, the entrance of a large retirement community in Lower Providence, had 7,111 EMS calls, most of them medical-alert alarms (2,073) and falls (1,427). Smaller boroughs are left out of the ranking because one busy address moves their rate a lot: Telford, with 2,667 residents, would top it at 206.

## What the data can be trusted for

| Step | Records |
|:---|---:|
| Records in the file | 663,522 |
| Exact duplicates removed | 240 |
| Calls in neighbouring counties (mutual aid) removed | 13,532 |
| Records without a municipality removed | 293 |
| **Analysed** | **649,457** |

- **A record is a dispatch, not an emergency.** A crash can be logged as a Traffic, an EMS and a Fire call. Grouping records at the same address less than 15 minutes apart gives 604,172 incidents: 45,285 records (7%) are a further unit sent to the same emergency, and 10% of crashes appear in more than one category.
- **The feed has gaps.** It falls silent for more than two hours 10 times, the longest for 13.1 hours on 1 May 2016. The quietest days in the data are these outages, not quiet days.
- **Coordinates are approximate.** They are snapped to intersections and expressway reference points: 25 points hold 10% of the mappable records. 10,517 records lie outside the county, and 1,172 sit at a fallback point the feed uses for addresses it cannot place, almost all from the borough of Hatfield. The maps leave both out; 94% of the remaining points lie in the municipality the record names.

## Method

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 260, "minNodeWidth": 50, "rankSpacing": 30, "nodeSpacing": 30, "diagramPadding": 10}}}%%
flowchart LR
    A["Kaggle: 911.csv<br/>663,522 records"] --> B["Clean<br/>duplicates, other counties,<br/>no municipality"]
    B --> C["649,457 dispatches"]
    C --> D["When<br/>calls per hour of each weekday,<br/>per day of each month"]
    C --> E["Exceptional days<br/>each day against the median<br/>of the 29 days around it"]
    C --> F["Clock change and 2020<br/>against the same weeks<br/>of 2016-2019"]
    G["Census Bureau<br/>boundaries, population"] --> H["Where<br/>points in the county,<br/>calls per resident"]
    C --> H
    D & E & F & H ~~~ pad["...................."]:::pad
    classDef pad fill:none,stroke:none,color:transparent
```

- **Rates, not counts.** Every comparison divides by the number of hours, weekdays or days it covers, so that a period with more Mondays or a longer month does not look busier.
- **Complete periods.** Patterns by hour, weekday and month use the full years 2016-2019; day-by-day analyses use every complete day.
- **Robust baselines.** Typical days and usual weeks are medians, so that a storm does not set its own baseline.
- **No randomness.** The analysis has no random step and gives the same numbers on every run. Each input file is checked against a SHA-256 hash.

## Limits

- The feed covers EMS, fire and traffic dispatches only: no crime reports or other police work, and nothing about the outcome of a call.
- Per resident is not per person at risk. Commuters, shoppers and patients call where they are, so hospitals, care homes and shopping centres raise the rate of the municipality they are in.
- The weather is named from reports, not measured; the clock-change comparison rests on four autumns.
- The data end on 29 July 2020, with the last version of the dataset.

## Data

- **911 calls:** [Emergency - 911 Calls](https://www.kaggle.com/datasets/mchirico/montcoalert) by Mike Chirico on Kaggle, version 32 (29 July 2020), with the acknowledgement "Data provided by montcoalert.org". Licence as stated on Kaggle: "Database: Open Database, Contents: Database Contents", i.e. the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/) for the database and the [Database Contents License (DbCL) 1.0](https://opendatacommons.org/licenses/dbcl/1-0/) for its contents. The charts and numbers here contain information from Emergency - 911 Calls, which is made available under the ODbL.
- **Municipal boundaries:** U.S. Census Bureau, [2024 Cartographic Boundary Files](https://www2.census.gov/geo/tiger/GENZ2024/shp/), county subdivisions of Pennsylvania, 1:500,000.
- **Population:** U.S. Census Bureau, [Vintage 2019 Population Estimates](https://www2.census.gov/programs-surveys/popest/datasets/2010-2019/cities/totals/), subcounty totals for Pennsylvania. The Census Bureau publishes its data as [open data](https://www.census.gov/about/policies/open-gov/open-data.html), free for use and re-use.

None of the data is stored in this repository. The notebook downloads each file from its source on the first run, checks it against a SHA-256 hash and caches it in `data/`, which git ignores.

## Run it

You need [uv](https://docs.astral.sh/uv/).

```bash
make setup        # install the locked dependencies
make notebook     # download the data (28 MB, once), run the notebook, rewrite the charts: about 15 seconds
make ci           # lint (the notebook included), types and tests
```

Every chart and number in this README is written by the notebook, so it always matches the code and the data. A test checks the numbers quoted here against [`results/summary.json`](results/summary.json).

## Project structure

```
emergency_calls.ipynb       the analysis
src/calls911/data.py        download with a SHA-256 check, reading the feed
src/calls911/quality.py     cleaning, gaps in the feed, records of one incident
src/calls911/patterns.py    rates by hour and month, exceptional days, comparisons with other years
src/calls911/geo.py         municipal boundaries, points in polygons, population
tests/                      tests of the helpers, and of the numbers quoted in this README
results/summary.json        every number quoted in this README, written by the notebook
images/                     the charts, written by the notebook
data/                       the downloaded data (not in git)
```

## License

The code is available under the MIT licence, see [`LICENSE`](LICENSE). The licence does not cover the data: the notebook downloads it from its sources, and it keeps its own terms, listed under [Data](#data).
