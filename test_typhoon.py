"""Six checks covering tie-breaking, selection, feedback and budget."""

import unittest
from random import Random
from unittest.mock import patch

import typhoon as t


class TyphoonTest(unittest.TestCase):
    def test_tie_order(self):
        self.assertEqual(t.nearest([60, 90], 75), 0)
        self.assertEqual(t.nearest([90, 60], 75), 0)
        self.assertEqual(t.nearest([20, 60, 90], 75), 1)

    def test_one_turn(self):
        self.assertEqual(t.one_turn(), {
            "static": ("B", .23, .03, 1),
            "adaptive": ("C", .02, .19, 3),
        })

    def test_reader_is_held_out(self):
        with patch.object(t, "READERS", (75, 20, 10)):
            self.assertEqual(t.one_turn()["adaptive"], ("C", .02, .65, 3))

    def test_feedback(self):
        # Identical noise and config B. Moving the prefix by 25 moves the center by 10.
        low = t.candidate(25, 1, Random(4))
        high = t.candidate(50, 1, Random(4))
        self.assertEqual(high[0] - low[0], 10)

    def test_repeat_selection(self):
        # Candidate 2 has the best probe. Candidate 3 has the best reader.
        batch = [(50, 50, 40), (65, 74, 60), (80, 79, 75)]
        with patch.object(t, "candidate", side_effect=batch) as sampler:
            winner, cost = t.choose("three-best", 75, 25, [1, 2, 3])
            self.assertEqual((winner, cost), (batch[1], 3))
            self.assertEqual([c.args[1] for c in sampler.call_args_list], [1, 1, 1])

    def test_budget_and_paired_draws(self):
        rows = t.experiment(seed=8, runs=4)
        self.assertEqual(rows["single"][:2], rows["three-first"][:2])
        self.assertEqual(rows["single"][2], 28)
        for key in ("three-first", "three-best", "diverse-best"):
            self.assertEqual(rows[key][2], 84)
        self.assertEqual(rows, t.experiment(seed=8, runs=4))


if __name__ == "__main__":
    unittest.main()
