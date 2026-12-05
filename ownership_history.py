"""Keep one validated snapshot per reporting month for ownership comparisons."""


def remember(history, day, positions):
    if not day or not positions:
        return
    month = day[:7]
    previous = next((date for date in history if date.startswith(month)), None)
    if previous and previous > day:
        return
    if previous and previous != day:
        del history[previous]
    history[day] = positions
    for old in sorted(history)[:-14]:
        del history[old]


def remember_shareholders(payload, destination=None):
    history = (destination if destination is not None else payload).setdefault("ownershipHistory", {})
    for source in ("own5", "own1"):
        dates = payload.get("sources", {}).get(source, {}).get("period", "").split(" / ")
        if len(dates) != 2:
            continue
        series = history.setdefault(source, {})
        rows = payload.get(source, [])
        for day, pct_index, shares_index in ((dates[0], 5, 8), (dates[1], 4, 7)):
            positions = [
                [*row[:4], row[pct_index], row[shares_index]] for row in rows
                if any(value is not None and value > 0 for value in (row[pct_index], row[shares_index]))
            ]
            remember(series, day, positions)


def remember_types(summary, destination=None):
    history = (destination if destination is not None else summary).setdefault("typeHistory", {})
    remember(history, summary.get("previousTypePeriod"), summary.get("previousTypes"))
    remember(history, summary.get("period"), {
        code: row["types"] for code, row in summary.get("stocks", {}).items() if "types" in row
    })


def remember_classification(details, destination=None):
    if len(details.get("periods", ())) != 2:
        return
    history = (destination if destination is not None else details).setdefault("investorHistory", {})
    for index, day in enumerate(details["periods"], 2):
        positions = {
            code: [[*row[:2], row[index]] for row in rows if row[index]]
            for code, rows in details.get("investor", {}).items()
        }
        remember(history, day, {code: rows for code, rows in positions.items() if rows})
