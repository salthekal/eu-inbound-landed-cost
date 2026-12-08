"""Air vs sea, landed cost and import VAT on real Dutch imports of power converters (CN 8504 40).

Data: Eurostat Comext DS-059334 (extra-EU trade by mode of transport), reporter NL, flow import,
partners China, Taiwan, Vietnam, annual 2022-2025 and monthly China Jan 2025 - Sep 2026.
"""
import os
import numpy as np
import pandas as pd
import config as C

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)

A = pd.read_csv(f"{DATA}/eurostat_nl_imports_850440_annual.csv")
M = pd.read_csv(f"{DATA}/eurostat_nl_imports_850440_cn_monthly.csv")
NAMES = {"CN": "China", "TW": "Taiwan", "VN": "Vietnam"}

# ------------------------------------------------------------ 1. mode mix and value density
A["value_m"] = A.value_eur / 1e6
mix = A.pivot_table(index=["partner", "year"], columns="transport_mode", values="value_eur", aggfunc="sum").fillna(0)
mix_share = (mix.div(mix.sum(axis=1), axis=0) * 100).round(1)
mix_share.to_csv(f"{OUT}/mode_mix_value_share.csv")
dens = A[A.transport_mode.isin(["Sea", "Air", "Road", "Rail"])].copy()
dens["eur_per_kg"] = (dens.value_eur / dens.quantity_kg).round(2)
dens.to_csv(f"{OUT}/value_density.csv", index=False)

# ------------------------------------------------------------ 2. freight cost per kg at Dec 2026 rates
sea_kg = ((C.SEA_USD_40FT + C.SEA_PSS_USD_40FT) / C.FX_USD_PER_EUR + C.SEA_PORT_EUR_40FT) / C.SEA_PAYLOAD_KG
air_kg = (C.AIR_RATE_USD_KG + C.AIR_FUEL_USD_KG + C.AIR_HANDLING_USD_KG) / C.FX_USD_PER_EUR
day_gap = C.SEA_TRANSIT_DAYS - C.AIR_TRANSIT_DAYS
breakeven = (air_kg - sea_kg) / (C.CAPITAL_COST_YEAR * day_gap / 365)   # EUR/kg value density

# ------------------------------------------------------------ 3. 2025 landed cost per EUR 100 of goods, by origin and mode
rows = []
y = dens[dens.year == 2025]
for _, r in y[y.transport_mode.isin(["Sea", "Air"])].iterrows():
    fk = sea_kg if r.transport_mode == "Sea" else air_kg
    days = C.SEA_TRANSIT_DAYS if r.transport_mode == "Sea" else C.AIR_TRANSIT_DAYS
    freight = fk * r.quantity_kg
    carrying = r.value_eur * C.CAPITAL_COST_YEAR * days / 365
    duty = 0.037 * r.value_eur          # statistical value is CIF at the EU border, close to the customs value
    rows.append(dict(origin=NAMES[r.partner], mode=r.transport_mode, value_eur=r.value_eur, kg=r.quantity_kg,
                     eur_per_kg=r.eur_per_kg, freight_eur=round(freight), freight_pct=round(freight / r.value_eur * 100, 2),
                     carrying_pct=round(carrying / r.value_eur * 100, 2), duty_pct_at_3_7=3.7,
                     import_vat_eur=round(C.VAT_RATE * (r.value_eur + duty))))
L = pd.DataFrame(rows)
L.to_csv(f"{OUT}/landed_cost_2025.csv", index=False)

# ------------------------------------------------------------ 4. the price of speed in 2025
prem = []
for p in ["CN", "TW", "VN"]:
    a = y[(y.partner == p) & (y.transport_mode == "Air")].iloc[0]
    extra_freight = a.quantity_kg * (air_kg - sea_kg)
    carrying_saved = a.value_eur * C.CAPITAL_COST_YEAR * day_gap / 365
    prem.append(dict(origin=NAMES[p], air_kg=a.quantity_kg, air_value_eur=a.value_eur, air_eur_per_kg=a.eur_per_kg,
                     extra_freight_eur=round(extra_freight), carrying_cost_saved_eur=round(carrying_saved),
                     net_premium_for_speed_eur=round(extra_freight - carrying_saved),
                     saving_per_10pct_air_moved_to_sea_eur=round(0.1 * (extra_freight - carrying_saved))))
P = pd.DataFrame(prem)
P.to_csv(f"{OUT}/price_of_speed_2025.csv", index=False)

