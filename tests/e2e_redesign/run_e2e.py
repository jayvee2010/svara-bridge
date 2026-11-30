"""Requirement-driven opaque-box E2E test runner for the SvaraBridge Frontend Redesign."""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from playwright.sync_api import sync_playwright

from helpers import DEFAULT_ORIGIN, REGISTRY, TestContext, launch_chromium

# Import tier modules to populate REGISTRY (intentionally not named test_*.py)
import tier1_features  # noqa: F401,E402
import tier2_boundaries  # noqa: F401,E402
import tier3_pairwise  # noqa: F401,E402
import tier4_scenarios  # noqa: F401,E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="SvaraBridge Redesign Opaque-Box E2E Suite")
    parser.add_argument(
        "--tier",
        choices=("1", "2", "3", "4", "all"),
        default="all",
        help="Run a specific tier (1..4) or all tiers (default: all).",
    )
    parser.add_argument(
        "--collect",
        action="store_true",
        help="List discovered test cases per tier and exit 0 without launching a browser.",
    )
    parser.add_argument(
        "--origin",
        default=DEFAULT_ORIGIN,
        help=f"Base server URL (default: {DEFAULT_ORIGIN}).",
    )
    parser.add_argument(
        "--shots-dir",
        default=str(HERE / ".shots"),
        help="Directory for Tier 4 visual audit screenshots (default: tests/e2e_redesign/.shots).",
    )
    parser.add_argument(
        "--json-out",
        default=None,
        help="Optional path to write structured JSON results.",
    )
    parser.add_argument(
        "--filter",
        default="",
        help="Optional case-insensitive substring filter on test name or feature.",
    )
    parser.add_argument(
        "--fail-fast",
        action="store_true",
        help="Abort immediately after the first failing test.",
    )
    return parser.parse_args(argv)


def select_tests(tier_arg: str, filt: str) -> list:
    selected = []
    needle = filt.strip().lower()
    for tc in REGISTRY:
        if tier_arg != "all" and str(tc.tier) != tier_arg:
            continue
        if needle and needle not in tc.name.lower() and needle not in tc.feature.lower():
            continue
        selected.append(tc)
    return selected


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    cases = select_tests(args.tier, args.filter)

    if args.collect:
        by_tier: dict[int, int] = {}
        for tc in cases:
            by_tier[tc.tier] = by_tier.get(tc.tier, 0) + 1
            print(f"[T{tc.tier}][{tc.feature}] {tc.name}")
        print("---")
        for t in sorted(by_tier):
            print(f"Tier {t}: {by_tier[t]} tests")
        print(f"Total collected: {len(cases)} tests")
        return 0

    if not cases:
        print("No tests matched the given filters.")
        return 1

    repo_root = HERE.parent.parent
    shots_dir = Path(args.shots_dir).resolve()
    origin = args.origin.rstrip("/")

    results: list[dict[str, object]] = []
    passed = 0
    failed = 0
    suite_start = time.monotonic()

    with sync_playwright() as playwright:
        browser = launch_chromium(playwright)
        ctx = TestContext(
            origin=origin,
            repo_root=repo_root,
            shots_dir=shots_dir,
            browser=browser,
        )
        try:
            for tc in cases:
                t0 = time.monotonic()
                label = f"[T{tc.tier}][{tc.feature}] {tc.name}"
                try:
                    tc.fn(ctx)
                    dt = time.monotonic() - t0
                    passed += 1
                    print(f"[PASS] {label} ({dt:.2f}s)", flush=True)
                    results.append({
                        "tier": tc.tier,
                        "feature": tc.feature,
                        "name": tc.name,
                        "status": "PASS",
                        "duration_s": round(dt, 3),
                    })
                except AssertionError as exc:
                    dt = time.monotonic() - t0
                    failed += 1
                    msg = str(exc) or "AssertionError"
                    print(f"[FAIL] {label} ({dt:.2f}s)\n       Reason: {msg}", flush=True)
                    results.append({
                        "tier": tc.tier,
                        "feature": tc.feature,
                        "name": tc.name,
                        "status": "FAIL",
                        "duration_s": round(dt, 3),
                        "error": msg,
                    })
                    if args.fail_fast:
                        break
                except Exception as exc:
                    dt = time.monotonic() - t0
                    failed += 1
                    tb = traceback.format_exc(limit=3).strip()
                    msg = f"{type(exc).__name__}: {exc}"
                    print(f"[FAIL] {label} ({dt:.2f}s)\n       Exception: {msg}\n       {tb}", flush=True)
                    results.append({
                        "tier": tc.tier,
                        "feature": tc.feature,
                        "name": tc.name,
                        "status": "FAIL",
                        "duration_s": round(dt, 3),
                        "error": msg,
                    })
                    if args.fail_fast:
                        break
        finally:
            browser.close()

    total_dt = time.monotonic() - suite_start
    print("=" * 72)
    print(f"Summary: {passed} passed, {failed} failed, {passed + failed} executed in {total_dt:.2f}s")

    if args.json_out:
        out_path = Path(args.json_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(
                {
                    "origin": origin,
                    "passed": passed,
                    "failed": failed,
                    "total": passed + failed,
                    "duration_s": round(total_dt, 3),
                    "results": results,
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
