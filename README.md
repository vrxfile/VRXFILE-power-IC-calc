# Power IC External Components Calculator (`VRXFILE-power-IC-calc`)

Engineering calculator for external passive components, thermal copper polygon sizing, performance curves (Efficiency, Input Current, Power Dissipation vs. 0–100% load), typical application schematics (PNG/SVG), and multi-page PDF reports for **36 Power ICs** (**22 DC-DC** and **14 LDO**).

> **Code Generation Notice:** This codebase (both the Python desktop application `VRXFILE-power-IC-calc.py` and the React/TypeScript web application) was generated with **Google AI Studio (Neon 4)**.

- **Author:** Rostislav Varzar
- **Email:** `vrxfile@mail.ru`, `vrxfile1987@gmail.com`
- **Version:** `2.0.0`
- **User Manuals:**
  - Russian: [manuals/USER_MANUAL_RU.md](./manuals/USER_MANUAL_RU.md) | [manuals/USER_MANUAL_RU.pdf](./manuals/USER_MANUAL_RU.pdf)
  - English: [manuals/USER_MANUAL_EN.md](./manuals/USER_MANUAL_EN.md) | [manuals/USER_MANUAL_EN.pdf](./manuals/USER_MANUAL_EN.pdf)

---

## Supported Power ICs (36 Total)

Sorted by regulator type (**DC-DC** first, then **LDO**) and alphabetically within each group:

### DC-DC Converters & Isolated Modules (22)
1. `51028500-S` — Frontgrade, 21–38 V, 4–5 V (OS trim-down), 10 A (50 W), Isolated 200 VDC
2. `LMR14050SDDA` — Texas Instruments, 4–40 V, 0.8–28 V, 5 A, Async Buck (external L1 & Schottky D1, 40 uA sleep Iq, RT/SYNC & ext. SS)
3. `MGDS-10-J-C` — GAIA, 16–40 V, 5 V fixed, 2 A (10 W), Isolated 1500 VDC
4. `MPM3551CGQWE-AEC1` — MPS, 3.3–36 V, 3 A, Sync Buck Module (FCCM, integrated 1.0 uH), 2.2 MHz
5. `MPM3551GQWE-AEC1` — MPS, 3.3–36 V, 3 A, Sync Buck Module (AAM, integrated 1.0 uH), 2.2 MHz
6. `RPL-10-T` — RECOM, 4.0–16 V, 10 A, Sync Buck LGA Module (integrated 1.0 uH), 800 kHz
7. `RPX-1.5Q` — RECOM, 4.0–36 V, 1.5 A, Sync Buck Module (integrated 2.2 uH), 2.2 MHz
8. `RPX-4.0-R` — RECOM, 3.8–36 V, 4 A, Sync Buck Module (integrated 2.2 uH), ~1 MHz
9. `RSDW08F-03` — MEAN WELL, 9–36 V, 3.3 V fixed, 2 A (6.6 W), Railway Isolated 1500 VDC
10. `RSK-2412SRUW/H3/ADJ` — RECOM, 4.5–36 V, TRIM 3.3–17 V (nom 12 V), 0.17 A (2 W), Isolated 3000 VDC
11. `SN6507DGQR` — Texas Instruments, 3–36 V, 0.5 A, Isolated Push-Pull Transformer Driver
12. `TPS54561DPR` — Texas Instruments, 4.5–60 V, 5 A, Async Buck (external L1 & Schottky D1)
13. `TPSM33606S3QRDNRQ1` — Texas Instruments, 3–36 V, 0.6 A, Automotive Sync Buck Module (3.3 uH int.)
14. `TPSM5601R5HEXTRDAR` — Texas Instruments, 4.2–60 V, 1.5 A, Extended-Temp Sync Buck Module (15 uH int.)
15. `TPSM5601R5HRDAR` — Texas Instruments, 4.2–60 V, 1.5 A, Sync Buck HotRod Module (10 uH int.)
16. `VDMC25B05` — Voltbricks, 9–40 V, TRIM 4.0–5.5 V (nom 5 V), 5 A (25 W), Isolated 2000 VDC
17. `VDN5V05` — Voltbricks, 18–40 V, 5 V fixed, 1 A (5 W), Isolated 1500 VDC
18. `VDN5V09` — Voltbricks, 18–40 V, 9 V fixed, 0.56 A (5 W), Isolated 1500 VDC
19. `VDR10V05` — Voltbricks, 17–36 V, 5 V fixed, 2 A (10 W), Isolated 750 VDC
20. `VDR250V09` — Voltbricks, 17–36 V, 9 V (±5% trim), 27.7 A (250 W), Isolated 750 VDC
21. `VDRI10W05` — Voltbricks, 18–75 V, 5 V fixed, 2 A (10 W), Isolated 1500 VDC
22. `VDV50-1E12` — Voltbricks, 9–70 V, TRIM 11.4–12.6 V (nom 12 V), 4.16 A (50 W), Isolated 500 VAC

