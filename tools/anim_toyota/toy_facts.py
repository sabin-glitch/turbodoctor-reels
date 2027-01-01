"""Every number shown or spoken in the reel, with its source, and the arithmetic behind the derived ones.
`python3 toy_facts.py` prints the derived values (the check run before delivery). Sources read on 01.01.2027."""

F = dict(
    # Toyota, the company
    toyota_sales_2025_mil=11.3,      # GROUP sales 2025 (Toyota, Lexus, Daihatsu, Hino: 11,322,575), record; top-selling automaker 6th year in a row; Toyota + Lexus alone: 10,536,807 (Reuters / Bloomberg / RTE, 29.01.2026)
    toyota_rank_years=6,
    hyb_share_2025=42.0,             # petrol-electric hybrids, % of Toyota + Lexus sales 2025 (Reuters, 29.01.2026)
    bev_share_2025=1.9,              # battery-electric, same source
    # Akio Toyoda, January 2024 (Toyota Times; Bloomberg 23.01.2024): BEVs will reach 30% market share at most; "the enemy is CO2"
    bev_cap=30,
    # the 1:6:90 rule (Toyota document for its dealers, 2023): raw materials of 1 long-range BEV = 6 PHEV = 90 HEV
    rule=(1, 6, 90),
    # the new engines (Toyota Times 04.06.2024, Multipathway Workshop 28.05.2024; Toyota Motor Europe 10.2026 via WardsAuto / InsideEVs)
    eng15_vol=-10, eng15_h=-10,      # 1.5 NA vs today's 1.5 three-cylinder: volume and height, %
    eng15t_vol=-20, eng15t_h=-15,    # 1.5 turbo vs the 2.5 NA
    eng20t_vol=-10, eng20t_h=-10,    # 2.0 turbo vs the 2.4 turbo
    hyb_new_eff=15,                  # next-generation hybrid system with the 1.5: fuel economy target, %
    # prices: Toyota Romania list prices incl. VAT, December 2026
    price_hev=32993.07,              # C-HR 1.8 HEV FWD Active (toyota.ro price list 01-31.12.2026)
    price_bev=38553.0,               # C-HR+ electric, 57.7 kWh, from (Toyota Romania dealers, 12.2026; list 06.2026: 38,536.08)
    cons_hev=4.7,                    # l/100 km WLTP combined (list: 4.7-4.8)
    cons_bev=13.4,                   # kWh/100 km WLTP combined (C-HR+ 167 CP)
    batt_hev=0.8, batt_bev=57.7,     # kWh (the same two price lists)
    # energy prices, Romania
    petrol=8.95,                     # lei/l, national average standard 95, 01.01.2027 (Peco Online / pretcarburant.ro)
    kwh_home=1.60,                   # lei/kWh, household, all taxes: big suppliers 1.53-1.81, cheapest offer 1.19 (12.2026)
    kwh_dc=2.60,                     # lei/kWh, public DC fast charging: 2.30-2.95 by network and power
    km_year=15000,
    eur=5.3497,                      # BNR, 30.12.2026
)


def derived():
    f = F; d = {}
    d['cost_hev'] = f['cons_hev'] * f['petrol']                    # lei / 100 km
    d['cost_bev_home'] = f['cons_bev'] * f['kwh_home']
    d['cost_bev_dc'] = f['cons_bev'] * f['kwh_dc']
    d['price_diff'] = f['price_bev'] - f['price_hev']              # EUR
    d['save_home_eur'] = (d['cost_hev'] - d['cost_bev_home']) * f['km_year'] / 100 / f['eur']
    d['save_dc_eur'] = (d['cost_hev'] - d['cost_bev_dc']) * f['km_year'] / 100 / f['eur']
    d['payback_home'] = d['price_diff'] / d['save_home_eur']       # years
    d['payback_dc'] = d['price_diff'] / d['save_dc_eur']
    d['batt_ratio'] = f['batt_bev'] / f['batt_hev']
    d['other_share'] = 100 - f['hyb_share_2025'] - f['bev_share_2025']
    return d


D = derived()

if __name__ == '__main__':
    for k, v in D.items(): print(f'{k:16s} {v:10.2f}')
    # what the voice says, against the arithmetic
    said = dict(cost_hev=42, cost_bev_home=21, cost_bev_dc=35, payback_home=10, batt_ratio=70)
    for k, v in said.items():
        ok = abs(D[k] - v) / v < .06
        print(f'spus {v:>3} vs calcul {D[k]:6.2f}  {"OK" if ok else "DIFERIT"}   ({k})')
    print(f"spus 33.000 / 38.500 vs listă {F['price_hev']:.0f} / {F['price_bev']:.0f}")
    # sensitivity of the payback (years) to the home electricity price and the yearly distance
    for kwh in (1.19, 1.60, 1.81):
        for km in (10000, 15000, 20000):
            s = (D['cost_hev'] - F['cons_bev'] * kwh) * km / 100 / F['eur']
            print(f'  curent {kwh:.2f} lei/kWh, {km} km/an -> {D["price_diff"] / s:5.1f} ani')
