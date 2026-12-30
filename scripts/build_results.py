"""Summarize selected questions from the joined CADORS archive."""
from datetime import date
from html import escape
from urllib.parse import urlencode
from xml.etree import ElementTree as ET

BASE = "https://coolcode.ca/strangeskies/records/"
UNUSUAL = "Weather balloon, meteor, rocket, CIRVIS/UFO"
LASER = "Laser interference"


def has_event(row, event):
    labels = row[17] + row[18] + row[20]
    return any(label[0] == event for label in labels) or any(
        label[0] == event for aircraft in row[19] for label in aircraft[9]
    )


def highlights(data, latest):
    # Exclude the newest occurrence year, which is generally still in progress.
    years = [y for y in data if y.isdecimal() and y < latest[:4] and data[y]]
    if not years:
        return ""
    year = max(years)
    cards = []
    for event, title, note in (
        ("Incursion - runway - animal", "Animals on runways", "An incursion can occur without a collision."),
        (UNUSUAL, "What was in the sky?", "The same label covers balloons, meteors, rockets and CIRVIS/UFO reports."),
        ("Bird strike", "Bird strikes", "A report can qualify even when nobody saw the impact."),
        ("Weather - lightning", "Lightning", "The weather label alone does not tell us whether an aircraft was damaged."),
    ):
        count = sum(has_event(row, event) for row in data[year])
        if not count:
            continue
        query = escape(urlencode(dict(year=year, event=event)))
        noun = "report" if count == 1 else "reports"
        cards.append(f'<a href="#{query}"><strong>{title} →</strong>{count:,} {noun}. {note}</a>')
    if not cards:
        return ""
    return (f'<section class="highlights" id="highlights"><h2>What turned up in {year}?</h2>'
            '<p>Open the matching CADORS reports. Each count includes all locations and counts a report once '
            'per label. Labels can overlap and preliminary reports can change.</p>'
            f'<div class="highlight-grid">{"".join(cards)}</div></section>')


def write_page(directory, path, heading, description, body):
    target = directory / path
    target.mkdir(exist_ok=True)
    root = "../../" if path else "../"
    canonical = BASE + path
    (target / "index.html").write_text(f"""<!doctype html>
<html lang="en-CA">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(heading)} · CoolCode</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" href="{root}sky.svg">
  <link rel="stylesheet" href="{root}style.css">
<script defer src="/assets/tool-finder.js" referrerpolicy="no-referrer"></script>
</head>
<body class="occurrence-guide">
  <header class="mast"><div class="wrap mast-inner"><a class="brand" href="https://coolcode.ca/">CoolCode</a><a class="nav-link" href="{root}">Strange Skies Canada</a></div></header>
  <main id="main">
    <div class="hero"><div class="wrap guide-intro"><h1>{escape(heading)}</h1><p class="intro">{escape(description)}</p></div></div>
    <div class="wrap workspace">{body}<p><a href="{root}wildlife-strikes/">Try the wildlife strike reporting rule</a></p></div>
  </main>
</body>
</html>
""", encoding="utf-8")
    return canonical


def report(data, years, manifest, matches, filters, scope, related):
    by_year = {year: [row for row in data[year] if matches(row)] for year in years}
    if not any(by_year.values()):
        return None
    latest = years[0]
    headline_year = next((year for year in years[1:] if by_year[year]), latest)
    head_count = len(by_year[headline_year])
    totals = []
    for year in years:
        query = urlencode(dict(year=year, **filters))
        label = f"{year} (latest year in snapshot)" if year == latest else year
        totals.append(
            f'<tr><th scope="row">{label}</th><td>{len(by_year[year]):,}</td>'
            f'<td><a href="../../#{escape(query)}">Search {year} in CADORS explorer</a></td></tr>'
        )
    recent = [row for year in years for row in by_year[year]][:8]
    samples = []
    for row in recent:
        number, when, place, _, airfield_name, region, _, kind = row[:8]
        report_url = urlencode({"q": number, "year": when[:4], "report": number})
        samples.append(
            f'<tr><th scope="row"><a href="../../#{escape(report_url)}">{escape(number)}</a></th>'
            f'<td>{escape(when)}</td><td>{escape(place or airfield_name or region or "Unspecified")}</td><td>{escape(kind or "Unspecified")}</td></tr>'
        )

    source_date = manifest["sourceUpdated"]
    edition = f' Transport Canada’s occurrence file was last modified on <time datetime="{escape(source_date)}">{escape(source_date[:10])}</time>.' if source_date else ""
    search = urlencode(dict(year="", **filters))
    return f"""
    <section class="report" aria-labelledby="totals">
      <h2 id="totals">Reported occurrences by year</h2>
      <p><strong>{head_count:,} matching {"report" if head_count == 1 else "reports"} in {headline_year}</strong>. {scope}</p>
      <p>Through <time datetime="{escape(manifest["latest"])}">{escape(manifest["latest"])}</time>. Preliminary counts can change. The newest year may be incomplete.</p>
      <details><summary>Archive dates</summary><p>Latest occurrence across all reports: {escape(manifest["latest"])}.{edition}</p></details>
      <div class="report-table" tabindex="0" role="region" aria-labelledby="totals"><table>
        <thead><tr><th scope="col">Occurrence year</th><th scope="col">Reports</th><th scope="col">Explore</th></tr></thead>
        <tbody>{"".join(totals)}</tbody>
      </table></div>
      <p><a href="../../#{escape(search)}">Run the related search across all years</a> · <a href="../">See more occurrence summaries</a></p>
    </section>
    <section class="report" aria-labelledby="samples">
      <h2 id="samples">Recent matching report numbers</h2>
      <div class="report-table" tabindex="0" role="region" aria-labelledby="samples"><table>
        <thead><tr><th scope="col">CADORS number</th><th scope="col">Occurrence date</th><th scope="col">Reported location</th><th scope="col">Report type</th></tr></thead>
        <tbody>{"".join(samples)}</tbody>
      </table></div>
      <p>Look up a report number in <a href="{escape(manifest["query"])}">Transport Canada’s CADORS query</a> for its narrative, where available. The public CSVs supply structured fields and omit the narratives.</p>
    </section>
    <section class="report"><h2>Follow the source</h2>
      <p>Counts use distinct CADORS numbers and describe reporting activity. Comparing safety or risk requires other evidence, including the amount and type of flying. <a href="../../occurrences.html">Find TSB occurrence datasets and investigations</a> for separate official records.</p>
      <p>{related}</p>
      <p>Source data from <a href="{escape(manifest["source"])}">Transport Canada’s CADORS archive</a>, under the <a href="{escape(manifest["licence"])}">Open Government Licence – Canada</a>.</p>
    </section>"""


