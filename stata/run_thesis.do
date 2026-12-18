* Chuong trinh uoc luong Stata 17 - KLTN Kieu hoi, REER va Nhap khau hang hoa
version 17
clear all
capture restore, not
set more off

local root "."
local code "`root'/data"
local out  "`root'/outputs"
capture mkdir "`out'"

foreach pkg in xttest3 xtserial xtcd2 xtscc xtabond2 {
    capture which `pkg'
    if _rc ssc install `pkg', replace
}

capture log close _all
log using "`out'/stata_output.smcl", smcl replace name(master)

* 1. Thong ke mo ta va phan nhom (Muc 4.3.1: Bang 4.3 & 4.4)
di _n "--- 1. Thong ke mo ta va phan nhom ---"
import delimited using "`code'/final.csv", varnames(1) case(preserve) asdouble encoding("UTF-8") clear
isid country_id Year
xtset country_id Year

local qx R C ln_gdppc gov OPEN ln_TOT
local mx q R C DC Y

forvalues yr = 2000/2024 {
    gen byte yr`yr' = (Year == `yr')
}
gen double dq = D.q
gen double absdq = abs(dq)
gen double ln_remit_usd = ln(remit_musd) if remit_musd > 0

tabstat R q m C ln_gdppc gov OPEN ln_TOT Y DC, statistics(n mean sd p50 min max) columns(statistics)
foreach v in R q m C ln_gdppc gov OPEN ln_TOT Y DC {
    summarize `v', detail
    xtsum `v'
}

tempfile panel common plan
save `panel'

foreach v in R q m {
    bysort country_id: egen double avg_`v' = mean(`v') if inrange(Year, 2005, 2024)
    gen double w_`v' = `v' - avg_`v' if inrange(Year, 2005, 2024)
}
preserve
keep if sample_common
foreach group in income_group regime3 {
    local change dq
    if "`group'" == "regime3" local change absdq
    encode `group', gen(g)
    egen flag = tag(g country_id) if !missing(g)
    tabstat R `change', by(g) statistics(n mean median)
    tabulate g if flag == 1
    foreach v in R `change' {
        kwallis `v', by(g)
        oneway `v' g
    }
    drop g flag
}
bysort income_group: pwcorr w_R w_q w_m, sig obs
encode income_group, gen(inc)
bysort country_id: egen modal_income = mode(inc), minmode
bysort country_id: gen n_years = _N
keep if n_years >= 8
statsby rho = r(rho), by(country_id modal_income) clear: correlate R q
tabstat rho, by(modal_income) statistics(n median)
kwallis rho, by(modal_income)
restore
drop w_R w_q w_m avg_R avg_q avg_m

* 2. Tuong quan va VIF noi bo hai chieu (Muc 4.3.2: Phu luc B)
di _n "--- 2. Tuong quan Pearson va Within VIF ---"
foreach eq in q m {
    local x `qx'
    if "`eq'" == "m" local x `mx'
    correlate `eq' `x' if sample_`eq'
    local residuals
    foreach v of local x {
        quietly areg `v' i.Year if sample_`eq', absorb(country_id)
        quietly predict double w_`v' if e(sample), residuals
        local residuals `residuals' w_`v'
    }
    foreach col of local residuals {
        local rest : list residuals - col
        quietly regress `col' `rest', noconstant
        di "Within VIF (`eq' - `col') = " %9.4f 1 / (1 - e(r2))
    }
    drop `residuals'
}

* 3. Kiem dinh chon mo hinh va khuyet tat (Muc 4.5.1: Bang 4.5)
di _n "--- 3. Kiem dinh chon mo hinh va khuyet tat ---"
foreach eq in q m {
    local x `qx'
    if "`eq'" == "m" local x `mx'

    quietly xtreg `eq' `x' i.Year if sample_`eq', fe
    estimates store fe_homo_`eq'
    di "F-test country FE (`eq'): F(" e(df_a) ", " e(df_r) ") = " %9.2f e(F_f)

    quietly xtreg `eq' `x' i.Year if sample_`eq', re sa
    estimates store re_homo_`eq'
    xttest0

    hausman fe_homo_`eq' re_homo_`eq', sigmaless

    preserve
    keep if sample_`eq'

    local mvars
    foreach v of local x {
        bysort country_id: egen double m_`v' = mean(`v')
        local mvars `mvars' m_`v'
    }
    quietly xtreg `eq' `x' `mvars' i.Year, re sa vce(cluster country_id)
    test `mvars'

    quietly xtreg `eq' `x' i.Year, fe vce(cluster country_id)
    testparm i.Year

    * Loc Ti >= 3 cho Modified Wald
    quietly xtreg `eq' `x' i.Year, fe
    predict double e_u, e
    bysort country_id: gen int Ti = _N
    gen double e2 = e_u^2
    quietly summarize e2, meanonly
    scalar s2_all = r(mean)
    bysort country_id: egen double s2_i = mean(e2)
    bysort country_id: egen double sum_dev2 = total((e2 - s2_i)^2)
    gen double Vi = sum_dev2 / (Ti * (Ti - 1)) if Ti >= 3
    egen byte tag_c = tag(country_id) if Ti >= 3 & Vi > 0
    gen double w_term = ((s2_i - s2_all)^2) / Vi if tag_c == 1
    quietly summarize w_term, meanonly
    di "Modified Wald (`eq', Ti>=3): chi2(" r(N) ") = " %12.2f r(sum)
    quietly xtreg `eq' `x' i.Year if Ti >= 3, fe
    capture noisily xttest3

    quietly xtreg `eq' `x', fe
    predict double e1w, e
    capture noisily xtcd2 e1w
    capture noisily xtcd2 e_u
    restore

    xtserial `eq' `x' yr2006-yr2024 if sample_`eq'
}

