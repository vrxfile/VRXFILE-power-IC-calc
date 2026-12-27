# User Manual: Power IC External Components Calculator (`VRXFILE-power-IC-calc`)

**Software Version:** 2.0.0  
**Document Type:** Complete Technical User Manual & Feature Reference  
**Author:** Rostislav Varzar (`vrxfile@mail.ru`, `vrxfile1987@gmail.com`)  
**Code Generation Notice:** The source code of both the desktop Python application (`VRXFILE-power-IC-calc.py`) and the React / TypeScript web application was generated with **Google AI Studio (Neon 4)**.

---

## Table of Contents

1. [Purpose and Program Overview](#1-purpose-and-program-overview)
2. [System Requirements, Installation, and Launch](#2-system-requirements-installation-and-launch)
3. [User Interface and Controls](#3-user-interface-and-controls)
4. [Supported Power IC Catalog (36 ICs)](#4-supported-power-ic-catalog-36-ics)
5. [Input Parameters, Validation Rules, and PCB Stackup Configuration](#5-input-parameters-validation-rules-and-pcb-stackup-configuration)
6. [Engineering Calculation Methodology (Sections 1–9)](#6-engineering-calculation-methodology-sections-19)
7. [Interactive Performance Curves](#7-interactive-performance-curves)
8. [Typical Application Schematics and PNG Export](#8-typical-application-schematics-and-png-export)
9. [IC Technical Specifications Table](#9-ic-technical-specifications-table)
10. [Multi-Page Themed PDF Report](#10-multi-page-themed-pdf-report)
11. [Interface Themes (6 Themes) and Multilingual Support (11 Languages)](#11-interface-themes-6-themes-and-multilingual-support-11-languages)
12. [Worked Engineering Design Scenarios](#12-worked-engineering-design-scenarios)
13. [File Structure](#13-file-structure)
14. [Troubleshooting and FAQ](#14-troubleshooting-and-faq)

---

## 1. Purpose and Program Overview

**Power IC External Components Calculator (`VRXFILE-power-IC-calc`)** is an engineering calculation tool for automated sizing of external passive components, thermal copper polygon area, efficiency, and electrical operating parameters for power management ICs and DC-DC converter modules.

Designed for electrical engineers, PCB designers, and power supply specialists, the software takes high-level system requirements (`Vin`, `Vout`, `Iout`, `fsw`, and PCB stackup parameters) and produces a verified bill of materials (BOM), 0–100% load performance curves, an annotated typical application schematic, and a ready-to-share multi-page PDF engineering report in seconds.

### Key Capabilities in Version 2.0.0

- **Two Feature-Parity Implementations Sharing One Calculation Engine:**
  - **Web Application (Web SPA)** built on React 19, TypeScript, Vite 8, and Tailwind CSS v4 — runs directly in any modern browser, dynamically recalculates as sliders or inputs move, renders vector SVG performance curves and schematics, and includes built-in viewers for the Python desktop source code and `requirements.txt`.
  - **Python Desktop Application (`VRXFILE-power-IC-calc.py`)** built on `tkinter`/`ttk`, `matplotlib`, `numpy`, and `pillow` — a fully offline, standalone desktop utility requiring no browser.
- **Database of 36 Power Management ICs & Converter Modules:**
  - **22 DC-DC Converters & Isolated Modules** (asynchronous and synchronous buck regulators, integrated-inductor power modules, industrial/railway/space-grade isolated DC-DC modules, and an isolated push-pull transformer driver).
  - **14 Linear LDO Regulators** (fixed and adjustable outputs, ultralow-noise RF LDOs, AEC-Q100 automotive 40–42 V LDOs, microamp ultra-low-$I_Q$ LDOs, and dual-channel LDOs).
- **9 Structured Calculation Sections** — from feedback voltage dividers / TRIM resistors and power inductor selection to power dissipation, junction temperature $T_j$, and required `GND` copper polygon area.
- **Built-In IC Technical Specifications Reference** — 15–17 datasheet parameters per IC displayed in a dedicated modal/window table and automatically embedded into the PDF report.
- **3 Performance Plots** across 0% to 100% load current (Efficiency, Input Current, and Power Dissipation).
- **Typical Application Schematics** with live calculated component values annotated directly on the circuit diagram, an accompanying BOM summary, and high-resolution PNG export.
- **4-Page Themed PDF Report** fully synchronized with the currently selected interface theme and active language.
- **6 Interface Themes** (`Dark`, `Light`, `GTA (Miami)`, `Fallout (Pip-Boy)`, `Umbrella Corporation`, `Metro 2033`).
- **11 Interface Languages** (8 LTR languages and 3 RTL languages with automatic right-to-left layout mirroring in the web app).

---

## 2. System Requirements, Installation, and Launch

### 2.1. Python Desktop Application

**Requirements:**
- Python **3.10+** (Python 3.12 recommended) with the standard `tkinter` GUI module.
- Operating system: Windows 10/11, Linux (with `python3-tk`), or macOS.
- Dependencies listed in `requirements.txt`:
  - `matplotlib>=3.8.0` — renders performance curves, typical application schematics, and 4-page PDF reports (`PdfPages`);
  - `numpy>=1.26.0` — generates numerical load-sweep arrays from 0% to 100% load;
  - `pillow>=10.0.0` — rasterizes and exports schematic diagrams to PNG.

**Installation and Launch:**

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Launch the desktop application
python VRXFILE-power-IC-calc.py
```

> **Linux Note:** If your system Python installation omits `tkinter`, install `python3-tk` via your package manager (for example, `sudo apt install python3-tk`). The desktop window opens with a fixed geometry of `1260×920+10+10`.

### 2.2. Web Application (React / TypeScript / Vite)

**Requirements:**
- Node.js **18+** (Node.js 20 LTS recommended) and `npm`.
- Any modern desktop or mobile browser (Chrome, Edge, Firefox, Safari).

**Installation, Launch, and Verification:**

```bash
# 1. Install npm packages
npm install

# 2. Start the local development server (port 3000)
npm run dev

# 3. Create a production build
npm run build

# 4. Run TypeScript static type checking (lint)
npm run lint

# 5. Run automated unit tests for the calculation engine
npx tsx --test src/utils/tps54561.test.ts
```

After running `npm run dev`, open `http://localhost:3000` in your browser.

---

## 3. User Interface and Controls

Both the Web and Python desktop editions follow a unified workspace layout and **consistent button color coding** for rapid engineering navigation.

### 3.1. Primary Button Color Coding

| Button | Color (HEX) | Function |
| :--- | :--- | :--- |
| **Calculate** | `#38BDF8` (Sky Blue) | Validates inputs, executes all 9 calculation sections, refreshes all 3 performance plots, and updates schematic component values |
| **Clear / Exit** | `#DC2626` (Red) | Resets input parameters to datasheet defaults for the selected IC; in the Python edition, `Exit` closes the application |
| **PDF Report (`PDF`)** | `#00FF00` (Bright Green) | Generates and downloads/saves a 4-page themed engineering PDF report in the active language |
| **Schematic / Download PNG** | `#FACC15` (Yellow) | In Python, opens a dedicated schematic viewer window with PNG save; in Web, exports the live SVG schematic to `.png` |

### 3.2. Web Application Layout

1. **Top Navigation Bar:**
   - Application title and version (`Power IC External Components Calculator v2.0.0`).
   - **4 Workspace Tabs:**
     - `Calculator` — primary interactive engineering calculation workspace;
     - `Python Source` — built-in viewer for `VRXFILE-power-IC-calc.py` with one-click copy and download;
     - `requirements.txt` — viewer and downloader for Python package dependencies;
     - `Author Info` — software version, author details, contact emails, and code generation notice.
   - **Theme Switcher** (dropdown of 6 themes, persisted in `localStorage` under `power-ic-calc-theme`).
   - **PDF Export Button** (`#00FF00`).
2. **Left Sidebar (Controls & Input Parameters):**
   - Quick action row: `Calculate`, `Clear`, `Language` dropdown (11 languages, persisted in `localStorage`), `Author Info`, `PDF Report`.
   - Power IC selector (`36 ICs`, grouped by topology: 22 DC-DC first, then 14 LDO) accompanied by a concise engineering summary note for the selected part.
   - **`IC Specifications` Button** — opens a modal datasheet table displaying all key technical specifications for the selected IC.
   - **Input Parameters Section** — synchronized numeric inputs and sliders for `Vin_min`, `Vin_nom`, `Vin_max`, `Vout` (or `Vout1`/`Vout2`), `Iout_max` (or `Iout1`/`Iout2`), `fsw` (for frequency-programmable ICs), and `Tss` (for ICs with external soft-start).
   - **PCB Configuration Section** — dropdown selectors for PCB layer count (9 options) and copper thickness (4 options).
3. **Right Main Workspace (Results & Visualizations):**
   - **4 Summary KPI Cards** (quick at-a-glance metrics: nominal efficiency, total / IC power dissipation, estimated junction temperature $T_j$, and recommended `GND` thermal polygon area).
   - **9 Numbered Calculation Sections (1–9)** presenting formulas, standard component values, and engineering recommendations.
   - **3 Performance Curves** (responsive vector SVG plots across 0%–100% load).
   - **Typical Application Schematic Panel** (interactive vector SVG diagram + BOM component cards + `Download PNG` button).

### 3.3. Python Desktop Application Layout (`VRXFILE-power-IC-calc.py`)

The desktop utility is built with `tkinter`/`ttk` in a fixed `1260×920+10+10` window mirroring the web workspace:
- Top command toolbar featuring `Calculate` (`#38BDF8`), `Clear` (`#DC2626`), `Language` popup menu (11 languages), `Theme` popup menu (6 themes), `IC Specifications`, `Schematic` (`#FACC15`), `PDF Report` (`#00FF00`), `Author Info`, and `Exit` (`#DC2626`).
- Left parameter panel for IC selection, electrical operating inputs, and PCB stackup selectors (`PCB Layers`, `Copper Thickness`).
- Right results pane combining the scrollable 9-section text calculation report with an embedded `matplotlib` canvas plotting all 3 load performance curves.
- Dedicated secondary windows: `Treeview` IC technical specifications table, typical application schematic window with PNG save dialog, Author Info dialog, and OS file-save dialog for the 4-page `PdfPages` report.

---

## 4. Supported Power IC Catalog (36 ICs)

All 36 supported components are grouped by regulator family and sorted alphabetically within each group: **22 DC-DC converters and isolated modules** first, followed by **14 linear LDO regulators**.

### 4.1. DC-DC Converters and Power Modules (22 ICs)

| # | Part Number | Manufacturer | $V_{in}$, V | $V_{out}$, V | $I_{out,\max}$, A | $f_{sw}$, kHz | Package | $R_{\theta JA}$, °C/W | Topology & Key Features |
| :-: | :--- | :--- | :--- | :--- | :-: | :--- | :--- | :-: | :--- |
| 1 | `51028500-S` | Frontgrade | 21–38 | 4–5 (TRIM OS, nom. 5) | 10 | 433 | Hermetic Metal Flange (Space-Grade) | 8.0 | Isolated DC-DC module (OS trim-down) |
| 2 | `LMR14050SDDA` | Texas Instruments | 4–40 | 0.8–28 | 5 | 200–2500 | HSOIC-8 PowerPAD (DDA, 4.9×6.0 mm) | 43.2 | Async Buck (ext. L1, D1, $R_T$, $C_{SS}$) |
| 3 | `MGDS-10-J-C` | GAIA Converter | 16–40 | 5 (fixed) | 2 | 480 | Low-Profile Metallic Case (10 W) | 12.0 | Isolated DC-DC module (fixed 5 V) |
| 4 | `MPM3551CGQWE-AEC1` | MPS | 3.3–36 | 0.8–34.2 | 3 | 2200 | QFN-19 (3×5 mm, Wettable Flank) | 34.8 | Sync Buck module (FCCM, int. L1) |
| 5 | `MPM3551GQWE-AEC1` | MPS | 3.3–36 | 0.8–34.2 | 3 | 2200 | QFN-19 (3×5 mm, Wettable Flank) | 34.8 | Sync Buck module (AAM, int. L1) |
| 6 | `RPL-10-T` | RECOM Power | 4–16 | 0.6–5.5 | 10 | 800 | LGA-21 (5×5×1.6 mm) | 18.5 | Sync Buck module (int. L1) |
| 7 | `RPX-1.5Q` | RECOM Power | 4–36 | 0.8–30 | 1.5 | 2200 | QFN-11 (3×5×1.6 mm) | 46.0 | Sync Buck module (int. L1) |
| 8 | `RPX-4.0-R` | RECOM Power | 3.8–36 | 1–7 | 4 | 1000 | QFN-24 (5×5.5×4.1 mm) | 28.0 | Sync Buck module (int. L1) |
| 9 | `RSDW08F-03` | MEAN WELL | 9–36 | 3.3 (fixed) | 2 | 100 | DIP-24 (31.8×20.3 mm) | 24.0 | Railway isolated DC-DC module (fixed 3.3 V) |
| 10 | `RSK-2412SRUW/H3/ADJ` | RECOM Power | 4.5–36 | 3.3–17 (TRIM, nom. 12) | 0.17 | 250 | SIP-8 (21.8×9.2×11.1 mm) | 36.0 | 8:1 isolated DC-DC module (TRIM) |
| 11 | `SN6507DGQR` | Texas Instruments | 3–36 | 3.3–30 | 0.5 | 100–2000 | HVSSOP-10 (DGQ, Thermal Pad) | 48.2 | Isolated Push-Pull transformer driver |
| 12 | `TPS54561DPR` | Texas Instruments | 4.5–60 | 0.8–58.8 | 5 | 100–2500 | WSON-10 (DPR, 4×4 mm Thermal Pad) | 35.1 | Async Buck (ext. L1, D1, $R_T$, $C_{SS}$) |
| 13 | `TPSM33606S3QRDNRQ1` | Texas Instruments | 3–36 | 1–7 | 0.6 | 2200 | HotRod QFN-11 (RDN, 3.5×4.5 mm) | 42.0 | Automotive sync Buck module (int. L1) |
| 14 | `TPSM5601R5HEXTRDAR` | Texas Instruments | 4.2–60 | 1–16 | 1.5 | 1000 | QFN-15 (RDA, 5×5.5 mm) | 36.3 | Extended-temp sync Buck module (int. L1) |
| 15 | `TPSM5601R5HRDAR` | Texas Instruments | 4.2–60 | 1–16 | 1.5 | 1000 | HotRod QFN-15 (RDA, 5×5.5 mm) | 31.0 | HotRod sync Buck module (int. L1) |
| 16 | `VDMC25B05` | Voltbricks | 9–40 | 4–5.5 (TRIM, nom. 5) | 5 | 500 | 1/32 Brick (23.4×19.1 mm) | 14.0 | Isolated 1/32 Brick DC-DC module (TRIM) |
| 17 | `VDN5V05` | Voltbricks | 18–40 | 5 (fixed) | 1 | 600 | SIP-8 (21.8×9.6×11.2 mm) | 42.0 | Isolated DC-DC module (fixed 5 V) |
| 18 | `VDN5V09` | Voltbricks | 18–40 | 9 (fixed) | 0.56 | 600 | SIP-8 (21.8×9.6×11.2 mm) | 42.0 | Isolated DC-DC module (fixed 9 V) |
| 19 | `VDR10V05` | Voltbricks | 17–36 | 5 (fixed) | 2 | 540 | DIP-24 / Shielded Metal Case (10 W) | 28.0 | Isolated DC-DC module (fixed 5 V) |
| 20 | `VDR250V09` | Voltbricks | 17–36 | 9 (fixed) | 27.7 | 400 | High-Power Copper-Flange Case (250 W) | 5.3 | High-power isolated DC-DC module (9 V) |
| 21 | `VDRI10W05` | Voltbricks | 18–75 | 5 (fixed) | 2 | 450 | DIP-16 (23.8×13.7 mm) | 34.0 | 4:1 isolated DC-DC module (fixed 5 V) |
| 22 | `VDV50-1E12` | Voltbricks | 9–70 | 11.4–12.6 (TRIM, nom. 12) | 4.16 | 300 | Low-Profile Metal Case (50 W) | 7.8 | Ultra-wide-input isolated DC-DC module |

### 4.2. Linear LDO Regulators (14 ICs)

| # | Part Number | Manufacturer | $V_{in}$, V | $V_{out}$, V | $I_{out,\max}$, A | $V_{do}$, mV | Package | $R_{\theta JA}$, °C/W | Key Features |
| :-: | :--- | :--- | :--- | :--- | :-: | :-: | :--- | :-: | :--- |
| 23 | `ADM7150ACPZ-3.3` | Analog Devices | 4.5–16 | 3.3 (fixed) | 0.8 | 600 | LFCSP-8 (3×3 mm, Exposed Pad) | 51.0 | Ultralow-noise RF LDO (high PSRR) |
| 24 | `ADM7172ACPZ-3.3-R7` | Analog Devices | 2.3–6.5 | 3.3 (fixed) | 2.0 | 172 | LFCSP-8 (3×3 mm, Exposed Pad) | 50.6 | Low-noise LDO (adjustable soft-start $C_{SS}$) |
| 25 | `BD33HC5VEFJ-ME2` | ROHM Semiconductor | 4.5–8 | 3.3 (fixed) | 1.5 | 600 | HTSOP-J8 (Exposed Thermal Pad) | 55.5 | Automotive linear LDO (fixed 3.3 V) |
| 26 | `HX1118D-5033RG` | HGC | 6.5–12 | CH1: 5, CH2: 3.3 (fixed) | 1.0 / 1.0 | 1300 | ESOP-8 (Exposed Thermal Pad) | 50.0 | Dual linear LDO (fixed 5.0 V & 3.3 V) |
| 27 | `LT3030HUFD` | Analog Devices | 1.8–20 | CH1/CH2: 1.22–19.5 (adj.) | 0.75 / 0.25 | 300 | QFN-28 (4×5 mm, Exposed Pad) | 34.0 | Dual adjustable low-noise LDO |
| 28 | `MCP1700T-1802E/TT` | Microchip | 2.3–6 | 1.8 (fixed) | 0.2 | 150 | SOT-23-3 (3-Pin) | 212.0 | Ultra-low quiescent current $I_Q$ (fixed 1.8 V) |
| 29 | `MCP1700T-3302E/TT` | Microchip | 2.3–6 | 3.3 (fixed) | 0.25 | 178 | SOT-23-3 (3-Pin) | 212.0 | Ultra-low quiescent current $I_Q$ (fixed 3.3 V) |
| 30 | `NCV5663DSADJR4G` | onsemi | 2–9 | 0.9–7.7 (adj.) | 3.0 | 1300 | D2PAK-5 (Case 936A, Thermal Tab) | 45.0 | Automotive ultra-fast adjustable LDO (3 A) |
| 31 | `NCV8187AMLE330TCG` | onsemi | 1.5–5.5 | 3.3 (fixed) | 1.0 | 135 | DFNW8 (3×3 mm, Wettable Flank) | 69.0 | Automotive ultra-low dropout LDO with PG |
| 32 | `TLE4473GV53AUMA2` | Infineon Technologies | 4.5–42 | CH1: 3.3, CH2: 5 (fixed) | 0.3 / 0.18 | 500 | PG-DSO-12 (Exposed Thermal Pad) | 65.0 | Automotive dual LDO (3.3 V / 5.0 V) |
| 33 | `TPS70936QDBVRQ1` | Texas Instruments | 2.7–30 | 3.6 (fixed) | 0.15 | 930 | SOT-23-5 (DBV) | 210.9 | 30 V automotive ultra-low-$I_Q$ LDO |
| 34 | `TPS7A2433DBVR` | Texas Instruments | 2.4–18 | 3.3 (fixed) | 0.2 | 250 | SOT-23-5 (DBV, 2.90×1.60 mm) | 167.8 | 18 V ultra-low-$I_Q$ (2.0 µA) LDO (3.3 V) |
| 35 | `TPS7B8633QDDAR` | Texas Instruments | 3–40 | 3.3 (fixed) | 0.5 | 535 | HSOIC-8 PowerPAD (DDA, 4.90×6.00 mm) | 41.8 | 40 V automotive low-$I_Q$ LDO (3.3 V) |
| 36 | `XC6206P182MR` | UMW | 1.8–8 | 1.8 (fixed) | 0.25 | 200 | SOT-23-3 (3-Pin) | 200.0 | Low-power CMOS LDO (fixed 1.8 V) |

---

## 5. Input Parameters, Validation Rules, and PCB Stackup Configuration

Whenever a new IC is selected, the calculator automatically loads safe datasheet defaults and adapts the visible input fields to match that part's electrical architecture.

### 5.1. Electrical Input Parameters

| Parameter | Symbol | Description & Visibility Rules |
| :--- | :--- | :--- |
| Minimum Input Voltage | `Vin_min` (V) | Lower boundary of the input rail; checked against the datasheet $V_{in,\min}$ and headroom/dropout requirements |
| Nominal Input Voltage | `Vin_nom` (V) | Primary operating point used for efficiency, power loss, load curves, and thermal calculations |
| Maximum Input Voltage | `Vin_max` (V) | Upper boundary of the input rail; sets voltage ratings for $C_{in}$, Schottky diode $V_R$, and worst-case inductor ripple |
| Output Voltage (Channel 1) | `Vout` / `Vout1` (V) | Editable for adjustable ICs and TRIM modules; locked (read-only) for fixed-output parts |
| Maximum Load Current (Channel 1) | `Iout_max` / `Iout1` (A) | Maximum continuous load current for Channel 1 (bounded by the IC rating) |
| Output Voltage (Channel 2) | `Vout2` (V) | Displayed **only** for dual-output LDOs (`HX1118D-5033RG`, `LT3030HUFD`, `TLE4473GV53AUMA2`) |
| Maximum Load Current (Channel 2) | `Iout2` (A) | Displayed **only** for dual-output LDOs |
| Switching Frequency | `fsw` (kHz) | Programmable for `LMR14050SDDA` (200–2500 kHz), `TPS54561DPR` (100–2500 kHz), and `SN6507DGQR` (100–2000 kHz); fixed for other DC-DC parts; hidden/disabled for LDOs |
| Soft-Start Time | `Tss` (ms) | Enabled for ICs with an external `SS` capacitor pin (`LMR14050SDDA`, `TPS54561DPR`, `ADM7172ACPZ-3.3-R7`, etc.) |

### 5.2. Built-In Engineering Validation

Before running a calculation (and dynamically on every input update in the web edition), the engine enforces the following electrical constraints:
1. Input voltage ordering: $V_{in,\min} \le V_{in,\text{nom}} \le V_{in,\max}$.
2. Datasheet operating limits for $V_{in}$, $V_{out}$, $I_{out,\max}$, $f_{sw}$, and $T_{ss}$.
3. Non-isolated step-down (Buck) regulators: $V_{in,\min} > V_{out}$ with sufficient maximum duty-cycle margin.
4. All linear LDO regulators (including both channels of dual LDOs): mandatory dropout headroom check:
   $$V_{in,\min} \ge V_{out} + V_{do}$$
   If any rule is violated, the application displays a clear localized error message showing the valid range and prevents misleading component values from being generated.

### 5.3. PCB Stackup Parameters

To provide realistic thermal resistance estimates, the calculator models both PCB layer count and copper foil weight:

**PCB Layer Count (9 Options) and Thermal Factor $k_{\text{layers}}$:**

| PCB Layers | 1 layer | 2 layers (base) | 4 layers | 6 layers | 8 layers | 12 layers | 14 layers | 16 layers | 20 layers |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **$k_{\text{layers}}$** | `1.35` | `1.00` | `0.72` | `0.60` | `0.54` | `0.48` | `0.46` | `0.44` | `0.41` |

**Copper Foil Thickness (4 Options) and Thermal Factor $k_{\text{copper}}$:**

| Copper Thickness | 0.5 oz (18 µm) | 1 oz (35 µm, base) | 2 oz (70 µm) | 3 oz (105 µm) |
| :--- | :-: | :-: | :-: | :-: |
| **$k_{\text{copper}}$** | `1.30` | `1.00` | `0.78` | `0.65` |

> **Note:** PCB layer and copper thickness dropdowns are localized across all 11 languages and mapped by option index rather than translated string keys, ensuring error-free recalculation when switching languages at any time.

---

## 6. Engineering Calculation Methodology (Sections 1–9)

Calculation outputs are always organized into **9 sequentially numbered sections**, consistent across the web UI, the Python text pane, and Page 1 of the PDF report.

### Section 1. Feedback / Trim Resistors (`Feedback Resistors`)

Depending on the IC architecture, the calculator computes:
- **Standard Resistive Feedback Divider** (adjustable DC-DC regulators and adjustable LDOs such as `LMR14050SDDA`, `TPS54561DPR`, `NCV5663DSADJR4G`, and `LT3030HUFD` CH1/CH2):
  $$R_{HS} = R_{LS} \cdot \left(\frac{V_{out}}{V_{FB}} - 1\right)$$
  The calculator selects a datasheet-recommended base resistor $R_{LS}$ (or upper resistor where specified), calculates the exact target resistance, and recommends the nearest **E96 (1%)** standard resistor value.
- **External `TRIM` / `OS` Resistors for Isolated Modules** (`51028500-S`, `RSK-2412SRUW/H3/ADJ`, `VDMC25B05`, `VDV50-1E12`): calculates trim-up (`TRIM-UP`) or trim-down (`TRIM-DOWN` / `OS-DOWN`) resistor values using each manufacturer's published equations.
- **Control Resistors for Push-Pull Driver `SN6507DGQR`:** computes the current-limit resistor $R_{ILIM}$ and duty-cycle/bias resistor $R_{DC}$.
- **Fixed-Output ICs:** confirms that an internal precision resistor divider is integrated (no external feedback resistors required).

### Section 2. Output Inductor / Transformer / LDO Dropout

- **Asynchronous Buck Converters with External Inductor (`LMR14050SDDA`, `TPS54561DPR`):**
  Minimum inductance $L_o$ is calculated at $V_{in,\max}$ for a target inductor current ripple ratio $K_{ind} \approx 0.3\text{–}0.4$:
  $$L_{\min} = \frac{(V_{in,\max} - V_{out}) \cdot V_{out}}{V_{in,\max} \cdot f_{sw} \cdot K_{ind} \cdot I_{out,\max}}$$
  Peak current $I_{\text{peak}} = I_{out,\max} + \frac{\Delta I_L}{2}$, RMS current $I_{\text{rms}}$, and minimum saturation current $I_{\text{sat}}$ (with at least 20–30% safety margin above peak / current-limit threshold) are also reported.
- **Integrated-Inductor Modules (`MPM3551*`, `RPL-10-T`, `RPX-*`, `TPSM*`):** indicates the integrated power inductor value (no external inductor required).
- **Isolated DC-DC Modules:** specifies the galvanic isolation test rating (VDC / VAC) and optional Y-capacitor guidance for EMI suppression.
- **Push-Pull Transformer Driver (`SN6507DGQR`):** computes transformer turns ratio $N = N_s / N_p$ and minimum volt-second product $(V \cdot t)_{\min}$ for transformer selection.
- **Linear LDO Regulators:** reports datasheet dropout voltage $V_{do}$ and actual input voltage headroom $V_{in,\min} - (V_{out} + V_{do})$.

### Section 3. Input Capacitor (`Cin`)

- Determines the minimum recommended input capacitance $C_{in}$ (accounting for input voltage ripple and RMS ripple current $I_{rms,in} = I_{out,\max}\sqrt{D(1-D)}$ on DC-DC converters, or datasheet requirements on LDOs such as $1\text{–}10\text{ }\mu\text{F}$ ceramic or $150\text{ }\mu\text{F}$ OSCON for `NCV5663DSADJR4G`).
- Specifies rated working voltage with ceramic DC-bias derating margin (typically $\ge 1.5\text{–}2 \times V_{in,\max}$), **X7R / X5R** dielectric grade, and recommended input LC/common-mode EMI filtering for isolated modules.

### Section 4. Output Capacitor (`Cout`)

- Calculates the minimum output capacitance $C_{out}$ required to satisfy steady-state output ripple, control-loop stability, and load-transient overshoot/undershoot limits.
- Details voltage rating ($\ge 1.5\text{–}2 \times V_{out}$), dielectric type (`X7R`/`X5R`), and allowable ESR range (critical for LDO loop stability, e.g., $1\text{ m}\Omega\text{–}2\text{ }\Omega$ for `TPS7B8633QDDAR` or $50\text{–}300\text{ m}\Omega$ for `NCV5663DSADJR4G`).
- For dual-output LDOs, lists `Cout1` and `Cout2` separately; for low-noise regulators (`ADM7150ACPZ-3.3`, `LT3030HUFD`), also sizes auxiliary bypass/reference capacitors ($C_{BYP}$ / $C_{REF}$).

### Section 5. Catch / Output Schottky Diode (`D1` / `D2`)

- For asynchronous buck converters (`LMR14050SDDA`, `TPS54561DPR`), specifies:
  - minimum reverse blocking voltage $V_R \ge 1.25 \times V_{in,\max}$;
  - average and peak forward current $I_F$ (with margin above $I_{out,\max}$);
  - typical forward voltage drop $V_f$ used in conduction-loss modeling.
- For `SN6507DGQR`, sizes the dual secondary-side Schottky rectifier pair (`D1, D2`).
- For synchronous buck modules, isolated modules, and LDOs, reports `Not required (N/A)`.

### Section 6. Frequency Setting Resistor (`RT` / `R_CLK`)

- For `LMR14050SDDA` (200–2500 kHz range), uses the exact TI SNVSAA6B datasheet equation:
  $$R_T\text{ (k}\Omega\text{)} = 32537 \cdot f_{sw}\text{ (kHz)}^{-1.045}$$
- For `TPS54561DPR` (100–2500 kHz) and `SN6507DGQR` (100–2000 kHz), applies each device's respective datasheet $R_T$ / $R_{CLK}$ formula.
- For fixed-frequency DC-DC parts, displays the internal switching frequency; for LDOs, reports `N/A (linear DC operation)`.

### Section 7. Soft-Start Capacitor (`C_SS`)

- For devices supporting programmable external soft-start, calculates $C_{SS}$ from target ramp time $T_{ss}$ (ms):
  - For example, on `LMR14050SDDA` ($I_{SS} = 3\text{ }\mu\text{A}$, $V_{REF} = 0.75\text{ V}$):
    $$C_{SS}\text{ (nF)} = \frac{T_{ss}\text{ (ms)} \cdot I_{SS}\text{ (}\mu\text{A)}}{V_{REF}\text{ (V)}} = 4 \cdot T_{ss}\text{ (ms)}$$
  - Equivalent datasheet formulas are implemented for `TPS54561DPR` and `ADM7172ACPZ-3.3-R7`.
- For all other ICs, reports the fixed internal soft-start period.

### Section 8. Efficiency and Power Dissipation at Maximum Load

- Computes efficiency $\eta$ (%) at $(V_{in,\text{nom}}, I_{out,\max})$, input power $P_{in}$, output power $P_{out}$, total system loss $P_{\text{loss,total}}$, and heat dissipated directly inside the IC package ($P_{IC}$).
- For linear LDO regulators:
  $$P_{IC} = (V_{in,\text{nom}} - V_{out}) \cdot I_{out,\max} + V_{in,\text{nom}} \cdot I_Q, \qquad \eta \approx \frac{V_{out}}{V_{in,\text{nom}}} \cdot 100\%$$
  Dual-output LDOs provide an itemized breakdown for `CH1`, `CH2`, and combined package dissipation.

### Section 9. `GND` Thermal Polygon Area and Junction Temperature

1. Effective junction-to-ambient thermal resistance adjusted for the selected PCB stackup:
   $$R_{\theta,\text{eff}} = R_{\theta JA,\text{base}} \cdot k_{\text{layers}} \cdot k_{\text{copper}}$$
2. Estimated steady-state junction temperature at ambient temperature $T_A = 25\,^\circ\text{C}$:
   $$T_j = 25\,^\circ\text{C} + P_{IC} \cdot R_{\theta,\text{eff}}$$
3. Recommended minimum copper `GND` thermal polygon area (in **mm²** and **cm²**, with a **100 mm²** floor), plus thermal warnings regarding heatsinking, thermal vias, or power derating when $T_j$ approaches the datasheet maximum.

---

## 7. Interactive Performance Curves

Both versions render **3 synchronized load-sweep plots** spanning **0% to 100%** of $I_{out,\max}$ at nominal input voltage $V_{in,\text{nom}}$:

| Plot | Curve Color | X-Axis | Y-Axis | Engineering Insight |
| :--- | :--- | :--- | :--- | :--- |
| **1. Efficiency** | `#16A34A` (Green) | Load Current $I_{out}$, A | Efficiency $\eta$, % | Highlights peak efficiency region and light-load behavior (DCM / Sleep / AAM / FCCM) |
| **2. Input Current** | `#0055FF` (Blue) | Load Current $I_{out}$, A | Input Current $I_{in}$, A | Guides input fuse selection, trace width sizing, and upstream supply loading |
| **3. Power Dissipation** | `#DC2626` (Red) | Load Current $I_{out}$, A | Power Loss $P_{\text{loss}}$, W | Quantifies thermal heat load across the entire output current range |

In the web app, charts render as crisp scalable SVG with gridlines and axis labels; in Python, they render on an embedded `matplotlib` figure; on Page 3 of the PDF report, all three charts are placed on high-contrast white cards framed in the active theme's accent styling.

---

## 8. Typical Application Schematics and PNG Export

The application automatically builds an **annotated typical application schematic** tailored to the selected IC, injecting the live calculated component values directly onto the circuit diagram and into the accompanying BOM summary.

### Supported Schematic Topologies

1. **Asynchronous Step-Down Buck (`Async Buck`):** IC with `VIN`, `EN`, `BOOT` ($C_{BOOT} = 0.1\text{ }\mu\text{F}$), `SW`, `RT/SYNC` ($R_T$), `SS` ($C_{SS}$), `FB` ($R_{HS}, R_{LS}$), `GND`, external Schottky catch diode `D1`, inductor `L1`, `Cin`, and `Cout` (`LMR14050SDDA`, `TPS54561DPR`).
2. **Integrated-Inductor Synchronous Buck Module (`Sync Buck Module`):** streamlined external circuit with `Cin`, `Cout`, feedback divider, and `EN`/`PG` pins (`MPM3551*`, `RPL-10-T`, `RPX-*`, `TPSM*`).
3. **Isolated DC-DC Converter Module (`Isolated Module`):** galvanic isolation barrier separating `VIN+ / VIN-` from `VOUT+ / VOUT-`, input/output filters, and optional `TRIM` / `OS` resistor (`51028500-S`, `MGDS-10-J-C`, `RSDW08F-03`, `RSK-2412SRUW/H3/ADJ`, `Voltbricks` series).
4. **Isolated Push-Pull Transformer Driver (`Push-Pull Driver`):** `SN6507DGQR` with `D1`/`D2` switch nodes, center-tapped transformer, secondary Schottky rectifier pair, `R_CLK`, `R_ILIM`, and filter capacitors.
5. **Single-Channel LDO (Fixed & Adjustable):** `Cin`/`Cout`, `EN` control, optional feedback divider `R1`/`R2` (`NCV5663DSADJR4G`), soft-start cap `C_SS` (`ADM7172ACPZ-3.3-R7`), bypass cap `C_BYP` (`ADM7150ACPZ-3.3`), or `PG` pin (`TPS7B8633QDDAR`).
6. **Dual-Channel LDO (Fixed & Adjustable):** independent `VOUT1` and `VOUT2` rails with dedicated `Cout1`/`Cout2` capacitors and (for `LT3030HUFD`) separate feedback dividers on both channels.

### Exporting Schematics to PNG

- In the **Web edition**, clicking **`Download PNG`** (`#FACC15`) beneath the schematic rasterizes the vector SVG at high resolution and downloads `<IC_NAME>_schematic.png`.
- In the **Python edition**, clicking **`Schematic`** (`#FACC15`) opens a dedicated `matplotlib` diagram window with a native Save-to-PNG dialog.

---

## 9. IC Technical Specifications Table

Clicking **`IC Specifications`** opens a structured reference table of key parameters extracted directly from the manufacturer's official datasheet.

Each table contains **15–17 rows** tailored to the device category:
- Manufacturer and full orderable part number;
- Regulator category and conversion topology (DC-DC / LDO, Sync / Async / Isolated / Dual);
- Recommended input voltage range $V_{in}$ and absolute maximum rating;
- Output voltage range $V_{out}$ and internal feedback reference $V_{FB}$;
- Maximum continuous output current $I_{out,\max}$ (and per-channel CH1/CH2 ratings for dual LDOs);
- Switching frequency $f_{sw}$ (DC-DC) or dropout voltage $V_{do}$ (LDO);
- Operating quiescent current $I_Q$ and shutdown current $I_{SHDN}$;
- Typical efficiency / PSRR and output noise density (LDOs);
- Control features (`EN`, `PG`, `SS`, `SYNC`, `TRIM`) and integrated protections (`UVLO`, `OCP`, `OVP`, `TSD`);
- Package code, nominal dimensions, and Thermal Pad / PowerPAD presence;
- Thermal resistance $R_{\theta JA}$ and operating junction temperature range $T_j$.

This identical specifications table is **automatically included on Page 2 of every exported PDF report**.

---

## 10. Multi-Page Themed PDF Report

Clicking **`PDF Report`** (`#00FF00`) builds a print-ready A4 engineering report consisting of **4 structured pages**:

| Page | Contents |
| :-: | :--- |
| **Page 1** | Report header (IC part number, calculation date, author), summary of all electrical and PCB stackup inputs, and complete calculation breakdown (Sections **1–9**). |
| **Page 2** | Complete IC Technical Specifications table (15–17 datasheet rows). |
| **Page 3** | All 3 load performance curves (Efficiency `#16A34A`, Input Current `#0055FF`, Power Dissipation `#DC2626`) on crisp high-contrast chart cards. |
| **Page 4** | Annotated typical application schematic with calculated component values and a summary BOM table. |

### Theme & Language Synchronization

- **Active Theme Styling:** The PDF report automatically adopts the page background, accent headers, card borders, and typography palette of the **currently active interface theme** (any of the 6 themes). The plots on Page 3 and the schematic on Page 4 retain maximum legibility via high-contrast chart backgrounds framed by the active theme's accent borders.
- **Full Localization:** All headings, section labels, table headers, and chart axes are rendered in the **currently selected interface language**.
- The web edition builds the PDF client-side via `jsPDF` (high-DPI vector/canvas rendering); the Python edition builds it via `matplotlib.backends.backend_pdf.PdfPages`.

---

## 11. Interface Themes (6 Themes) and Multilingual Support (11 Languages)

### 11.1. Six Interface Themes

Selecting a theme immediately updates the entire application UI and subsequent PDF reports. In the web edition, the chosen theme is stored in `localStorage` (`power-ic-calc-theme`).

| # | Theme Name | Code | Primary Background | Accent Color | Border / Highlight | Visual Aesthetic |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Dark** | `dark` | `#07090E` | `#0055FF` | Slate Blue | High-contrast dark engineering workbench (default) |
| 2 | **Light** | `light` | `#F4F7FB` | `#0055FF` | Cool Gray | Clean daylight theme optimized for bright rooms & printing |
| 3 | **GTA (Miami)** | `gta` | `#1E0B38` | `#FF2E93` | `#22D3EE` (Neon Cyan) | Vice City / Synthwave neon twilight palette |
| 4 | **Fallout (Pip-Boy)** | `fallout` | `#0B1E0E` | `#39FF14` | `#288A38` | Monospaced phosphor-green Pip-Boy terminal |
| 5 | **Umbrella Corporation** | `umbrella` | `#14171D` | `#DC143C` | `#FFFFFF` | Corporate biolab aesthetic (dark steel, crimson, stark white) |
| 6 | **Metro 2033** | `metro2033` | `#1D1916` | `#EA580C` | `#8C5327` | Industrial post-apocalyptic palette (amber & weathered copper) |

### 11.2. Eleven Interface Languages

Every UI label, parameter name, PCB stackup option, validation message, IC specification row, calculation section (1–9), chart legend, and PDF report is localized into **11 languages**:

| Code | Language | Native Name | Text Direction |
| :-: | :--- | :--- | :-: |
| `EN` | English | English | LTR (left-to-right) |
| `RU` | Russian | Русский | LTR (left-to-right) |
| `DE` | German | Deutsch | LTR (left-to-right) |
| `FR` | French | Français | LTR (left-to-right) |
| `IT` | Italian | Italiano | LTR (left-to-right) |
| `ES` | Spanish | Español | LTR (left-to-right) |
| `PL` | Polish | Polski | LTR (left-to-right) |
| `ZH` | Chinese (Simplified) | 简体中文 | LTR (left-to-right) |
| `HE` | Hebrew | עברית | **RTL** (right-to-left) |
| `AR` | Arabic | العربية | **RTL** (right-to-left) |
| `FA` | Persian (Farsi) | فارسی | **RTL** (right-to-left) |

When `HE`, `AR`, or `FA` is selected, the web application automatically sets `dir="rtl"` on the document root so layouts, labels, and tables mirror cleanly for right-to-left reading.

---

## 12. Worked Engineering Design Scenarios

### Scenario 1. Asynchronous Step-Down Buck (`LMR14050SDDA`: 12 V → 5 V / 5 A)

1. Select `LMR14050SDDA` from the DC-DC converter list.
2. Enter: `Vin_min = 7 V`, `Vin_nom = 12 V`, `Vin_max = 36 V`, `Vout = 5 V`, `Iout_max = 5 A`, `fsw = 300 kHz`, `Tss = 5 ms`.
3. Choose PCB stackup: `4 layers`, `2 oz (70 µm)`.
4. Click **`Calculate`** (`#38BDF8`):
   - **Section 1:** feedback divider ($V_{FB} = 0.75\text{ V}$) with 1% E96 resistors $R_{HS}$ and $R_{LS}$;
   - **Section 2:** external power inductor around `8.2 µH` with saturation current well above `7.9 A`;
   - **Section 5:** external Schottky catch diode rated $V_R \ge 45\text{–}60\text{ V}$, $I_F \ge 6\text{–}7\text{ A}$;
   - **Section 6:** frequency resistor $R_T = 32537 \cdot 300^{-1.045} \approx 83.9\text{ k}\Omega$ (standard `84.5 kΩ`);
   - **Section 7:** soft-start capacitor $C_{SS} = 4 \cdot 5 = 20\text{ nF}$ (standard `22 nF`);
   - **Sections 8–9:** efficiency, power dissipation, estimated $T_j$, and minimum `GND` copper area.
5. Click **`PDF Report`** (`#00FF00`) to export the 4-page engineering document.

### Scenario 2. 40 V Automotive LDO (`TPS7B8633QDDAR`: 13.5 V → 3.3 V / 0.3 A)

1. Select `TPS7B8633QDDAR` from the LDO list.
2. Enter `Vin_min = 6 V`, `Vin_nom = 13.5 V`, `Vin_max = 40 V`, `Iout_max = 0.3 A` (`Vout = 3.3 V` is fixed).
3. Select PCB stackup: `4 layers`, `1 oz (35 µm)`.
4. The calculator verifies $V_{in,\min} \ge 3.3 + 0.535 = 3.835\text{ V}$, recommends X7R ceramic `Cin` ($\ge 1\text{ }\mu\text{F}, \ge 50\text{ V}$) and `Cout` ($\ge 2.2\text{–}10\text{ }\mu\text{F}$), computes package dissipation $P_{IC} \approx (13.5 - 3.3) \cdot 0.3 \approx 3.06\text{ W}$ and junction temperature $T_j$ using $R_{\theta JA,\text{base}} = 41.8\,^\circ\text{C/W}$ and $k_{\text{layers}} = 0.72$, and sizes the `GND` thermal copper plane.

### Scenario 3. Dual-Channel Adjustable LDO (`LT3030HUFD`: CH1 = 5 V / 0.5 A, CH2 = 3.3 V / 0.2 A)

1. Select `LT3030HUFD` — Channel 2 fields (`Vout2`, `Iout2`) appear automatically.
2. Enter `Vin_min = 6 V`, `Vin_nom = 7.5 V`, `Vin_max = 12 V`, `Vout1 = 5 V`, `Iout1 = 0.5 A`, `Vout2 = 3.3 V`, `Iout2 = 0.2 A`.
3. Inspect separate feedback dividers (`CH1` and `CH2`), individual output capacitors `Cout1`/`Cout2`, combined package power dissipation across both channels, and the dual-rail schematic.

### Scenario 4. Isolated DC-DC Module (`VDMC25B05` / `RSK-2412SRUW/H3/ADJ`)

1. Select an isolated module supporting `TRIM` output adjustment.
2. Adjust the target output voltage within the allowable `TRIM` window (for example, `5.2 V` on `VDMC25B05`).
3. Review the computed external `R_TRIM` resistor, galvanic isolation rating, input/output EMI filter recommendations, and the isolated application schematic.

---

## 13. File Structure

```text
VRXFILE-power-IC-calc/
├── VRXFILE-power-IC-calc.py          # Standalone Python/Tkinter desktop app (36 ICs, 11 languages, 6 themes, PDF/PNG)
├── requirements.txt                  # Python dependencies (matplotlib, numpy, pillow)
├── README.md                         # Project overview and quick-start guide
└── manuals/
    ├── USER_MANUAL_RU.md             # Full User Manual in Russian (Markdown)
    ├── USER_MANUAL_RU.pdf            # Full User Manual in Russian (A4 PDF)
    ├── USER_MANUAL_EN.md             # Full User Manual in English (Markdown)
    └── USER_MANUAL_EN.pdf            # Full User Manual in English (A4 PDF)
```

---

## 14. Troubleshooting and FAQ

- **`ModuleNotFoundError: No module named 'matplotlib'` (or `numpy`, `PIL`) in Python:**  
  Install dependencies with `pip install -r requirements.txt` inside the same Python interpreter environment used to run the script.
- **`ModuleNotFoundError: No module named 'tkinter'` on Linux:**  
  Install your distribution's Tk package (for example, `sudo apt install python3-tk`).
- **Dropout error (`Vin_min < Vout + Vdo`) on an LDO:**  
  Increase `Vin_min` so it exceeds the sum of the target output voltage and datasheet dropout voltage `Vdo` (for dual LDOs, this check applies against the higher of `Vout1` and `Vout2`).
- **`Vout` or `fsw` input field is read-only / disabled:**  
  The selected IC has a fixed output voltage (e.g., `TPS7B8633QDDAR`, `MGDS-10-J-C`), a fixed internal switching frequency, or is a linear LDO without PWM switching.
- **High estimated junction temperature $T_j$ in Section 9:**  
  Increase the PCB layer count (e.g., from 2 to 4–6 layers) and/or copper weight (`2 oz`), reduce the voltage drop $V_{in,\text{nom}} - V_{out}$ (on LDOs), add thermal vias/heatsinking, or switch from a linear LDO to a switching DC-DC converter.
- **Unicode font rendering in PDF for Chinese, Arabic, Persian, or Hebrew:**  
  The web edition uses the browser's native Unicode font stack; in the Python edition, ensure standard Unicode fonts (`Noto Sans`, `DejaVu Sans`, `Arial`, or `Segoe UI`) are installed on the system.

---

*Prepared for `VRXFILE-power-IC-calc v2.0.0`. Author: Rostislav Varzar (`vrxfile@mail.ru`, `vrxfile1987@gmail.com`).*
