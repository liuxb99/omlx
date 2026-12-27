import unittest
from boundary_analysis import analyze
class TestAnalysis(unittest.TestCase):
 def test_explicit_with_wrapper(self):
  t='十篇：總題\n一、晨\n青山清風明月流\n二、晚\n青山清風明月流\n十篇：結束'
  x=analyze(t,2)
  self.assertEqual(len(x['chapters']),2)
  self.assertEqual(x['body_han_sum'],14)
 def test_ambiguous(self):
  t='一、晨\n山\n二、晚\n水\n一、夜\n月\n二、朝\n日'
  self.assertEqual(analyze(t,2)['chapter_status'],'ambiguous')
 def test_repetition_and_candidate(self):
  t='一、山\n'+('清風明月照山泉。\n'*60)
  x=analyze(t,1)
  self.assertGreater(x['overall']['repeat8gram_excess'],0.9)
  self.assertIsNotNone(x['flags']['first_high_repeat_window'])
  self.assertIsNotNone(x['flags']['first_repeated_line_cluster'])
if __name__=='__main__':unittest.main()
