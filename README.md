# EU Inbound Landed Cost: Air vs Sea on Dutch Power-Converter Imports

An analysis of **real Dutch import data** for power converters and power supplies (CN 8504 40: the products of electronics makers like power-supply, EV-charger and inverter brands). It answers the questions an inbound logistics team in the Netherlands faces every week:

- What does each transport mode really cost per EUR 100 of goods?
- When is air freight worth it?
- What does the customs classification do to duty?
- How much cash does import VAT lock up without an Article 23 licence?

**Data:** Eurostat Comext dataset DS-059334 (extra-EU trade by mode of transport). The Netherlands is the reporter and the flow is imports, from China, Taiwan and Vietnam: annual figures for 2022–2025 and monthly figures for China from January 2025 to September 2026 (the latest month published). The monthly figures add up exactly to the published annual totals. Freight costs apply the current published rates: Drewry WCI Shanghai–Rotterdam on 3 Dec 2026, December peak-season surcharges, China–Europe peak air rates and fuel surcharge, and the ECB EUR/USD rate. Every rate is tagged SOURCE or ASSUMPTION in [`src/config.py`](src/config.py).

## Key findings

| | 2025 |
|---|---:|
| Dutch imports of CN 8504 40 from China, all modes | **EUR 3.04bn** |
| by sea / by air | EUR 2.28bn / EUR 238m |
| Air share of China imports: value / weight | 7.8% / 3.3% |
| Value density: sea vs air (China) | EUR 22.3/kg vs EUR 57.4/kg |
| Freight at Dec 2026 rates: sea vs air | EUR 0.71/kg vs EUR 6.86/kg |
| Freight as % of goods value, China: sea vs air | 3.2% vs 12.0% |
| Value density above which air pays for itself on carrying cost | **about EUR 641/kg** |
| Estimated net premium paid for air, China + Taiwan + Vietnam | **EUR 28.7m a year** |
| Saving for every 10% of that air weight moved to sea | EUR 2.9m a year |
| Duty on China flows at 0% / 2.7% / 3.7% (classification) | EUR 0 / 68.1m / 93.3m |
| Peak import VAT waiting for refund without Article 23 (China flow) | **EUR 125m** |
| China sea imports Jan–Sep 2026 vs 2025 / air | **+17.6%** / -5.7% |

**1. Air is bought for speed, not for cost.** Goods flown in from China are worth EUR 57 per kg, and from Taiwan and Vietnam EUR 80 to 87 per kg. Air only pays for itself on stock-in-transit cost above about EUR 640 per kg. So every flown kilo is a service decision (a customer line down, a backorder). Across the three origins, importers paid an estimated **EUR 28.7m** in 2025 for that speed. A rule that sends only true urgencies by air, and plans the rest by sea, saves about EUR 2.9m for every 10% of air weight moved.

![Value density vs break-even](outputs/charts/value_density_breakeven.png)

**2. The mode mix has already shifted, and planning must follow.** Rail from China collapsed from EUR 585m in 2023 to EUR 37m in 2025. Sea rose from 55% to 75% of value. In January to September 2026, sea grew another 17.6% year on year while air fell 5.7%. September 2026 was the biggest sea month in the series, at EUR 311m. More sea means longer lead times, so stock buffers and purchase order timing have to move earlier, especially before December peak surcharges.

![Mode mix](outputs/charts/mode_mix_china.png)
![Monthly](outputs/charts/monthly_china.png)

**3. Taiwan and Vietnam are flown far more than China.** Air carries 41% (Taiwan) and 50% (Vietnam) of import value, against 8% for China, and freight costs 7.9% to 8.5% of goods value. These lanes are the first place to look for air that could move to sea.

![Landed cost per 100](outputs/charts/landed_cost_per_100.png)

**4. Classification is worth tens of millions.** The duty rate under 8504 40 depends on the 10-digit code: 0% for IT and telecom supplies under the Information Technology Agreement, 2.7% for 8504 40 90, and 3.7% for most other subheadings. On China flows alone, one percentage point is worth about EUR 25m a year. Checking supplier invoice codes against the item master before arrival protects against both overpaying and post-clearance assessments.

**5. Article 23 is a cash decision.** Import VAT at 21% on the China flow alone would leave up to **EUR 125m** waiting for refund if paid at the border. For a single importer, every EUR 10m of monthly imports ties up about EUR 4.0m of VAT for roughly 55 days. With an Article 23 licence, the VAT is declared and deducted in the same Dutch VAT return, so nothing is paid at the border. Customs duty is still paid at import.

