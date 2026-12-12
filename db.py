import csv,json,sqlite3,hashlib,secrets,os
from pathlib import Path
from collections import Counter
from contextlib import contextmanager
from model_runtime import load_model,reason,probability
ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get('MONITOR_DB',str(ROOT/'instance/monitor.db')))
@contextmanager
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True);c=sqlite3.connect(DB);c.row_factory=sqlite3.Row;c.execute('PRAGMA foreign_keys=ON')
    try:
        with c:yield c
    finally:c.close()

def hash_password(p,salt=None):
    salt=salt or secrets.token_hex(16);return salt+'$'+hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(salt),310000).hex()
def verify_password(p,h):return secrets.compare_digest(hash_password(p,h.split('$')[0]),h)
def decode(r):
    x=json.loads(r['data']);x['prediction']=r['prediction'];x['pred_model']=r['pred_model'];x['pred_at']=r['pred_at'];return x

def import_rows():
    rows=[]
    for path in sorted((ROOT/'data').glob('Data_*.csv')):
        with path.open(encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f):
                x={k:(v.strip() or None) for k,v in r.items()};x['Angkatan']=int(x['Angkatan'])
                for k,v in list(x.items()):
                    if k.startswith(('IPS_','IPK_','SKS_','Nilai_')):x[k]=float(v) if v is not None else None
                x['Jml_MK_Mengulang']=None;rows.append(x)
    return rows

def create_account(c,role,ref,login=None,password=None):
    if role=='dosen':
        if not c.execute('SELECT 1 FROM students WHERE advisor=?',(ref,)).fetchone():raise ValueError('Dosen tidak ditemukan.')
    elif role=='mahasiswa':
        if not c.execute('SELECT 1 FROM students WHERE nim=?',(ref,)).fetchone():raise ValueError('NIM tidak ditemukan.')
        login=ref
    elif role=='admin':
        ref='Administrator';login=login or 'ADMIN-DEMO'
    else:raise ValueError('Role tidak valid')
    if not login:raise ValueError('ID akun dosen diperlukan.')
    password=password or secrets.token_urlsafe(12)
    if len(password)<10:raise ValueError('Minimal 10 karakter.')
    c.execute('INSERT INTO users(role,login,ref,password) VALUES(?,?,?,?) ON CONFLICT(role,login) DO UPDATE SET password=excluded.password,ref=excluded.ref',(role,login,ref,hash_password(password)));return login,password

def run_predictions(c,rows,m):
    from datetime import datetime,timezone
    count=0
    for row in rows:
        x=decode(row)
        if reason(m,x):continue
        p=probability(m,x);nim=x['NIM'];at=datetime.now(timezone.utc).isoformat(timespec='seconds')
        c.execute('UPDATE students SET prediction=?,pred_model=?,pred_at=? WHERE nim=?',(p,m['id'],at,nim));count+=1
        if p>=m['threshold'] and x.get('Dosen_PA'):
            # Satu peringatan untuk satu snapshot prediksi/model; tidak duplikat saat diulang.
            c.execute('INSERT OR IGNORE INTO alerts(nim,advisor,model,risk,created) VALUES(?,?,?,?,?)',(nim,x['Dosen_PA'],m['id'],p,at));c.execute('UPDATE alerts SET risk=? WHERE nim=? AND model=?',(p,nim,m['id']))
    return count

def ensure_admin(c):
    # Tambahkan akun admin pada database baru maupun lama tanpa mereset akun/data.
    if c.execute("SELECT 1 FROM users WHERE role='admin'").fetchone():return
    login,password=create_account(c,'admin','Administrator','ADMIN-DEMO')
    path=DB.parent/'AKUN_ADMIN.txt'
    path.write_text(f'AKUN ADMIN LOKAL SIMULASI (rahasia; jangan unggah)\nAdmin: {login}\nSandi: {password}\n',encoding='utf-8');os.chmod(path,0o600)
    print('Akun admin dibuat di',path)

def init():
    with connect() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS students(nim TEXT PRIMARY KEY, advisor TEXT, cohort INTEGER, class TEXT, data TEXT NOT NULL, prediction REAL, pred_model TEXT,pred_at TEXT);
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,role TEXT NOT NULL,login TEXT NOT NULL,ref TEXT NOT NULL,password TEXT NOT NULL, UNIQUE(role,login));
        CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY,nim TEXT REFERENCES students(nim),advisor TEXT,model TEXT,risk REAL,created TEXT,status TEXT DEFAULT 'Belum ditindaklanjuti',read_at TEXT,UNIQUE(nim,model));
        CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY,nim TEXT REFERENCES students(nim),advisor TEXT,body TEXT,scheduled TEXT,shared INTEGER,created TEXT,read_at TEXT);
        CREATE INDEX IF NOT EXISTS idx_advisor ON students(advisor); CREATE INDEX IF NOT EXISTS idx_notes ON notes(nim);''')
        if c.execute('SELECT COUNT(*) FROM students').fetchone()[0]:
            ensure_admin(c);return
        expected=('Data_2018_2024_Simulasi.csv','Data_2025_2026_Simulasi.csv')
        missing=[name for name in expected if not (ROOT/'data'/name).is_file()]
        if missing:raise RuntimeError('Dataset lokal belum tersedia: '+', '.join(missing)+'. Salin CSV asli ke folder data/ (lihat data/README.md).')
        data=import_rows()
        if not data or not any(x.get('Dosen_PA') for x in data):raise RuntimeError('Dataset kosong atau tidak memiliki Dosen_PA untuk akun demo.')
        c.executemany('INSERT INTO students(nim,advisor,cohort,class,data) VALUES(?,?,?,?,?)',[(x['NIM'],x['Dosen_PA'],x['Angkatan'],x['Kelas'],json.dumps(x,ensure_ascii=False)) for x in data]);m=load_model();run_predictions(c,c.execute('SELECT * FROM students').fetchall(),m)
        # Akun demo lokal, unik, tanpa NIP palsu yang diklaim resmi.
        advisor=c.execute('SELECT advisor,COUNT(*) n FROM alerts GROUP BY advisor ORDER BY n DESC,advisor LIMIT 1').fetchone()
        if not advisor:advisor=c.execute('SELECT advisor,COUNT(*) n FROM students WHERE advisor IS NOT NULL GROUP BY advisor ORDER BY n DESC LIMIT 1').fetchone()
        pa=advisor['advisor'];student=c.execute('SELECT nim FROM students WHERE advisor=? ORDER BY prediction DESC LIMIT 1',(pa,)).fetchone()['nim']
        l,p=create_account(c,'dosen',pa,'DOSEN-DEMO');l2,p2=create_account(c,'mahasiswa',student)
        path=DB.parent/'AKUN_DEMO.txt';path.write_text(f'AKUN LOKAL SIMULASI (rahasia; jangan unggah)\nDosen: {l}\nSandi: {p}\nDosen PA: {pa}\n\nMahasiswa: {l2}\nSandi: {p2}\n',encoding='utf-8');os.chmod(path,0o600)
        print('Akun demo dibuat di',path)
        ensure_admin(c)
