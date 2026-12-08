import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import config as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "outputs")
CH = os.path.join(OUT, "charts")
os.makedirs(CH, exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
COL = {"Sea": "#2B6CB0", "Air": "#DD6B20", "Road": "#718096", "Rail": "#2F855A", "Other": "#CBD5E0"}
SRC = "Source: Eurostat Comext DS-059334, Dutch imports of CN 8504 40"

A = pd.read_csv(os.path.join(HERE, "..", "data", "eurostat_nl_imports_850440_annual.csv"))
M = pd.read_csv(f"{OUT}/monthly_cn.csv")
L = pd.read_csv(f"{OUT}/landed_cost_2025.csv")
V = pd.read_csv(f"{OUT}/vat_cash_tied_up_cn.csv", parse_dates=["date"])
S = pd.read_csv(f"{OUT}/summary.csv", index_col=0).value

# 1. China mode mix by year
cn = A[A.partner == "CN"].copy()
cn["m"] = cn.transport_mode.where(cn.transport_mode.isin(["Sea", "Air", "Road", "Rail"]), "Other")
p = cn.pivot_table(index="year", columns="m", values="value_eur", aggfunc="sum")[["Sea", "Road", "Rail", "Air", "Other"]] / 1e9
ax = p.plot.bar(stacked=True, figsize=(7.5, 4), color=[COL[c] for c in p.columns], rot=0)
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda x, _: f"€{x:.1f}bn"))
ax.set_title("Dutch imports of power converters from China by transport mode\nRail fell from €585m (2023) to €37m (2025); sea took over")
ax.set_xlabel(SRC, fontsize=8)
ax.legend(frameon=False, fontsize=8, loc="upper right")
plt.tight_layout(); plt.savefig(f"{CH}/mode_mix_china.png", dpi=150); plt.close()

# 2. value density vs break-even
d = pd.read_csv(f"{OUT}/value_density.csv")
d = d[(d.year == 2025) & d.transport_mode.isin(["Sea", "Air"])]
be = float(S["Break-even value density for air (EUR/kg)"])
fig, ax = plt.subplots(figsize=(8, 3.8))
names = {"CN": "China", "TW": "Taiwan", "VN": "Vietnam"}
for i, p_ in enumerate(["CN", "TW", "VN"]):
    for m in ["Sea", "Air"]:
        r = d[(d.partner == p_) & (d.transport_mode == m)].iloc[0]
        ax.scatter(r.eur_per_kg, i, s=max(30, r.value_eur / 6e6), color=COL[m], alpha=0.8, label=m if i == 0 else None)
        ax.annotate(f"€{r.eur_per_kg:.0f}/kg", (r.eur_per_kg, i), xytext=(0, 12), textcoords="offset points", ha="center", fontsize=8)
ax.axvline(be, color="#C53030", ls="--")
ax.text(be / 1.05, 2.3, f"air pays for itself on\ncarrying cost only above\n≈ €{be:,.0f}/kg", color="#C53030", ha="right", fontsize=8.5)
ax.set_yticks(range(3)); ax.set_yticklabels(names.values()); ax.set_ylim(-0.6, 2.8)
ax.set_xscale("log"); ax.set_xlim(8, 1500)
ax.set_xlabel("Value density 2025, EUR per kg (log scale); bubble size = import value")
ax.set_title("Goods flown in are worth €57 to €87 per kg: far below the air break-even")
ax.legend(frameon=False, loc="lower right")
plt.tight_layout(); plt.savefig(f"{CH}/value_density_breakeven.png", dpi=150); plt.close()

# 3. landed cost per EUR 100 of goods
L["label"] = L.origin + " " + L["mode"].str.lower()
L = L.set_index("label")
lc = pd.DataFrame({"Freight (Dec 2026 rates)": L.freight_pct, "Duty (3.7%)": 3.7, "Stock in transit": L.carrying_pct})
ax = lc.plot.barh(stacked=True, figsize=(8, 3.8), color=["#2B6CB0", "#A0AEC0", "#DD6B20"])
for i, t in enumerate(lc.sum(axis=1)):
    ax.text(t + 0.2, i, f"€{t:.1f}", va="center", fontsize=8.5)
ax.invert_yaxis(); ax.set_ylabel("")
ax.set_title("Landed cost on top of every €100 of goods (2025 flows, December 2026 rates; excl. VAT)")
ax.legend(frameon=False, fontsize=8, loc="lower right")
plt.tight_layout(); plt.savefig(f"{CH}/landed_cost_per_100.png", dpi=150); plt.close()

# 4. monthly China sea and air
M["date"] = pd.to_datetime(M.month)
w = M.pivot(index="date", columns="transport_mode", values="value_eur") / 1e6
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.plot(w.index, w.Sea, color=COL["Sea"], lw=2.5, label="Sea")
ax.plot(w.index, w.Air, color=COL["Air"], lw=2.5, label="Air")
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda x, _: f"€{x:.0f}m"))
ax.set_title(f"China monthly imports: sea Jan-Sep 2026 {float(S['China sea Jan-Sep 2026 vs Jan-Sep 2025 (%)']):+.1f}% y/y, "
             f"air {float(S['China air Jan-Sep 2026 vs Jan-Sep 2025 (%)']):+.1f}%")
ax.legend(frameon=False)
plt.tight_layout(); plt.savefig(f"{CH}/monthly_china.png", dpi=150); plt.close()

# 5. VAT tied up
fig, ax = plt.subplots(figsize=(8, 3.4))
v = V[V.date <= "2026-11-30"]
ax.fill_between(v.date, v.vat_outstanding_eur / 1e6, color="#A0AEC0")
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda x, _: f"€{x:.0f}m"))
ax.set_title(f"Import VAT on the China flow waiting for refund if paid at the border\n"
             f"(peak €{v.vat_outstanding_eur.max()/1e6:.0f}m; with an Article 23 licence: €0)")
plt.tight_layout(); plt.savefig(f"{CH}/vat_cash_tied_up.png", dpi=150); plt.close()
print("charts saved")
