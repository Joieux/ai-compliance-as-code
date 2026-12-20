import unittest
from cloud.normalize import normalize


class CloudFixtureTests(unittest.TestCase):
    def test_absent_or_malformed_signals_are_omitted_not_passed(self):
        states = normalize({"a":{"captured_at":"2026-12-20T00:00:00Z",
                                 "trail_status":{"IsLogging":"true"},
                                 "iam_config_evaluation":{"ComplianceType":"INSUFFICIENT_DATA"}}})
        self.assertEqual({"captured_at":"2026-12-20T00:00:00Z"}, states["a"])

    def test_known_disabled_logging_and_kms_are_distinct(self):
        states = normalize({"a": {"trail_status":{"IsLogging":False}, "trail":{"IsMultiRegionTrail":True},
             "bucket_encryption":{"ServerSideEncryptionConfiguration":{"Rules":[
                 {"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"aws:kms"}}]}}}})
        self.assertIs(states["a"]["audit_trail_enabled"], False)
        self.assertIs(states["a"]["kms_default_encryption"], True)

    def test_invalid_export_refused(self):
        with self.assertRaises(ValueError):
            normalize([])