### Linear LDO Regulators (14)
1. `ADM7150ACPZ-3.3` — Analog Devices, 4.5–16 V, 3.3 V fixed, 0.8 A, Ultralow-Noise RF LDO
2. `ADM7172ACPZ-3.3-R7` — Analog Devices, 2.3–6.5 V, 3.3 V fixed, 2 A, Adjustable Soft-Start
3. `BD33HC5VEFJ-ME2` — ROHM Semiconductor, 4.5–8.0 V, 3.3 V fixed, 1.5 A
4. `HX1118D-5033RG` — HGC, 6.5–12 V, Dual fixed 5.0 V / 3.3 V, 1 A/ch
5. `LT3030HUFD` — Analog Devices, 1.8–20 V, Dual adjustable 750 mA / 250 mA
6. `MCP1700T-1802E/TT` — Microchip, 2.3–6.0 V, 1.8 V fixed, 200 mA, SOT-23-3
7. `MCP1700T-3302E/TT` — Microchip, 2.3–6.0 V, 3.3 V fixed, 250 mA, SOT-23-3
8. `NCV5663DSADJR4G` — onsemi, 2.0–9.0 V, 0.9–7.7 V adj., 3 A, Ultra-Fast Automotive LDO (D2PAK-5)
9. `NCV8187AMLE330TCG` — onsemi, 1.5–5.5 V, 3.3 V fixed, 1 A, Automotive Low-Iq with PG
10. `TLE4473GV53AUMA2` — Infineon Technologies, 4.5–42 V, Dual fixed 3.3 V (300 mA) / 5.0 V (180 mA)
11. `TPS70936QDBVRQ1` — Texas Instruments, 2.7–30 V, 3.6 V fixed, 150 mA, 30 V Low-Iq Automotive
12. `TPS7A2433DBVR` — Texas Instruments, 2.4–18 V, 3.3 V fixed, 200 mA, 2.0 uA Ultra-Low-Iq LDO (SOT-23-5)
13. `TPS7B8633QDDAR` — Texas Instruments, 3.0–40 V, 3.3 V fixed, 500 mA, 40 V Automotive Low-Iq LDO (HSOIC-8 PowerPAD)
14. `XC6206P182MR` — UMW, 1.8–8.0 V, 1.8 V fixed, 250 mA, SOT-23-3

---

## Key Features

- **IC Technical Specifications Table:** Dedicated **IC Specifications / Характеристики ИС** button opens a structured technical specifications table (manufacturer, topology, package, operating temperature, `Vin`/`Vout`/`Iout`, nominal max power, `fsw`, `Vdo`/isolation/integrated inductor/`Rds(on)`, `Iq`, soft-start, recommended `Cin`/`Cout`, `RθJA`, and datasheet features) for any of the 36 supported ICs.
- **External Component Sizing (Sections 1–9):** Feedback dividers / TRIM resistors, inductor / transformer parameters, input and output capacitors (`Cin`, `Cout`, EMI Y-caps, auxiliary bypass caps), Schottky rectifiers, timing resistors (`R_T` / `R_CLK`), soft-start capacitors (`C_SS`), power loss & efficiency, and GND thermal polygon area.
- **Dual-Output Support:** Independent calculations and dual-channel schematic rendering for dual-output LDOs (`HX1118D-5033RG`, `LT3030HUFD`, `TLE4473GV53AUMA2`).
- **PCB Stackup Modeling:** Supports `1`, `2`, `4`, `6`, `8`, `12`, `14`, `16`, and `20` layers with `0.5 oz`, `1 oz`, `2 oz`, and `3 oz` copper thickness.
- **Performance Curves:** Real-time 0–100% load curves for Efficiency (green), Input Current (blue), and Power Dissipation (red).
- **Typical Application Schematics:** Generates annotated schematic images (`PNG` / `SVG`) with calculated component values for all supported topologies.
- **4-Page Themed PDF Reports:** Exports input parameters and full calculation breakdown (Page 1), the complete IC technical specifications table (Page 2), all 3 performance plots (Page 3), and the typical application schematic (Page 4) styled with the currently selected interface theme.
- **6 Interface Themes:** Instant switching between **Dark**, **Light**, **GTA (Miami)**, **Fallout (Pip-Boy)**, **Umbrella Corporation**, and **Metro 2033** themes in both the web app (persisted in `localStorage`) and the Python desktop application (popup theme menu).
- **11 Interface Languages:** Instant switching between **English (`EN`)**, **Russian (`RU`)**, **German (`DE`)**, **French (`FR`)**, **Italian (`IT`)**, **Spanish (`ES`)**, **Polish (`PL`)**, **Simplified Chinese (`ZH`)**, **Hebrew (`HE`)**, **Arabic (`AR`)**, and **Persian (`FA`)** via a dropdown menu in both the web app (persisted in `localStorage`, with automatic RTL layout for Hebrew, Arabic, and Persian) and the Python desktop application (popup language menu), including localized calculation results, IC technical specifications, schematics, and PDF reports.

---

## Running the Desktop Python App (`VRXFILE-power-IC-calc.py`)

```bash
pip install -r requirements.txt
python VRXFILE-power-IC-calc.py
```

## Running the Web Application (React + Vite + TypeScript)

```bash
npm install
npm run dev
```

### Build, Lint & Unit Tests

```bash
npm run build
npm run lint
npx tsx --test src/utils/tps54561.test.ts
```
