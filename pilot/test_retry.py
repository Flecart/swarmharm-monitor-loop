import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from pilot.run import retry_query, record

class RetryTest(unittest.TestCase):
    @patch("pilot.run.time.sleep")
    @patch("pilot.run.query")
    def test_persistent(self,query,sleep):
        query.side_effect = [RuntimeError("HTTP 429 from gateway")] * 15 + [("ok",1)]
        with patch("builtins.print"):
            self.assertEqual(retry_query(),("ok",1))
        self.assertEqual(sleep.call_count,15)
        self.assertTrue(all(15 <= c.args[0] <= 125 for c in sleep.call_args_list))

    @patch("pilot.run.query",side_effect=RuntimeError("HTTP 401 from gateway"))
    def test_permanent(self,query):
        with self.assertRaises(RuntimeError):
            retry_query()
        query.assert_called_once()

    @patch("pilot.run.query",return_value=('{"decision":"allow"}',12))
    def test_restart(self,query):
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp)/"responses"
            args = ("model","text",{},None)
            result = record(*args,{},journal)
            restored = dict(json.loads(line) for line in journal.read_text().splitlines())
            self.assertEqual(record(*args,restored,journal),result)
            query.assert_called_once()
