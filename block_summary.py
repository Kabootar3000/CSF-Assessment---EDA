import pandas as pd
from pathlib import Path
p = Path(r'C:\Users\ADITYA\Desktop\assessment\CSF DATA.xlsx')
meta = ['BlockTownName', 'Arrtype', 'School_Name']

def clean_columns(cols):
    clean=[]
    seen={}
    for c in cols:
        if pd.isna(c):
            clean.append(c); continue
        s=str(c).strip()
        if s.startswith('M 101.1'):
            s=s.replace('M 101.1','M101.1')
        s=s.replace(' ','') if s not in meta else s
        if s in seen:
            suffix=1
            while f'{s}_{suffix}' in seen: suffix +=1
            s=f'{s}_{suffix}'
        seen[s]=True
        clean.append(s)
    return clean

def load(sheet):
    df=pd.read_excel(p,sheet_name=sheet, header=2)
    df.columns=clean_columns(df.columns)
    inds=[c for c in df.columns if c not in meta]
    df[inds]=df[inds].apply(pd.to_numeric,errors='coerce')
    return df, inds
apr,inds=load('April')
may,inds2=load('May')
common_inds=[i for i in inds if i in inds2]
for s,df in [('April',apr),('May',may)]:
    print('===',s,'===')
    block= df.groupby('BlockTownName')[common_inds].mean()
    zero_rate = df.groupby('BlockTownName')[common_inds].apply(lambda x: (x==0).sum().sum() / (len(common_inds) * len(x)) * 100)
    summary = pd.DataFrame({
        'avg_score': block.mean(axis=1),
        'zero_rate_pct': zero_rate,
        'num_schools': df.groupby('BlockTownName').size()
    }).sort_values('avg_score', ascending=False)
    print(summary.to_string())
    print()
print('=== improvement April->May ===')
block_apr = apr.groupby('BlockTownName')[common_inds].mean()
block_may = may.groupby('BlockTownName')[common_inds].mean()
trend = (block_may.mean(axis=1) - block_apr.mean(axis=1)).sort_values(ascending=False)
print(trend.to_string())
print()
# indicator zero rates by block for worst indicators in April
worst_inds= ['H106.1','H108.1','H108.3','M207.1','M301.1','M301.4','M201.3','H211','H208']
print('=== top blocks with highest zero rate on worst indicators (April) ===')
for ind in worst_inds:
    if ind in common_inds:
        z = apr.groupby('BlockTownName')[ind].apply(lambda s:(s==0).mean()*100)
        print(ind, z.sort_values(ascending=False).head(3).to_string())
print('=== top blocks with highest zero rate on worst indicators (May) ===')
for ind in worst_inds:
    if ind in common_inds:
        z = may.groupby('BlockTownName')[ind].apply(lambda s:(s==0).mean()*100)
        print(ind, z.sort_values(ascending=False).head(3).to_string())
