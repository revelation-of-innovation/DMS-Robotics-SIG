"""Find upcoming Robotics SIG events on the DMS calendar and save them to events.json."""
import json
import re
import sys
import urllib.request
from datetime import date, datetime

CALENDAR = "https://calendar.dallasmakerspace.org"
MATCH = "robotics sig"  # the event title must contain this (any capitals)


def event_date(month_day, weekday, today):
    """The calendar omits the year, so pick the nearest one where the weekday fits."""
    options = []
    for year in (today.year - 1, today.year, today.year + 1):
        try:
            d = datetime.strptime(f"{month_day} {year}", "%b %d %Y").date()
        except ValueError:
            continue
        if d.strftime("%a") == weekday:
            options.append(d)
    return min(options, key=lambda d: abs((d - today).days))


def parse(page, today):
    panels = page.split("panel event-panel")[1:]
    if not panels:
        raise SystemExit("No events found at all: the calendar layout probably changed.")
    found = {}
    for panel in panels:
        title = re.search(r'class="panel-title">.*?</span>(.*?)</h4>', panel, re.S)
        if not title or MATCH not in " ".join(title.group(1).split()).lower():
            continue
        when = re.search(r"When</strong></td>\s*<td>\s*(\w{3}) (\w{3} \d+)", panel)
        link = re.search(r"href='(/events/view/\d+)'", panel)
        if when and link:
            d = event_date(when.group(2), when.group(1), today)
            found.setdefault(d.isoformat(), CALENDAR + link.group(1))
    return dict(sorted(found.items()))


if __name__ == "__main__":
    if len(sys.argv) > 1:  # test against a saved copy of the page
        with open(sys.argv[1], encoding="utf-8") as f:
            page = f.read()
    else:
        request = urllib.request.Request(CALENDAR, headers={"User-Agent": "event-link-updater"})
        page = urllib.request.urlopen(request, timeout=30).read().decode("utf-8")
    events = parse(page, date.today())
    with open("events.json", "w", encoding="utf-8") as f:
        json.dump(events, f, indent=2)
        f.write("\n")
    print(events)
