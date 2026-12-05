import unittest
import tempfile
from pathlib import Path
from opencut import parse_srt, clean_srt, seconds, write_markers

class ToolkitTests(unittest.TestCase):
    def test_seconds(self): self.assertAlmostEqual(seconds('01:02:03,500'),3723.5)
    def test_clean(self):
        cues=parse_srt('7\n00:00:01,000 --> 00:00:03,000\n Hello world! ')
        self.assertEqual(clean_srt(cues),'1\n00:00:01,000 --> 00:00:03,000\nHello world!\n')
    def test_invalid_duration(self):
        with self.assertRaises(ValueError): parse_srt('1\n00:00:03,000 --> 00:00:01,000\nHi')
    def test_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'markers.csv'; write_markers([('00:00:01,000','00:00:02,000','Hi')],p)
            self.assertIn('1.000,2.000,Hi',p.read_text())

if __name__=='__main__': unittest.main()
