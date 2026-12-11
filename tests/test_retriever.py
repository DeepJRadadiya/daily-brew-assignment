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


if __name__ == "__main__":
    unittest.main()
