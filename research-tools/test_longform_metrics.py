# SPDX-License-Identifier: Apache-2.0
import unittest
from longform_metrics import metrics

class TestMetrics(unittest.TestCase):
    def test_empty(self):
        a=metrics("")
        self.assertEqual(a["han_chars"],0)
        self.assertIsNone(a["mattr_500han"])
        self.assertEqual(a["chapter_count_detected"],0)
    def test_repeat_lines_and_cross_chapter(self):
        s="一、遠山\n清風明月照山泉\n清風明月照山泉\n二、石橋\n清風明月照山泉\n清風明月照山泉"
        a=metrics(s)
        self.assertEqual(a["chapter_count_detected"],2)
        self.assertEqual(a["chapter_han_counts"],[14,14])
        self.assertEqual(a["repeated_full_line_excess_ratio"],.75)
        self.assertEqual(a["cross_chapter_unique_8gram_seen_in_previous_ratio"],[None,1.0])
        self.assertGreater(a["repeated_8gram_excess_ratio"],0)
    def test_long_distinct_vs_repeated(self):
        a=metrics("山"*1000)
        self.assertEqual(a["han_chars"],1000)
        self.assertEqual(a["mattr_500han"],1/500)
        self.assertGreater(a["repeated_8gram_excess_ratio"],.99)

if __name__=="__main__":
    unittest.main()
