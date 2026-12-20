"""Normalize a bounded, synthetic AWS-shaped export. No SDK or cloud access."""
import argparse
import json
from pathlib import Path


def nested(obj, *keys):
    for key in keys:
        if not isinstance(obj, dict):
            return None
        obj = obj.get(key)
    return obj


def normalize(resources):
    if not isinstance(resources, dict):
        raise ValueError("Export must be keyed by AI system")
    out = {}
    for asset, resource in resources.items():
        if not isinstance(resource, dict):
            raise ValueError(f"{asset}: expected an object")
        converted = {"captured_at": resource.get("captured_at")}
        logging = nested(resource, "trail_status", "IsLogging")
        multiregion = nested(resource, "trail", "IsMultiRegionTrail")
        if isinstance(logging, bool) and isinstance(multiregion, bool):
            converted["audit_trail_enabled"] = logging and multiregion
        iam = nested(resource, "iam_config_evaluation", "ComplianceType")
        if iam in ("COMPLIANT", "NON_COMPLIANT"):
            converted["no_full_admin_policy"] = iam == "COMPLIANT"
        rules = nested(resource, "bucket_encryption", "ServerSideEncryptionConfiguration", "Rules")
        if isinstance(rules, list) and len(rules) == 1:
            algo = nested(rules[0], "ApplyServerSideEncryptionByDefault", "SSEAlgorithm")
            if algo in ("AES256", "aws:kms", "aws:kms:dsse"):
                converted["kms_default_encryption"] = algo in ("aws:kms", "aws:kms:dsse")
        out[asset] = converted
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(normalize(json.loads(args.input.read_text())), indent=2, sort_keys=True))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Cannot normalize export: {exc}\n")
