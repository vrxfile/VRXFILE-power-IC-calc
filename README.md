# VRXFILE Power IC Calculator

A desktop GUI application written in Python for calculating external components, power losses, thermal parameters, PCB ground polygon areas, and typical application schematics for non-isolated DC-DC buck converters, isolated DC-DC modules, push-pull transformer drivers, and single/dual-channel LDO linear regulators.

> **Note:** This program was created with the assistance of **Google AI Studio (Neon 4)**.

## Key Features

* **Comprehensive External Component Sizing:**
  * **Feedback & Trim Networks:** Feedback resistor dividers ($R_{\text{LS}}$, $R_{\text{HS}}$, feedforward $C_{\text{FF}}$), isolated module TRIM/OS resistors (with optional RC snubber), and push-pull driver control resistors ($R_{\text{ILIM}}$, $R_{\text{DC}}$).
  * **Magnetics & Rectification:** Output inductance ($L_1$, peak/RMS/saturation currents), external Schottky diode specs, galvanic isolation specs, and push-pull transformer sizing (turns ratio $1:N$, minimum volt-second product $Vt_{\text{min}}$, and dual center-tap Schottky diodes).
  * **Capacitors, Timing & Soft-Start:** Input/output capacitors ($C_{\text{in}}$, $C_{\text{out}}$ with voltage ratings and dielectric recommendations), auxiliary bypass caps ($C_{\text{VCC}}$, $C_{\text{REG}}$, $C_{\text{BYP}}$, $C_{\text{REF}}$), EMI common-mode Y-capacitors, timing resistors ($R_T$ / $R_{\text{CLK}}$), and soft-start capacitors ($C_{\text{SS}}$).
* **Dual-Output LDO Support:** Dynamic Channel 2 (`VOUT2` / `Iout2`) controls, independent divider and output capacitor calculations, and per-channel power dissipation analysis for dual-output regulators.
* **Thermal & PCB Estimation:** Estimates converter efficiency, total/IC power dissipation, junction temperature ($T_j$), and recommended GND thermal polygon area based on PCB layer count (1 to 20 layers) and copper thickness (0.5 oz to 3 oz).
* **Interactive Performance Plots:** Real-time, color-coded Matplotlib graphs across 0% to 100% load:
  * Efficiency vs. Load
  * Input Current ($I_{\text{in}}$) vs. Load
  * Power Dissipation vs. Load
* **Typical Application Schematic Generator (`SCHEMATIC (PNG)`):** Renders topology-aware schematics (Async Buck, Sync Buck Module, Single/Dual Fixed & Adjustable LDO, Fixed/TRIM Isolated Module, and Isolated Push-Pull Driver) populated with calculated component values, with preview and export to high-resolution **PNG** or vector **SVG**.
* **3-Page PDF Report Export:** Generates a complete PDF report containing:
  1. Input parameters and full calculation results
  2. All three performance curves (0% - 100% load)
  3. Landscape typical application schematic with calculated values
* **Bilingual Interface:** Instant switching between **English** and **Russian** for the GUI, schematics, and exported reports.

## Supported ICs (27 Total)

### Non-Isolated DC-DC Buck Converters (9)

| Part Number | $V_{\text{in}}$ Range | $V_{\text{out}}$ Range | Max $I_{\text{out}}$ | Notes |
| ----- | ----- | ----- | ----- | ----- |
| **MPM3551CGQWE-AEC1** | 3.3 - 36 V | 0.8 - 34.2 V | 3.0 A | Sync Buck, integrated $1.0\,\mu\text{H}$ inductor, FCCM, 2.2 MHz FSS |
| **MPM3551GQWE-AEC1** | 3.3 - 36 V | 0.8 - 34.2 V | 3.0 A | Sync Buck, integrated $1.0\,\mu\text{H}$ inductor, AAM, 2.2 MHz FSS |
| **RPL-10-T** | 4.0 - 16 V | 0.6 - 5.5 V | 10.0 A | Sync Buck, integrated $1.0\,\mu\text{H}$ inductor, 800 kHz LGA |
| **RPX-1.5Q** | 4.0 - 36 V | 0.8 - 30.0 V | 1.5 A | Sync Buck, integrated $2.2\,\mu\text{H}$ inductor, 1.8 - 2.6 MHz |
| **RPX-4.0-R** | 3.8 - 36 V | 1.0 - 7.0 V | 4.0 A | Sync Buck, integrated $2.2\,\mu\text{H}$ inductor, adaptive 1 MHz |
| **TPS54561DPR** | 4.5 - 60 V | 0.8 - 58.8 V | 5.0 A | Async Buck, external inductor & Schottky diode, 100 - 2500 kHz |
| **TPSM33606S3QRDNRQ1** | 3.0 - 36 V | 1.0 - 7.0 V | 0.6 A | Automotive Sync Buck module, integrated $3.3\,\mu\text{H}$ inductor, 2.2 MHz, $C_{\text{VCC}}$ |
| **TPSM5601R5HEXTRDAR** | 4.2 - 60 V | 1.0 - 16.0 V | 1.5 A | Sync Buck module, integrated $15.0\,\mu\text{H}$ inductor, $-55^\circ\text{C}$ to $125^\circ\text{C}$, 1 MHz |
| **TPSM5601R5HRDAR** | 4.2 - 60 V | 1.0 - 16.0 V | 1.5 A | Sync Buck module, integrated $10.0\,\mu\text{H}$ inductor, 1 MHz HotRod QFN |

### Isolated DC-DC Modules & Push-Pull Drivers (10)

