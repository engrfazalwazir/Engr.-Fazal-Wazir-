"""Doors and Windows / دروازے اور کھڑکیاں
Area (sq ft) = width (ft) x height (ft) x quantity
Cost = area x rate (Rs per sq ft)
"""
import streamlit as st

# name shown to user -> key in Secrets
TYPES = {
    "Steel Door / سٹیل کا دروازہ": "door_steel",
    "Wood Door / لکڑی کا دروازہ": "door_wood",
    "Steel Window / سٹیل کی کھڑکی": "win_steel",
    "Wood Window / لکڑی کی کھڑکی": "win_wood",
}
SQFT_TO_SQM = 0.092903


def _secret_rate(province, key):
    """Rate from [rates.<province>] in Secrets; 0 if not found."""
    try:
        return float(st.secrets["rates"][province][key])
    except (KeyError, FileNotFoundError):
        return 0.0


def doors_windows_section(province):
    """province: 'punjab', 'kpk', 'sindh' or 'balochistan'."""
    st.subheader("Doors and Windows / دروازے اور کھڑکیاں")
    count = st.number_input(
        "Kitne size/qism? / کتنی اقسام", min_value=0, max_value=30,
        value=0, step=1, key="dw_count")

    rows = []
    for i in range(int(count)):
        with st.expander(f"Item {i + 1}", expanded=True):
            label = st.selectbox("Qism / قسم", list(TYPES), key=f"dw_type_{i}")
            c1, c2, c3 = st.columns(3)
            width = c1.number_input("Width (ft) / چوڑائی", min_value=0.0,
                                    value=0.0, step=0.25, key=f"dw_w_{i}")
            height = c2.number_input("Height (ft) / اونچائی", min_value=0.0,
                                     value=0.0, step=0.25, key=f"dw_h_{i}")
            qty = c3.number_input("Tadaad / تعداد", min_value=1,
                                  value=1, step=1, key=f"dw_q_{i}")
            key = TYPES[label]
            # key includes province and type, so the rate refreshes on change
            rate = st.number_input(
                "Rate (Rs / sq ft)", min_value=0.0,
                value=_secret_rate(province, key), step=50.0,
                key=f"dw_r_{i}_{province}_{key}")

            area = width * height * qty
            cost = area * rate
            st.write(f"Area: **{area:,.2f} sq ft** | Cost: **Rs {cost:,.0f}**")
            if area and not rate:
                st.warning("Rate 0 hai. Rate likhein ya Secrets check karein.")

        if area:
            rows.append({
                "item": label.split(" / ")[0], "width_ft": width,
                "height_ft": height, "qty": int(qty), "area_sqft": area,
                "rate": rate, "cost": cost,
            })

    total_area = sum(r["area_sqft"] for r in rows)
    total_cost = sum(r["cost"] for r in rows)
    if rows:
        st.success(f"Total area: {total_area:,.2f} sq ft | "
                   f"Total cost: Rs {total_cost:,.0f}")

    return {"rows": rows, "area_sqft": total_area,
            "area_sqm": total_area * SQFT_TO_SQM, "cost": total_cost}


def doors_windows_lines(result):
    """English text lines for the PDF report / WhatsApp / copy."""
    if not result["rows"]:
        return []
    lines = ["Doors and Windows"]
    for r in result["rows"]:
        lines.append(
            f"{r['item']}: {r['width_ft']:g} x {r['height_ft']:g} ft x {r['qty']}"
            f" = {r['area_sqft']:,.2f} sq ft @ Rs {r['rate']:,.0f}"
            f" = Rs {r['cost']:,.0f}")
    lines.append(f"Total: {result['area_sqft']:,.2f} sq ft, Rs {result['cost']:,.0f}")
    return lines
