"""Validate source pointers and aggregate a manually reviewed quantity audit.

The script audits the review worksheet and files. It does not adjudicate OCR,
generate gold labels, or infer the effective obligations of unresolved cases.
"""
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"
OUT = PROCESSED / "quantity_fallback"


def read_rows(filename):
    with (OUT / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def main():
    agreements = read_rows("agreements.tsv")
    pairs = read_rows("pairs.tsv")
    sources = json.loads((OUT / "sources.json").read_text())
    agreement_keys = {(a["procurement"], a["agreement"]): a for a in agreements}
    assert len(agreement_keys) == len(agreements)
    for source in sources.values():
        path = PROCESSED / source["file"]
        with path.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == source["sha256"], path
        info = subprocess.check_output(["pdfinfo", str(path)], text=True)
        page_count = int(re.search(r"^Pages:\s+(\d+)", info, flags=re.MULTILINE)[1])
        assert source["pages"] and all(1 <= p <= page_count for p in source["pages"]), path
        source["total_pages"] = page_count
    keys = set()
    seen_receipt_pages = {}
    em = defaultdict(list)
    for pair in pairs:
        key = pair["procurement"], pair["agreement"]
        assert key in agreement_keys
        pair_key = (*key, pair["item"], pair["event"])
        assert pair_key not in keys
        keys.add(pair_key)
        date.fromisoformat(pair["accepted_on"])
        refs = []
        for column in ("requirement_source", "acceptance_source"):
            code, pages = pair[column].split(":")
            page_set = frozenset(map(int, pages.split(",")))
            assert page_set <= set(sources[code]["pages"])
            refs.append((sources[code]["sha256"], page_set))
        # Two roles can come from different original documents reproduced in
        # one audit PDF, provided their cited pages do not overlap.
        assert refs[0][0] != refs[1][0] or not (refs[0][1] & refs[1][1])
        if pair["review"] == "verified":
            assert agreement_keys[key]["disposition"] == "verified"
            assert pair["unit_basis"] in ("explicit", "countable", "packaging")
            assert pair["unit_basis"] != "explicit" or pair["accepted_unit"] == pair["required_unit"]
            assert int(pair["required"]) > 0 and int(pair["accepted"]) > 0
            receipt_page_key = (*key, pair["item"], *refs[1])
            assert receipt_page_key not in seen_receipt_pages, pair_key
            seen_receipt_pages[receipt_page_key] = pair["event"]
            em[(*key, pair["item"])].append(pair)
    assert {k[:2] for k in em} == {k for k, a in agreement_keys.items() if a["disposition"] == "verified"}
    totals = []
    for (procurement, agreement, item), events in sorted(em.items()):
        required = {int(e["required"]) for e in events}
        units = {e["required_unit"] for e in events}
        assert len(required) == len(units) == 1
        accepted = sum(int(e["accepted"]) for e in events)
        expected = required.pop()
        totals.append(dict(procurement=procurement, agreement=agreement, item=item,
                           recorded_requirement=expected, unit=units.pop(),
                           verified_accepted_so_far=accepted,
                           quantity_evidence="meets_obligation" if accepted >= expected else "partial_evidence",
                           event_count=len(events)))
    summary = {}
    for cohort in ("prior", "reverse"):
        ac = [a for a in agreements if a["cohort"] == cohort]
        pc = [line for line in pairs if agreement_keys[(line["procurement"], line["agreement"])]["cohort"] == cohort]
        summary[cohort] = {
            "distinct_procurements_reviewed": len({a["procurement"] for a in ac}),
            "distinct_procurements_with_verified_quantity": len({a["procurement"] for a in ac if a["disposition"] == "verified"}),
            "agreements_or_calloffs_by_disposition": dict(Counter(a["disposition"] for a in ac)),
            "review_rows_by_disposition": dict(Counter(r["review"] for r in pc)),
        }
    verified = [r for r in pairs if r["review"] == "verified"]
    summary.update(
        verified_item_event_links=len(verified),
        distinct_obligations=len(totals),
        accepted_quantity_meets_required=sum(r["quantity_evidence"] == "meets_obligation" for r in totals),
        obligations_with_multiple_acceptance_events=sum(r["event_count"] > 1 for r in totals),
        link_unit_basis=dict(Counter(r["unit_basis"] for r in verified)),
        distinct_acceptance_acts=len({(r["procurement"], r["agreement"], r["event"]) for r in verified}),
        unique_document_hashes=len({s["sha256"] for s in sources.values()}),
        registered_source_entries=len(sources),
        human_gold_labels=0,
    )
    (OUT / "evidence_manifest.json").write_text(json.dumps(
        dict(summary=summary, sources=sources, agreements=agreements, reviewed_pairs=pairs,
             quantity_totals=totals), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
