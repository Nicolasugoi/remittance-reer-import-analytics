"""Static FE estimators and exact-key model samples."""
import numpy as np
import pandas as pd
from scipy import stats
from linearmodels import PanelOLS


def select_sample(frame, dep, regressors):
    d = frame.copy()
    ledger = [{'filter':'country-year universe/restriction','remaining':len(d),'lost':0,'economies':d.ISO3.nunique()}]
    for field in [dep]+list(regressors):
        before = len(d)
        d = d.loc[d[field].notna() & np.isfinite(d[field])].copy()
        ledger.append({'filter':field,'remaining':len(d),'lost':before-len(d),'economies':d.ISO3.nunique()})
    return d.sort_values(['ISO3','Year']).reset_index(drop=True), ledger


def fit_fe(frame, dep, regressors, covariances=True):
    d = frame.set_index(['ISO3','Year']).sort_index()
    mod = PanelOLS(d[dep], d[list(regressors)], entity_effects=True,time_effects=True,drop_absorbed=True,check_rank=True)
    if not covariances:
        return mod.fit(cov_type='unadjusted')
    results = {'cluster':mod.fit(cov_type='clustered',cluster_entity=True,group_debias=True,debiased=True)}
    for b in [1,2,3]: results[f'DK{b}'] = mod.fit(cov_type='kernel',kernel='bartlett',bandwidth=b,debiased=True)
    return results


def linear_effect(result, weights):
    w = pd.Series(weights).reindex(result.params.index,fill_value=0).to_numpy()
    b = float(w@result.params)
    variance = float(w@result.cov.to_numpy()@w)
    se = np.sqrt(max(variance,0))
    crit = stats.t.ppf(.975,result.df_resid)
    p = 2*stats.t.sf(abs(b/se),result.df_resid) if se>0 else np.nan
    return {'estimate':b,'se':se,'lo':b-crit*se,'hi':b+crit*se,'p':p,'variance':variance}
