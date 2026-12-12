from pathlib import Path
import json, math, hashlib
ROOT=Path(__file__).resolve().parent
BASE=[*(f'IPS_Semester_{i}' for i in range(1,5)), 'IPK_Semester_4','SKS_Kumulatif_Semester_4','Nilai_Algoritma_dan_Pemrograman','Nilai_Teknologi_Informasi','Nilai_Kecerdasan_Buatan']
REPEAT='Jml_MK_Mengulang'
def load_model():
    path=ROOT/'model/original_model.json'; path=path if path.exists() else ROOT/'model/demo_model.json'
    raw=path.read_bytes(); m=json.loads(raw); names=m['features']; n=len(names)
    expected=set(BASE)|({REPEAT} if path.name=='original_model.json' else set())
    if set(names)!=expected or n!=len(expected) or m.get('kind')!=('original_notebook' if path.name=='original_model.json' else 'demo_csv') or m['threshold']!=.5:raise ValueError('Model tidak sesuai skema.')
    for k in ('median','center','scale','coef'):
        if len(m[k])!=n or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in m[k]):raise ValueError('Parameter model tidak valid.')
    if min(m['scale'])<=0 or not all(math.isfinite(m[k]) for k in ('intercept','cal_coef','cal_intercept')):raise ValueError('Parameter model tidak valid.')
    m['id']=hashlib.sha256(raw).hexdigest();return m

def sigmoid(x):return 1/(1+math.exp(-max(-700,min(700,x))))
def probability(m,row):
    z=m['intercept']+sum(c*((row.get(f) if row.get(f) is not None else med)-cent)/sc for f,med,cent,sc,c in zip(m['features'],m['median'],m['center'],m['scale'],m['coef']))
    p=max(1e-6,min(1-1e-6,sigmoid(z)));return sigmoid(m['cal_intercept']+m['cal_coef']*math.log(p/(1-p)))
def reason(m,row):
    if not row.get('Status_Semester_4') or any(row.get(f) is None for f in ('IPS_Semester_4','IPK_Semester_4','SKS_Kumulatif_Semester_4')):return 'Data akhir semester 4 belum lengkap.'
    if m['kind']=='original_notebook' and row.get(REPEAT) is None:return 'Jumlah mata kuliah mengulang belum diverifikasi.'
    if m['kind']=='demo_csv' and row['Angkatan']<=m['train_end']:return 'Data pelatihan historis; prediksi demo tidak ditampilkan.'
    return None
