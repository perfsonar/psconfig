#!/usr/bin/env python3
"""Regression test for #191: validate_refs() must call label.context_refs().

Before the fix, both the local-label and remote-label branches iterated
over the bound method itself (``label.context_refs`` without ``()``),
raising ``TypeError: 'method' object is not iterable`` whenever a label
had contexts.
"""

import unittest

from psconfig.client.psconfig.config import Config


def _config_with_label_context(contexts):
    return Config(data={
        "addresses": {"h": {"address": "h.example.net",
                            "labels": {"p": {"address": "10.0.0.1",
                                              "contexts": contexts}}}},
        "contexts": {"ns1": {"context": "linuxnamespace",
                             "data": {"namespace": "ns1"}}},
        "groups": {}, "tests": {}, "tasks": {},
    })


class TestValidateRefsLabelContexts(unittest.TestCase):
    def test_local_label_with_existing_context(self):
        # Issue #191 minimal reproduction: must not raise TypeError.
        self.assertEqual(_config_with_label_context(["ns1"]).validate_refs(), [])

    def test_local_label_with_missing_context_is_reported(self):
        errors = _config_with_label_context(["missing"]).validate_refs()
        self.assertEqual(len(errors), 1)
        self.assertIn("missing", errors[0])
        self.assertIn("label p", errors[0])


if __name__ == "__main__":
    unittest.main()
