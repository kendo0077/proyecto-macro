"""Núcleo reproducible para MacroLab: regresión lineal simple FIX–INPC.

El módulo no depende de Streamlit. Todas las transformaciones parten de los
niveles (FIX promedio mensual e INPC); ningún resultado econométrico está fijado.
"""
from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
import numpy as np
import pandas as pd
import statsmodels.api as sm

REQUIRED = ("fecha", "FIX_promedio_mensual", "INPC_general")
SPECIAL = ("2020-03", "2020-04")


def clean_input(source: str | BytesIO | pd.DataFrame) -> pd.DataFrame:
    """Lee y valida niveles mensuales positivos con calendario completo."""
    if isinstance(source, pd.DataFrame):
        frame = source.copy()
    else:
        frame = pd.read_csv(source, encoding="utf-8-sig")
    missing_cols = [k for k in REQUIRED if k not in frame.columns]
    if missing_cols:
        raise ValueError(f"Faltan columnas: {', '.join(missing_cols)}")
    frame = frame[list(REQUIRED)].copy()
    frame["fecha"] = frame["fecha"].astype(str).str.strip()
    try:
        dates = pd.to_datetime(frame["fecha"], format="%Y-%m", errors="raise")
    except Exception as exc:
        raise ValueError("La fecha debe tener formato AAAA-MM (p. ej., 2020-01).") from exc
    frame["fecha"] = dates.dt.to_period("M")
    if frame["fecha"].duplicated().any():
        raise ValueError("La base tiene meses duplicados.")
    for col in REQUIRED[1:]:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
        if frame[col].isna().any():
            raise ValueError(f"La columna {col} contiene datos faltantes o no numéricos.")
        if not np.isfinite(frame[col]).all() or (frame[col] <= 0).any():
            raise ValueError(f"La columna {col} debe contener niveles finitos mayores que cero.")
    frame = frame.sort_values("fecha").reset_index(drop=True)
    expected = pd.period_range(frame["fecha"].iloc[0], frame["fecha"].iloc[-1], freq="M")
    omitted = expected.difference(pd.PeriodIndex(frame["fecha"]))
    if len(omitted):
        example = ", ".join(str(d) for d in omitted[:6])
        raise ValueError(f"Faltan {len(omitted)} meses consecutivos (ej.: {example}).")
    frame["fecha"] = frame["fecha"].astype(str)
    return frame


def transform(data: pd.DataFrame, lag: int = 0) -> pd.DataFrame:
    """Tasas porcentuales mes a mes; rezago en X antes de filtrar la muestra."""
    if lag < 0 or lag > 12:
        raise ValueError("El rezago debe estar entre 0 y 12 meses.")
    d = clean_input(data)
    d["X_variacion_FIX_pct"] = d["FIX_promedio_mensual"].pct_change() * 100
    d["Y_inflacion_mensual_pct"] = d["INPC_general"].pct_change() * 100
    d["X_modelo_pct"] = d["X_variacion_FIX_pct"].shift(lag)
    return d


def sample(data: pd.DataFrame, start: str, end: str, lag: int = 0,
           exclude_shock: bool = False) -> pd.DataFrame:
    if start > end:
        raise ValueError("La fecha inicial debe preceder a la fecha final.")
    d = transform(data, lag)
    d = d.loc[d["fecha"].between(start, end)].copy()
    if exclude_shock:
        d = d.loc[~d["fecha"].isin(SPECIAL)].copy()
    return d.dropna(subset=["X_modelo_pct", "Y_inflacion_mensual_pct"]).reset_index(drop=True)


@dataclass(frozen=True)
class Model:
    data: pd.DataFrame
    intercept: float
    slope: float
    r2: float
    adj_r2: float
    n: int
    rmse: float
    residuals: np.ndarray
    fitted: np.ndarray
    se_intercept: float
    se_slope: float
    t_intercept: float
    t_slope: float
    p_intercept: float
    p_slope: float
    ci_slope: tuple[float, float]
    covariance: str
    lag: int


def regress(data: pd.DataFrame, covariance: str = "Clásico MCO", lag: int = 0) -> Model:
    if len(data) < 4:
        raise ValueError("Se necesitan al menos 4 pares de observaciones.")
    x = data["X_modelo_pct"].astype(float).to_numpy()
    y = data["Y_inflacion_mensual_pct"].astype(float).to_numpy()
    if np.std(x) < 1e-12:
        raise ValueError("X no presenta variación suficiente para estimar una pendiente.")
    X = sm.add_constant(x, has_constant="add")
    ols = sm.OLS(y, X).fit()
    if covariance == "Clásico MCO":
        infer = ols
    elif covariance == "Robusto HC3":
        infer = ols.get_robustcov_results(cov_type="HC3")
    elif covariance == "HAC (2 rezagos)":
        infer = ols.get_robustcov_results(cov_type="HAC", maxlags=2)
    else:
        raise ValueError("Método de incertidumbre desconocido")
    fitted = np.asarray(ols.fittedvalues, dtype=float)
    resid = np.asarray(ols.resid, dtype=float)
    return Model(
        data=data.assign(Y_ajustada_pct=fitted, residuo_pp=resid),
        intercept=float(ols.params[0]), slope=float(ols.params[1]),
        r2=float(ols.rsquared), adj_r2=float(ols.rsquared_adj),
        n=len(data), rmse=float(np.sqrt(np.mean(resid ** 2))),
        residuals=resid, fitted=fitted,
        se_intercept=float(infer.bse[0]), se_slope=float(infer.bse[1]),
        t_intercept=float(infer.tvalues[0]), t_slope=float(infer.tvalues[1]),
        p_intercept=float(infer.pvalues[0]), p_slope=float(infer.pvalues[1]),
        ci_slope=tuple(float(z) for z in infer.conf_int(alpha=0.05)[1]),
        covariance=covariance, lag=lag,
    )


def model_text(m: Model) -> str:
    sign = "+" if m.slope >= 0 else "−"
    return f"Inflación estimada = {m.intercept:.4f} {sign} {abs(m.slope):.4f} × variación del FIX"


def description(m: Model) -> str:
    direction = "positiva" if m.slope > 0 else "negativa" if m.slope < 0 else "nula"
    return (
        f"En esta muestra, un aumento de 1% en el FIX se asocia con "
        f"{m.slope:+.4f} puntos porcentuales en la inflación mensual estimada "
        f"(asociación {direction}). El modelo explica {m.r2 * 100:.2f}% de "
        f"la variabilidad observada (R²={m.r2:.4f}). "
        f"El valor p para la pendiente, bajo el método {m.covariance}, es {m.p_slope:.4f}. "
        "La asociación no constituye una estimación causal."
    )