* 4. Uoc luong co so va so sanh 5 phuong phap (Bang 4.6, 4.7, 4.9)
di _n "--- 4. Uoc luong TWFE co so va doi chieu ---"
* dfadj: hieu chinh bac tu do sai so chuan cum
foreach eq in q m {
    local x `qx'
    if "`eq'" == "m" local x `mx'
    regress `eq' `x' if sample_`eq', vce(cluster country_id)
    xtreg   `eq' `x' i.Year if sample_`eq', re sa vce(cluster country_id)
    xtreg   `eq' `x' if sample_`eq', fe vce(cluster country_id) dfadj
    xtreg   `eq' `x' i.Year if sample_`eq', fe vce(cluster country_id) dfadj
    forvalues bw = 1/3 {
        xtscc `eq' `x' yr2006-yr2024 if sample_`eq', fe lag(`bw')
    }
}

* 5. Mau giao, tach REER va bootstrap (Bang 4.8, 4.11, C.6)
di _n "--- 5. Mau giao, tach REER va bootstrap ---"
use `panel', clear
keep if sample_common
save `common'

foreach dep in q n170 rp {
    xtreg `dep' `qx' i.Year, fe vce(cluster country_id) dfadj
    xtscc `dep' `qx' yr2006-yr2024, fe lag(2)
}
xtreg m `mx' i.Year, fe vce(cluster country_id) dfadj
xtscc m `mx' yr2006-yr2024, fe lag(2)

xtreg m n170 rp R C DC Y i.Year, fe vce(cluster country_id) dfadj
test n170 = rp
xtscc m n170 rp R C DC Y yr2006-yr2024, fe lag(2)
test n170 = rp

* Bootstrap cum theo quoc gia (999 luot)
capture program drop paths_one
program define paths_one, rclass
    args id
    tempname aq an ar b bn br cp
    quietly areg q R C ln_gdppc gov OPEN ln_TOT i.Year, absorb(`id')
    scalar `aq' = _b[R]
    quietly areg n170 R C ln_gdppc gov OPEN ln_TOT i.Year, absorb(`id')
    scalar `an' = _b[R]
    quietly areg rp R C ln_gdppc gov OPEN ln_TOT i.Year, absorb(`id')
    scalar `ar' = _b[R]
    quietly areg m q R C DC Y i.Year, absorb(`id')
    scalar `b'  = _b[q]
    scalar `cp' = _b[R]
    quietly areg m n170 rp R C DC Y i.Year, absorb(`id')
    scalar `bn' = _b[n170]
    scalar `br' = _b[rp]
    return scalar a        = `aq'
    return scalar b        = `b'
    return scalar direct   = `cp'
    return scalar ie       = `aq' * `b'
    return scalar nominal  = `an' * `b'
    return scalar price    = `ar' * `b'
    return scalar en       = `an' * `bn'
    return scalar ep       = `ar' * `br'
    return scalar expanded = `an' * `bn' + `ar' * `br'
end

paths_one country_id
return list

import delimited using "`code'/bootstrap_plan.csv", varnames(1) clear
reshape long slot, i(draw) j(copy_id)
rename slot country_id
isid draw copy_id
save `plan'

tempname post
tempfile draws
postfile `post' int draw double(a b direct ie nominal price en ep expanded) using `draws'
forvalues i = 1/999 {
    quietly use if draw == `i' using `plan', clear
    quietly joinby country_id using `common'
    quietly paths_one copy_id
    post `post' (`i') (r(a)) (r(b)) (r(direct)) (r(ie)) (r(nominal)) (r(price)) (r(en)) (r(ep)) (r(expanded))
}
postclose `post'

use `draws', clear
gen double difference = expanded - ie
correlate a b, covariance
foreach v in ie nominal price en ep expanded difference {
    summarize `v'
    sort `v'
    scalar lower = `v'[25]  + 0.95 * (`v'[26]  - `v'[25])
    scalar upper = `v'[974] + 0.05 * (`v'[975] - `v'[974])
    di "`v' 95% percentile CI: [" %10.6f lower " ; " %10.6f upper "]"
}

* 6. Kiem dinh do vung va LOCO (Bang 4.10)
di _n "--- 6. Kiem dinh do vung va LOCO ---"
* Winsorize noi suy tuyen tinh
capture program drop winsor_lin
program define winsor_lin
    syntax varlist, p(real)
    foreach v of local varlist {
        preserve
        keep if !missing(`v')
        sort `v'
        local n = _N
        local pos_lo = 1 + (`n' - 1) * `p'
        local idx_lo = floor(`pos_lo')
        scalar q_lo  = `v'[`idx_lo'] + (`pos_lo' - `idx_lo') * (`v'[`idx_lo' + 1] - `v'[`idx_lo'])
        local pos_hi = 1 + (`n' - 1) * (1 - `p')
        local idx_hi = floor(`pos_hi')
        scalar q_hi  = `v'[`idx_hi'] + (`pos_hi' - `idx_hi') * (`v'[`idx_hi' + 1] - `v'[`idx_hi'])
        restore
        quietly replace `v' = q_lo if `v' < q_lo & !missing(`v')
        quietly replace `v' = q_hi if `v' > q_hi & !missing(`v')
    }
end

use `panel', clear
foreach pct in 0.01 0.025 {
    preserve
    keep if sample_q
    winsor_lin q `qx', p(`pct')
    xtreg q `qx' i.Year, fe vce(cluster country_id) dfadj
    restore

    preserve
    keep if sample_m
    winsor_lin m `mx', p(`pct')
    xtreg m `mx' i.Year, fe vce(cluster country_id) dfadj
    restore

    preserve
    keep if sample_common
    winsor_lin q m n170 rp R C ln_gdppc gov OPEN ln_TOT DC Y, p(`pct')
    xtreg n170 `qx' i.Year, fe vce(cluster country_id) dfadj
    xtreg rp   `qx' i.Year, fe vce(cluster country_id) dfadj
    restore
}

foreach cond in `"ISO3 != "LBN""' `"Coarse_Code != 5"' `"!inlist(Year,2008,2009)"' ///
                `"!inlist(Year,2020,2021)"' `"Year <= 2019"' `"Year <= 2014"' `"Year >= 2015"' {
    xtreg q    `qx' i.Year if sample_q      & (`cond'), fe vce(cluster country_id) dfadj
    xtreg m    `mx' i.Year if sample_m      & (`cond'), fe vce(cluster country_id) dfadj
    xtreg n170 `qx' i.Year if sample_common & (`cond'), fe vce(cluster country_id) dfadj
    xtreg rp   `qx' i.Year if sample_common & (`cond'), fe vce(cluster country_id) dfadj
}

