from pathlib import Path
import math
import sys
import pandas as pd
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from analysis import clean_input, transform, sample, regress

BASE=Path(__file__).resolve().parents[1]/"datos_fix_inpc.csv"


def test_calendar_and_transformations():
    d=clean_input(BASE)
    assert len(d)==73
    assert d.fecha.iloc[0]=="2019-12" and d.fecha.iloc[-1]=="2025-12"
    transformed=transform(d)
    assert transformed["X_variacion_FIX_pct"].isna().sum()==1
    assert transformed["Y_inflacion_mensual_pct"].isna().sum()==1
    assert abs(transformed.loc[3,"X_variacion_FIX_pct"]-18.7542)<0.001
    assert abs(transformed.loc[4,"Y_inflacion_mensual_pct"]+1.01368)<0.001


def test_ols_baseline_against_project():
    d=clean_input(BASE)
    m=regress(sample(d,"2020-01","2025-12"))
    assert m.n==72
    assert math.isclose(m.intercept,0.41789440699,abs_tol=1e-9)
    assert math.isclose(m.slope,-0.02361399715,abs_tol=1e-9)
    assert math.isclose(m.r2,0.05627048671,abs_tol=1e-9)
    assert math.isclose(m.p_slope,0.04482041288,abs_tol=1e-9)
    assert math.isclose(m.se_slope,0.011558565,abs_tol=1e-8)


def test_hac_and_sensitivity():
    d=clean_input(BASE)
    m=regress(sample(d,"2020-01","2025-12"),"HAC (2 rezagos)")
    assert abs(m.p_slope-0.125141298)<0.0001
    reduced=regress(sample(d,"2020-01","2025-12",exclude_shock=True))
    assert reduced.n==70
    assert abs(reduced.slope-0.00960744174)<0.00001
    assert abs(reduced.p_slope-0.52859657724)<0.00001


def test_lag_and_invalid_input():
    d=clean_input(BASE)
    d2=sample(d,"2020-01","2025-12",lag=2)
    assert len(d2)==70
    assert d2.fecha.iloc[0]=="2020-03"
    bad=d.iloc[:-1].copy()
    bad=bad.loc[bad.fecha!="2020-02"]
    with pytest.raises(ValueError,match="Faltan"):
        clean_input(bad)
