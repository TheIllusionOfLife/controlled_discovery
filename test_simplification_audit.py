import json
import unittest

import simplification as study
import simplification_audit as audit


class SimplificationAuditTests(unittest.TestCase):
    def setUp(self):
        blocks = study.blocks()
        prior = study.prior_pairs()

        def ask(key, body):
            name, i, mode, suffix = key.split("/")
            if name == "prior36":
                return json.dumps(prior[f"{i}/{mode}"]), "stop"
            if mode == "query":
                return '"A"', "stop"
            return json.dumps(blocks[int(i)].seed), "stop"

        self.data = study.learn(ask)
        self.output = study.transfer(self.data)

    def test_fixed_position_selects_one_third_but_never_updates(self):
        result = audit.audit(self.data, self.output)
        self.assertEqual(result["informative"], 96)
        self.assertEqual(result["hits_by_position"], [96, 0, 0])
        self.assertEqual(result["choices_by_position"], [288, 0, 0])
        self.assertEqual(result["stable"], 0)
        self.assertAlmostEqual(result["symbolic_chosen"], 2 / 3)
        self.assertEqual(result["diagnostic"]["fits"], 96)
        self.assertEqual(result["diagnostic"]["correct"], 96)
        self.assertEqual(result["chosen"]["fits"], 480)
        self.assertEqual(result["chosen"]["correct"], 288)
        self.assertFalse(result["prior_pass"])

    def test_detect_misassigned_world_and_prior_outcomes(self):
        row = self.output["rows"][0]["chosen"]
        row["broad"], row["narrow"] = row["narrow"], row["broad"]
        with self.assertRaises(ValueError):
            audit.audit(self.data, self.output)
        self.output = study.transfer(self.data)
        self.output["prior"]["review"]["correct"] += 1
        with self.assertRaises(ValueError):
            audit.audit(self.data, self.output)

    def test_invalid_selection_uses_displayed_first_but_is_flagged(self):
        self.data["blocks"][0]["choices"][0] = None
        self.data["sha256"] = study.induction.digest(
            {k: self.data[k] for k in ("blocks", "prior")}
        )
        result = audit.audit(self.data, study.transfer(self.data))
        self.assertEqual(result["invalid_choices"], 1)
        self.assertEqual(result["informative"], 96)

    def test_cap_sensitivity_recovers_only_complete_enum_values(self):
        valid = ('"0**1"\n  \t', "length")
        self.assertEqual(audit.recover(*valid), ('"0**1"\n  \t', "stop"))
        for bad in ('"0**1', '"0**1"x', '"A"', "null", '["0**1"]'):
            self.assertEqual(audit.recover(bad, "length"), (bad, "length"))
        self.assertEqual(audit.recover('"0**1"', "error"), ('"0**1"', "error"))
