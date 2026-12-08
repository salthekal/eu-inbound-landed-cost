"""Rates applied to the real Eurostat import flows. SOURCE = published figure, ASSUMPTION = planning value."""

FX_USD_PER_EUR = 1.0865            # SOURCE: ECB reference rate, 7 Dec 2026

# Sea, Shanghai -> Rotterdam, 40ft
SEA_USD_40FT = 3994                # SOURCE: Drewry WCI, 3 Dec 2026
SEA_PSS_USD_40FT = 1000            # SOURCE: Dec 2026 North Europe peak season surcharges (USD 500/TEU to 1,500/FEU), midpoint
SEA_PAYLOAD_KG = 8000              # ASSUMPTION: boxed power electronics fill a 40ft by volume before weight (sensitivity 6-12 t)
SEA_PORT_EUR_40FT = 285 + 785      # ASSUMPTION: Rotterdam terminal handling + truck to a Dutch warehouse
SEA_TRANSIT_DAYS = 40              # ASSUMPTION: port to port incl. dwell

# Air, China/Taiwan/Vietnam -> Schiphol, per chargeable kg
AIR_RATE_USD_KG = 6.00             # SOURCE: China-Europe peak range USD 4.50-7.50/kg, midpoint
AIR_FUEL_USD_KG = 1.25             # SOURCE: fuel surcharge USD 0.50-2.00/kg; jet fuel +112.8% y/y (IATA, Oct 2026)
AIR_HANDLING_USD_KG = 0.20         # SOURCE: terminal handling USD 0.10-0.30/kg
AIR_TRANSIT_DAYS = 5               # ASSUMPTION: airport to airport incl. handling

CAPITAL_COST_YEAR = 0.10           # ASSUMPTION: cost of money tied up in stock in transit

# Duty on CN 8504 40 depends on the 10-digit code (SOURCES: globx.eu checked against TARIC Oct 2026;
# fbkpower.com; ITA for IT/telecom power supplies)
DUTY_OPTIONS = {"0% (ITA: IT and telecom supplies)": 0.0, "2.7% (8504 40 90)": 0.027, "3.7% (most 8504 40)": 0.037}

VAT_RATE = 0.21                    # SOURCE: Dutch standard VAT
VAT_REFUND_LAG_DAYS = 55           # ASSUMPTION: monthly return filed by end of next month + refund time
