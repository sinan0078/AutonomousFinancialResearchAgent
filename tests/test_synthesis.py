import unittest

from synthesis.conflict_resolver import Claim, resolve_conflict


class SynthesisTests(unittest.TestCase):
    def test_sec_claim_beats_web_claim(self):
        result = resolve_conflict([
            Claim(text="Web says revenue fell", value="fell", source_type="web"),
            Claim(text="10-K says revenue rose", value="rose", source_type="sec"),
        ])
        self.assertEqual(result["resolved_value"], "rose")


if __name__ == "__main__":
    unittest.main()

