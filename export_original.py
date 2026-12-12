"""Konversi HANYA joblib tepercaya hasil notebook sendiri. Joblib dapat mengeksekusi kode."""
import argparse,json,hashlib
from pathlib import Path
import joblib,numpy as np
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import RobustScaler
from sklearn.feature_selection import SelectKBest
from sklearn.linear_model import LogisticRegression
from model_runtime import probability,BASE,REPEAT
MAPPING={**{f'ips_sem{i}':f'IPS_Semester_{i}' for i in range(1,5)},'ipk_sem4':'IPK_Semester_4','sks_kumulatif_sem4':'SKS_Kumulatif_Semester_4','jml_mk_mengulang':REPEAT,'nilai_algoritma_pemrograman':'Nilai_Algoritma_dan_Pemrograman','nilai_teknologi_informasi':'Nilai_Teknologi_Informasi','nilai_kecerdasan_buatan':'Nilai_Kecerdasan_Buatan'}
def main():
    p=argparse.ArgumentParser();p.add_argument('artifact',type=Path);p.add_argument('--trust-local-joblib',action='store_true');a=p.parse_args()
    if not a.trust_local_joblib:p.error('Gunakan --trust-local-joblib hanya untuk artefak tepercaya milik sendiri.')
    b=joblib.load(a.artifact)
    imp,sc,sel=b['steps'];lr=b['model'];cal=b['cal']
    assert isinstance(imp,SimpleImputer) and imp.strategy=='median' and not imp.add_indicator and isinstance(sc,RobustScaler) and isinstance(sel,SelectKBest) and isinstance(lr,LogisticRegression) and isinstance(cal,LogisticRegression)
    assert list(lr.classes_)==[0,1] and list(cal.classes_)==[0,1] and b['threshold']==.5
    ids=sel.get_support(indices=True); names=[b['cols'][i] for i in ids];assert names==b['names'] and set(names)==set(MAPPING)
    m=dict(kind='original_notebook',version='notebook-final',features=[MAPPING[n] for n in names],median=imp.statistics_[ids].tolist(),center=sc.center_[ids].tolist(),scale=sc.scale_[ids].tolist(),coef=lr.coef_[0].tolist(),intercept=float(lr.intercept_[0]),cal_coef=float(cal.coef_[0,0]),cal_intercept=float(cal.intercept_[0]),threshold=.5,synthetic=True,source_sha256=hashlib.sha256(a.artifact.read_bytes()).hexdigest())
    rng=np.random.default_rng(42); x=np.tile(imp.statistics_,(32,1))+rng.normal(size=(32,len(imp.statistics_)));x[0,ids[0]]=np.nan
    z=x
    for s in b['steps']:z=s.transform(z)
    p=np.clip(lr.predict_proba(z)[:,1],1e-6,1-1e-6);ref=cal.predict_proba(np.log(p/(1-p)).reshape(-1,1))[:,1]
    ours=[probability(m,{MAPPING[n]:None if np.isnan(v[i]) else float(v[i]) for n,i in zip(names,ids)}) for v in x]
    assert np.allclose(ref,ours,atol=1e-10,rtol=0)
    path=Path(__file__).resolve().parent/'model/original_model.json';path.write_text(json.dumps(m,indent=2));print('Model asli diekspor; selisih maksimum',max(abs(ref-ours)))
if __name__=='__main__':main()
