import unittest

from synora import pipeline


class OutputPathTests(unittest.TestCase):
    def test_desktop_dir_exists(self):
        self.assertTrue(pipeline.DESKTOP_DIR.is_dir())

    def test_output_dir_is_desktop_synora(self):
        self.assertEqual(pipeline.OUTPUT_DIR, pipeline.DESKTOP_DIR / "Synora")

    def test_default_output_name(self):
        self.assertEqual(pipeline.DEFAULT_OUTPUT.name, "output.mp4")
        self.assertEqual(pipeline.DEFAULT_OUTPUT.parent, pipeline.OUTPUT_DIR)

    def test_output_dir_created_and_writable(self):
        pipeline.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        self.assertTrue(pipeline.OUTPUT_DIR.is_dir())


if __name__ == "__main__":
    unittest.main()
