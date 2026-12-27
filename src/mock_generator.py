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
    for row in generate_rows():
        cells = "".join(f"<td>{value}</td>" for value in row)
        rows.append(f"        <tr>{cells}</tr>")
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
    th, td {{ padding: .65rem 1rem; text-align: left; }}
    th {{ background: #183348; color: white; }}
    td:nth-child(n+3) {{ font-variant-numeric: tabular-nums; text-align: right; }}
    tbody tr:nth-child(6n+1), tbody tr:nth-child(6n+2),
    tbody tr:nth-child(6n+3) {{ background: #eff6fa; }}
    tbody tr:nth-child(3n+1) {{ border-top: 2px solid #cadbe6; }}
    tbody tr:hover {{ background: #d2f5ef; }}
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
