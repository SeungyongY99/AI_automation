"""Generate a reproducible mock T1 timing table using integer nanoseconds."""

from pathlib import Path

OUTPUT_PATH = Path(__file__).resolve().parents[1] / "data/input/T1_Measurement.html"
NS_PER_MS = 1_000_000
NS_PER_US = 1_000

# Nominal times in microseconds, keyed by task period in milliseconds.
REFERENCES_US = {
    1: {"Period": 1000, "Execution Time": 200, "Response Time": 400},
    5: {"Period": 5000, "Execution Time": 800, "Response Time": 1500},
    10: {"Period": 10000, "Execution Time": 1500, "Response Time": 3000},
}

# Percentages of each reference in HTML column order (Min, Max, Average).
PROFILES = {
    "a": (94, 108, 101),  # Within tolerance
    "b": (80, 120, 100),  # Both inclusive limits
    "c": (75, 130, 103),  # Outliers at both ends
}


def format_time(total_ns: int) -> str:
    """Keep the last four digits in ns to exercise values such as 4000ns."""
    milliseconds, remainder_ns = divmod(total_ns, NS_PER_MS)
    tens_of_us, nanoseconds = divmod(remainder_ns, 10 * NS_PER_US)
    return f"{milliseconds}ms {tens_of_us * 10}us {nanoseconds}ns"


def generate_rows():
    for period_ms, references in REFERENCES_US.items():
        for suffix, profile in PROFILES.items():
            task = f"Task_{period_ms}ms_{suffix}"
            for metric, reference_us in references.items():
                minimum, maximum, average = profile
                if suffix == "c":
                    # Also exercise averages below and above tolerance.
                    average = {"Period": 78, "Execution Time": 125, "Response Time": 103}[metric]
                reference_ns = reference_us * NS_PER_US
                values = [
                    format_time(reference_ns * percent // 100)
                    for percent in (minimum, maximum, average)
                ]
                yield task, metric, *values


def build_html() -> str:
    rows = []
    previous_task = previous_period = None
    for row in generate_rows():
        task = row[0]
        period = task.split("_", 2)[1]
        classes = [f"period-{period}"]
        if previous_period is not None and period != previous_period:
            classes.append("period-start")
        elif previous_task is not None and task != previous_task:
            classes.append("task-start")
        cells = "".join(f"<td>{value}</td>" for value in row)
        rows.append(f'        <tr class="{" ".join(classes)}">{cells}</tr>')
        previous_task, previous_period = task, period
    body = "\n".join(rows)
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>T1 Timing | Mock Data</title>
  <style>
    body {{ max-width: 1050px; margin: 3rem auto; padding: 0 1rem;
            font: 16px/1.5 system-ui, sans-serif; color: #183348; }}
    p {{ color: #526478; }}
    strong {{ color: #006c65; }}
    main {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; white-space: nowrap; }}
    th, td {{ padding: .65rem 1rem; text-align: left; border: 1px solid #b7c7d4; }}
    th {{ background: #183348; color: white; }}
    th:nth-child(n+3), td:nth-child(n+3) {{ text-align: center; font-variant-numeric: tabular-nums; }}
    .period-1ms {{ background: #eaf4ff; }}
    .period-5ms {{ background: #e8f8ee; }}
    .period-10ms {{ background: #f3edff; }}
    .task-start td {{ border-top: 2px solid #849aaf; }}
    .period-start td {{ border-top: 4px solid #405b74; }}
    tbody tr:hover td {{ background: rgba(24, 51, 72, .06); }}
  </style>
</head>
<body>
  <h1>T1 Timing Measurement</h1>
  <p><strong>Mock Data</strong> · 테스트용 가상 데이터입니다. 실제 ECU 측정값이 아닙니다.</p>
  <main>
    <table>
      <thead>
        <tr><th>Task Name</th><th>Metric</th><th>Min</th><th>Max</th><th>Average</th></tr>
      </thead>
      <tbody>
{body}
      </tbody>
    </table>
  </main>
</body>
</html>
"""


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(build_html(), encoding="utf-8")
    print(f"Generated {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
