import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch


CONTRACT = Path(__file__).resolve().parents[1] / "contracts" / "fed_release_review.py"
DECISION_URL = "https://www.federalreserve.gov/newsevents/pressreleases/monetary20260916a.htm"
SPEECH_URL = "https://www.federalreserve.gov/newsevents/speech/bowman20261125a.htm"
DECISION_TEXT = "The Committee voted to change the federal funds target range today."
SPEECH_TEXT = "My presentation discusses how bank supervisors can evaluate risk."


class UserError(Exception):
    pass


class Return:
    def __init__(self, calldata):
        self.calldata = calldata


class FedReleaseReviewTests(unittest.TestCase):
    def setUp(self):
        self.sources = {}
        self.answers = {}
        sdk = SimpleNamespace(
            TreeMap=dict,
            gl=SimpleNamespace(
                Contract=object,
                public=SimpleNamespace(write=lambda method: method, view=lambda method: method),
                nondet=SimpleNamespace(
                    web=SimpleNamespace(render=self.render), exec_prompt=self.exec_prompt
                ),
                vm=SimpleNamespace(UserError=UserError, Return=Return, run_nondet_unsafe=self.run_consensus),
            ),
        )
        spec = importlib.util.spec_from_file_location("fed_release_review", CONTRACT)
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"genlayer": sdk}):
            spec.loader.exec_module(module)
        self.contract = module.FedReleaseReview()
        self.contract.records = {}

    def mock_source(self, url, text, label, evidence=None):
        self.sources[url] = text
        self.answers[url] = {"label": label, "evidence": text if evidence is None else evidence}

    def render(self, url, *, mode):
        self.assertEqual(mode, "text")
        return self.sources[url]

    def exec_prompt(self, prompt, *, response_format):
        self.assertEqual(response_format, "json")
        url = next(line.removeprefix("Source URL: ") for line in prompt.splitlines() if line.startswith("Source URL: "))
        return self.answers[url]

    def run_consensus(self, leader, validator):
        self.proposal = Return(leader())
        self.validate = validator
        if not self.validate(self.proposal):
            raise UserError("Validator disagrees")
        return self.proposal.calldata

    def assert_review(self, url, text, label):
        self.mock_source(url, text, label)
        self.contract.review(url)
        actual = json.loads(self.contract.get_review(url))
        self.assertEqual(actual, {"label": label, "evidence": text})

    def test_records_a_rate_decision(self):
        self.assert_review(DECISION_URL, DECISION_TEXT, "fomc_rate_decision")

    def test_records_official_remarks(self):
        self.assert_review(SPEECH_URL, SPEECH_TEXT, "official_remarks")

    def test_validator_rejects_a_different_classification(self):
        self.assert_review(SPEECH_URL, SPEECH_TEXT, "official_remarks")
        self.mock_source(SPEECH_URL, SPEECH_TEXT, "other_release")
        self.assertFalse(self.validate(self.proposal))

    def test_validator_checks_evidence_against_its_own_source(self):
        self.assert_review(SPEECH_URL, SPEECH_TEXT, "official_remarks")
        replacement = "This talk concerns the supervision of financial institutions."
        self.mock_source(SPEECH_URL, replacement, "official_remarks")
        self.assertFalse(self.validate(self.proposal))

    def test_fabricated_evidence_does_not_create_a_review(self):
        self.mock_source(SPEECH_URL, SPEECH_TEXT, "official_remarks", DECISION_TEXT)
        with self.assertRaises(UserError):
            self.contract.review(SPEECH_URL)
        self.assertEqual(self.contract.get_review(SPEECH_URL), "")

    def test_rejects_a_lookalike_source(self):
        lookalike = DECISION_URL.replace("federalreserve.gov", "federalreserve.gov.example.org")
        with self.assertRaises(UserError):
            self.contract.review(lookalike)
