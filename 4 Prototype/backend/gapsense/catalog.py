"""Product catalogue and solution templates as plain data (deck slides 6-7, A2, A8; BOM sizing note).

Brands are only CNL's verified vendors (A8). Recorder, storage, switch, UPS, rack, cooling and
non-Honeywell cabling items are placeholders under GENERIC. List prices are realistic INR planning
values, not CNL's price list; gm_pct bands: brand business 25-35%, channel boxes 5-7%, enterprise
2-3%, surveillance solution items 9-12%, Honeywell cabling 28% (deck), annuity 20% (A7).
STQC: Matrix and Sparsh cameras certified; Dahua cameras not (note Q4).

Each SKU also carries `spec`, the technical attributes BOM sizing needs; it is not stored in the db.
"""
import sqlite3

GENERIC = "Generic (to validate)"
ZICOM = "Zicom (proposed)"
CNL_SERVICE = "CNL service"
UNRESTRICTED_BRANDS = {GENERIC, ZICOM, CNL_SERVICE}  # placeholders/services: no brand authorisation needed

# slot -> category it is filled by, whether it is an annuity line, and the bom.py sizing rule
TEMPLATES = {
    "surveillance": {
        "ip_camera": {"category": "ip_camera", "recurring": False, "rule": "cameras"},
        "nvr": {"category": "nvr", "recurring": False, "rule": "nvr_channels_bandwidth"},
        "storage_hdd": {"category": "storage_hdd", "recurring": False, "rule": "storage_tb"},
        "poe_switch": {"category": "poe_switch", "recurring": False, "rule": "poe_budget_per_floor"},
        "display": {"category": "display", "recurring": False, "rule": "one_per_nvr"},
        "ups": {"category": "ups", "recurring": False, "rule": "ups_va_battery_wh"},
        "cabling": {"category": "cabling", "recurring": False, "rule": "cat6_boxes"},
        "amc": {"category": "amc", "recurring": True, "rule": "amc_pct_of_hardware"},
        "monitoring": {"category": "monitoring", "recurring": True, "rule": "per_camera_year"},
    },
    "server_room": {
        "rack": {"category": "rack", "recurring": False, "rule": "rack_units"},
        "server": {"category": "server", "recurring": False, "rule": "workload"},
        "network_switch": {"category": "network_switch", "recurring": False, "rule": "nic_ports"},
        "storage_ssd": {"category": "storage_ssd", "recurring": False, "rule": "capacity_tb"},
        "cabling": {"category": "cabling", "recurring": False, "rule": "cat6a_boxes"},
        "ups": {"category": "ups", "recurring": False, "rule": "ups_va_runtime"},
        "cooling": {"category": "cooling", "recurring": False, "rule": "it_load_kw"},
        "display": {"category": "display", "recurring": False, "rule": "console_per_row"},
        "amc": {"category": "amc", "recurring": True, "rule": "amc_pct_of_hardware"},
    },
    "workstation": {
        "pc": {"category": "pc", "recurring": False, "rule": "per_user"},
        "display": {"category": "display", "recurring": False, "rule": "per_user"},
        "endpoint_security": {"category": "endpoint_security", "recurring": True, "rule": "seats_term"},
        "ups": {"category": "ups", "recurring": False, "rule": "per_desk_va"},
        "storage_flash": {"category": "storage_flash", "recurring": False, "rule": "per_user"},
        "cabling": {"category": "cabling", "recurring": False, "rule": "drop_per_user"},
    },
}

SKUS: list[dict] = []


def _add(sku, name, brand, category, price, gm, recurring=False, term=None, stqc=False, oem=True, **spec):
    SKUS.append({"sku": sku, "name": name, "brand": brand, "category": category,
                 "component": category if any(category in t for t in TEMPLATES.values()) else None,
                 "recurring": recurring, "term_months": term, "list_price": float(price), "gm_pct": gm,
                 "discount_floor_pct": round(gm * 0.6, 2), "stqc": stqc, "oem_confidential": oem,
                 "spec": spec})


# ---------------------------------------------------------------- surveillance
CAM_BASE = {2: 3_800, 4: 5_600, 5: 6_900, 8: 9_800}          # dome price by MP
CAM_FORM = {"dome": 1.0, "turret": 1.04, "bullet": 1.08}
CAM_WATTS = {2: 5, 4: 6, 5: 7, 8: 8}                          # typical draw; PoE class 3 reserves 15.4 W
for brand, code, premium, certified in [("Matrix", "MTX", 1.10, True), ("Sparsh", "SPR", 1.15, True),
                                         ("Dahua", "DAH", 0.90, False)]:
    for mp, base in CAM_BASE.items():
        for form, mult in CAM_FORM.items():
            _add(f"{code}-CAM-{form[0].upper()}{mp}", f"{brand} {mp}MP IP {form} camera, IR, H.265",
                 brand, "ip_camera", round(base * mult * premium, -1), 11.0, stqc=certified,
                 mp=mp, form=form, watts=CAM_WATTS[mp], poe_class_w=15.4)
    for mp in (2, 4):
        _add(f"{code}-CAM-PTZ{mp}", f"{brand} {mp}MP IP PTZ camera, 25x zoom", brand, "ip_camera",
             round(CAM_BASE[mp] * 6.5 * premium, -1), 11.0, stqc=certified,
             mp=mp, form="ptz", watts=25, poe_class_w=30.0)

