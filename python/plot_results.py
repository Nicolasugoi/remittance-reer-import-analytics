"""Create portfolio figures from committed results; never refit a model."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent


def main():
    out=ROOT/'reports/figures';out.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,
                         'axes.spines.right':False,'axes.labelcolor':'#243b46','text.color':'#243b46',
                         'axes.titleweight':'bold','figure.facecolor':'white','savefig.facecolor':'white',
                         'svg.fonttype':'none'})
    teal,slate='#087f8c','#6e7e91'
    cf=pd.read_csv(ROOT/'outputs/fe/coefficients.csv')
    boot=json.loads((ROOT/'outputs/transmission/FE_transmission.json').read_text())
    assert boot['draws_requested']==999 and boot['draws_usable']+boot['draws_failed']==999

    fig,axes=plt.subplots(1,2,figsize=(12,4.6))
    chart_rows=[]
    for ax,model,term,scale,title,xlabel in [
        (axes[0],'FE_Q_BASE','R',100,'Remittances → REER','REER change (%) per +1 pp remittances/GDP'),
        (axes[1],'FE_M_BASE','q',1,'REER → merchandise import volume','Import-volume change (%) per +1% REER')]:
        for y,cov,color in [(1,'cluster',teal),(0,'DK2',slate)]:
            row=cf.loc[cf.model.eq(model)&cf.term.eq(term)&cf.covariance.eq(cov)].iloc[0]
            b,lo,hi=scale*row.coef,scale*row.lo,scale*row.hi
            ax.errorbar(b,y,xerr=[[b-lo],[hi-b]],fmt='o',color=color,capsize=6,lw=2.2,markersize=7)
            chart_rows.append({'chart':'01_fe_uncertainty','model':model,'covariance':cov,'term':term,
                               'display_b':b,'display_lo':lo,'display_hi':hi,'scale':scale})
        ax.axvline(0,color='#a3afb4',ls='--',lw=1)
        ax.set(yticks=[1,0],yticklabels=['Country cluster','Driscoll–Kraay (2)'],ylim=(-.65,1.65),xlabel=xlabel,title=title)
        ax.grid(axis='x',alpha=.15)
    fig.suptitle('The first link remains imprecise',fontsize=18,x=.5,y=.98)
    fig.text(.07,.04,'Two-way fixed effects, 2005–2024. Bars: 95% CIs. Q: 2,409 observations / 131 economies; M: 2,468 / 136.\nConditional associations; different equation samples. DK bandwidth = 2 years; short-T inference remains limited.',fontsize=9)
    fig.tight_layout(rect=(0,.17,1,.91))
    for ext in ['png','svg']:fig.savefig(out/f'01_fe_uncertainty.{ext}',dpi=170)
    plt.close(fig)

    effects=sorted(boot['effects'],key=lambda x:x['FI_eff_0_100'])
    labels={'C_p25':'25th percentile','C_p50':'Median','C_p75':'75th percentile','C0_FIeff50':'Reference value'}
    fig,ax=plt.subplots(figsize=(10.5,5.5))
    for i,row in enumerate(effects):
        b,lo,hi=100*row['estimate'],100*row['lo_percentile'],100*row['hi_percentile']
        assert lo<0<hi, 'The portfolio headline must follow the actual interval'
        ax.errorbar(b,i,xerr=[[b-lo],[hi-b]],fmt='o',color=teal,capsize=5,lw=2,markersize=7)
        chart_rows.append({'chart':'02_transmission','FI_eff':row['FI_eff_0_100'],'display_b':b,'display_lo':lo,'display_hi':hi,'scale':100})
    ax.set(yticks=range(len(effects)),yticklabels=[f"FI_eff {r['FI_eff_0_100']:.1f}\n{labels[r['label']]}" for r in effects],
           xlabel='Approximate import-volume change (%) per +1 pp remittances/GDP',
           title='Transmission intervals include zero',ylim=(-.6,len(effects)-.4))
    ax.axvline(0,color=slate,ls='--',lw=1.2);ax.grid(axis='x',alpha=.15)
    fig.text(.04,.025,'Paired whole-country bootstrap: 999 usable draws, seed 20261104. Bars: percentile 95% intervals.\nBoth FE equations: the same 2,311 country-years / 130 economies. Model-based transmission, not causal mediation.',fontsize=9)
    fig.tight_layout(rect=(0,.14,1,1))
    for ext in ['png','svg']:fig.savefig(out/f'02_transmission.{ext}',dpi=170)
    plt.close(fig)

    fig,ax=plt.subplots(figsize=(12,5.2))
    labels=[];coverage_rows=[]
    for i,(model,country,label) in enumerate([
        ('FE_Q_BASE','CHN','China · REER baseline'),('FE_Q_BASE','VNM','Vietnam · REER baseline'),
        ('FE_M_BASE','CHN','China · imports with credit'),('FE_M_BASE','VNM','Vietnam · imports with credit'),
        ('FE_M_NODC_AVAILABLE','CHN','China · imports without credit'),('FE_M_NODC_AVAILABLE','VNM','Vietnam · imports without credit')]):
        sample=pd.read_csv(ROOT/'outputs/fe'/(model+'_sample.csv'))
        actual=set(sample.loc[sample.ISO3.eq(country),'Year'])
        labels.append(label)
        for year in range(2005,2025):
            used=year in actual
            ax.scatter(year,i,marker='o' if used else 'x',s=65,color=teal if used else '#b06c53',linewidths=1.6)
            coverage_rows.append({'model':model,'ISO3':country,'Year':year,'included':used})
    ax.set(yticks=range(6),yticklabels=labels,xticks=[2005,2010,2015,2020,2024],xlim=(2004.3,2024.7),xlabel='Actual contributing year',
           title='Missing credit removes Vietnam’s final two import years')
    ax.invert_yaxis();ax.grid(axis='x',alpha=.15)
    fig.text(.04,.025,'Filled dot: included country-year. Cross: absent from that model sample. No values were filled to recover coverage.\n2005–2024 model window, unweighted. Source: exact saved ISO3/year keys; 2023–2024 restored only in no-credit available sample.',fontsize=9)
    fig.tight_layout(rect=(0,.14,1,1))
    for ext in ['png','svg']:fig.savefig(out/f'03_sample_coverage.{ext}',dpi=170)
    plt.close(fig)
    pd.DataFrame(chart_rows).to_csv(out/'coefficient_plot_data.csv',index=False)
    pd.DataFrame(coverage_rows).to_csv(out/'coverage_plot_data.csv',index=False)
    assert sum(r['included'] for r in coverage_rows if r['model']=='FE_M_BASE' and r['ISO3']=='VNM')==18
    print('Created 3 PNG/SVG figures and their plotted numeric data from saved estimates.')


if __name__=='__main__':main()
