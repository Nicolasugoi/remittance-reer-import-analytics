"""Immutable source audit and explicit country-year measurement pipeline."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
KEY = ['ISO3', 'Year']
MAPS = {
 'wdi.csv': {
  'Domestic credit to private sector by banks (% of GDP)':'DC',
  'Domestic credit to private sector (% of GDP)':'credit_private',
  'Domestic credit provided by financial sector (% of GDP)':'credit_financial',
  'Net barter terms of trade index (2015 = 100)':'TOT',
  'GDP (current US$)':'GDP_USD', 'GDP (constant 2015 US$)':'GDP_real',
  'GDP per capita (current US$)':'GDPpc_USD', 'GDP per capita (constant 2015 US$)':'GDPpc_real',
  'General government final consumption expenditure (% of GDP)':'gov',
  'Real interest rate (%)':'interest', 'Imports of goods and services (% of GDP)':'gs_share_wdi',
  'Goods imports (BoP, current US$)':'goods_value', 'Trade (% of GDP)':'OPEN',
  'Import volume index (2015 = 100)':'goods_volume', 'Goods imports (% of GDP)':'goods_share_supplied'},
 'import data.csv': {'Imports of goods and services (% of GDP)':'gs_share',
  'Imports of goods and services (current US$)':'gs_nominal',
  'Imports of goods and services (constant 2015 US$)':'gs_real'},
 'remittance.csv': {'Remittance inflows (US$ million)':'remit_musd'},
 'NEER REER.csv': {x:x for x in ['NEER_65','REER_65','NEER_170','REER_170']},
 'FinData-complete-dataset.csv': {x:x for x in ['OFD','Financial Institution','FI_eff','Banks','FI_access','FI_depth',
  'Bank net interest margin (%)','Bank cost-to-income ratio (%)','Bank return on assets (%)',
  'Bank overheads to total assets (%)','Bank lending-deposit spread (percentage points)',
  'Average cost of sending USD 200 to the country (% of amount sent)',
  'Private credit by deposit money banks to GDP (%)']},
 'Ilzetzki Reinhart Rogoff ex rate regime.csv': {'Fine_code':'Fine_code','Coarse_Code':'Coarse_Code'},
 'IMF region and group.csv': {x:x for x in ['Development_Status','EMDE_Geo_Region','Currency_Union','Region_bloc','Global_Club','Vulnerability_Group','Code']},
 'income classification.csv': {'Income Group':'Income Group'}
}
SOURCES = {n:f'S{i+1}' for i,n in enumerate(MAPS)}
TEXT = {'Development_Status','EMDE_Geo_Region','Currency_Union','Region_bloc','Global_Club','Vulnerability_Group','Income Group'}


def save_json(path, data):
    def default(v):
        if isinstance(v, np.bool_): return bool(v)
        if isinstance(v, (np.integer,)): return int(v)
        if isinstance(v, (np.floating,)): return float(v)
        if isinstance(v, np.ndarray): return v.tolist()
        if isinstance(v, Path): return str(v)
        raise TypeError(type(v).__name__)
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False, default=default), encoding='utf-8')


def exact_lag(frame, field, lag=1):
    prior = frame[KEY+[field]].copy()
    prior['Year'] += lag
    return frame[KEY].merge(prior, on=KEY, how='left', validate='one_to_one')[field].set_axis(frame.index)


def keyed_join(left, right):
    return left.merge(right,on=KEY,how='left',validate='one_to_one')


def transforms(frame):
    d = frame.copy()
    for src, dst in [('REER_170','q'),('REER_65','q65'),('NEER_170','n170'),('NEER_65','n65'),
                     ('goods_volume','m'),('gs_real','m_gs_real'),('GDP_real','Y'),('GDPpc_real','ln_gdppc'),('TOT','ln_TOT')]:
        if src in d:
            d[dst] = np.log(d[src].where(d[src] > 0))
    for src,dst in [('FI_eff','C'),('FI_depth','Cdepth')]:
        if src in d: d[dst] = d[src]/100 - .5
    if {'remit_musd','GDP_USD'} <= set(d):
        d['R'] = 100*d.remit_musd*1e6/d.GDP_USD.where(d.GDP_USD>0)
    if {'goods_value','GDP_USD'} <= set(d):
        d['goods_share'] = 100*d.goods_value/d.GDP_USD.where(d.GDP_USD>0)
    if {'R','C'} <= set(d): d['RC'] = d.R*d.C
    if {'R','Cdepth'} <= set(d): d['RCdepth'] = d.R*d.Cdepth
    if 'Coarse_Code' in d:
        d['regime3'] = d.Coarse_Code.map({1:'Fixed',2:'Intermediate',3:'Intermediate',4:'Floating'})
        d['Fixed'] = (d.Coarse_Code == 1).astype(float).where(d.regime3.notna())
        d['Intermediate'] = d.Coarse_Code.isin([2,3]).astype(float).where(d.regime3.notna())
        if 'R' in d:
            d['RFixed'] = d.R*d.Fixed
            d['RIntermediate'] = d.R*d.Intermediate
    return d


def suspect_variant(frame):
    d = frame.copy()
    decisions = []
    for col in ['gov','OPEN','gs_nominal','gs_share','gs_share_wdi']:
        if col not in d: continue
        mask = (d.ISO3=='VEN') & d.Year.between(2000,2011) & d[col].eq(0)
        for _, row in d.loc[mask,KEY+[col]].iterrows():
            decisions.append({'issue':'M05','ISO3':row.ISO3,'Year':int(row.Year),'field':col,'before':0.,'after':'missing',
                              'reason':'suspect zero conflicting with positive real/merchandise imports; source preserved'})
        d.loc[mask,col] = np.nan
        state = col+'__state'
        if state in d: d.loc[mask,state] = 'suspect_as_missing_M05'
    return d, decisions


def build_panel():
    (ROOT/'outputs/audit').mkdir(parents=True,exist_ok=True)
    manifest = pd.read_csv(ROOT/'spec/source_manifest.csv')
    raw, audits, conversions = {}, [], []
    for _, meta in manifest.iterrows():
        p = ROOT/'data/raw'/meta['file']
        blob = p.read_bytes()
        digest = hashlib.sha256(blob).hexdigest()
        assert digest == meta.sha256, f'Hash mismatch {p.name}'
        assert len(blob) == meta.bytes
        d = pd.read_csv(p,encoding='cp1252',keep_default_na=False,na_values=[''])
        assert d.shape == (int(meta.rows),int(meta.columns)), p.name
        assert set(KEY+list(MAPS[p.name])) <= set(d), f'Schema changed: {p.name}'
        d.ISO3 = d.ISO3.astype('string').str.strip().str.upper()
        d.Year = pd.to_numeric(d.Year,errors='raise').astype(int)
        if 'Country' in d: d.Country = d.Country.str.strip()
        blank = d.ISO3.isna() | d.ISO3.eq('')
        assert not d.loc[~blank].duplicated(KEY).any(), f'Duplicate keys in {p.name}'
        for field in MAPS[p.name]:
            if field in TEXT: continue
            numeric = pd.to_numeric(d[field],errors='coerce')
            bad = d[field].notna() & numeric.isna()
            for _,row in d.loc[bad,KEY+[field]].iterrows():
                conversions.append({'file':p.name,'field':field,'ISO3':row.ISO3,'Year':int(row.Year),'token':str(row[field])})
            d[field] = numeric
        raw[p.name] = d
        audits.append({'source':SOURCES[p.name],'file':p.name,'sha256':digest,'bytes':len(blob),
                       'rows':len(d),'columns':d.shape[1],'economies':d.ISO3.nunique(),
                       'min_year':int(d.Year.min()),'max_year':int(d.Year.max()),'blank_ISO3':int(blank.sum()),
                       'encoding':'cp1252 (ASCII-compatible where documented)','hash_match':True})
    # A token that is not a documented source null must be handled explicitly.
    assert not conversions, f'Unparsed numeric tokens: {conversions[:5]}'
    wb = json.loads((ROOT/'reference_external/worldbank_countries.json').read_text(encoding='utf-8-sig'))[1]
    country = {x['id']:x['name'] for x in wb if x['region']['value'] != 'Aggregates'}
    aggregate = {x['id'] for x in wb if x['region']['value'] == 'Aggregates'} | {'EMU'}
    country['TWN'] = 'Taiwan, China'  # separate economy in FinData/IRR, not in current WB country API
    country['AIA'] = 'Anguilla'  # separate territory in IRR; not a WB API aggregate
    country['ANT'] = 'Netherlands Antilles (historical)'  # retain predecessor in source inventory, never splice to successors
    universe = set().union(*(set(d.ISO3.dropna()) for d in raw.values()))
    unknown = sorted(universe-set(country)-aggregate)
    assert not unknown, f'Unknown source codes require explicit review: {unknown}'
    codes = sorted(universe & set(country))
    panel = pd.MultiIndex.from_product([codes,range(2000,2025)],names=KEY).to_frame(index=False)
    panel['Country'] = panel.ISO3.map(country)
    for name,d in raw.items():
        src = SOURCES[name]
        good = d.ISO3.notna() & d.ISO3.isin(codes) & d.Year.between(2000,2024)
        selected = d.loc[good,KEY+list(MAPS[name])].rename(columns=MAPS[name]).copy()
        selected[src+'__present'] = True
        panel = keyed_join(panel,selected)
        panel[src+'__present'] = panel[src+'__present'].astype('boolean').fillna(False).astype(bool)
        for col in MAPS[name].values():
            state = np.where(~panel[src+'__present'],'source_row_absent',np.where(panel[col].isna(),'supplied_null','observed'))
            panel[col+'__state'] = state
        a = next(x for x in audits if x['file']==name)
        a.update({'country_rows_2000_2024':int(good.sum()),'aggregate_rows_all_years':int(d.ISO3.isin(aggregate).sum()),
                  'aggregate_codes':sorted(set(d.loc[d.ISO3.isin(aggregate),'ISO3']))})
    panel.loc[panel.remit_musd.isna() & panel['S3__present'],'remit_musd__state'] = 'supplied_null_recode_history_unverified_M02'
    panel['institutional_labels_copied_2023'] = panel.Year.ge(2024) & panel['S7__present']
    panel['income_year_alignment_unverified'] = panel['S8__present']
    for col in ['FI_eff','FI_depth','FI_access','OFD','Banks','Financial Institution']:
        assert panel[col].dropna().between(0,100).all(), f'Index outside 0–100: {col}'
    fine_map = {**dict.fromkeys(range(1,5),1), **dict.fromkeys(range(5,9),2), **dict.fromkeys(range(9,13),3),13:4,14:5,15:6}
    irr = panel.dropna(subset=['Fine_code','Coarse_Code'])
    assert irr.Fine_code.map(fine_map).eq(irr.Coarse_Code).all(), 'IRR recode conflict'
    original = transforms(panel)
    cleaned, decisions = suspect_variant(panel)
    cleaned = transforms(cleaned)
    for d in [original,cleaned]:
        for field in ['R','q','q65','m','Y','ln_gdppc','C','n170','n65']:
            d[field+'_lag1'] = exact_lag(d,field)
            d['d_'+field] = d[field]-d[field+'_lag1']
        d['RlagC'] = d.R_lag1*d.C
    imp = original
    valid = imp[['gs_share','gs_nominal','GDP_USD']].notna().all(axis=1) & imp.GDP_USD.gt(0)
    discrepancy = (imp.loc[valid,'gs_share']-100*imp.loc[valid,'gs_nominal']/imp.loc[valid,'GDP_USD']).abs()
    overlap = imp[['gs_share','gs_share_wdi']].notna().all(axis=1)
    base = imp.Year.eq(2015) & imp[['gs_real','gs_nominal']].notna().all(axis=1)
    internal = {'share_vs_nominal_GDP_n':int(valid.sum()),'share_vs_nominal_max_abs_pp':float(discrepancy.max()),
                'share_vs_nominal_above_0_01pp':int(discrepancy.gt(.01).sum()),
                'share_overlap_n':int(overlap.sum()),'share_overlap_max_abs_pp':float((imp.loc[overlap,'gs_share']-imp.loc[overlap,'gs_share_wdi']).abs().max()),
                '2015_base_n':int(base.sum()),'2015_base_max_absolute_USD':float((imp.loc[base,'gs_real']-imp.loc[base,'gs_nominal']).abs().max()),
                'CHN_real_gs_years_all_source':raw['import data.csv'].loc[lambda x:x.ISO3.eq('CHN')&x['Imports of goods and services (constant 2015 US$)'].notna(),'Year'].tolist(),
                'remit_null_count_raw':int(raw['remittance.csv']['Remittance inflows (US$ million)'].isna().sum()),
                'remit_zero_count_raw':int(raw['remittance.csv']['Remittance inflows (US$ million)'].eq(0).sum()),
                'all_null_remittance_economies':raw['remittance.csv'].groupby('ISO3')['Remittance inflows (US$ million)'].count().loc[lambda x:x.eq(0)].index.tolist()}
    audit = {'sources':audits,'country_universe':codes,'N_universe':len(codes),'country_year_universe':len(panel),
             'excluded_aggregate_codes':sorted(universe & aggregate),'unknown_codes':unknown,'numeric_parse_failures':conversions,
             'internal_checks':internal,'decisions':decisions}
    (ROOT/'data/processed').mkdir(parents=True,exist_ok=True)
    original.to_csv(ROOT/'data/processed/panel_as_supplied.csv',index=False)
    cleaned.to_csv(ROOT/'data/processed/panel_suspect_missing.csv',index=False)
    pd.DataFrame(decisions).to_csv(ROOT/'outputs/audit/cell_decisions.csv',index=False)
    pd.DataFrame(audits).to_csv(ROOT/'outputs/audit/source_audit.csv',index=False)
    save_json(ROOT/'outputs/audit/audit.json',audit)
    # All source-cell states include pre-existing nulls and absent rows, not only recodes.
    provenance = []
    for name in MAPS:
        for col in MAPS[name].values():
            for state,n in cleaned[col+'__state'].value_counts().items():
                provenance.append({'source':SOURCES[name],'field':col,'state':state,'country_years':int(n)})
    pd.DataFrame(provenance).to_csv(ROOT/'outputs/audit/cell_state_counts.csv',index=False)
    return original,cleaned,audit


if __name__ == '__main__':
    _,_,a = build_panel()
    print(json.dumps({'N_universe':a['N_universe'],'checks':a['internal_checks'],'suspect_cells':len(a['decisions'])},indent=2))
