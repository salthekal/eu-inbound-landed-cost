# Power BI report: Inbound mode and landed cost (about 2 hours)

## 1. Load (Home > Get data > Text/CSV)

- `data/eurostat_nl_imports_850440_annual.csv` → `trade_annual`
- `data/eurostat_nl_imports_850440_cn_monthly.csv` → `trade_monthly`
- `outputs/landed_cost_2025.csv`, `outputs/price_of_speed_2025.csv`, `outputs/vat_cash_tied_up_cn.csv`, `outputs/summary.csv`

In Power Query, add a `partner_name` column (CN China, TW Taiwan, VN Vietnam) and a date column `month_date = Date.FromText([month] & "-01")`.

## 2. Measures (DAX)

```DAX
Import Value = SUM ( trade_annual[value_eur] )
Import Kg = SUM ( trade_annual[quantity_kg] )
Value per Kg = DIVIDE ( [Import Value], [Import Kg] )
Air Share Value = DIVIDE ( CALCULATE ( [Import Value], trade_annual[transport_mode] = "Air" ), [Import Value] )
Air Share Kg = DIVIDE ( CALCULATE ( [Import Kg], trade_annual[transport_mode] = "Air" ), [Import Kg] )
Monthly Value = SUM ( trade_monthly[value_eur] )
YoY % =
VAR cur = [Monthly Value]
VAR prev = CALCULATE ( [Monthly Value], DATEADD ( 'Date'[Date], -12, MONTH ) )
RETURN DIVIDE ( cur - prev, prev )
Premium for Speed = SUM ( price_of_speed_2025[net_premium_for_speed_eur] )
Peak VAT Tied Up = MAX ( vat_cash_tied_up_cn[vat_outstanding_eur] )
```

## 3. Pages

1. **Mode mix:** stacked column of Import Value by year and transport mode, with a partner slicer; cards for Air Share Value and Air Share Kg.
2. **Air vs sea:** scatter of Value per Kg by partner and mode, with a constant line at the break-even (about EUR 641/kg); table from `price_of_speed_2025`.
3. **Monthly trend:** line chart of Monthly Value by month and mode, with YoY %.
4. **Landed cost and VAT:** stacked bar from `landed_cost_2025` (freight %, duty, carrying %); area chart of the VAT curve; cards for Premium for Speed and Peak VAT Tied Up.

Save as `powerbi/Inbound_Mode_Landed_Cost.pbix` and export the pages to `outputs/charts/powerbi_page*.png`.