![VAT cash](outputs/charts/vat_cash_tied_up.png)

## Method

- **Value density** = Eurostat statistical value (CIF at the EU border, close to the customs value) ÷ net mass, by partner, mode and year.
- **Sea freight per kg** = (Drewry WCI USD 3,994 + USD 1,000 peak surcharge) ÷ ECB rate + Rotterdam handling and trucking, spread over an 8-tonne payload per 40ft. Boxed electronics fill a container by volume first. Sensitivity: EUR 0.94/kg at 6 t and EUR 0.47/kg at 12 t, which is 2.1% to 4.2% of value for China sea.
- **Air freight per kg** = USD 6.00 peak base + USD 1.25 fuel + USD 0.20 handling, ÷ ECB rate.
- **Break-even value density** = (air − sea freight per kg) ÷ (10% cost of capital × 35 days saved ÷ 365).
- **Import VAT** = 21% × (value + duty). Without the licence, it is refunded about 55 days later through the monthly return.

## How I built this with AI

- **Framing.** I used Claude to turn a logistics coordinator job description (inbound from Asia into the Netherlands) into a question a real importer asks: when is flying worth it, and what does customs and VAT do to the cash?
- **Finding real data.** The AI found the right Eurostat Comext dataset (EU imports by transport mode) and pulled the Dutch imports of power converters (CN 850440) from China, Taiwan and Vietnam. I checked that the monthly figures add up to the annual totals.
- **Rates and rules.** The AI collected the freight rates (Drewry index, air rates), the ECB exchange rate and the customs rules (Article 23 VAT licence, duty rates by tariff code). Each value in `src/config.py` is labelled as a published SOURCE or my own ASSUMPTION, so it can be checked and changed.
- **Code and charts.** The AI drafted the analysis and charts. I tested the break-even formula by hand on one row and ran the payload sensitivity (6 t to 12 t) to see how much the answer moves.
- **Write-up.** The AI drafted this README; every number comes from the scripts.

## Limits

- These are country-level trade flows, not one company's shipments. A real importer would use its own invoices, weights and freight bills.
- Freight rates are a snapshot at one point in time; container and air rates move a lot from month to month.
- Customs duty depends on the exact tariff code of each product, which is why duty is shown as three cases (EUR 0 / 68.1m / 93.3m) rather than one number.
- The cost of capital (10%), the transit times (40 days sea, 5 days air) and the VAT refund lag (55 days) are my assumptions; the break-even moves in line with both.

## Files

| File | What it holds |
|---|---|
| `data/eurostat_nl_imports_850440_annual.csv` | Real Eurostat values and kg by partner, year and mode |
| `data/eurostat_nl_imports_850440_cn_monthly.csv` | Real monthly China sea and air, Jan 2025 – Sep 2026 |
| `outputs/landed_cost_2025.csv` | Freight, carrying cost, duty and VAT per origin and mode |
| `outputs/price_of_speed_2025.csv` | Extra freight vs stock-in-transit saving for air, per origin |
| `outputs/duty_sensitivity_cn_2025.csv`, `outputs/vat_cash_tied_up_cn.csv`, `outputs/summary.csv` | Duty sensitivity, VAT cash curve, headline numbers |

A Power BI report built on these tables is described in [`powerbi/POWERBI_GUIDE.md`](powerbi/POWERBI_GUIDE.md).

## Run it

```bash
pip install -r requirements.txt
cd src
python analysis.py
python charts.py
```

## Sources

- Eurostat Comext, DS-059334 "Extra-EU trade since 2002 by mode of transport, by HS2-4-6", reporter NL, product 850440, flow import (retrieved Dec 2026)
- Drewry World Container Index, Shanghai–Rotterdam 40ft USD 3,994 (3 Dec 2026); December 2026 North Europe peak season surcharges (Hapag-Lloyd, CMA CGM, Maersk)
- China–Europe air freight USD 4.50–7.50/kg peak, fuel surcharge USD 0.50–2.00/kg, handling USD 0.10–0.30/kg (2026 market guides); jet fuel +112.8% year on year to Oct 2026 (IATA, via TAC Index)
- EU duty rates for 8504 40 (globx.eu, checked against TARIC Oct 2026; fbkpower.com); Information Technology Agreement
- Dutch VAT 21% and the Article 23 import VAT deferment licence (Belastingdienst; holdwise.nl; avalara.com)
- ECB EUR/USD reference rate 1.0865 (7 Dec 2026)