for ch, bays, mbps, max_tb, price in [(8, 1, 80, 10, 7_500), (16, 2, 160, 16, 14_000), (32, 4, 256, 16, 32_000),
                                      (32, 8, 320, 16, 52_000), (64, 8, 384, 16, 98_000), (128, 16, 512, 20, 210_000)]:
    _add(f"GEN-NVR-{ch}C{bays}B", f"NVR {ch}-channel, {bays}-bay, {mbps} Mbps incoming", GENERIC, "nvr",
         price, 10.0, channels=ch, bays=bays, mbps=mbps, max_disk_tb=max_tb, watts=25)
for ch, price in [(8, 11_500), (16, 21_000)]:
    _add(f"GEN-NVR-{ch}CPOE", f"NVR {ch}-channel with {ch} PoE ports, 2-bay", GENERIC, "nvr", price, 10.0,
         channels=ch, bays=2, mbps=80 * ch // 8, max_disk_tb=10, watts=25, poe=True)

for tb, price in [(2, 5_200), (4, 9_000), (6, 13_500), (8, 17_500), (10, 23_000), (12, 27_500),
                  (16, 38_000), (20, 49_000)]:
    _add(f"GEN-HDD-{tb}T", f"Surveillance HDD {tb} TB, 24x7 rated", GENERIC, "storage_hdd", price, 6.0,
         tb=tb, watts=7)

for ports, budget, uplinks, price, managed in [(4, 60, 1, 3_200, False), (8, 120, 2, 6_800, False),
                                               (16, 300, 2, 18_500, False), (24, 370, 4, 26_000, False),
                                               (48, 740, 4, 52_000, False), (8, 150, 2, 9_800, True),
                                               (16, 320, 2, 24_500, True), (24, 410, 4, 34_000, True)]:
    kind = "managed" if managed else "unmanaged"
    _add(f"GEN-POE-{ports}{'M' if managed else 'U'}", f"PoE+ switch {ports}-port, {budget} W budget, "
         f"{uplinks} gigabit/SFP uplinks, {kind}", GENERIC, "poe_switch", price, 9.0,
         ports=ports, budget_w=budget, watts=20 if ports <= 16 else 35)

for code, name, price in [("AGG8", "Aggregation switch 8-port gigabit SFP, managed", 14_000),
                          ("UM8", "Desktop switch 8-port gigabit, unmanaged", 1_900),
                          ("UM16", "Switch 16-port gigabit, unmanaged", 4_800),
                          ("M24", "Access switch 24-port gigabit + 4 SFP, managed", 22_000),
                          ("M48", "Access switch 48-port gigabit + 4 SFP+, managed", 48_000),
                          ("10G24", "ToR switch 24-port 10G SFP+, L3", 185_000),
                          ("10G48", "ToR switch 48-port 10G SFP+ + 6 x 40G, L3", 420_000),
                          ("L3C24", "Core switch 24-port gigabit + 4 x 10G, L3", 95_000)]:
    _add(f"GEN-SW-{code}", name, GENERIC, "network_switch", price, 3.0, watts=15)

for va, wh, price in [(1_000, 324, 24_000), (2_000, 648, 42_000), (3_000, 864, 58_000),
                      (6_000, 0, 125_000), (10_000, 0, 195_000)]:
    _add(f"GEN-UPS-ON{va // 1000}K", f"Online UPS {va // 1000} kVA, double conversion"
         + (f", internal battery {wh} Wh" if wh else ", external battery"), GENERIC, "ups", price, 10.0,
         va=va, battery_wh=wh, online=True)
for va, price in [(600, 3_400), (1_000, 5_600), (1_500, 8_900)]:
    _add(f"GEN-UPS-LI{va}", f"Line-interactive UPS {va} VA (per desk)", GENERIC, "ups", price, 8.0,
         va=va, battery_wh=0, online=False)
_add("GEN-UPS-BAT504", "External battery pack 12 V 42 Ah (504 Wh)", GENERIC, "ups", 9_500, 8.0,
     battery_pack_wh=504)

# Honeywell structured cabling (deck slide 7: 28% GM); boxes are 305 m
for code, name, price, extra in [
        ("C6U305", "Honeywell Cat6 U/UTP cable, 305 m box", 11_800, {"box_m": 305, "grade": "cat6"}),
        ("C6L305", "Honeywell Cat6 U/UTP LSZH cable, 305 m box", 13_900, {"box_m": 305, "grade": "cat6"}),
        ("C6S305", "Honeywell Cat6 F/UTP shielded cable, 305 m box", 16_500, {"box_m": 305, "grade": "cat6"}),
        ("C6A305", "Honeywell Cat6A U/FTP cable, 305 m box", 22_000, {"box_m": 305, "grade": "cat6a"}),
        ("C6AS305", "Honeywell Cat6A S/FTP cable, 305 m box", 26_500, {"box_m": 305, "grade": "cat6a"}),
        ("C5E305", "Honeywell Cat5e U/UTP cable, 305 m box", 7_900, {"box_m": 305, "grade": "cat5e"}),
        ("RJ6P100", "Honeywell Cat6 RJ45 connectors, pack of 100", 2_400, {"pack": 100, "grade": "cat6"}),
        ("RJ6AP100", "Honeywell Cat6A RJ45 connectors, pack of 100", 4_800, {"pack": 100, "grade": "cat6a"}),
        ("PP6-24", "Honeywell Cat6 patch panel 24-port, loaded", 4_200, {}),
        ("PP6-48", "Honeywell Cat6 patch panel 48-port, loaded", 7_800, {}),
        ("PP6A-24", "Honeywell Cat6A patch panel 24-port, loaded", 7_400, {}),
        ("PP6A-48", "Honeywell Cat6A patch panel 48-port, loaded", 13_600, {}),
        ("PC6-1M", "Honeywell Cat6 patch cord 1 m, pack of 10", 1_800, {}),
        ("PC6-2M", "Honeywell Cat6 patch cord 2 m, pack of 10", 2_200, {}),
        ("PC6-3M", "Honeywell Cat6 patch cord 3 m, pack of 10", 2_600, {}),
        ("PC6-5M", "Honeywell Cat6 patch cord 5 m, pack of 10", 3_400, {}),
        ("KJ6-24", "Honeywell Cat6 keystone jack, pack of 24", 3_000, {}),
        ("KJ6A-24", "Honeywell Cat6A keystone jack, pack of 24", 5_200, {}),
        ("FP1", "Honeywell faceplate single-port, pack of 10", 900, {}),
        ("FP2", "Honeywell faceplate dual-port, pack of 10", 1_100, {})]:
    _add(f"HON-{code}", name, "Honeywell", "cabling", price, 28.0, **extra)
_add("GEN-CND25-100", "PVC conduit 25 mm with accessories, 100 m", GENERIC, "cabling", 1_500, 10.0, length_m=100)
_add("GEN-CSG25-100", "PVC casing-capping 25 mm, 100 m", GENERIC, "cabling", 1_300, 10.0, length_m=100)

for u, price, wall in [(6, 4_500, True), (9, 6_000, True), (12, 8_000, True), (15, 9_800, True),
                       (24, 38_000, False), (32, 52_000, False), (42, 72_000, False)]:
    _add(f"GEN-RACK-{u}U", f"{'Wall-mount' if wall else 'Floor-standing'} network rack {u}U", GENERIC, "rack",
         price, 10.0, units=u, wall=wall)

for code, name, price in [("SPLIT15", "Comfort split AC 1.5 TR (5.3 kW), inverter", 42_000),
                          ("SPLIT20", "Comfort split AC 2 TR (7.0 kW), inverter", 52_000),
                          ("PAC35", "Precision AC 3.5 kW, wall-mount", 260_000),
                          ("PAC7", "Precision AC 7 kW, floor-standing", 520_000),
                          ("PAC12", "Precision AC 12.5 kW, floor-standing", 780_000),
                          ("IRC20", "In-row cooling 20 kW", 1_350_000)]:
    _add(f"GEN-COOL-{code}", name, GENERIC, "cooling", price, 10.0)

# AMC is CNL back-to-back at wholesale, partner-delivered (A2): CNL-owned terms, not OEM-confidential
for code, name, price, per_lakh in [
        ("CCTV-COMP", "Comprehensive CCTV AMC, 12 months, per ₹1 lakh of hardware covered", 10_000, True),
        ("CCTV-NONCOMP", "Non-comprehensive IP CCTV/NVR AMC, 12 months, per device", 750, False),
        ("DC-COMP", "Comprehensive server-room AMC, 12 months, per ₹1 lakh of hardware covered", 10_000, True),
        ("UPS-BATT", "UPS battery-replacement contract, 12 months, per kVA", 2_200, False)]:
    _add(f"AMC-{code}-12", name, CNL_SERVICE, "amc", price, 20.0, recurring=True, term=12, oem=False,
         per_lakh=per_lakh)
for term, price in [(12, 1_500), (24, 2_800)]:
    _add(f"ZIC-MON-{term}", f"Monitoring subscription (Zicom, proposed), per camera, {term} months", ZICOM,
         "monitoring", price, 20.0, recurring=True, term=term)

# ---------------------------------------------------------------- general catalogue: channel boxes
for brand, code, prem in [("AOC", "AOC", 1.0), ("Samsung", "SAM", 1.08), ("ViewSonic", "VSN", 1.04)]:
    for size, fhd, qhd in [(22, 7_200, None), (24, 8_900, 14_500), (27, 12_500, 19_000), (32, 19_500, 27_000)]:
        _add(f"{code}-MON-{size}F", f"{brand} {size}\" FHD IPS monitor", brand, "display",
             round(fhd * prem, -1), 6.0, inch=size)
        _add(f"{code}-MON-{size}Q" if qhd else f"{code}-MON-{size}FT",
             f"{brand} {size}\" {'QHD IPS' if qhd else 'FHD touch'} monitor", brand, "display",
             round((qhd or fhd * 1.6) * prem, -1), 6.0, inch=size)
    for size, price in [(27, 26_500), (32, 34_000)]:
        _add(f"{code}-MON-{size}U", f"{brand} {size}\" 4K UHD monitor", brand, "display",
             round(price * prem, -1), 6.0, inch=size)
    for size, price in [(24, 13_900), (27, 21_500)]:
        _add(f"{code}-MON-{size}G", f"{brand} {size}\" 165 Hz gaming monitor", brand, "display",
             round(price * prem, -1), 6.0, inch=size)
    _add(f"{code}-MON-34W", f"{brand} 34\" ultrawide QHD monitor", brand, "display",
         round(38_000 * prem, -1), 6.0, inch=34)
for code, name, size, price in [("EV24", "EIZO FlexScan 24\" office monitor", 24, 32_000),
                                ("EV27", "EIZO FlexScan 27\" QHD office monitor", 27, 52_000),
                                ("CS24", "EIZO ColorEdge 24\" colour-accurate monitor", 24, 98_000),
                                ("CG27", "EIZO ColorEdge 27\" calibration monitor", 27, 240_000),
                                ("CG32", "EIZO ColorEdge 32\" 4K calibration monitor", 32, 420_000),
                                ("DV24", "EIZO DuraVision 24\" 24x7 surveillance monitor", 24, 62_000),
                                ("DV32", "EIZO DuraVision 32\" 24x7 surveillance monitor", 32, 118_000)]:
    _add(f"EIZ-MON-{code}", name, "EIZO", "display", price, 7.0, inch=size)

for code, name, price in [("OFF-I3", "CyberPower PC office desktop, Core i3, 8 GB, 512 GB SSD", 32_000),
                          ("OFF-I5", "CyberPower PC office desktop, Core i5, 16 GB, 512 GB SSD", 44_000),
                          ("OFF-R5", "CyberPower PC office desktop, Ryzen 5, 16 GB, 1 TB SSD", 46_000),
                          ("OFF-I7", "CyberPower PC business desktop, Core i7, 16 GB, 1 TB SSD", 62_000),
                          ("CRE-I7", "CyberPower PC creator workstation, Core i7, 32 GB, RTX 4060", 118_000),
                          ("CRE-R9", "CyberPower PC creator workstation, Ryzen 9, 64 GB, RTX 4070", 185_000),
                          ("CRE-I9", "CyberPower PC creator workstation, Core i9, 64 GB, RTX 4080", 265_000),
                          ("CAD-X", "CyberPower PC CAD workstation, Xeon, 64 GB ECC, RTX A2000", 310_000),
                          ("GAM-R5", "CyberPower PC gaming desktop, Ryzen 5, 16 GB, RTX 4060", 92_000),
                          ("GAM-I5", "CyberPower PC gaming desktop, Core i5, 16 GB, RTX 4060 Ti", 105_000),
                          ("GAM-R7", "CyberPower PC gaming desktop, Ryzen 7, 32 GB, RTX 4070 Super", 158_000),
                          ("GAM-I7", "CyberPower PC gaming desktop, Core i7, 32 GB, RTX 4070 Ti", 182_000),
                          ("GAM-R9", "CyberPower PC gaming desktop, Ryzen 9, 32 GB, RTX 4080 Super", 245_000),
                          ("GAM-I9", "CyberPower PC gaming desktop, Core i9, 64 GB, RTX 4090", 395_000),
                          ("MINI-I5", "CyberPower PC mini PC, Core i5, 16 GB, 512 GB SSD", 39_000)]:
    _add(f"CPP-{code}", name, "CyberPower PC", "pc", price, 6.0)

COMPONENTS = [
    ("Corsair", "COR", [("RAM-D4-8", "Corsair Vengeance LPX 8 GB DDR4-3200", 2_300),
                        ("RAM-D4-16", "Corsair Vengeance LPX 16 GB DDR4-3200", 3_900),
                        ("RAM-D4-32", "Corsair Vengeance LPX 32 GB (2x16) DDR4-3200", 7_400),
                        ("RAM-D5-16", "Corsair Vengeance 16 GB DDR5-5600", 5_200),
                        ("RAM-D5-32", "Corsair Vengeance 32 GB (2x16) DDR5-6000", 10_500),
                        ("RAM-D5-64", "Corsair Vengeance 64 GB (2x32) DDR5-6000", 19_800),
                        ("PSU-550", "Corsair CX550 power supply, 80+ Bronze", 5_400),
                        ("PSU-650", "Corsair CX650 power supply, 80+ Bronze", 6_300),
                        ("PSU-750", "Corsair RM750e power supply, 80+ Gold", 9_400),
                        ("PSU-850", "Corsair RM850e power supply, 80+ Gold", 11_200),
                        ("PSU-1000", "Corsair RM1000x power supply, 80+ Gold", 17_500),
                        ("AIO-240", "Corsair Nautilus 240 liquid CPU cooler", 8_900),
                        ("AIO-360", "Corsair iCUE H150i liquid CPU cooler, 360 mm", 16_500),
                        ("CASE-4000D", "Corsair 4000D Airflow mid-tower case", 8_200),
                        ("CASE-5000D", "Corsair 5000D Airflow mid-tower case", 13_900),
                        ("CASE-3500X", "Corsair 3500X tempered-glass case", 9_600),
                        ("FAN-120-3", "Corsair RS120 ARGB fans, 3-pack", 4_600),
                        ("SSD-MP600-1", "Corsair MP600 Pro 1 TB NVMe SSD", 9_800),
                        ("SSD-MP600-2", "Corsair MP600 Pro 2 TB NVMe SSD", 17_200),
                        ("PASTE", "Corsair XTM70 thermal paste", 900)]),
    ("Cooler Master", "CM", [("CASE-NR200", "Cooler Master NR200P mini-ITX case", 8_400),
                             ("CASE-TD500", "Cooler Master TD500 Mesh mid-tower case", 8_900),
                             ("CASE-H500", "Cooler Master MasterCase H500", 10_400),
                             ("CASE-Q300L", "Cooler Master Q300L micro-ATX case", 3_900),
                             ("CASE-HAF700", "Cooler Master HAF 700 full-tower case", 24_500),
                             ("CASE-CMP510", "Cooler Master CMP 510 mid-tower case", 5_200),
                             ("AIR-212", "Cooler Master Hyper 212 air CPU cooler", 2_900),
                             ("AIR-622", "Cooler Master Hyper 622 Halo air CPU cooler", 5_600),
                             ("AIO-240", "Cooler Master MasterLiquid 240L Core", 6_400),
                             ("AIO-360", "Cooler Master MasterLiquid 360 Atmos", 13_200),
                             ("PAD-U3", "Cooler Master NotePal U3 laptop cooling pad", 2_700),
                             ("FAN-120", "Cooler Master SickleFlow 120 ARGB fan", 1_100),
                             ("PSU-650", "Cooler Master MWE 650 Bronze V2 power supply", 5_200),
                             ("PSU-750", "Cooler Master MWE Gold 750 V2 power supply", 8_100),
                             ("PSU-850", "Cooler Master MWE Gold 850 V2 power supply", 9_900),
                             ("PSU-1200", "Cooler Master V1200 Platinum power supply", 22_000)]),
    ("Colorful", "CLF", [("GPU-3050", "Colorful GeForce RTX 3050 6 GB graphics card", 17_500),
                         ("GPU-4060", "Colorful GeForce RTX 4060 8 GB graphics card", 29_500),
                         ("GPU-4060TI", "Colorful GeForce RTX 4060 Ti 8 GB graphics card", 39_000),
                         ("GPU-4070", "Colorful GeForce RTX 4070 12 GB graphics card", 57_000),
                         ("GPU-4070S", "Colorful iGame RTX 4070 Super 12 GB graphics card", 64_000),
                         ("GPU-4070TIS", "Colorful iGame RTX 4070 Ti Super 16 GB graphics card", 84_000),
                         ("GPU-4080S", "Colorful iGame RTX 4080 Super 16 GB graphics card", 112_000),
                         ("GPU-4090", "Colorful iGame RTX 4090 24 GB graphics card", 205_000),
                         ("MB-H610", "Colorful H610M motherboard (LGA1700)", 7_200),
                         ("MB-B760", "Colorful B760M motherboard (LGA1700, DDR5)", 11_500),
                         ("MB-Z790", "Colorful iGame Z790 motherboard", 24_500),
                         ("MB-B650", "Colorful B650M motherboard (AM5)", 13_400),
                         ("MB-A620", "Colorful A620M motherboard (AM5)", 8_600),
                         ("MB-X670", "Colorful X670E motherboard (AM5)", 27_800)]),
    ("Zion", "ZN", [("RAM-D4-8", "Zion 8 GB DDR4-3200 desktop memory", 1_900),
                    ("RAM-D4-16", "Zion 16 GB DDR4-3200 desktop memory", 3_300),
                    ("RAM-SO-8", "Zion 8 GB DDR4-3200 laptop memory", 1_950),
                    ("RAM-SO-16", "Zion 16 GB DDR4-3200 laptop memory", 3_400)]),
]
for brand, code, items in COMPONENTS:
    for c, name, price in items:
        _add(f"{code}-{c}", name, brand, "pc_component", price, 6.0)

FLASH = [
    ("Lexar", "LXR", [("SSD-S256", "Lexar NS100 256 GB SATA SSD", 2_100), ("SSD-S512", "Lexar NS100 512 GB SATA SSD", 3_300),
                      ("SSD-S1T", "Lexar NQ100 1 TB SATA SSD", 5_900), ("SSD-N512", "Lexar NM620 512 GB NVMe SSD", 3_700),
                      ("SSD-N1T", "Lexar NM710 1 TB NVMe SSD", 6_400), ("SSD-N2T", "Lexar NM790 2 TB NVMe SSD", 12_900),
                      ("SSD-N4T", "Lexar NM790 4 TB NVMe SSD", 25_500), ("PSSD-1T", "Lexar SL500 1 TB portable SSD", 8_900),
                      ("PSSD-2T", "Lexar SL500 2 TB portable SSD", 15_800), ("SD-64", "Lexar Professional 64 GB SDXC UHS-II", 3_200),
                      ("SD-128", "Lexar Professional 128 GB SDXC UHS-II", 5_400), ("SD-256", "Lexar Professional 256 GB SDXC UHS-II", 9_800),
                      ("MSD-64", "Lexar PLAY 64 GB microSDXC", 900), ("MSD-128", "Lexar PLAY 128 GB microSDXC", 1_300),
                      ("MSD-256", "Lexar PLAY 256 GB microSDXC", 2_300), ("MSD-512", "Lexar PLAY 512 GB microSDXC", 4_300),
                      ("CFE-128", "Lexar Professional CFexpress Type B 128 GB", 13_500),
                      ("CFE-256", "Lexar Professional CFexpress Type B 256 GB", 22_500),
                      ("USB-64", "Lexar JumpDrive 64 GB USB 3.2", 650), ("USB-128", "Lexar JumpDrive 128 GB USB 3.2", 1_050),
                      ("USB-256", "Lexar JumpDrive 256 GB USB 3.2", 1_950), ("RDR-CFE", "Lexar CFexpress/SD dual card reader", 4_900)]),
    ("PNY", "PNY", [("SSD-S250", "PNY CS900 250 GB SATA SSD", 2_000), ("SSD-S500", "PNY CS900 500 GB SATA SSD", 3_100),
                    ("SSD-S1T", "PNY CS900 1 TB SATA SSD", 5_600), ("SSD-N500", "PNY CS1031 500 GB NVMe SSD", 3_400),
                    ("SSD-N1T", "PNY CS2241 1 TB NVMe SSD", 6_100), ("SSD-N2T", "PNY CS2241 2 TB NVMe SSD", 11_800),
                    ("SSD-N4T", "PNY CS3150 4 TB NVMe SSD", 27_000), ("PSSD-1T", "PNY EliteX-PRO 1 TB portable SSD", 8_400),
                    ("SD-64", "PNY Elite 64 GB SDXC", 750), ("SD-128", "PNY Elite 128 GB SDXC", 1_200),
                    ("MSD-64", "PNY Pro Elite 64 GB microSDXC", 850), ("MSD-128", "PNY Pro Elite 128 GB microSDXC", 1_250),
                    ("MSD-256", "PNY Pro Elite 256 GB microSDXC", 2_200), ("MSD-512", "PNY Pro Elite 512 GB microSDXC", 4_100),
                    ("USB-64", "PNY Turbo 64 GB USB 3.2", 600), ("USB-128", "PNY Turbo 128 GB USB 3.2", 980),
                    ("USB-256", "PNY Turbo 256 GB USB 3.2", 1_850), ("DUO-128", "PNY Duo-Link 128 GB USB-C/USB-A", 1_400)]),
    ("Zion", "ZN", [("SSD-S256", "Zion 256 GB SATA SSD", 1_800), ("SSD-S512", "Zion 512 GB SATA SSD", 2_900),
                    ("SSD-S1T", "Zion 1 TB SATA SSD", 5_200), ("SSD-N256", "Zion 256 GB NVMe SSD", 2_000),
                    ("SSD-N512", "Zion 512 GB NVMe SSD", 3_200), ("SSD-N1T", "Zion 1 TB NVMe SSD", 5_700)]),
]
for brand, code, items in FLASH:
    for c, name, price in items:
        _add(f"{code}-{c}", name, brand, "storage_flash", price, 5.5)

for brand, code in [("Lexar", "LXR"), ("PNY", "PNY")]:
    for kind, mult in [("SATA", 1.0), ("NVMe", 1.25)]:
        for tb, price in [(0.96, 14_500), (1.92, 26_000), (3.84, 49_000)]:
            _add(f"{code}-ESSD-{kind[0]}{int(tb * 100)}", f"{brand} enterprise {kind} SSD {tb} TB", brand,
                 "storage_ssd", round(price * mult, -2), 3.0, tb=tb)

for code, name, price in [
        ("1U-E2", "Super Micro 1U server, Xeon E-2400, 32 GB, 2 x 960 GB SSD", 215_000),
        ("1U-S4", "Super Micro 1U server, Xeon Silver 4410Y, 64 GB, 2 x 960 GB SSD", 385_000),
        ("1U-S4D", "Super Micro 1U server, 2 x Xeon Silver 4410Y, 128 GB", 520_000),
        ("1U-G5", "Super Micro 1U server, Xeon Gold 5415+, 128 GB", 610_000),
        ("1U-G6", "Super Micro 1U server, 2 x Xeon Gold 6430, 256 GB", 1_150_000),
        ("1U-EP", "Super Micro 1U server, AMD EPYC 9124, 128 GB", 640_000),
        ("1U-EPD", "Super Micro 1U server, 2 x AMD EPYC 9254, 256 GB", 1_280_000),
        ("2U-S4", "Super Micro 2U server, Xeon Silver 4410Y, 64 GB, 8-bay", 430_000),
        ("2U-S4D", "Super Micro 2U server, 2 x Xeon Silver 4416+, 128 GB, 12-bay", 640_000),
        ("2U-G5", "Super Micro 2U server, Xeon Gold 5418Y, 128 GB, 12-bay", 720_000),
        ("2U-G6", "Super Micro 2U server, 2 x Xeon Gold 6438Y+, 256 GB, 12-bay", 1_390_000),
        ("2U-EP", "Super Micro 2U server, AMD EPYC 9224, 128 GB, 12-bay", 760_000),
        ("2U-EPD", "Super Micro 2U server, 2 x AMD EPYC 9354, 384 GB, 24-bay", 1_620_000),
        ("2U-GPU", "Super Micro 2U GPU server, 2 x Xeon Gold 6430, 4 GPU slots", 1_950_000),
        ("4U-GPU", "Super Micro 4U GPU server, 2 x AMD EPYC 9354, 8 GPU slots", 3_400_000),
        ("4U-STO", "Super Micro 4U storage server, 36-bay, Xeon Silver", 980_000),
        ("TWR-E2", "Super Micro tower server, Xeon E-2400, 32 GB", 168_000),
        ("TWR-S4", "Super Micro tower server, Xeon Silver 4410Y, 64 GB", 345_000),
        ("TWIN-2U", "Super Micro TwinPro 2U 4-node server, Xeon Silver", 2_100_000),
        ("EDGE-1U", "Super Micro short-depth edge server, Xeon D", 185_000),
        ("WS-W7", "Super Micro workstation, Xeon W-2400, 64 GB", 420_000),
        ("SBE-6U", "Super Micro blade enclosure 6U", 980_000),
        ("NAS-1U", "Super Micro 1U storage appliance, 4-bay", 240_000),
        ("NAS-2U", "Super Micro 2U storage appliance, 12-bay", 520_000),
        ("JBOD-4U", "Super Micro 4U JBOD 60-bay expansion", 880_000),
        ("PSU-RED", "Super Micro redundant power supply module 1200 W", 32_000)]:
    _add(f"SMC-{code}", name, "Super Micro", "server", price, 2.5)

for code, name, price in [("KB-K55", "Corsair K55 RGB Pro keyboard", 3_900), ("KB-K70", "Corsair K70 RGB Pro mechanical keyboard", 13_500),
                          ("KB-K65", "Corsair K65 Plus wireless 75% keyboard", 14_200), ("KB-K100", "Corsair K100 RGB optical keyboard", 21_500),
                          ("KB-K60", "Corsair K60 Pro TKL keyboard", 8_900), ("KB-K57", "Corsair K57 RGB wireless keyboard", 8_400),
                          ("MS-HAR", "Corsair Harpoon RGB wireless mouse", 3_800), ("MS-M65", "Corsair M65 RGB Ultra mouse", 6_400),
                          ("MS-DS", "Corsair Darkstar wireless MMO mouse", 10_800), ("MS-SAB", "Corsair Sabre RGB Pro mouse", 4_900),
                          ("MS-KAT", "Corsair Katar Pro mouse", 2_300), ("HS-HS35", "Corsair HS35 v2 stereo headset", 3_600),
                          ("HS-HS55", "Corsair HS55 wireless headset", 7_900), ("HS-HS80", "Corsair HS80 RGB wireless headset", 13_900),
                          ("HS-VOID", "Corsair Void Wireless v2 headset", 9_400), ("HS-VRT", "Corsair Virtuoso Pro headset", 16_900),
                          ("MP-MM300", "Corsair MM300 extended mouse pad", 2_400)]:
    _add(f"COR-{code}", name, "Corsair", "peripherals", price, 6.5)
for code, name, price in [("KB-CK352", "Cooler Master CK352 mechanical keyboard", 5_900), ("KB-MK770", "Cooler Master MK770 wireless keyboard", 9_200),
                          ("KB-SK622", "Cooler Master SK622 60% wireless keyboard", 8_400), ("MS-MM712", "Cooler Master MM712 wireless mouse", 5_400),
                          ("MS-MM311", "Cooler Master MM311 wireless mouse", 1_900), ("MS-MM720", "Cooler Master MM720 mouse", 3_900),
                          ("HS-MH630", "Cooler Master MH630 headset", 3_400), ("HS-MH670", "Cooler Master MH670 wireless headset", 7_200)]:
    _add(f"CM-{code}", name, "Cooler Master", "peripherals", price, 6.5)

# ---------------------------------------------------------------- brand business
for years, seat_ksos, seat_next in [(1, 3_250, 4_900), (2, 5_650, 8_500), (3, 7_900, 11_900)]:
    _add(f"KAS-KSOS-{years}Y", f"Kaspersky Small Office Security, per seat, {years} year", "Kaspersky",
         "endpoint_security", seat_ksos, 25.0, recurring=True, term=12 * years, seats=1, max_seats=25)
    _add(f"KAS-NEXT-{years}Y", f"Kaspersky Next EDR Foundations, per seat, {years} year", "Kaspersky",
         "endpoint_security", seat_next, 25.0, recurring=True, term=12 * years, seats=1)
    for edition, base in [("Standard", 1_200), ("Plus", 1_700), ("Premium", 2_400)]:
        for devices, mult in [(1, 1.0), (3, 2.2)]:
            _add(f"KAS-{edition[:3].upper()}-{devices}D{years}Y", f"Kaspersky {edition}, {devices} device"
                 f"{'s' if devices > 1 else ''}, {years} year", "Kaspersky", "endpoint_security",
                 round(base * mult * (1 + 0.8 * (years - 1)), -1), 30.0, recurring=True, term=12 * years,
                 seats=devices)

PURIFIERS = [("V1", "Air Touch V1", 7_990, "S"), ("V2", "Air Touch V2", 10_990, "S"), ("V3", "Air Touch V3", 13_990, "M"),
             ("V5", "Air Touch V5", 17_990, "M"), ("I8", "Air Touch i8", 24_990, "L"), ("P2", "Air Touch P2 (large room)", 32_990, "L")]
for code, name, price, family in PURIFIERS:
    _add(f"HON-AP-{code}", f"Honeywell {name} air purifier", "Honeywell", "air_purifier", price, 30.0, filter_family=family)
for family, hepa, carbon in [("S", 1_990, 990), ("M", 2_490, 1_290), ("L", 3_490, 1_690)]:
    _add(f"HON-FLT-HEPA-{family}", f"Honeywell HEPA replacement filter ({family} series), 6-month life", "Honeywell",
         "air_filter", hepa, 32.0, recurring=True, term=6, filter_family=family)
    _add(f"HON-FLT-CARB-{family}", f"Honeywell activated-carbon filter ({family} series), 4-month life", "Honeywell",
         "air_filter", carbon, 32.0, recurring=True, term=4, filter_family=family)
for family in "SML":
    _add(f"HON-FLT-PRE-{family}", f"Honeywell washable pre-filter ({family} series)", "Honeywell", "air_filter",
         590, 32.0, filter_family=family)

for brand, code, gm, items in [
        ("Instax Fujifilm", "INX", 28.0, [("MINI12", "Instax mini 12 instant camera", 7_499), ("MINI99", "Instax mini 99 instant camera", 15_999),
                                          ("EVO", "Instax mini Evo hybrid camera", 18_999), ("SQ1", "Instax SQUARE SQ1 instant camera", 11_999),
                                          ("WIDE300", "Instax WIDE 300 instant camera", 12_499), ("LINK3", "Instax mini Link 3 smartphone printer", 9_999),
                                          ("FILM-MINI20", "Instax mini film, 20 shots", 1_299), ("FILM-SQ10", "Instax SQUARE film, 10 shots", 1_099),
                                          ("FILM-WIDE20", "Instax WIDE film, 20 shots", 1_999), ("FILM-MINI-RB", "Instax mini film rainbow, 10 shots", 899)]),
        ("Ruark", "RUA", 32.0, [("R1", "Ruark R1 Mk4 DAB/FM radio", 24_990), ("R2", "Ruark R2 Mk4 smart music system", 59_990),
                                ("R3", "Ruark R3S compact music system", 89_990), ("MR1", "Ruark MR1 Mk2 Bluetooth speakers", 44_990),
                                ("R410", "Ruark R410 integrated music console", 299_990)]),
        ("Lenco", "LEN", 30.0, [("LS10", "Lenco LS-10 turntable with speakers", 9_990), ("LS50", "Lenco LS-50 turntable", 14_990),
                                ("L3808", "Lenco L-3808 direct-drive turntable", 19_990), ("LBT188", "Lenco LBT-188 Bluetooth turntable", 29_990),
                                ("PA45", "Lenco PA-45 portable speaker", 5_990)]),
        ("OM Systems", "OMS", 26.0, [("OM1M2", "OM System OM-1 Mark II body", 219_990), ("OM5", "OM System OM-5 with 12-45 mm kit", 139_990),
                                     ("TG7", "OM System Tough TG-7 compact camera", 54_990), ("L1240", "M.Zuiko 12-40 mm f/2.8 PRO II lens", 84_990),
                                     ("L40150", "M.Zuiko 40-150 mm f/4 PRO lens", 89_990), ("L150600", "M.Zuiko 150-600 mm IS lens", 279_990),
                                     ("L25", "M.Zuiko 25 mm f/1.8 lens", 29_990)]),
        ("Cricut", "CRI", 30.0, [("JOY", "Cricut Joy cutting machine", 19_990), ("EXP3", "Cricut Explore 3 cutting machine", 34_990),
                                 ("MAK3", "Cricut Maker 3 cutting machine", 49_990), ("EP3", "Cricut EasyPress 3 heat press", 17_990),
                                 ("MUGP", "Cricut Mug Press", 15_990), ("MAT-STD", "Cricut StandardGrip cutting mat, 3-pack", 1_990)])]:
    for c, name, price in items:
        _add(f"{code}-{c}", name, brand, "consumer_electronics", price, gm)

BY_SKU = {s["sku"]: s for s in SKUS}
assert len(BY_SKU) == len(SKUS), "duplicate SKU codes"

SEGMENT_DISCOUNT = {"long_tail": 0.0, "mid": 0.02, "key": 0.04}  # partner price list tiers (assumption)


def partner_price(sku_row, segment: str = "long_tail") -> float:
    """Partner price list: list price minus the partner segment's discount, never below CNL's
    discount floor (the discount is capped at gm_pct - discount_floor_pct)."""
    headroom = (sku_row["gm_pct"] - sku_row["discount_floor_pct"]) / 100
    return round(sku_row["list_price"] * (1 - min(SEGMENT_DISCOUNT[segment], headroom)), 2)


COLUMNS = ("sku", "name", "brand", "category", "component", "recurring", "term_months", "list_price",
           "gm_pct", "discount_floor_pct", "stqc", "oem_confidential")


def load_catalog(con: sqlite3.Connection) -> int:
    con.executemany(f"INSERT OR REPLACE INTO product ({','.join(COLUMNS)}) VALUES ({','.join('?' * len(COLUMNS))})",
                    [tuple(int(s[c]) if isinstance(s[c], bool) else s[c] for c in COLUMNS) for s in SKUS])
    con.commit()
    return len(SKUS)
