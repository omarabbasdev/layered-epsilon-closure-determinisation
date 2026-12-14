"""A smoke test for the headline experiment."""

import os
import tempfile
import unittest

from layered_dfa import experiment


class TestExperiment(unittest.TestCase):
    def test_small_sample(self):
        records = experiment.run_experiment(
            sizes=(6, 8), alphabet_sizes=(2,), eps_densities=(0.4, 0.8), reps=1
        )
        self.assertEqual(len(records), 4)
        summary = experiment.summarise(records)
        self.assertEqual(summary["instances_measured"], 4)
        self.assertTrue(summary["sound_on_all"])
        self.assertEqual(summary["false_negatives_total"], 0)
        self.assertIsNotNone(summary["mean_reduction_pct"])
        self.assertIn(6, summary["by_size"])

    def test_csv_and_json_are_written(self):
        records = experiment.run_experiment(
            sizes=(6,), alphabet_sizes=(2,), eps_densities=(0.4,), reps=1
        )
        summary = experiment.summarise(records)
        with tempfile.TemporaryDirectory() as folder:
            csv_path = os.path.join(folder, "results.csv")
            json_path = os.path.join(folder, "summary.json")
            experiment.write_csv(records, csv_path)
            experiment.write_json(summary, json_path)
            self.assertTrue(os.path.getsize(csv_path) > 0)
            self.assertTrue(os.path.getsize(json_path) > 0)

    def test_saving_bins(self):
        records = experiment.run_experiment(
            sizes=(8, 10), alphabet_sizes=(2,), eps_densities=(0.4, 0.8), reps=1
        )
        bins = experiment.saving_bins(records)
        self.assertTrue(all("mean_fpr" in b for b in bins))


if __name__ == "__main__":
    unittest.main()
