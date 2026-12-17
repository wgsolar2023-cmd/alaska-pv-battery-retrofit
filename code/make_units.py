"""Build units.csv: diesel unit list for each plant.
Source 1: AEA 2021 powerhouse assessment, per-unit kW, from the AEDG Data Pond (Zenodo 10.5281/zenodo.23424721, CC BY 4.0),
          files generators.csv and plants.geojson in ../数据 (or $AEDG_DIR).
Source 2: Form EIA-860 (eia860_units.csv, 0.1 MW resolution) where source 1 has no assessment units or they do not cover the reported peak.
Rule: internal-combustion units, not retired, nameplate > 0. Units in service (OP, SB) are used; if these are fewer than two
      or do not cover the reported peak load, units listed as out of service (OS) are included as well (ALL_UNITS=1 always includes them)."""
import os,re,json,pandas as pd,run_model as M
H=os.path.dirname(os.path.abspath(__file__)); G=os.environ.get('AEDG_DIR',H+'/../数据'); ALL=bool(os.environ.get('ALL_UNITS'))
ALIAS={'Chenega':'Chenega Bay','Slana':'Slana Generating Station'}
key=lambda s:re.sub(r'[^a-z]','',str(s).lower())
def main():
    I=M.inputs(); g=pd.read_csv(G+'/generators.csv'); p=pd.DataFrame([f['properties'] for f in json.load(open(G+'/plants.geojson'))['features']]); pk_=p.name.map(key)
    E=pd.read_csv(H+'/eia860_units.csv',index_col=0); rows=[]
    for c in M.C:
        m=p[pk_==key(ALIAS.get(c,c))]; a=g[g.aea_plant_id.isin(m.aea_plant_id)&(g.prime_mover=='IC')&~g.source.isin(['EIA860','EIA-860'])&(g.nameplate_capacity_mw>0)&(g.status!='RE')].sort_values('nameplate_capacity_mw')
        kw=lambda q:sorted((q.nameplate_capacity_mw*1000).round().tolist()); allu=kw(a); act=kw(a[a.status.isin(['OP','SB'])]); pk=I[c]['pk']; U,src=None,'imputed'
        if allu and sum(allu)>=pk: U=allu if ALL or sum(act)<pk or len(act)<2 else act; src='AEA 2021'
        elif c in E.index: U=[float(x) for x in str(E.units_kw[c]).split(',')]; src='EIA-860'
        rows.append(dict(community=c,source=src,units_kw=','.join(str(int(x)) for x in U) if U else '',smallest_kw=min(U) if U else '',n_units=len(U) if U else 0,aea_units_kw=','.join(str(int(x)) for x in allu),aea_status=','.join(a.status)))
    t=pd.DataFrame(rows).set_index('community'); t.to_csv(H+'/units.csv'); print(t.source.value_counts().to_dict())
if __name__=='__main__': main()
