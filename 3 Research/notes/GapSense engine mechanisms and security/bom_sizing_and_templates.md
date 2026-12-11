# BOM sizing rules and solution templates (Partner BOM builder + GapSense Engine 2)

Scope: the engineering rules that turn "office, 3 floors, 40 cameras, 30-day recording, government site" into a full bill of materials, plus solution templates used to say "partner owns 6 of 9 components". India market, December 2026. Brands are limited to CNL's verified vendors (AOC, Dahua, Honeywell, Lexar, Super Micro, CyberPower PC, PNY, Samsung monitors, ViewSonic, Sparsh, Matrix, Kaspersky, EIZO). Recorder, HDD, switch and UPS brands are placeholders.

Research ran on about 20 searches and fetches. Primary sources: the STQC procedure PDF, Dahua datasheets, Seagate datasheets and Redington financials. Several numbers come from vendor blogs, and each one is labelled as such.

---

## Q1. Surveillance template: components and how each is sized

### Takeaway
A CCTV BOM has 9 sizeable components. Each one comes from a few site inputs: camera count, resolution/codec, retention days, recording hours, floors, average cable run, backup minutes and site type. Every quantity follows from those inputs with the formulas below. The template can be the GapSense Engine 2 "solution" definition, with 9 slots.

### Cited Findings
- Storage formula: daily GB per camera = bitrate (Mbps) x 10.8; total = daily GB x cameras x retention days. A 4 Mbps camera writes about 43.2 GB/day — [Omada Networks](https://www.omadanetworks.com/ph/blog/2818/how-much-cctv-storage-do-you-need-for-24-7-recording-/); same formula in Kbps form at [Reolink](https://reolink.com/blog/cctv-storage-calculation-formula/)
- Motion or event recording reduces storage; calculators apply activity multipliers (e.g. 0.25 for low activity) — [CCTV Camera Pros calculator](https://videos.cctvcamerapros.com/video-storage-calculator.md)
- NVR incoming bandwidth is a hard limit, separate from channel count. Example: Dahua NVR4832-4KS2/I (32 ch, 2U) lists 256 Mbps access/storage/forwarding with AI off, 8 SATA bays, up to 10 TB per disk — [Dahua](https://www.dahuasecurity.com/products/All-Products/Discontinued-Products/Network-Recorders/NVR4832-4KS2/I)
- Dahua NVR5832-EI (32 ch, 8 SATA, up to 16 TB per disk) lists 384 Mbps incoming with AI disabled, dropping to 200 Mbps with AI enabled — [Dahua NVR5832-EI](https://www.dahuasecurity.com/bd/products/All-Products/Network-Recorders/WizSense-Series/NVR-5-EI-Series/8HDD/NVR5832-EI)
- PoE: 802.3af delivers 15.4 W at the switch port (12.95 W at the device); 802.3at delivers 30 W (25.5 W at the device). Most fixed cameras fit 802.3af; heaters, motorised zoom, high-output IR or multi-sensor heads may need 802.3at or higher — [element14](https://community.element14.com/members-area/b/blog/posts/choosing-poe-switches-and-power-budgets-for-ip-camera-deployments); [TP-Link/Omada PoE guide](https://www.omadanetworks.com/ph/blog/2627/poe-switch-guide-standards-power-budget-and-planning-for-business/)
- Switches reserve power by the class a device declares, not by what it actually draws (unless 802.3bt Autoclass). A Class 3 device takes 15.4 W of the budget even if it draws 7.5 W — [Trendnet](https://www.trendnet.com/press/resource-library/how-poe-device-class-affects-your-poe-budget)
- Common convention: size the PoE budget 20–30% above total reserved draw. Example: 12 PTZ x 25 W = 300 W, +20% = 360 W — [element14](https://community.element14.com/members-area/b/blog/posts/choosing-poe-switches-and-power-budgets-for-ip-camera-deployments) (a planning habit, not a standard)
- Cabling: ANSI/TIA-568 limits a horizontal twisted-pair channel to 100 m, made up of a 90 m permanent link plus 10 m total of patch and equipment cords — [CablingInstall](https://www.cablinginstall.com/cable/article/14281909/going-the-distance-what-you-need-to-know-about-breaking-the-100meter-distance-limitation); [CommScope](https://www.commscope.com/insights/the-enterprise-source/extended-reach-the-fact-file/)
- Cat6 carries 1G over the full 100 m channel; 10G only to about 55 m (secondary source). Cat6A carries 10G over the full 100 m — [Windy City Wire](https://windycitywire.com/blogs/UNDERSTANDING-DISTANCE-LIMITS-ACROSS-CAT5E-CAT6-AND-CAT6A-NETWORKS)
- UPS: VA = W / power factor. Default PF 0.8 if unknown (some tools use 0.9). Add 1.2–1.25x headroom. Battery energy (Wh) = load W x backup hours / (inverter efficiency x usable depth), e.g. 300 W for 1 h at 85% efficiency and 80% depth ≈ 441 Wh — [Legrand](https://www.legrand.com/datacenter/int-en/news/understanding-ups-capacity-practical-guide-for-technical-decision-makers); [Eaton VA vs W](https://images.eaton.com/sg/en-us/products/backup-power-ups-surge-it-power-distribution/backup-power-ups/va-versus-watts--eaton.html); [Anker Solix](https://www.ankersolix.com/blogs/battery/battery-backup-calculator-for-ups)
- Measure real draw where possible; nameplate ratings overstate it — [TechTarget](https://www.techtarget.com/news/How-do-I-size-a-UPS-unit/866149/)
- AMC is a standard line in Indian institutional CCTV tenders. Example: SBI specified a 1-year comprehensive warranty followed by 4 years of onsite comprehensive AMC — [SBI CCTV NIT](https://sbi.co.in/webfiles/uploads/files_2122/07092021_NOTICE%20INVITING%20TENDER%20CCTV%20FOR%20UPLOADING.pdf)

### Inferences (template definition for the prototype)

**Site inputs:** `cams`, `mp` (2/4/8), `codec` (h264/h265), `fps` (default 15), `hours_per_day` (24), `retention_days`, `floors`, `avg_run_m` (default 40), `backup_min` (default 30), `site_type` (govt/private), `growth` (default 1.2).

| # | Component | Sizing rule (defaults are assumptions) | CNL brand slot |
|---|---|---|---|
| 1 | IP cameras | qty = `cams`; mix of dome (indoor) and bullet (outdoor) from the site description; must be STQC/ER-compliant (Q4) | Matrix, Sparsh, Dahua (see the Dahua flag in Q4) |
| 2 | NVR / recorder | channels ≥ `cams` x 1.1–1.25, rounded up to 8/16/32/64; **and** incoming Mbps ≥ Σ bitrate x 1.25; **and** bays x max-disk ≥ storage TB. If no single box fits, split across 2 NVRs | Matrix (Dahua NVRs are listed but carry the same certification question); otherwise placeholder |
| 3 | Surveillance HDD | TB = Σ bitrate Mbps x 10.8 x days / 1000, x 1.1 for formatting and overhead; disks = ceil(TB / disk size); +1 if RAID5 | placeholder (WD Purple / Seagate SkyHawk class) |
| 4 | PoE switches | ports = cams per floor (or per closet), + 2 uplinks; PoE budget ≥ Σ class max per port x 1.2–1.3; one per floor or IDF; core or aggregation switch if > 1 floor | placeholder |
| 5 | Display / monitor | 1 per NVR viewing point (default 1 x 22–32"); video wall only if a control room is mentioned | AOC, Samsung, ViewSonic, EIZO (EIZO for 24x7 control room) |
| 6 | UPS | load W = NVR + HDDs + switches (PoE draw + base) + monitor; VA = W / 0.8 x 1.25; battery Wh = W x `backup_min`/60 / (0.85 x 0.8) | placeholder (online UPS for NVR rack) |
| 7 | Structured cabling | metres = `cams` x (`avg_run_m` + 10% slack); boxes = ceil(m / 305); RJ45 = 2 per run + 10%; conduit/casing ≈ cable metres; any run > 90 m needs an extra IDF switch or fibre; inter-floor uplinks are separate line items | placeholder |
| 8 | AMC | annual line, quoted per device or as % of hardware (Q4); years 2–5 after warranty | CNL/partner service |
| 9 | Monitoring / VMS / cloud subscription | per-channel or per-site annual licence; needed for multi-site viewing or central monitoring | Matrix (SATATYA VMS) / Sparsh VMS — placeholder |

- Engine 2 gap logic: a partner "owns" a component if they have sold or quoted that SKU category to the customer. "Owns 6 of 9" means they hold, say, cameras, NVR, HDD, switch, cabling and monitor, and are missing UPS, AMC and monitoring. Those are the upsell items.
- Recurring components (AMC, VMS/cloud) belong in the template, because they generate annuity revenue (Q6).

### Gaps
- No vendor published a single authoritative 4MP H.265 bitrate. 2–4 Mbps is a planning range from secondary sources.
- The 305 m (1000 ft) Cat6 box is industry convention. I found no standards citation for it in this session.
- Typical PoE draw of specific Matrix/Sparsh/Dahua 4MP models was not checked. Use datasheet class values in production.

---

## Q2. Storage formula and the worked example (40 x 4MP H.265, 30 days, 24h)

### Takeaway
At 24/7 continuous recording, 40 x 4MP H.265 cameras need about **26–52 TB raw** (39 TB at the 3 Mbps midpoint). That means roughly **44–48 TB installed** for the midpoint: for example 6 x 8 TB with no RAID, or 7 x 8 TB in RAID5. The NVR must take 40 channels and at least 160 Mbps incoming, so a single 32-channel box is ruled out.

### Cited Findings
- Bitrate planning values for 4MP H.265: about 2 Mbps for quiet indoor scenes, about 4 Mbps for busy or outdoor scenes — [Omada Networks](https://www.omadanetworks.com/ph/blog/2818/how-much-cctv-storage-do-you-need-for-24-7-recording-/)
- H.265 roughly halves bitrate versus H.264 at equal quality (Fraunhofer HHI, cited in the search summary of the storage guides) — [network-data-cabling 4K guide](https://network-data-cabling.co.uk/knowledge-base/cctv/4k-cctv-storage-bandwidth-guide/)
- Manufacturer tools allow bitrates of 512 Kbps to 8 Mbps per stream — [TP-Link VIGI disk calculator](https://www.tp-link.com/ro/smb/vigi-tool/disk)
- WD's surveillance capacity calculator exists as a vendor cross-check — [Western Digital](https://www.westerndigital.com/en-ae/tools/surveillance-capacity-calculator)
- Surveillance HDD class: Seagate SkyHawk is rated for 180 TB/year workload, 20% duty cycle, always-on. SkyHawk AI is rated 550 TB/year and goes up to 24 TB — [Seagate SkyHawk datasheet](https://www.seagate.com/files/www-content/datasheets/pdfs/skyhawk-3-5-hdd-DS1902-16-2106US-en_US.pdf); [Seagate SkyHawk AI flyer](https://www.seagate.com/content/dam/seagate/assets/iscwest-23/_shared/files/sc760-4-2201us-skyhawk-AI-product-flyer.pdf)
- Older SkyHawk capacities listed: 1, 2, 3, 4, 6, 8, 10 TB — [StorageReview](https://www.storagereview.com/seagate_skyhawk_surveillance_hdd_10tb_review)
- NVR maximum per-disk capacity varies by model (10 / 16 / 20 TB per bay on Dahua 32-ch 8-bay units) and can depend on ambient temperature — [Dahua NVR4832-4KS2/I](https://www.dahuasecurity.com/products/All-Products/Discontinued-Products/Network-Recorders/NVR4832-4KS2/I); [Dahua NVR5832-EI](https://www.dahuasecurity.com/bd/products/All-Products/Network-Recorders/WizSense-Series/NVR-5-EI-Series/8HDD/NVR5832-EI)

### Inferences (worked example, all arithmetic mine)

Assumptions: 4MP, H.265, 15 fps, continuous 24h, 30 days, constant main-stream bitrate.

| Bitrate / cam | GB/day/cam (x10.8) | 40 cams x 30 days | +10% overhead |
|---|---|---|---|
| 2 Mbps (quiet indoor) | 21.6 | 25.9 TB | 28.5 TB |
| **3 Mbps (default)** | **32.4** | **38.9 TB** | **42.8 TB** |
| 4 Mbps (busy/outdoor) | 43.2 | 51.8 TB | 57.0 TB |

- HDDs at the 3 Mbps default: 42.8 TB → 6 x 8 TB = 48 TB (JBOD), or 7 x 8 TB in RAID5 (48 TB usable). The 4 Mbps case needs 8 x 8 TB or 6 x 10–12 TB, which fills an 8-bay NVR.
- Rough default table for the prototype (H.265, 15 fps; H.264 ≈ 2x): 2MP ≈ 1–2 Mbps, 4MP ≈ 2–4 Mbps, 8MP/4K ≈ 4–8 Mbps. The 2MP and 8MP figures are extrapolated from the 4MP data and the 512 Kbps–8 Mbps tool range, so they are assumptions.
- NVR for 40 cameras: 40 x 1.2 growth = 48 channels, which rounds up to a 64-channel NVR. Alternatively use 32 + 16 channels split by floor. Incoming bandwidth: 40 x 4 Mbps = 160 Mbps, plus substreams ≈ 180 Mbps. That fits within the 256–384 Mbps ratings above, but note the 200 Mbps limit when AI is enabled on the NVR5832-EI.
- Event-only recording at a 0.25–0.5 activity factor cuts storage proportionally. The prototype should show this as an alternative option, not the default.

### Gaps
- Current India MRP for 8/10/12 TB surveillance HDDs was not collected.
- I did not get a 64-channel Matrix or Sparsh NVR datasheet. Use placeholders.

---

## Q3. NVR channels, PoE, switch ports, cabling and UPS: the 40-camera / 3-floor example

### Takeaway
For 3 floors and about 14 cameras per floor, the default is one 16-port PoE switch per floor (≥ 230 W budget, 2 gigabit/SFP uplinks), about 6 boxes of Cat6, and a 1 kVA online UPS for the NVR and switches, with about 300 Wh of battery for 30 minutes.

### Cited Findings
- PoE per-port classes and budget reservation: see Q1 — [element14](https://community.element14.com/members-area/b/blog/posts/choosing-poe-switches-and-power-budgets-for-ip-camera-deployments); [Trendnet](https://www.trendnet.com/press/resource-library/how-poe-device-class-affects-your-poe-budget)
- Switch datasheets give a total PoE budget, and per-port ratings alone do not show whether every port can run at full power — [Omada PoE guide](https://www.omadanetworks.com/ph/blog/2627/poe-switch-guide-standards-power-budget-and-planning-for-business/)
- 100 m channel / 90 m permanent link — [CommScope](https://www.commscope.com/insights/the-enterprise-source/extended-reach-the-fact-file/)
- UPS formulas and 1.2–1.25x headroom; a 450 W load at PF 0.9 with 25% reserve needs a 650 VA UPS — [Legrand](https://www.legrand.com/datacenter/int-en/news/understanding-ups-capacity-practical-guide-for-technical-decision-makers)

### Inferences (worked numbers; device wattages are assumptions)
- **Switches:** 40 / 3 floors ≈ 14 per floor → 16-port PoE switch per floor (14 used + 2 spare). Budget if all cameras are Class 3: 14 x 15.4 = 216 W → choose ≥ 230–250 W. Plus 1 aggregation switch at the NVR location if the floors uplink to it. Uplinks are Cat6 under 90 m, otherwise fibre with SFPs.
- **Cabling:** 40 runs x 40 m avg x 1.1 = 1,760 m → 6 x 305 m boxes. Inter-floor uplinks: 3 x ~30 m (in a 7th box or fibre). RJ45: 80 + 10% = 88. Plus patch cords (2 per run), conduit/casing ≈ 1,800 m, and a wall-mount rack per floor (6U–9U).
- **UPS load:** cameras 40 x ~6 W actual = 240 W; switch base 3 x 20 W = 60 W; NVR + 8 HDDs ≈ 80 W; monitor ≈ 30 W; total ≈ 410 W. VA = 410 / 0.8 x 1.25 ≈ 640 VA → 1 kVA online UPS (round up for battery-charging headroom). 30 minutes: 410 x 0.5 / (0.85 x 0.8) ≈ 300 Wh. Per-floor switches either get their own 600 VA line-interactive UPS units or are fed from the central UPS.
- **NVR:** 64-channel, 8-bay, ≥ 256 Mbps incoming, or 2 x 32-channel units.

### Gaps
- Actual 4MP camera draw (assumed ~6 W) and NVR draw (assumed ~80 W with 8 HDDs) were not confirmed from Matrix/Sparsh/Dahua datasheets.

---

## Q4. Indian context: STQC, AMC pricing, margins

### Takeaway
Since **1 April 2026**, no CCTV camera that fails MeitY's Essential Requirements (ER) may be sold in India. Compliance means STQC IoTSCS test/certification plus BIS registration under the Compulsory Registration Order. The rule covers cameras explicitly. NVRs and DVRs are **not clearly named** in the sources found. **Flag:** Dahua is on CNL's verified-vendor list, but several outlets report Dahua and Hikvision can no longer sell connected cameras in India. Every Dahua camera SKU needs its certification status checked before the BOM builder offers it. AMC pricing has no national benchmark (per-device ₹450–750/yr, or a % of hardware value ranging from single digits to 20–45%). No published CCTV or cabling margins were found; distributor gross margin is about 5%.

### Cited Findings — STQC
- STQC's IoT System Certification Scheme (operated by STQC Directorate, MeitY) tests CCTV cameras against the Essential Requirements in the MeitY Gazette Notification dated 6 March 2024. The procedure is IoTSCS-P01, issue 1, dated 21 May 2024 — [STQC IoTSCS-P01](https://www.stqc.gov.in/sites/default/files/2024-05/IoTSCS-P01-Procedure-for-CCTV-Testing-Evaluation-and-Certification.pdf)
- What is tested: exposed network services, communication protocols, physical access to UART/JTAG/SWD, firmware/memory extraction, secure firmware update, data storage encryption, penetration testing. Where a feature is claimed, implementation details and source code must be provided. A Director with a DIN must sign the compliance declaration — [STQC IoTSCS-P01](https://www.stqc.gov.in/sites/default/files/2024-05/IoTSCS-P01-Procedure-for-CCTV-Testing-Evaluation-and-Certification.pdf)
- The certificate of approval is valid for 3 years from issue — [STQC IoTSCS-P01](https://www.stqc.gov.in/sites/default/files/2024-05/IoTSCS-P01-Procedure-for-CCTV-Testing-Evaluation-and-Certification.pdf)
- STQC also issued separate supply-chain security guidance for CCTV certification — [STQC supply-chain guidance PDF](https://stqc.gov.in/sites/default/files/2024-08/Guidance%20on%20Supply%20Chain%20Security%20Aspects%20-%20CCTV%20certification.pdf) (not read in full)
- The ER requires disclosure of the country of origin of key components including chipsets, plus compulsory vulnerability testing; manufacturers got a 2-year transition. More than 500 CCTV models have been certified. Hikvision, Dahua and TP-Link are named as affected — [The News Minute](https://www.thenewsminute.com/amp/story/news/explained-why-india-is-restricting-chinese-cctv-cameras-from-april-1)
- Matrix Comsec says CCTV cameras were added to the Compulsory Registration Order by a gazette dated **9 April 2024**, with a 2024–25 stock-clearing window. "From 01 April 2026 onwards, no sale of CCTV cameras not conforming to the ERs will be allowed." The rule applies to **sale**. Government/PSU projects also come under the Public Procurement Order (supplier class, local content) — [Matrix Comsec](https://www.matrixcomsec.com/stqc-certification-er-compliance-for-cctv-cameras/). Date conflict: STQC cites **6 March 2024** for the ER gazette. The 9 April 2024 date may be the CRO amendment. Verify against the gazette.
- The rule covers internet-connected cameras, and cameras already installed are not banned from use — [91mobiles](https://www.91mobiles.com/hub/what-happens-existing-chinese-cctvs-indian-households-april-1st/)
- Asianet reports there is no formal brand ban. The difficulty is that some companies cannot get STQC certification — [Asianet Newsable](https://newsable.asianetnews.com/india/new-cctv-rules-in-india-explained-why-some-cctv-camera-brands-face-trouble-from-april-1-articleshow-73ytpc6)
- Inc42 says the rules "effectively bar" Hikvision and Dahua. CP Plus share rose from 20.2% (FY25) to 45.4% (Q3 FY26). Sparsh serves railways, airports, highways, oil and gas, and defence. India CCTV market: $4.8 Bn (2025), est. $5.75 Bn (2026) (Mordor, via Inc42) — [Inc42](https://inc42.com/features/the-cctv-gold-rush-indian-startups-oems-race-to-fill-surveillance-vacuum/)
- Indian firms gaining share include CP Plus, Qubo, Prama, Matrix and Sparsh — [The News Minute](https://www.thenewsminute.com/amp/story/news/explained-why-india-is-restricting-chinese-cctv-cameras-from-april-1)

### Cited Findings — AMC
- One dealer lists AMC at ₹450 per unit/year for HD CCTV and DVR, and ₹750 per unit/year for IP CCTV and NVR — [search result: Indian dealer AMC listing; see IndiaMART category](https://m.indiamart.com/impcat/cctv-amc-services.html) (IndiaMART listings range from about ₹250 to ₹1.5 lakh/yr depending on scope)
- One dealer claims a comprehensive AMC costs 20–45% of invoice value — [buycctvs.com](https://buycctvs.com/?p=6280) (single seller's marketing claim)
- A cost guide puts AMC at a single-digit % of hardware cost per year — [Studiomatrx lifecycle guide](https://www.studiomatrx.org/guides/security-lifecycle-cost-guide-india)
- Non-comprehensive AMC covers labour and servicing but not parts. Comprehensive AMC adds replacement of faulty parts, excluding physical damage — [Studiomatrx AMC guide](https://www.studiomatrx.org/guides/security-amc-buying-guide-india)

### Cited Findings — margins
- Redington (India's largest IT distributor) gross margin: 6.04% (FY22) → 5.31% (FY25) → 4.95% (FY26) → 4.91% (Jun-2026 quarter) — [StockAnalysis](https://stockanalysis.com/quote/nse/REDINGTON/financials/). SISA segment 5.2% in FY24 — [Muthu report](https://reports.muthu.co/posts/redington-ltdannual-report-2023-24-analysis) (third-party)

### Inferences
- The BOM builder should run a **compliance gate** on every camera SKU: `stqc_cert_no`, `valid_until` (3 years from issue) and `bis_crs_reg_no`. When `site_type = govt`, it should also require a PPO local-content class. Missing data should raise a warning, not silently pass.
- **Dahua risk:** Dahua cameras should be treated as "verify before quoting" unless CNL holds a current STQC certificate number for the specific model. Matrix and Sparsh (Indian OEMs on the list) are the safe default for government sites.
- NVRs: until the gazette text is checked, the cautious rule is to prefer recorders from the same certified Indian OEM on government sites. The camera ER covers cameras; the recorder treatment is unclear.
- AMC default for the prototype: comprehensive AMC at **8–12% of hardware value per year** (assumption sitting between the single-digit guide figure and the dealer claim), with a per-device alternative of ₹450–750 per device/year for non-comprehensive AMC. Mark both as editable.
- Margin defaults must be labelled assumptions. Distributors earn about 5% gross. The integrator margin split across cabling, labour, cameras and boxes was not found published.

### Gaps
- MeitY OM said to be dated 16 January 2026 ending the relaxation appeared only in search summaries. Not verified.
- Whether NVRs, DVRs and VMS fall under the CCTV ER/CRO is not confirmed. Read the 6 March 2024 gazette or the STQC letter dated 18 Dec 2025 ([STQC letter](https://www.stqc.gov.in/sites/default/files/2025-12/Letter%20dated%2018.12.2025.pdf), not read).
- Dahua India's current certification status was not found in any source.
- No published Indian margins by category (cabling vs cameras vs boxes) were found.
- The electronicsforu analysis piece timed out.

---

## Q5. Second and third templates: small server room / DC, and workstation / SME IT

### Takeaway
No authoritative source lists these components as a fixed set. The lists below are standard industry practice (inference), with sizing reusing the TIA 100 m cabling rule and the UPS VA/Wh formulas above.

### Cited Findings
- Cabling rule (90 m permanent link + 10 m cords; Cat6A for 10G over 100 m) applies to server-room horizontal cabling — [CommScope](https://www.commscope.com/insights/the-enterprise-source/extended-reach-the-fact-file/); [Windy City Wire](https://windycitywire.com/blogs/UNDERSTANDING-DISTANCE-LIMITS-ACROSS-CAT5E-CAT6-AND-CAT6A-NETWORKS)
- UPS sizing from measured load with 1.2–1.25x headroom — [Legrand](https://www.legrand.com/datacenter/int-en/news/understanding-ups-capacity-practical-guide-for-technical-decision-makers)
- KSOS is sold in India as 1-year licences (e.g. ₹3,250 per piece, IndiaMART reseller). Kaspersky licences are listed in 1, 2 and 3-year durations — [IndiaMART Kaspersky](https://m.indiamart.com/impcat/kaspersky-antivirus-software.html)
- A KSOS bundle of 5 PCs + 1 file server + 5 mobiles for 1 year is listed at ₹4,100 (unverified marketplace) — [CashKaro](https://cashkaro.com/kaspersky-small-office-security-latest-version-5-pcs-1-file-server-1-year-cd-5-mobile-devices/CKS-Electronics-Accessories-000889)

### Inferences (template definitions)

**Template B: small server room / data centre (9 slots)**
1. Rack: 42U floor rack (or 24U for SME); qty = ceil(total U x 1.3 / 42)
2. Servers: from the workload description; Super Micro (CNL brand)
3. Network switches: core/ToR; ports = server NICs x 2 + uplinks + 20%
4. Storage / drives: NAS/SAN or in-server SSDs; Lexar, PNY, Samsung (check that CNL's Samsung line covers drives; the verified list says monitors only)
5. Structured cabling: Cat6A copper ≤ 90 m permanent links plus patch panels, cords and fibre uplinks; cable metres = drops x avg run x 1.1; boxes = ceil(m / 305)
6. UPS: online double-conversion; VA = IT load W / 0.9 x 1.25; runtime for graceful shutdown (10–15 min assumed); CyberPower (CNL list)
7. Cooling: precision AC or comfort split; kW cooling ≥ IT load kW (all IT power ends up as heat), N+1 recommended (industry practice, no source found here)
8. KVM / monitor console: 1 console per rack row; AOC, ViewSonic, EIZO
9. AMC / support: hardware AMC + UPS battery-replacement contract

**Template C: workstation / SME IT (6 slots)**
1. PCs or workstations: qty = users
2. Monitors: qty = users x (1 or 2); AOC, Samsung, ViewSonic, EIZO (EIZO for design/medical)
3. Endpoint security: Kaspersky (KSOS for ≤ 25 seats, or Kaspersky Next for larger); seats = PCs + file servers + mobiles; term 1 or 2 years
4. UPS: per-desk 600–1000 VA, or a central online UPS; CyberPower
5. Storage / peripherals: SSD/flash (Lexar, PNY), backup drive
6. Network and cabling: 1 Cat6 drop per user + printer + AP, plus an access switch

Optional add-on for an office template: Honeywell air purifiers (1 per room, sized by room area), with filter annuity (Q6).

### Gaps
- No source gives a canonical BOM for small server rooms or SME IT; the component lists are inference.
- Cooling sizing rule (1 W of IT load = 1 W of heat; 3.517 kW per TR) is standard engineering but was not cited in this session.
- An official India KSOS price list (1-year vs 2-year, renewal) was not found. Kaspersky's US site says renewal is unavailable for US customers, which is not relevant to India.

---

## Q6. Recurring / annuity items

### Takeaway
Four annuity streams attach to these templates: CCTV AMC (yearly, after the 1-year warranty, typically for 3–4 years in tenders), VMS/cloud licences (yearly per channel), Kaspersky renewals (1-year or 2-year terms) and Honeywell purifier filters (HEPA every 6–12 months; carbon every 3–6 months). Each one can be an Engine 2 "renewal due" trigger.

### Cited Findings
- CCTV tenders specify a 1-year comprehensive warranty, then 4 years of onsite comprehensive AMC — [SBI CCTV NIT](https://sbi.co.in/webfiles/uploads/files_2122/07092021_NOTICE%20INVITING%20TENDER%20CCTV%20FOR%20UPLOADING.pdf)
- AMC price points: ₹450/750 per unit/yr; 20–45% of invoice (dealer claim) vs single-digit % (guide) — see Q4 sources
- Kaspersky licences are sold with 1, 2 or 3-year durations in India; KSOS 1-year at ₹3,250 per piece (reseller) — [IndiaMART](https://m.indiamart.com/impcat/kaspersky-antivirus-software.html)
- Honeywell says to change filters every 6–12 months depending on air quality and use — [MySmartPrice Air Touch V5 review](https://www.mysmartprice.com/gear/air-purifiers/air-purifiers-reviews/honeywell-air-touch-v5-review/)
- HEPA lasts about 6–12 months and activated carbon about 3–6 months — [Eureka Forbes](https://www.eurekaforbes.com/blog/what-does-it-cost-to-run-an-air-purifier.html) (a competitor brand's blog; general guidance)
- Check filters every 3–6 months; do not wash HEPA filters (pre-filters are washable) — [Bajaj Finserv](https://bajajfinserv.in/honeywell-air-purifier)
- A retailer guide claims Indian air clogs filters 2–3x faster than box schedules, and suggests 4–6 months for carbon in India (uncited claim) — [readthisfirst.in](https://readthisfirst.in/?p=379)
- A replacement filter costs about ₹2,500 (one listing) — [Bajaj Finserv](https://bajajfinserv.in/honeywell-air-purifier)

### Inferences
- Default renewal intervals for the prototype: AMC 12 months; VMS 12 months; Kaspersky = purchased term (12 or 24 months); Honeywell HEPA 6 months for Indian metros (conservative end of 6–12 months), carbon 4 months. All editable.
- A 2-year Kaspersky term halves the number of renewal touchpoints. Engine 2 should track term end-date per licence key, not per invoice.

### Gaps
- Matrix/Sparsh VMS or cloud licence pricing (per channel per year) was not found.
- No official Honeywell India filter-life page was found; guidance comes from reviews and retailers.
- No official Kaspersky India 2-year price was found.
