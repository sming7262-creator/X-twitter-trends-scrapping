import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cryptography.fernet import Fernet

import security


class SecurityTest(unittest.TestCase):
    def test_encrypt_value_round_trips_json_values(self):
        key = Fernet.generate_key().decode("utf-8")
        with patch.dict(os.environ, {"DATA_ENCRYPTION_KEY": key}):
            encrypted = security.encrypt_value(["privacy", "security"])

            self.assertTrue(encrypted.startswith(security.ENCRYPTED_PREFIX))
            self.assertEqual(
                security.decrypt_value(encrypted),
                ["privacy", "security"],
            )

    def test_decrypt_value_preserves_legacy_plaintext(self):
        self.assertEqual(security.decrypt_value("plain"), "plain")

    def test_audit_log_writes_jsonl_entry(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            audit_path = Path(tmpdir) / "audit.log"
            with patch.object(security, "AUDIT_LOG_PATH", audit_path):
                security.audit_log("data_access", route="/fetch-trends")

            contents = audit_path.read_text(encoding="utf-8")
            self.assertIn('"event": "data_access"', contents)
            self.assertIn('"route": "/fetch-trends"', contents)


if __name__ == "__main__":
    unittest.main()
