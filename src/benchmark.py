import argparse
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import numpy as np
import pandas as pd
import yaml

from analyze import derive_respondent_level, validate_survey

ROOT = Path(__file__).resolve().parents[1]


def project_path(value):
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def timestamp():
    return datetime.now(timezone.utc).isoformat(
        timespec="microseconds"
    )


def mac_hardware():
    def read_sysctl(key):
        try:
            return subprocess.check_output(
                ["sysctl", "-n", key],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
        except (OSError, subprocess.CalledProcessError):
            return None

    cpu = read_sysctl("machdep.cpu.brand_string")
    ram_bytes = read_sysctl("hw.memsize")

    return {
        "cpu_model": cpu or "not reported",
        "ram_gib": (
            round(int(ram_bytes) / (1024 ** 3), 2)
            if ram_bytes and ram_bytes.isdigit()
            else None
        ),
    }


def check_guardrails(report, cfg):
    """Verify item completeness against the research criterion (outside timing)."""
    share = report["rows_clean"] / report["rows_input"]
    threshold = cfg["observation"]["min_complete_share"]
    print(
        f"[INFO] Guardrail check: {report['rows_clean']}/{report['rows_input']} "
        f"rows complete ({100 * share:.1f}%, required >= {100 * threshold:.0f}%)."
    )
    return share >= threshold


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        default="configs/config.yaml",
    )
    args = parser.parse_args()

    with project_path(args.config).open(
        encoding="utf-8"
    ) as file:
        cfg = yaml.safe_load(file)

    settings = cfg.get("benchmark", {})
    warmup_runs = int(settings.get("warmup_runs", 10))
    measured_runs = int(settings.get("measured_runs", 100))
    seed = int(cfg["reproducibility"].get("random_seed", 42))

    if warmup_runs < 0 or measured_runs < 100:
        raise ValueError(
            "Use warmup_runs >= 0 and measured_runs >= 100."
        )

    np.random.seed(seed)

    input_path = project_path(
        settings.get("input_path", "data/sample/sample_data.csv")
    )
    output_path = project_path(
        settings.get("output_path", "data/raw/test_run.jsonl")
    )

    # Reading the CSV is outside the timed function.
    # Validation and the guardrail check are also outside the timed section.
    data, report = validate_survey(pd.read_csv(input_path), cfg)
    check_guardrails(report, cfg)

    records = []

    for run in range(warmup_runs + measured_runs):
        phase = "warmup" if run < warmup_runs else "measurement"
        started_at = timestamp()
        error = None
        result = None

        # Only the target function is timed.
        start = time.perf_counter_ns()

        try:
            result = derive_respondent_level(data, cfg)
        except Exception as exc:
            elapsed_ns = time.perf_counter_ns() - start
            error = {
                "type": type(exc).__name__,
                "message": str(exc),
            }
        else:
            elapsed_ns = time.perf_counter_ns() - start

        # Validation and logging preparation are outside timing.
        if error is None:
            if not isinstance(result, pd.DataFrame) or result.empty:
                error = {
                    "type": "InvalidOutput",
                    "message": "Expected a non-empty DataFrame.",
                }

        records.append({
            "run": run + 1,
            "phase": phase,
            "timestamp_utc": started_at,
            "duration_ms": elapsed_ns / 1_000_000,
            "success": error is None,
            "error": error,
            "input_rows": len(data),
            "output_rows": (
                len(result)
                if isinstance(result, pd.DataFrame)
                else None
            ),
        })

    measured = [
        record for record in records
        if record["phase"] == "measurement"
    ]
    successful_times = [
        record["duration_ms"]
        for record in measured
        if record["success"]
    ]
    failed_runs = sum(
        not record["success"] for record in measured
    )

    summary = {
        "measured_runs": measured_runs,
        "successful_runs": len(successful_times),
        "failed_runs": failed_runs,
        "error_rate": failed_runs / measured_runs,
        "latency_scope": "successful measured runs only",
        "mean_ms": None,
        "median_ms": None,
        "p95_ms": None,
        "p99_ms": None,
    }

    if successful_times:
        summary.update({
            "mean_ms": float(np.mean(successful_times)),
            "median_ms": float(np.median(successful_times)),
            "p95_ms": float(np.percentile(
                successful_times, 95, method="linear"
            )),
            "p99_ms": float(np.percentile(
                successful_times, 99, method="linear"
            )),
        })

    metadata = {
        "timestamp_utc": timestamp(),
        "target_function": "derive_respondent_level",
        "python": sys.version,
        "os": platform.platform(),
        **mac_hardware(),
        "logical_cpu_count": __import__("os").cpu_count(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "pyyaml": yaml.__version__,
        "input_path": str(input_path),
        "input_rows": len(data),
        "warmup_runs": warmup_runs,
        "measured_runs": measured_runs,
        "random_seed": seed,
        "config": cfg,
    }

    # All file writes happen after the timed runs.
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(
                record, ensure_ascii=False, allow_nan=False
            ) + "\n")

    metadata_path = output_path.with_name(
        output_path.stem + "_metadata.json"
    )
    summary_path = output_path.with_name(
        output_path.stem + "_summary.json"
    )

    for path, content in [
        (metadata_path, metadata),
        (summary_path, summary),
    ]:
        with path.open("w", encoding="utf-8") as file:
            json.dump(
                content, file, indent=2,
                ensure_ascii=False, allow_nan=False
            )

    print(json.dumps(summary, indent=2))
    print(f"Measurements saved to: {output_path}")

    if failed_runs:
        raise SystemExit(
            "Some measured runs failed. Check the JSONL log."
        )


if __name__ == "__main__":
    main()
