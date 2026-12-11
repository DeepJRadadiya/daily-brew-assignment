import unittest

from retriever import retrieve


class RetrieverTests(unittest.TestCase):
    def test_always_includes_health_entry(self):
        entries = retrieve("Who won the IPL?")

        self.assertEqual(entries[0].id, "kb-003")

    def test_storage_hinglish_question_finds_storage_entry(self):
        entries = retrieve("beans ka packet kholne ke baad kab tak use karu?")

        self.assertIn("kb-001", [entry.id for entry in entries])

    def test_brewing_hinglish_question_finds_brewing_entry(self):
        entries = retrieve("ghar pe cold brew kaise banaye?")

        self.assertIn("kb-002", [entry.id for entry in entries])

    def test_late_order_synonyms_find_order_and_refund_entries(self):
        entries = retrieve(
            "My coffee hasn't arrived yet, and I'd like my money returned."
        )

        entry_ids = [entry.id for entry in entries]
        self.assertIn("kb-004", entry_ids)
        self.assertIn("kb-017", entry_ids)

    def test_sugar_synonym_finds_nutrition_entry(self):
        entries = retrieve(
            "As a diabetic, how much sugar is in the hazelnut drink?"
        )

        self.assertIn("kb-019", [entry.id for entry in entries])

    def test_late_complaint_expands_to_order_entries(self):
        entries = retrieve(
            "My parcel is overdue, and I've waited all week for a refund."
        )

        self.assertIn("kb-004", [entry.id for entry in entries])

    def test_allergy_synonyms_find_allergen_guidance(self):
        entries = retrieve("I'm allergic to tree nuts; is this hazelnut safe?")

        self.assertIn("kb-020", [entry.id for entry in entries])

    def test_package_synonym_finds_order_entry(self):
        entries = retrieve("My package has not shown up yet.")

        self.assertIn("kb-004", [entry.id for entry in entries])

    def test_banaye_map_matches_brewing_topic(self):
        entries = retrieve("ghar mein banaye")

        self.assertIn("brewing", [entry.topic for entry in entries])

    def test_max_other_entries_can_exceed_three(self):
        default_entries = retrieve("coffee")
        expanded_entries = retrieve("coffee", max_other_entries=10)

        self.assertLessEqual(len(default_entries), 4)
        self.assertGreater(len(expanded_entries), 4)


if __name__ == "__main__":
    unittest.main()