| Part Number | $V_{\text{in}}$ Range | $V_{\text{out}}$ Range | Max $I_{\text{out}}$ | Notes |
| ----- | ----- | ----- | ----- | ----- |
| **51028500-S** | 21.0 - 38.0 V | 4.0 - 5.0 V (OS trim) | 10.0 A | Isolated 200 VDC, 50 W space-grade module, 433 kHz, ext. $C_{\text{SS}}$ |
| **MGDS-10-J-C** | 16.0 - 40.0 V | Fixed 5.0 V | 2.0 A | Isolated 1500 VDC, 10 W module, 480 kHz, EMI Y-cap |
| **RSDW08F-03** | 9.0 - 36.0 V | Fixed 3.3 V | 2.0 A | Isolated 1500 VDC, 8 W railway SMD module, 100 kHz |
| **RSK-2412SRUW/H3/ADJ** | 4.5 - 36.0 V | 3.3 - 17.0 V (TRIM) | 0.17 A | Isolated 3000 VDC, 2 W 8:1 SIP8 module, 250 kHz |
| **SN6507DGQR** | 3.0 - 36.0 V | 3.3 - 30.0 V | 0.5 A | Isolated push-pull transformer driver (ext. $T_1$), 100 kHz - 2 MHz |
| **VDMC25B05** | 9.0 - 40.0 V | 4.0 - 5.5 V (TRIM) | 5.0 A | Isolated 2000 VDC, 25 W 1/32 Brick module, 500 kHz |
| **VDN5V05** | 18.0 - 40.0 V | Fixed 5.0 V | 1.0 A | Isolated 1500 VDC, 5 W SIP-8 module, 600 kHz |
| **VDN5V09** | 18.0 - 40.0 V | Fixed 9.0 V | 0.56 A | Isolated 1500 VDC, 5 W SIP-8 module, 600 kHz |
| **VDR250V09** | 17.0 - 36.0 V | Fixed 9.0 V | 27.7 A | Isolated 750 VDC, 250 W copper-flange module, 400 kHz, EMI Y-cap |
| **VDV50-1E12** | 9.0 - 70.0 V | 11.4 - 12.6 V (TRIM) | 4.16 A | Isolated 500 VAC, 50 W module, 300 kHz, EMI Y-cap |

### LDO Linear Regulators (8)

| Part Number | $V_{\text{in}}$ Range | $V_{\text{out}}$ Range | Max $I_{\text{out}}$ | Notes |
| ----- | ----- | ----- | ----- | ----- |
| **ADM7150ACPZ-3.3** | 4.5 - 16.0 V | Fixed 3.3 V | 0.8 A | Ultra-low-noise RF LDO, $V_{\text{do}} = 0.60\text{ V}$, LFCSP-8, aux bypass caps |
| **ADM7172ACPZ-3.3-R7** | 2.3 - 6.5 V | Fixed 3.3 V | 2.0 A | Ultra-low-noise LDO, $V_{\text{do}} = 172\text{ mV}$, external soft-start, LFCSP-8 |
| **BD33HC5VEFJ-ME2** | 4.5 - 8.0 V | Fixed 3.3 V | 1.5 A | Automotive LDO, $V_{\text{do}} = 0.60\text{ V}$, HTSOP-J8 |
| **HX1118D-5033RG** | 6.5 - 12.0 V | Fixed 5.0 V / 3.3 V | 1.0 A / 1.0 A | Dual fixed LDO, $V_{\text{do}} = 1.30\text{ V}$, ESOP-8 |
| **LT3030HUFD** | 1.8 - 20.0 V | 1.22 - 19.5 V (Dual) | 0.75 A / 0.25 A | Dual adjustable low-noise LDO, $V_{\text{do}} = 300\text{ mV}$, QFN-28 |
| **NCV8187AMLE330TCG** | 1.5 - 5.5 V | Fixed 3.3 V | 1.0 A | Ultra-low-dropout automotive LDO with PG pin, $V_{\text{do}} = 135\text{ mV}$, WDFNW8 |
| **TLE4473GV53AUMA2** | 4.5 - 42.0 V | Fixed 3.3 V / 5.0 V | 0.30 A / 0.18 A | Dual fixed automotive LDO, $V_{\text{do}} = 500\text{ mV}$, DSO-12 |
| **TPS70936QDBVRQ1** | 2.7 - 30.0 V | Fixed 3.6 V | 0.15 A | Ultra-low-$I_q$ ($1.4\,\mu\text{A}$) automotive LDO, $V_{\text{do}} = 0.93\text{ V}$, SOT-23-5 |

## Requirements

* **Python 3.8+** (standard library modules: `tkinter`, `math`, `datetime`)
* **Primary third-party packages:**
  * `matplotlib >= 3.8.0`
  * `numpy >= 1.26.0`
  * `pillow >= 10.0.0`
* Full pinned dependency list (including `contourpy`, `cycler`, `fonttools`, `kiwisolver`, `packaging`, `pyparsing`, and `python-dateutil`) is provided in `requirements.txt`.

## Installation & Usage

1. Clone the repository:

   ```bash
   git clone https://github.com/<your-username>/<your-repo-name>.git
   cd <your-repo-name>
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:

   ```bash
   python VRXFILE-power-IC-calc.py
   ```

4. Select a power IC, adjust operating and PCB parameters using the sliders or text fields, and click **CALCULATE** to update results and performance plots. Use **SCHEMATIC (PNG)** to preview or export the typical application circuit (PNG/SVG), or **PDF REPORT** to save a 3-page report.

## Author & Version

* **Author:** Rostislav Varzar
* **Contact:** vrxfile@mail.ru, vrxfile1987@gmail.com
* **Version:** 2.0.0
* **AI Assistance:** Created using **Google AI Studio (Neon 4)**