import unittest
import ac_builder as ac
class Tests(unittest.TestCase):
 def test_launcher_duplicate_and_special_keys(self):
  d,n=ac.js_read('var chs={"A":"旧","A":"新","$suffix_nd":"nd","Brake &amp; tyre":"制动"};')
  self.assertEqual(n,1)
  self.assertEqual(d['A'],'新')
  self.assertEqual(ac.escape("Driver's brake & tyre"),'Driver&#39;s brake &amp; tyre')
 def test_career_preserves_car_designation_and_identifies_race_length(self):
  self.assertEqual(ac.career('Race weekend 30L BMW Z4 GT3 at Nurburgring GP'),'纽博格林 GP｜BMW Z4 GT3 赛事周末（30 圈）')
  self.assertEqual(ac.career('TimeAttack Lotus Elise SC at Silverstone National'),'银石国家赛道｜Lotus Elise SC 计时挑战')
  self.assertEqual(ac.career('Unsupported input'),None)
 def test_ini_keep_sections_and_fix_duplicate(self):
  src='[STRINGS]\r\nDOWN=降挡\r\nDOWN=升挡\r\nKeep=保留 ; 字面\r\n'
  new=ac.patch_ini(src,{('STRINGS','DOWN'):'降挡',('STRINGS','UP'):'升挡'})
  self.assertEqual(new.count('DOWN='),1)
  self.assertEqual(ac.ini_read(new)[('STRINGS','UP')],'升挡')
  self.assertIn('Keep=保留 ; 字面',new)
  self.assertIn('\r\n',new)
 def test_placeholders_are_not_swallowed(self):
  self.assertEqual(ac.tokens('Time %0.3f {%s} {0} <br />'),ac.tokens('时间 %0.3f {%s} {0}<br/>'))
  self.assertNotEqual(ac.tokens('Time {0}'),ac.tokens('时间'))
 def test_no_path_escape(self):
  for s in ('../cfg.ini','a/../../x','/cfg.ini','C:/Windows/x','a\\..\\x'):
   with self.assertRaises(ValueError):ac.safe_relative(s)
  self.assertEqual(ac.safe_relative('system/locales/chs.ini').as_posix(),'system/locales/chs.ini')
 def test_typography_only_affects_chinese(self):
  original='body{font-family:"Segoe UI";}.icon{font-family:Icons;}h1{font-family:"Segoe UI Light";}'
  result=ac.launcher_css(original)
  self.assertTrue(result.startswith(original))
  self.assertIn('html.language_chs h1',result)
  self.assertNotIn('html.language_chs .icon',result)
  self.assertEqual(ac.launcher_css(result),result)
 def test_track_metadata_only_translates_display_fields(self):
  result,missing,parsed=ac.track_strings('{"name":"Monza","description":"Autodromo","id":"monza","tags":["circuit"],}',{'name':{'Monza':'蒙扎'},'description':{'Autodromo':'赛车场'}})
  self.assertIn('"name":"蒙扎"',result)
  self.assertIn('"description":"赛车场"',result)
  self.assertIn('"id":"monza","tags":["circuit"]',result)
  self.assertEqual(missing,[])
if __name__=='__main__':unittest.main()
