"""Model demo dari CSV, bukan model final penelitian. Jalankan untuk reproduksi."""
from pathlib import Path
import json, hashlib
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import RobustScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score, accuracy_score, recall_score
ROOT=Path(__file__).resolve().parent
FEATURES=[*(f'IPS_Semester_{i}' for i in range(1,5)), 'IPK_Semester_4','SKS_Kumulatif_Semester_4','Nilai_Algoritma_dan_Pemrograman','Nilai_Teknologi_Informasi','Nilai_Kecerdasan_Buatan']
def main():
    d=pd.read_csv(ROOT/'data/Data_2018_2024_Simulasi.csv')
    # Hanya data dengan basis prediksi sem 4 yang tersedia, label sintetis.
    d=d[d.Status_Akhir.isin(['LULUS','TIDAK']) & d.IPK_Semester_4.notna() & d.SKS_Kumulatif_Semester_4.notna() & d.IPS_Semester_4.notna()].copy()
    X=d[FEATURES].to_numpy(float); y=(d.Status_Akhir=='TIDAK').astype(int).to_numpy(); years=d.Angkatan.to_numpy()
    def fit(mask):
        imp=SimpleImputer(strategy='median').fit(X[mask]); sc=RobustScaler().fit(imp.transform(X[mask])); lr=LogisticRegression(C=.1,class_weight='balanced',max_iter=2000,random_state=42).fit(sc.transform(imp.transform(X[mask])),y[mask]); return imp,sc,lr
    def pred(parts,x):
        imp,sc,lr=parts; return lr.predict_proba(sc.transform(imp.transform(x)))[:,1]
    def logit(p):
        p=np.clip(p,1e-6,1-1e-6);return np.log(p/(1-p)).reshape(-1,1)
    pp=[]; yy=[]
    for t in [2019,2020,2021]:
        pp.extend(pred(fit(years<t),X[years==t]));yy.extend(y[years==t])
    cal=LogisticRegression(C=1,max_iter=1000).fit(logit(np.array(pp)),yy)
    imp,sc,lr=fit(years<=2021)
    out={'kind':'demo_csv','version':'demo-csv-v1','features':FEATURES,'median':imp.statistics_.tolist(),'center':sc.center_.tolist(),'scale':sc.scale_.tolist(),'coef':lr.coef_[0].tolist(),'intercept':float(lr.intercept_[0]),'cal_coef':float(cal.coef_[0,0]),'cal_intercept':float(cal.intercept_[0]),'threshold':.5,'train_end':2021,'train_n':int(sum(years<=2021)), 'synthetic':True,'source_sha256':hashlib.sha256((ROOT/'data/Data_2018_2024_Simulasi.csv').read_bytes()).hexdigest()}
    out['evaluation']={}
    for label,mask in [('2022',years==2022),('2023-2024',years>=2023)]:
        p=cal.predict_proba(logit(pred((imp,sc,lr),X[mask])))[:,1];out['evaluation'][label]={'n':int(sum(mask)),'ap':float(average_precision_score(y[mask],p)),'auc':float(roc_auc_score(y[mask],p)),'accuracy':float(accuracy_score(y[mask],p>=.5)),'recall':float(recall_score(y[mask],p>=.5))}
    (ROOT/'model/demo_model.json').write_text(json.dumps(out,indent=2)); print(json.dumps(out['evaluation'],indent=2))
if __name__=='__main__':main()
