import unittest

from glucose.lint import problems
from glucose.requirements import REQUIREMENTS
from tests.tagging import support


class RequirementWordingTests(unittest.TestCase):
    @support("requirement wording lint")
    def test_a_wish_is_rejected(self):
        wish = "The pump should alarm quickly when glucose is low."
        self.assertEqual(
            problems(wish),
            ["needs exactly one 'shall'", "quotes no number to check against",
             "vague word: quickly"],
        )

    @support("requirement wording lint")
    def test_a_testable_sentence_is_accepted(self):
        good = "The system shall raise a LOW alarm within 4 samples."
        self.assertEqual(problems(good), [])

    @support("requirement wording lint")
    def test_every_written_requirement_passes_the_lint(self):
        for req in REQUIREMENTS:
            with self.subTest(req=req.id):
                self.assertEqual(problems(req.text), [], req.text)

    @support("requirement wording lint")
    def test_ids_are_unique(self):
        ids = [r.id for r in REQUIREMENTS]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