xtset country_id Year
gen double q_lag1 = L.q
xtreg q R_lag1 C ln_gdppc gov OPEN ln_TOT i.Year if sample_q & !missing(R_lag1),        fe vce(cluster country_id) dfadj
xtreg m q      R_lag1 C DC Y i.Year              if sample_m & !missing(R_lag1),        fe vce(cluster country_id) dfadj
xtreg m q_lag1 R_lag1 C DC Y i.Year              if sample_m & !missing(q_lag1, R_lag1), fe vce(cluster country_id) dfadj

tempname lq lm
tempfile lqf lmf
postfile `lq' str3 iso double(a) using `lqf'
levelsof ISO3 if sample_q, local(isos_q)
foreach c of local isos_q {
    quietly xtreg q `qx' i.Year if sample_q & ISO3 != "`c'", fe vce(cluster country_id) dfadj
    post `lq' ("`c'") (_b[R])
}
postclose `lq'
preserve
use `lqf', clear
summarize a, detail
restore

postfile `lm' str3 iso double(b cp) using `lmf'
levelsof ISO3 if sample_m, local(isos_m)
foreach c of local isos_m {
    quietly xtreg m `mx' i.Year if sample_m & ISO3 != "`c'", fe vce(cluster country_id) dfadj
    post `lm' ("`c'") (_b[q]) (_b[R])
}
postclose `lm'
preserve
use `lmf', clear
summarize b cp, detail
restore

