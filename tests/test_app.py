import unittest,os,tempfile,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
TMP=tempfile.TemporaryDirectory();os.environ['MONITOR_DB']=str(Path(TMP.name)/'test.db')
from fastapi.testclient import TestClient
from app import app
from db import connect,DB
from model_runtime import load_model,reason,probability
class AppTests(unittest.TestCase):
    def test_portals(self):
        with TestClient(app) as c:
            def token(response):return re.search(r'name="csrf" value="([^"]+)"',response.text).group(1)
            def sign_in(role,login,pw):
                r=c.get('/');return c.post('/login',data={'role':role,'identity':login,'password':pw,'csrf':token(r)},follow_redirects=False)
            creds=(DB.parent/'AKUN_DEMO.txt').read_text().splitlines();pa=creds[3].split(': ',1)[1];dp=creds[2].split(': ',1)[1];nim=creds[5].split(': ',1)[1];sp=creds[6].split(': ',1)[1]
            self.assertEqual(c.get('/dashboard',follow_redirects=False).status_code,303)
            self.assertEqual(sign_in('mahasiswa','DOSEN-DEMO',dp).status_code,200)
            self.assertEqual(sign_in('dosen','DOSEN-DEMO',dp).status_code,303)
            for p in ['dashboard','mahasiswa','monitoring','prediksi','peringatan','bimbingan','notifikasi','laporan','pengaturan','panduan','detail/'+nim,'mahasiswa?year=2024&sort=low','monitoring?sem=1']:
                r=c.get('/'+p);self.assertEqual(r.status_code,200,p)
            with connect() as d:
                foreign=d.execute('SELECT nim FROM students WHERE advisor IS NOT ? LIMIT 1',(pa,)).fetchone()[0];count=d.execute('SELECT COUNT(*) FROM students').fetchone()[0];alert=d.execute('SELECT id FROM alerts WHERE advisor=? LIMIT 1',(pa,)).fetchone()[0]
            self.assertEqual(count,874);self.assertEqual(c.get('/detail/'+foreign).status_code,404)
            dpage=c.get('/detail/'+nim);t=token(dpage)
            self.assertEqual(c.post('/note/'+foreign,data={'csrf':t,'body':'X'}).status_code,404)
            self.assertEqual(c.post('/note/'+nim,data={'csrf':t,'body':'internal rahasia'} ,follow_redirects=False).status_code,303)
            self.assertEqual(c.post('/note/'+nim,data={'csrf':t,'body':'pesan tes untuk mahasiswa','shared':'yes','scheduled':'2026-12-15'},follow_redirects=False).status_code,303)
            self.assertEqual(c.post('/predict',data={'csrf':t},follow_redirects=False).status_code,303)
            self.assertEqual(c.post('/alert/'+str(alert),data={'csrf':t,'status':'Dalam pendampingan'},follow_redirects=False).status_code,303)
            self.assertEqual(c.get('/export').status_code,200)
            self.assertEqual(c.post('/logout',data={'csrf':t},follow_redirects=False).status_code,303)
            self.assertEqual(sign_in('mahasiswa',nim,sp).status_code,303)
            for p in ['dashboard','profil','monitoring','nilai','prediksi','bimbingan','notifikasi','pengaturan','panduan','detail/'+nim]:self.assertEqual(c.get('/'+p).status_code,200,p)
            self.assertIn('pesan tes untuk mahasiswa',c.get('/bimbingan').text);self.assertNotIn('internal rahasia',c.get('/bimbingan').text)
            self.assertEqual(c.get('/peringatan').status_code,404);self.assertEqual(c.get('/mahasiswa').status_code,404);self.assertEqual(c.get('/export').status_code,403);self.assertEqual(c.get('/detail/'+foreign).status_code,404)
            self.assertEqual(c.post('/predict',data={'csrf':token(c.get('/dashboard'))}).status_code,403)
            self.assertEqual(c.post('/password',data={'csrf':'bad'}).status_code,403)
            with connect() as d:
                self.assertEqual(d.execute('SELECT COUNT(*) FROM students WHERE cohort>=2025 AND prediction IS NOT NULL').fetchone()[0],0)
                self.assertEqual(d.execute('SELECT COUNT(*) FROM alerts WHERE advisor IS NULL').fetchone()[0],0)
if __name__=='__main__':unittest.main()
