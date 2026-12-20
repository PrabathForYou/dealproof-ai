# SECOP II pilot rebuild and source check

The pilot rebuild uses the existing 150-contract selection and the recovered amendment Parquet. It screens contracts for potentially useful receipt records, then retains their execution history. The original pilot and raw CSVs were left in place.

The execution export uses month-first AM/PM timestamps, for example `07/26/2019 05:00:00 PM`. The previous parser dropped these timestamps. The updated parser retains the date and time, and the pilot sorts rows by parsed creation timestamp before flagging repeats. Creation time is the export's recording time. Public availability time and the meaning of each delivery date still require source evidence.

## Original document trace

I chose three agreements with a positive quantity on a receipt row flagged valid and a public SECOP process link. The sample includes three types of goods and was selected for source tracing.

| SECOP II contract | Goods | Procurement record | Retrieval |
|---|---|---|---|
| CO1.PCCNTR.1119619 | Printer spare part | [CO1.NTC.935720](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.935720&isFromPublicArea=True&isModal=true&asPopupView=true) | HTTP 403 |
| CO1.PCCNTR.1014104 | Rigid stretchers | [CO1.NTC.852038](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.852038&isFromPublicArea=True&isModal=true&asPopupView=true) | HTTP 403 |
| CO1.PCCNTR.1055627 | Metal storage shelving | [CO1.NTC.888511](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.888511&isFromPublicArea=True&isModal=true&asPopupView=true) | HTTP 403 |

Exact contract-ID queries to the official OCDS releases API also timed out. The public search for these cases yielded an indexed shelving procurement description. The description is a process lead. The signed item schedule, binding deadline, and separate acceptance evidence remain unverified for all three. A portal error establishes a retrieval problem for this run. The documents may still be available from another public source. [Official OCDS API manual](https://www.colombiacompra.gov.co/sites/cce_public/files/cce_documentos/cce_manual_datos_abiertos.pdf#page=19)

Zero of the three cases reached full obligation-to-delivery verification. Before counting any case, inspect the actual signed item schedule or incorporated annex, establish the quantity and deadline, and compare with dated acceptance evidence. Verify the scope and effective date of any change used in that comparison.

The export reports positive received totals of 1, 48 and 104 for the printer, stretchers and shelving cases respectively. Each has one retained row flagged valid in the inspected view. The unit in each row is the source code `NXTWY.UMT.3`, which still needs verification against the signed schedule. The printer and stretcher contracts each have two published modification rows in the rebuilt cohort. Their application to any specific item remains unverified.

## Rebuild checks

The rebuild produced 150 unique agreements, 169,947 execution records and 291 distinct amendments across 136 agreements. All 291 amendments matched their recovered source contract ID, modification ID and cancellation status. All 43 cancelled amendments remained flagged and none was marked approved. There were 242 rows marked approved by the adapter based on the source's published status. Zero amendments had verified item scope. Every execution row joined to an agreement. The 36,705 receipt rows flagged valid all had populated expected, actual and creation fields after parsing. Their availability timestamps remained unknown.

The checks used read-only DuckDB queries over the pilot and recovery Parquet files. The project test suite passed 18 tests.

The final output is under `data/processed/pilot_verified/`. Build it from the project root with `PYTHONPATH=src .venv/bin/python scripts/build_pilot.py --out-dir data/processed/pilot_verified`. The final audit used these files. The access-check responses are under `data/processed/pilot_rebuilt/source_checks/`.
