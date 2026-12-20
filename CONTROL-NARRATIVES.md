# Control narratives and evidence boundaries

| Control | Objective and test | Evidence / owner action | Candidate reference |
| --- | --- | --- | --- |
| EVAL-01 / APP-01 | Block releases without passing evaluation; require human review at high risk. | Retain decision reasons and link a review and evaluation to the exact immutable release. Independent reviewer verifies artifact provenance. | NIST AI RMF 1.0 MEASURE and MANAGE |
| MON-01 | Require monitoring, except a short, explicitly scoped low-risk exception. | Capture approved waiver, reason, scope and expiry. Route expired items to the risk owner. Never waive evaluation or high-risk review. | NIST AI RMF 1.0 MANAGE |
| LOG-01 | Require evidence that the sampled audit trail is logging and multi-region. | In a real account reconcile trail coverage, destinations, event selection and log integrity separately. A configuration flag is not proof of delivery. | NIST SP 800-53 Rev. 5 AU-12, partial |
| IAM-01 | Require a compliant result from the modeled managed-policy no-full-administrator check. | Verify rule scope/results; review effective permissions and identity relationships separately. A managed policy check does not establish least privilege. | NIST SP 800-53 Rev. 5 AC-6, partial |
| ENC-01 | Require KMS-backed default encryption for the scoped storage export. | Validate key policy and existing object coverage separately. SSE-S3 is encrypted, but it does not meet this fictional KMS-specific baseline. | NIST SP 800-53 Rev. 5 SC-28, partial |

The cloud adapter reads synthetic fragments shaped like CloudTrail status/settings, AWS Config compliance output, and S3 bucket encryption configuration. It neither contacts AWS nor certifies any actual account. A missing or unavailable check is not a pass. Start with one approved asset, bind each observation to the asset and check identity, then add authenticated evidence sources and immutable receipts when going live.

References: [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1), [SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), [AWS Config managed rule](https://docs.aws.amazon.com/config/latest/developerguide/iam-policy-no-statements-with-admin-access.html), [Vanta API](https://help.vanta.com/en/articles/11345411-vanta-api). Mappings are illustrative, not evidence of certification or EU AI Act conformity. Scope for SOC 2, NIST CSF, ISO 27001, ISO 42001 and the EU AI Act requires a separate applicability and mapping review; reuse evidence where appropriate, not attestations.
