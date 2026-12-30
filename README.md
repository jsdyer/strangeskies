# Strange Skies Canada

<!-- coolcode:guide -->
Move a marker across the 200-foot wildlife reporting boundary, add a witness or an alternative cause and open annual bird strike reports. Choose All years and expand Matching reports by occurrence year. Select a bar to read the reports behind it. Only matching years appear. Reporting and coverage can change between years. Search a CADORS number or select a year and event category, then copy the report number into Transport Canada’s original query. The bulk files omit narratives, and the combined balloon, meteor, rocket and CIRVIS/UFO category does not establish an explanation. Use the transport occurrence guide to find separate TSB aviation, marine, rail and pipeline records and their field definitions.

Open a report at one of eight matched Canadian airports and expand its passenger traffic entry to see boardings and arrivals for the occurrence year. The tool matches the aerodrome identifier and leaves missing years blank. Halifax Stanfield and Vancouver also have saved summaries.
When you switch places or years, watch the progress count. The new list appears after all selected years have been checked.
<!-- /coolcode:guide -->

An independent CoolCode.ca explorer for Transport Canada civil aviation occurrence reports. The landing page shows the snapshot total and latest occurrence date before the search index loads. The official CADORS query is beside the archive search for visitors looking for a narrative.

- Enter a complete CADORS number such as `2005O0014` to select the occurrence year automatically. The snapshot records exceptions where the number and occurrence years differ. Spaces and hyphens are optional. Other filters remain active. Use **Link to these search filters** to share the filters and current result page or **Copy report link** for an individual occurrence.
- New searches clear old report cards, counts, page links and charts immediately. A progress message identifies the active search until its result is complete. A failed download is reported separately from zero matches. Later responses from superseded searches are ignored.
- For repeated pages of the same search, the worker keeps the latest counts by year and skips downloading year files outside that result page. Changing filters rebuilds the counts.
- Search by CADORS number, date, airfield, location, event, aircraft or operator. The search checks English and French fields where the source supplies both.
- Filter by report type, year, province/territory/country, and occurrence or aircraft event. The initial view loads the latest year. Choose **All years** or a suggested search to explore the full history.
- Open a result for reported aircraft, categories, events, and casualty counts where supplied. Copy its number to look it up in Transport Canada's CADORS form, or copy an explorer deep link.

## What is in the archive

CADORS contains preliminary occurrence reports, which can be amended. The source category “Weather balloon, meteor, rocket, CIRVIS/UFO” combines several possible observations. Individual explanations belong in the source record where available. The bulk CSVs omit narratives, so the explorer links to the [official CADORS query](https://wwwapps.tc.gc.ca/Saf-Sec-Sur/2/CADORS-SCREAQ/q.aspx?lang=eng) for a report-number lookup and to the [official narrative search](https://wwwapps.tc.gc.ca/Saf-Sec-Sur/2/CADORS-SCREAQ/ws.aspx?lang=eng) for searches in narrative text.

The [Transport Canada Open Government dataset](https://open.canada.ca/data/en/dataset/a348c1d1-2392-4595-b5e2-c6a244a7e87f) lists these five source tables:

1. Occurrence Information
2. Occurrence Category
3. Occurrence Event Information
4. Aircraft Information
5. Aircraft Event Information

The builder joins exact CADORS numbers and associates aircraft events using the occurrence plus aircraft number. It retains unmatched aircraft events separately. The site shows the occurrence table's HTTP modification date, the latest event date in the snapshot and the build date as separate values. Publication can lag behind the actual events.

Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada).

## [What counts as a wildlife strike?](https://coolcode.ca/strangeskies/wildlife-strikes/)

The runway example uses Canadian Aviation Regulations 302.303 and Transport Canada AC 302-028, reviewed 6 December 2026. Check the two linked pages annually and after regulatory changes, then revise web/wildlife-strikes and tests together. A daily build regenerates the last eight available years from the same CADORS archive as search, counting a report once if any event or category is exactly Bird strike. Neither witnesses nor other causes are inferred from archive rows. The ft, witness, damage and other URL settings describe a fictional case.

## Published occurrence summaries

The Pages build renders [annual Canadian aviation occurrence summaries](https://coolcode.ca/strangeskies/records/) from the latest joined archive. It publishes only series with matching reports and lists their canonical URLs in the project sitemap. Edit the search definitions in `scripts/build_results.py`. The pages explain the scope of each tally and link back to CADORS searches, the exact report numbers and the original Transport Canada data.

The airport panel matches the source aerodrome code against eight explicit ICAO/IATA pairs. Opening the panel loads the Terminal Pulse annual airport series from Statistics Canada table 23-10-0253-01. It never infers an airport by place name, uses monthly screening as a substitute, or treats passenger totals as a safety denominator.

## Explore other transport modes

[Find Canadian transport occurrence records](https://coolcode.ca/strangeskies/occurrences.html) points directly to the TSB’s four Open Government catalogue records, their occurrence CSVs and English field dictionaries. It includes a rail investigation example. The daily CoolCode build collects CADORS aviation files only. The TSB publishes its own monthly datasets. Update the guide by checking the resource URLs and coverage in each federal catalogue entry, updating the review date in `web/occurrences.html`, exercising the guide links and pushing the change to main.

## Build and serve

Use Python 3.10 or later. The build uses the standard library and downloads the five official CSVs. Expect roughly 260 MB of downloads before compression.

```sh
python3 scripts/build.py
python3 -m http.server 8080 --directory dist
```

For an offline rebuild, put the official files in a directory under their names with the `CADORS_` prefix removed, and pass `--inputs /path/to/downloads`. HTTP source modification dates are unavailable in this mode. To place the build elsewhere, pass `--output /path/to/output`.

The GitHub Actions workflow builds and publishes the static `dist/` folder to GitHub Pages, with daily refreshes and a manual run option in **Actions**. The release build compares the newest occurrence date with the deployed edition at `https://coolcode.ca/strangeskies/data/manifest.json`. It identifies itself as the CoolCode edition comparison client and requires a successful direct response. Failed comparisons stop publication. When an upstream export drops months of coverage, it rebuilds the interface and summaries from the whole previous edition, preserving its original source date. When this happens, a note above search shows the coverage of the shorter export. The manifest keeps the original `built` timestamp and records the attempted export under `comparison`, with its check time, number of reports, latest occurrence date and retention decision. To recover an earlier published edition, run the workflow manually with the successful Pages run ID while its artifact is retained. An incomplete download or incompatible source schema fails the build before publication. Only the browser-ready output is deployed. A browser worker searches gzip files split by occurrence year, and retains a small cache of requested years. The site needs a current browser and no installation or runtime backend.

## Regression checks

Pull requests that change code run logic tests and Chromium checks at this tool’s
Pages subpath, including a real control interaction and 320/390-pixel layouts.
Documentation-only pull requests skip this workflow. Publication waits for the
same checks. Test data stays in a separate job and is never packaged for Pages.

```sh
node --test tests/*.test.mjs
python3 tests/build_fixture.py
python3 -m pip install -r tests/browser-requirements.txt
python3 -m playwright install chromium
python3 tests/browser_smoke.py
```

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [pages.yml](.github/workflows/pages.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/strangeskies/actions) with the [published freshness data](https://coolcode.ca/strangeskies/data/manifest.json).
<!-- /schedule-reliability -->

### Quick search

Start with an airport, place, aircraft, event or report number. The year stays in view and a complete number selects its occurrence year. More filters lists any active region, type or event. Examples and sources lead to the suggested searches, highlights, wildlife rule and official queries. Open a report for the core facts, its share link and expandable fields and aircraft.
