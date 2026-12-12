import unittest,os,tempfile,re,csv,io,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
# Reuse the test database configured by test_app; never touch a real local instance.
from test_app import TMP
from app import app
from db import connect,DB,init
from fastapi.testclient import TestClient
class AdminTests(unittest.TestCase):
    def test_admin(self):
        with TestClient(app) as client:
            def token(r):return re.search(r'name="csrf" value="([^"]+)"',r.text).group(1)
            def login(role,identity,pw):return client.post('/login',data={'csrf':token(client.get('/')),'role':role,'identity':identity,'password':pw},follow_redirects=False)
            creds=(DB.parent/'AKUN_ADMIN.txt').read_text().splitlines();pw=creds[2].split(': ',1)[1]
            self.assertEqual(login('dosen','ADMIN-DEMO',pw).status_code,200)
            self.assertEqual(login('admin','ADMIN-DEMO',pw).status_code,303)
            for page in ['dashboard','dosen','mahasiswa','monitoring','prediksi','peringatan','bimbingan','notifikasi','laporan','pengaturan','panduan']:
                r=client.get('/'+page);self.assertEqual(r.status_code,200,page)
                self.assertIn('Portal Admin',r.text,page)
            self.assertIn('874',client.get('/dashboard').text)
            with connect() as db:
                pa=db.execute('SELECT advisor FROM students WHERE advisor IS NOT NULL LIMIT 1').fetchone()[0]
                foreign=db.execute('SELECT nim FROM students WHERE advisor IS NOT ? LIMIT 1',(pa,)).fetchone()[0]
                student=db.execute('SELECT nim FROM students WHERE advisor=? LIMIT 1',(pa,)).fetchone()[0]
                db.execute("INSERT INTO notes(nim,advisor,body,shared,created) VALUES(?,?,?,?,?)",(student,pa,'PRIVATE-ADMIN-TEST',0,'2026-12-11'))
                alert=db.execute('SELECT id FROM alerts LIMIT 1').fetchone()[0]
                n=db.execute('SELECT count(*) FROM students WHERE advisor=?',(pa,)).fetchone()[0]
                unassigned=db.execute('SELECT count(*) FROM students WHERE advisor IS NULL').fetchone()[0]
            self.assertEqual(client.get('/detail/'+foreign).status_code,200)
            self.assertNotIn('PRIVATE-ADMIN-TEST',client.get('/detail/'+student).text)
            self.assertNotIn('PRIVATE-ADMIN-TEST',client.get('/bimbingan').text)
            def exported(params={}):return list(csv.DictReader(io.StringIO(client.get('/export',params=params).text.lstrip('\ufeff'))))
            self.assertEqual(len(exported()),874)
            filtered=exported({'advisor':pa});self.assertEqual(len(filtered),n);self.assertTrue(all(x['Dosen PA']==pa for x in filtered))
            self.assertEqual(len(exported({'advisor':'__unassigned__'})),unassigned)
            t=token(client.get('/dashboard'))
            self.assertIn('Prediksi seluruh mahasiswa',client.get('/prediksi').text)
            self.assertIn('Prioritas Pendampingan per Dosen PA',client.get('/dashboard').text)
            self.assertIn('Risiko / diprediksi',client.get('/dosen').text)
            from app import sanitize,advisor_rank,prediction_summary
            from db import decode
            from model_runtime import load_model,reason
            model=load_model()
            with connect() as db:
                raw=db.execute('SELECT * FROM students').fetchall()
                expected=sum(not reason(model,decode(r)) for r in raw)
                db.execute('UPDATE students SET prediction=NULL,pred_model=NULL,pred_at=NULL')
                alert_count=db.execute('SELECT COUNT(*) FROM alerts').fetchone()[0]
            self.assertEqual(client.post('/predict',data={'csrf':'bad'}).status_code,403)
            self.assertEqual(client.post('/predict',data={'csrf':t},follow_redirects=False).status_code,303)
            with connect() as db:
                rows=[sanitize(decode(r)) for r in db.execute('SELECT * FROM students')]
                summary=prediction_summary(rows);ranking=advisor_rank(rows)
                self.assertEqual(summary['predicted'],expected)
                self.assertEqual(summary['total'],874)
                self.assertEqual(summary['pending'],874-expected)
                self.assertAlmostEqual(summary['safe_rate']+summary['risk_rate'],1)
                self.assertEqual([d['risk'] for d in ranking],sorted([d['risk'] for d in ranking],reverse=True))
                self.assertEqual(sum(d['risk'] for d in ranking),sum(s['pred']=='Berisiko' and bool(s['Dosen_PA']) for s in rows))
                self.assertEqual(db.execute('SELECT COUNT(*) FROM alerts').fetchone()[0],alert_count)
                self.assertEqual(db.execute('SELECT COUNT(*) FROM students WHERE cohort>=2025 AND prediction IS NOT NULL').fetchone()[0],0)
                print('V3 summary:',summary, 'Top risk count:',ranking[0]['risk'])
            self.assertEqual(client.post('/predict',data={'csrf':t,'nim':foreign},follow_redirects=False).status_code,303)
            for path,fields in [('/repeat/'+student,{'repeat':0,'verified':'yes'}),('/note/'+student,{'body':'no'}),('/alert/'+str(alert),{'status':'Sudah ditindaklanjuti'}),('/read-notifications',{})]:self.assertEqual(client.post(path,data={'csrf':t}|fields).status_code,403,path)
            client.post('/logout',data={'csrf':t})
            self.assertEqual(client.get('/dosen',follow_redirects=False).status_code,303)
            creds=(DB.parent/'AKUN_DEMO.txt').read_text().splitlines();self.assertEqual(login('dosen','DOSEN-DEMO',creds[2].split(': ',1)[1]).status_code,303);self.assertEqual(client.get('/dosen').status_code,404)
            t=token(client.get('/dashboard'));client.post('/logout',data={'csrf':t});self.assertEqual(login('mahasiswa',creds[5].split(': ',1)[1],creds[6].split(': ',1)[1]).status_code,303);self.assertEqual(client.get('/dosen').status_code,404)
    def test_upgrade_existing_database(self):
        init()
        with connect() as db:
            before=[tuple(r) for r in db.execute("SELECT id,role,login,password FROM users WHERE role!='admin' ORDER BY id")];total=db.execute('SELECT count(*) FROM students').fetchone()[0];db.execute("DELETE FROM users WHERE role='admin'")
        init()
        with connect() as db:
            self.assertEqual(before,[tuple(r) for r in db.execute("SELECT id,role,login,password FROM users WHERE role!='admin' ORDER BY id")]);self.assertEqual(total,db.execute('SELECT count(*) FROM students').fetchone()[0]);self.assertEqual(1,db.execute("SELECT count(*) FROM users WHERE role='admin'").fetchone()[0])
if __name__=='__main__':unittest.main()
