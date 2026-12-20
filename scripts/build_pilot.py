#!/usr/bin/env python3
"""CLI entrypoint to build the normalized SECOP II pilot Parquet tables."""

from __future__ import annotations

import argparse
import json
import os
import pathlib

from dealproof.storage import build_secop2_pilot

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = pathlib.Path("/media/prabath/E67819907819609B/uni/5th year/FYP/datasets")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build normalized SECOP II pilot cohort.")
    parser.add_argument("--limit", type=int, default=150, help="Max strong-screen agreements to include.")
    parser.add_argument(
        "--out-dir",
        type=pathlib.Path,
        default=REPO_ROOT / "data" / "processed" / "pilot",
        help="Output directory for pilot Parquet files.",
    )
    args = parser.parse_args()

    data_dir = pathlib.Path(os.environ.get("DEALPROOF_DATA_DIR", str(DEFAULT_DATA_DIR)))
    contracts_parquet = REPO_ROOT / "data" / "processed" / "secop2_recovered" / "recovered_contracts.parquet"
    modifications_parquet = REPO_ROOT / "data" / "processed" / "secop2_recovered" / "recovered_modifications.parquet"
    execution_csv = data_dir / "execution.csv"
    modifications_csv = data_dir / "modifications.csv"

    manifest = build_secop2_pilot(
        contracts_parquet=contracts_parquet,
        execution_csv=execution_csv,
        out_dir=args.out_dir,
        modifications_csv=modifications_csv if modifications_csv.exists() else None,
        modifications_parquet=modifications_parquet if modifications_parquet.exists() else None,
        limit=args.limit,
    )
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