* 7. Do vung bo tro va GMM (Phu luc C)
di _n "--- 7. Do vung bo tro va GMM ---"
use `common', clear
xtset country_id Year
foreach dep in q n170 rp {
    xtreg `dep' ln_remit_usd C ln_gdppc gov OPEN ln_TOT i.Year, fe vce(cluster country_id) dfadj
}

use `panel', clear
xtset country_id Year

xtreg q   `qx' i.Year if sample_q & !missing(q65), fe vce(cluster country_id) dfadj
xtscc q   `qx' yr2006-yr2024 if sample_q & !missing(q65), fe lag(2)
xtreg q65 `qx' i.Year if sample_q & !missing(q65), fe vce(cluster country_id) dfadj
xtscc q65 `qx' yr2006-yr2024 if sample_q & !missing(q65), fe lag(2)

xtreg q R C ln_gdppc gov OPEN i.Year if !missing(q, R, C, ln_gdppc, gov, OPEN), fe vce(cluster country_id) dfadj
xtscc q R C ln_gdppc gov OPEN yr2001-yr2024 if !missing(q, R, C, ln_gdppc, gov, OPEN), fe lag(2)
xtreg q R C ln_gdppc gov OPEN i.Year if sample_q, fe vce(cluster country_id) dfadj
xtscc q R C ln_gdppc gov OPEN yr2006-yr2024 if sample_q, fe lag(2)

xtreg q R C ln_gdppc gov OPEN ln_TOT i.Year if sample_q & !missing(R_lag1), fe vce(cluster country_id) dfadj
xtscc q R C ln_gdppc gov OPEN ln_TOT yr2006-yr2024 if sample_q & !missing(R_lag1), fe lag(2)
xtreg q R Cdepth ln_gdppc gov OPEN ln_TOT i.Year if !missing(q, R, Cdepth, ln_gdppc, gov, OPEN, ln_TOT, C), fe vce(cluster country_id) dfadj
xtscc q R Cdepth ln_gdppc gov OPEN ln_TOT yr2006-yr2024 if !missing(q, R, Cdepth, ln_gdppc, gov, OPEN, ln_TOT, C), fe lag(2)

xtreg q `qx' i.Year if sample_q & Development_Status == "Emerging Market and Developing Economies" & Year <= 2023, fe vce(cluster country_id) dfadj
xtscc q `qx' yr2006-yr2023 if sample_q & Development_Status == "Emerging Market and Developing Economies" & Year <= 2023, fe lag(2)

xtreg q `qx' i.Year if sample_q & !missing(interest), fe vce(cluster country_id) dfadj
xtscc q `qx' yr2006-yr2024 if sample_q & !missing(interest), fe lag(2)
xtreg q `qx' interest i.Year if sample_q & !missing(interest), fe vce(cluster country_id) dfadj
xtscc q `qx' interest yr2006-yr2024 if sample_q & !missing(interest), fe lag(2)

xtreg q R C ln_gdppc gov_raw OPEN_raw ln_TOT i.Year if !missing(q, R, C, ln_gdppc, gov_raw, OPEN_raw, ln_TOT), fe vce(cluster country_id) dfadj
xtscc q R C ln_gdppc gov_raw OPEN_raw ln_TOT yr2006-yr2024 if !missing(q, R, C, ln_gdppc, gov_raw, OPEN_raw, ln_TOT), fe lag(2)

xtreg m q65 R C DC Y i.Year if sample_m & !missing(q65), fe vce(cluster country_id) dfadj
xtscc m q65 R C DC Y yr2006-yr2024 if sample_m & !missing(q65), fe lag(2)

xtreg m `mx' i.Year if sample_m & !missing(R_lag1), fe vce(cluster country_id) dfadj
xtscc m `mx' yr2006-yr2024 if sample_m & !missing(R_lag1), fe lag(2)
xtreg m q R Cdepth DC Y i.Year if !missing(m, q, R, Cdepth, DC, Y, C), fe vce(cluster country_id) dfadj
xtscc m q R Cdepth DC Y yr2006-yr2024 if !missing(m, q, R, Cdepth, DC, Y, C), fe lag(2)

xtreg m `mx' i.Year if sample_m & Development_Status == "Emerging Market and Developing Economies" & Year <= 2023, fe vce(cluster country_id) dfadj
xtscc m `mx' yr2006-yr2023 if sample_m & Development_Status == "Emerging Market and Developing Economies" & Year <= 2023, fe lag(2)

xtreg m `mx' i.Year if sample_m & !missing(interest), fe vce(cluster country_id) dfadj
xtscc m `mx' yr2006-yr2024 if sample_m & !missing(interest), fe lag(2)
xtreg m `mx' interest i.Year if sample_m & !missing(interest), fe vce(cluster country_id) dfadj
xtscc m `mx' interest yr2006-yr2024 if sample_m & !missing(interest), fe lag(2)

xtreg m q R C Y i.Year if !missing(m, q, R, C, Y), fe vce(cluster country_id) dfadj
xtscc m q R C Y yr2006-yr2024 if !missing(m, q, R, C, Y), fe lag(2)
xtreg m q R C Y i.Year if !missing(m, q, R, C, Y) & ISO3 != "LBN", fe vce(cluster country_id) dfadj
xtreg m q R C Y i.Year if sample_m, fe vce(cluster country_id) dfadj
xtscc m q R C Y yr2006-yr2024 if sample_m, fe lag(2)

xtreg goods_share `mx' i.Year if !missing(goods_share, q, R, C, DC, Y), fe vce(cluster country_id) dfadj
xtscc goods_share `mx' yr2006-yr2024 if !missing(goods_share, q, R, C, DC, Y), fe lag(2)

xtabond2 q L.q R C ln_gdppc gov OPEN ln_TOT yr2006-yr2024, ///
    gmmstyle(q R C ln_gdppc gov OPEN ln_TOT, laglimits(2 3) collapse) ///
    ivstyle(yr2006-yr2024) twostep robust h(3)

xtabond2 q L.q R C ln_gdppc gov OPEN ln_TOT yr2006-yr2024, ///
    gmmstyle(q R C ln_gdppc gov OPEN ln_TOT, laglimits(2 2) collapse) ///
    ivstyle(yr2006-yr2024) twostep robust h(3)

xtabond2 q L.q R C ln_gdppc gov OPEN ln_TOT yr2006-yr2024, ///
    gmmstyle(q R C ln_gdppc gov OPEN ln_TOT, laglimits(2 4) collapse) ///
    ivstyle(yr2006-yr2024) twostep robust h(3)

* Difference GMM khong hang so
xtabond2 q L.q R C ln_gdppc gov OPEN ln_TOT yr2006-yr2024, ///
    gmmstyle(q R C ln_gdppc gov OPEN ln_TOT, laglimits(2 3) collapse) ///
    ivstyle(yr2006-yr2024) twostep robust h(3) noleveleq noconstant

xtabond2 m L.m q R C DC Y yr2007-yr2024, ///
    gmmstyle(m q R C DC Y, laglimits(2 3) collapse) ///
    ivstyle(yr2007-yr2024) twostep robust h(3)

xtabond2 m L.m q R C DC Y yr2007-yr2024, ///
    gmmstyle(m q R C DC Y, laglimits(2 2) collapse) ///
    ivstyle(yr2007-yr2024) twostep robust h(3)

xtabond2 m L.m q R C DC Y yr2007-yr2024, ///
    gmmstyle(m q R C DC Y, laglimits(2 4) collapse) ///
    ivstyle(yr2007-yr2024) twostep robust h(3)

* Difference GMM khong hang so
xtabond2 m L.m q R C DC Y yr2007-yr2024, ///
    gmmstyle(m q R C DC Y, laglimits(2 3) collapse) ///
    ivstyle(yr2007-yr2024) twostep robust h(3) noleveleq noconstant

log close master
translate "`out'/stata_output.smcl" "`out'/stata_output.log", translator(smcl2log) replace
translate "`out'/stata_output.smcl" "`out'/stata_output.pdf", translator(smcl2pdf) replace