def wildlife(output, data, years, manifest):
    path = output / "wildlife-strikes/index.html"
    counts = [(year, sum(has_event(row, "Bird strike") for row in data[year])) for year in years]
    maximum = max([1] + [n for _, n in counts])
    bars = ''.join(
        f'<a href="../#year={year}&amp;event=Bird+strike">{year}<i aria-hidden="true" '
        f'style="width:{100*n/maximum:.2f}%"></i><strong>{n:,}</strong></a>'
        for year, n in counts)
    chart = (f'<p>Latest occurrence anywhere in this archive · {escape(manifest["latest"])}</p>'
             f'<div class="series">{bars}</div>')
    html = path.read_text(encoding="utf-8").replace("<!-- annual -->",chart)
    if date.today() >= date(2027,12,6):
        print("::warning::Review wildlife strike regulations and reporting guidance")
        html = html.replace("Rules reviewed", "Review due. Confirm the current rule with Transport Canada. Rules reviewed")
    path.write_text(html,encoding="utf-8")
    return "https://coolcode.ca/strangeskies/wildlife-strikes/"


def build_results(output, data, manifest):
    directory = output / "records"
    years = sorted((year for year in data if year.isdecimal()), reverse=True)[:8]
    cases = [
        (
            "unusual-observations/", "CADORS balloon, meteor and UFO reports in Canada",
            "See annual counts and recent records in Transport Canada’s combined balloon, meteor, rocket and CIRVIS/UFO category.",
            lambda row: row[6] == "Canada" and has_event(row, UNUSUAL),
            {"event": UNUSUAL},
            "This count uses the source country field and the single combined category. Use each report’s narrative to see what was described and whether an explanation was recorded. The related explorer search also shows reports outside Canada.",
            '<a href="/oldnews-oddities/topics/mystery-airship-reports/">Read historical mystery airship coverage</a>',
        ),
        (
            "iqaluit-airport/", "Iqaluit Airport CADORS reports by year",
            "Find Transport Canada aviation reports listing Iqaluit Airport (CYFB), with annual counts and recent CADORS identifiers.",
            lambda row: row[3] == "CYFB",
            {"q": "CYFB"},
            "The table uses the exact aerodrome code CYFB. The broader explorer search can also find that code in other location fields.",
            '<a href="/occurrenceatlas/">Compare Canadian transport occurrence datasets</a>',
        ),
        (
            "halifax-stanfield-airport/", "Halifax Stanfield Airport aviation occurrence reports by year",
            "Browse annual CADORS totals for Halifax Stanfield (CYHZ), recent report numbers and the passenger history for the same airport.",
            lambda row: row[3] == "CYHZ",
            {"q": "CYHZ"},
            "The tally uses only reports with CYHZ in the aerodrome field. Halifax-area reports without that identifier are outside this count.",
            '<a href="/terminalpulse/results/halifax-airport-passenger-traffic/">Halifax Stanfield passenger traffic history</a> · '
            '<a href="/occurrenceatlas/records/a15h0002/">Read the TSB investigation of Air Canada Flight 624 at Halifax Stanfield</a>',
        ),
        (
            "vancouver-airport-laser-reports/", "Vancouver Airport laser interference reports",
            "Read annual CADORS counts and report numbers for laser interference reports listing Vancouver International Airport (CYVR).",
            lambda row: row[3] == "CYVR" and has_event(row, LASER),
            {"q": "CYVR", "event": LASER},
            "The tally requires both the CYVR aerodrome code and the Laser interference event label. Reports under a wider airspace label without CYVR in the aerodrome field fall outside this tally.",
            '<a href="/terminalpulse/results/vancouver-airport-passenger-traffic/">Vancouver International passenger traffic history</a> · '
            '<a href="/occurrenceatlas/">Explore transportation safety occurrences</a>',
        ),
    ]
    pages = []
    for path, heading, description, predicate, filters, scope, related in cases:
        content = report(data, years, manifest, predicate, filters, scope, related)
        if content is not None:
            pages.append((path, heading, description, content))
    directory.mkdir()
    description = "Explore dated summaries of Transport Canada’s published civil aviation occurrence reports."
    links = "".join(f'<li><a href="{path}">{escape(heading)}</a><p>{escape(brief)}</p></li>' for path, heading, brief, _ in pages)
    urls = [write_page(directory, "", "Canadian aviation occurrence summaries", description,
                       f'<section class="report"><h2>Choose a report series</h2><ul>{links}</ul><p><a href="../">Search the CADORS archive</a> · <a href="../occurrences.html">Find TSB data by mode</a></p></section>')]
    urls.append(wildlife(output, data, years, manifest))
    urls.extend(write_page(directory, *page) for page in pages)
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for url in urls:
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = url
    ET.ElementTree(sitemap).write(output / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    return True
