#!/usr/bin/env python3
"""Fetch one non-empty batch of SECOP II contracts (jbjy-vk9h) via SODA API,
extract the first contract ID, and query SECOP II execution (mfmm-jqmq) for it.
"""

from __future__ import annotations

import json
import sys

import requests

CONTRACTS_URL = "https://www.datos.gov.co/resource/jbjy-vk9h.json"
EXECUTION_URL = "https://www.datos.gov.co/resource/mfmm-jqmq.json"
TIMEOUT_SECONDS = 30


def main() -> int:
    # 1. Fetch a single, non-empty batch of contracts (non-PII columns only)
    contracts_params = {
        "$select": "id_contrato,proceso_de_compra,tipo_de_contrato,estado_contrato",
        "$where": "id_contrato IS NOT NULL",
        "$limit": 5,
    }
    contracts_resp = requests.get(
        CONTRACTS_URL, params=contracts_params, timeout=TIMEOUT_SECONDS
    )
    contracts_resp.raise_for_status()
    contracts_batch = contracts_resp.json()

    if not isinstance(contracts_batch, list) or not contracts_batch:
        raise RuntimeError("Received an empty batch from Contracts SODA API (jbjy-vk9h).")

    first_contract_id = str(contracts_batch[0]["id_contrato"]).strip()
    print(f"Fetched {len(contracts_batch)} contract(s); first ID: {first_contract_id}")

    # 2. Query the Execution SODA API (mfmm-jqmq) specifically for that ID
    execution_params = {
        "identificadorcontrato": first_contract_id,
    }
    execution_resp = requests.get(
        EXECUTION_URL, params=execution_params, timeout=TIMEOUT_SECONDS
    )
    execution_resp.raise_for_status()
    execution_matches = execution_resp.json()

    # 3. Print resulting JSON if a match is found, or 'No match found' if empty
    if execution_matches:
        print(json.dumps(execution_matches, indent=2, ensure_ascii=False))
    else:
        print("No match found")

    return 0


if __name__ == "__main__":
    sys.exit(main())