# ------------------------------------------------------------ 5. duty classification sensitivity (China sea + air 2025)
cn25 = y[(y.partner == "CN") & (y.transport_mode.isin(["Sea", "Air"]))].value_eur.sum()
D = pd.DataFrame([dict(classification=k, duty_eur=round(cn25 * v)) for k, v in C.DUTY_OPTIONS.items()])
D.to_csv(f"{OUT}/duty_sensitivity_cn_2025.csv", index=False)

# ------------------------------------------------------------ 6. import VAT cash tied up without Article 23 (China, monthly)
M["date"] = pd.to_datetime(M.month) + pd.offsets.MonthEnd(0)
mv = M.groupby("date").value_eur.sum()
vat = (mv * (1 + 0.037) * C.VAT_RATE)
days = pd.date_range("2025-01-01", "2026-12-31", freq="D")
out = pd.Series(0.0, index=days)
for d, v in vat.items():
    # monthly flow spread evenly over the month, each day's VAT refunded after the lag
    start = d - pd.offsets.MonthBegin(1)
    span = pd.date_range(start, d, freq="D")
    per_day = v / len(span)
    for s in span:
        out[(out.index >= s) & (out.index < s + pd.Timedelta(days=C.VAT_REFUND_LAG_DAYS))] += per_day
V = out.rename("vat_outstanding_eur").reset_index().rename(columns={"index": "date"})
V.to_csv(f"{OUT}/vat_cash_tied_up_cn.csv", index=False)

# ------------------------------------------------------------ 7. monthly trend
M["eur_per_kg"] = (M.value_eur / M.quantity_kg).round(2)
M.to_csv(f"{OUT}/monthly_cn.csv", index=False)
ytd25 = M[(M.month >= "2025-01") & (M.month <= "2025-09")].groupby("transport_mode").value_eur.sum()
ytd26 = M[(M.month >= "2026-01") & (M.month <= "2026-09")].groupby("transport_mode").value_eur.sum()

# ------------------------------------------------------------ summary
S = {
    "China 2025 imports, all modes (EUR)": int(A[(A.partner == "CN") & (A.year == 2025)].value_eur.sum()),
    "China 2025 sea (EUR)": int(y[(y.partner == "CN") & (y.transport_mode == "Sea")].value_eur.iloc[0]),
    "China 2025 air (EUR)": int(y[(y.partner == "CN") & (y.transport_mode == "Air")].value_eur.iloc[0]),
    "China air share of value 2025 (%)": float(mix_share.loc[("CN", 2025), "Air"]),
    "China air share of weight 2025 (%)": round(4142785 / A[(A.partner == "CN") & (A.year == 2025)].quantity_kg.sum() * 100, 1),
    "China rail value 2023 -> 2025 (EUR m)": f"{584.6} -> {36.7}",
    "Sea freight at Dec 2026 rates (EUR/kg)": round(sea_kg, 3),
    "Air freight at Dec 2026 rates (EUR/kg)": round(air_kg, 2),
    "Break-even value density for air (EUR/kg)": round(breakeven),
    "China sea vs air value density 2025 (EUR/kg)": f"{dens[(dens.partner=='CN')&(dens.year==2025)&(dens.transport_mode=='Sea')].eur_per_kg.iloc[0]} vs {dens[(dens.partner=='CN')&(dens.year==2025)&(dens.transport_mode=='Air')].eur_per_kg.iloc[0]}",
    "Net premium paid for air, 3 origins, 2025 (EUR)": int(P.net_premium_for_speed_eur.sum()),
    "China duty at 0% / 2.7% / 3.7% (EUR m)": " / ".join(f"{x/1e6:.1f}" for x in D.duty_eur),
    "Peak import VAT tied up without Article 23, China flow (EUR)": int(V.vat_outstanding_eur.max()),
    "China sea Jan-Sep 2026 vs Jan-Sep 2025 (%)": round((ytd26["Sea"] / ytd25["Sea"] - 1) * 100, 1),
    "China air Jan-Sep 2026 vs Jan-Sep 2025 (%)": round((ytd26["Air"] / ytd25["Air"] - 1) * 100, 1),
}
pd.Series(S).to_csv(f"{OUT}/summary.csv", header=["value"])
pd.set_option("display.width", 200)
for k, v in S.items():
    print(f"{k}: {v}")
print(L.to_string())
print(P.to_string())
print(mix_share.to_string())
