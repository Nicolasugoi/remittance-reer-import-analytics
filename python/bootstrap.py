"""Paired whole-country bootstrap using validated two-way within OLS."""
import numpy as np
import pandas as pd
from clean import ROOT, save_json
from register import QX,MX
from estimators import select_sample,fit_fe


def fast_fe(frame, dep, regressors):
    values = frame[[dep]+list(regressors)].to_numpy(dtype=float).copy()
    g = pd.factorize(frame.ISO3,sort=True)[0]
    t = pd.factorize(frame.Year,sort=True)[0]
    for _ in range(1000):
        before = values.copy()
        for idx in [g,t]:
            count = np.bincount(idx)
            for col in range(values.shape[1]):
                means = np.bincount(idx,weights=values[:,col])/count
                values[:,col] -= means[idx]
        if np.max(np.abs(values-before)) < 1e-12: break
    else: raise RuntimeError('Within demeaning did not converge')
    coef,_,rank,_ = np.linalg.lstsq(values[:,1:],values[:,0],rcond=None)
    if rank != len(regressors): raise ValueError('Bootstrap design rank deficient')
    if not np.isfinite(coef).all(): raise ValueError('Non-finite bootstrap coefficient')
    return coef


def resample_histories(frame, sampled_countries):
    pieces = []
    for fresh_id,country in enumerate(sampled_countries):
        copy = frame.loc[frame.ISO3.eq(country)].copy()
        copy.ISO3 = fresh_id
        pieces.append(copy)
    return pd.concat(pieces,ignore_index=True)


def run_bootstrap(panel):
    required = list(dict.fromkeys(['q','m']+QX+['RC']+MX))
    d,_ = select_sample(panel,'q',required)
    # These are precisely the FE_TX_Q / FE_TX_M keys.
    qx = QX+['RC']
    bq = fast_fe(d,'q',qx)
    bm = fast_fe(d,'m',MX)
    for dep,x,b in [('q',qx,bq),('m',MX,bm)]:
        check = fit_fe(d,dep,x,covariances=False)
        np.testing.assert_allclose(check.params,b,rtol=1e-8,atol=1e-10)
    c_values = {'C0_FIeff50':0., **{f'C_p{p}':float(d.C.quantile(p/100)) for p in [25,50,75]}}
    countries = np.array(sorted(d.ISO3.unique()))
    rng = np.random.default_rng(20261104)
    rows = []
    for draw in range(1,1000):
        sampled = rng.choice(countries,size=len(countries),replace=True)
        try:
            boot = resample_histories(d,sampled)
            q = fast_fe(boot,'q',qx)
            m = fast_fe(boot,'m',MX)
            a,h,b = q[qx.index('R')],q[qx.index('RC')],m[MX.index('q')]
            row = {'draw':draw,'status':'ok','a':a,'h':h,'b':b}
            for label,c in c_values.items(): row[label]=(a+h*c)*b
        except (ValueError,RuntimeError,np.linalg.LinAlgError) as error:
            row = {'draw':draw,'status':'failed','error':str(error)}
        rows.append(row)
        if draw%100 == 0: print(f'Paired bootstrap {draw}/999',flush=True)
    draws = pd.DataFrame(rows)
    usable = draws.loc[draws.status.eq('ok')]
    a,h,b = bq[qx.index('R')],bq[qx.index('RC')],bm[MX.index('q')]
    effects = []
    for label,c in c_values.items():
        effects.append({'label':label,'C':c,'FI_eff_0_100':100*(c+.5),'estimate':float((a+h*c)*b),
                        'bootstrap_se':float(usable[label].std(ddof=1)),
                        'lo_percentile':float(usable[label].quantile(.025)),'hi_percentile':float(usable[label].quantile(.975))})
    out = {'draws_requested':999,'draws_usable':len(usable),'draws_failed':999-len(usable),'seed':20261104,
           'countries':len(countries),'country_years':len(d),'year_min':int(d.Year.min()),'year_max':int(d.Year.max()),
           'a':float(a),'h':float(h),'b':float(b),'effects':effects,
           'bootstrap_covariance_a_h_b':usable[['a','h','b']].cov().to_dict(),
           'focal':{c:sorted(d.loc[d.ISO3.eq(c),'Year'].tolist()) for c in ['CHN','VNM']},
           'failed_draws':draws.loc[draws.status.ne('ok')].fillna('').to_dict('records')}
    draws.to_csv(ROOT/'outputs/transmission/bootstrap_draws.csv',index=False)
    d[['ISO3','Year']].to_csv(ROOT/'outputs/transmission/common_sample.csv',index=False)
    save_json(ROOT/'outputs/transmission/FE_transmission.json',out)
    return out
