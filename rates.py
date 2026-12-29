"""Province-wise rate lists. Real rates live in Streamlit Secrets, never in GitHub."""
import math

from calc import DEFAULT_R

PROVINCES = {  # key -> (English name used in PDF, label shown in the app, both languages)
    "punjab": ("Punjab", "Punjab / پنجاب"),
    "kpk": ("Khyber Pakhtunkhwa (KPK)", "Khyber Pakhtunkhwa (KPK) / خیبر پختونخوا"),
    "sindh": ("Sindh", "Sindh / سندھ"),
    "balochistan": ("Balochistan", "Balochistan / بلوچستان"),
}


def _clean(table):
    """Keep only valid numbers (finite, zero or more) for known rate keys."""
    out = {}
    try:
        items = dict(table).items()
    except Exception:
        return out
    for k, v in items:
        if k not in DEFAULT_R or hasattr(v, "keys"):
            continue
        try:
            x = float(v)
        except (TypeError, ValueError):
            continue
        if math.isfinite(x) and x >= 0:
            out[k] = x
    return out


def get_rates(province, secrets):
    """Return (rates, source). source: 'province' = all 10 rates found for that province,
    'partial' = some taken from the common [rates] list or the standard defaults, 'default' = nothing set."""
    try:
        root = secrets["rates"]
    except Exception:
        return dict(DEFAULT_R), "default"
    prov = {}
    try:
        node = root[province]
        prov = _clean(node)
    except Exception:
        prov = {}
    common = _clean(root)  # old-style flat [rates] list, used for keys a province does not define
    rates = dict(DEFAULT_R)
    rates.update(common)
    rates.update(prov)
    if all(k in prov for k in DEFAULT_R):
        return rates, "province"
    if prov or common:
        return rates, "partial"
    return rates, "default"
