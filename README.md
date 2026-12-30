# Continuous AI Control Monitoring

[![Portfolio checks](https://github.com/Joieux/ai-compliance-as-code/actions/workflows/ci.yml/badge.svg)](https://github.com/Joieux/ai-compliance-as-code/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-155142.svg)](LICENSE)
A portable, standard-library Python demo of detective controls. It compares synthetic AI deployment receipts with an approved inventory; it never queries or changes live systems.

## Visual Preview

![Continuous AI and Cloud Control Monitoring snapshot showing drift failures and pass status](docs/screenshots/monitoring-preview.svg)

## Run the demonstration
From the repository root, using Python 3.11 or newer:
```sh
python3 -m unittest discover -s compliance -v
python3 compliance/monitor.py --as-of 2026-12-20T00:00:00Z --out out/ai
```

The fixture intentionally produces exit **2**: model version drift on Claims, which must go to the Claims AI Lead for reconciliation; Service has stale evidence, which goes to the Service AI Lead for recollection. Evidence also shows passing Claims controls. The JSON contains observed/expected values, collection date, accountable owner, machine-readable verdict and a framework reference. CSV supports review; Markdown is a count summary. The inventory owner field is a role label, not an automated notification target.

Exit codes: **0** all pass; **1** no observed failures but evidence is incomplete; **2** at least one confirmed failure; **3** invalid top-level input or output error. Type-mismatched fields and absent, stale, invalid or future-dated timestamps are UNKNOWN rather than compliant. An observed unit absent from inventory generates AI-000 for governance review.

The [NIST AI RMF](https://doi.org/10.6028/NIST.AI.100-1) references in controls.json are illustrative traceability, not normative equivalence or proof of certification. In production, authenticate the collector and its source, bind evidence to immutable deployment IDs, protect and retain evidence, configure scheduled execution and alert deduplication, and audit changes to the approved baseline. No live collection, scheduling or notifications are installed by this demo.

## Cloud-shaped configuration demo

```sh
mkdir -p out/cloud
python3 compliance/cloud/normalize.py compliance/cloud/export.json > out/cloud/observed.json
python3 compliance/monitor.py --controls compliance/cloud/controls.json --inventory compliance/cloud/inventory.json --observed out/cloud/observed.json --as-of 2026-12-20T12:00:00Z --out out/cloud
```

The demo is intentionally noncompliant (exit 2): two drift findings and one pass. See [sample cloud evidence](sample-cloud-evidence/) and [control narratives](CONTROL-NARRATIVES.md). The AI deployment drift and stale-data demo has sample output under [compliance/demo-evidence](compliance/demo-evidence/).

## Scope and limitations

This reference implementation uses synthetic data for demonstration and testing. It is not a production deployment, audit opinion, or certification.

## Related projects

- [AI release policy gate](https://github.com/Joieux/ai-policy-as-code-portfolio)
- [Continuous AI control monitoring](https://github.com/Joieux/ai-compliance-as-code)
- [Evidence-to-remediation workflow](https://github.com/Joieux/ai-grc-remediation-engine)
- [AI risk registry and RACI matrix](https://github.com/Joieux/ai-risk-registry)
- [AI risk assessment matrix generator](https://github.com/Joieux/ai-risk-matrix-portfolio)
