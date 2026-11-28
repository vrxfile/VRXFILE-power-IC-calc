# VRXFILE Power IC Calculator

A desktop GUI application written in Python for calculating external components, power losses, thermal parameters, and PCB ground polygon areas for DC-DC buck converters and LDO linear regulators.

> **Note:** This program was created with the assistance of **Google AI Studio (Neon 4)**.

## Key Features

- **External Component Sizing:** Automatically calculates feedback resistor dividers ($R_{\text{LS}}$, $R_{\text{HS}}$, and feedforward $C_{\text{FF}}$ where required), output inductance ($L_1$, peak/RMS/saturation currents), input and output capacitors ($C_{\text{in}}$, $C_{\text{out}}$ with voltage ratings and dielectric recommendations), Schottky diode specs (for asynchronous converters), timing resistor ($R_T$), and soft-start capacitor ($C_{\text{SS}}$).
- **Thermal & PCB Estimation:** Estimates efficiency, total/IC power dissipation, junction temperature ($T_j$), and recommended GND copper polygon area based on PCB layer count (1 to 20 layers) and copper thickness (0.5 oz to 3 oz).
- **Interactive Performance Plots:** Real-time Matplotlib graphs across 0% to 100% load:
  - Efficiency vs. Load
  - Input Current ($I_{\text{in}}$) vs. Load
  - Power Dissipation vs. Load
- **PDF Report Export:** Generates a 2-page PDF report containing input parameters, full calculation results, and all three performance curves.
- **Bilingual Interface:** Instant switching between **English** and **Russian** UI/reports.

## Supported ICs

### DC-DC Converters (Buck)

| Part Number | $V_{\text{in}}$ Range | $V_{\text{out}}$ Range | Max $I_{\text{out}}$ | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **TPS54561DPR** | 4.5 - 60 V | 0.8 - 58.8 V | 5.0 A | Async Buck, external inductor & Schottky diode, 100 - 2500 kHz |
| **MPM3551GQWE-AEC1** | 3.3 - 36 V | 0.8 - 34.2 V | 3.0 A | Sync Buck, integrated $1.0\,\mu\text{H}$ inductor, AAM, 2.2 MHz FSS |
| **MPM3551CGQWE-AEC1** | 3.3 - 36 V | 0.8 - 34.2 V | 3.0 A | Sync Buck, integrated $1.0\,\mu\text{H}$ inductor, FCCM, 2.2 MHz FSS |
| **RPX-1.5Q** | 4.0 - 36 V | 0.8 - 30.0 V | 1.5 A | Sync Buck, integrated $2.2\,\mu\text{H}$ inductor, 1.8 - 2.6 MHz |
| **RPX-4.0-R** | 3.8 - 36 V | 1.0 - 7.0 V | 4.0 A | Sync Buck, integrated $2.2\,\mu\text{H}$ inductor, adaptive 1 MHz |
| **RPL-10-T** | 4.0 - 16 V | 0.6 - 5.5 V | 10.0 A | Sync Buck, integrated $1.0\,\mu\text{H}$ inductor, 800 kHz LGA |
| **TPSM5601R5HRDAR** | 4.2 - 60 V | 1.0 - 16.0 V | 1.5 A | Sync Buck, integrated $10.0\,\mu\text{H}$ inductor, 1 MHz HotRod QFN |

### LDO Linear Regulators

| Part Number | $V_{\text{in}}$ Range | $V_{\text{out}}$ Range | Max $I_{\text{out}}$ | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **ADM7172ACPZ-3.3-R7** | 2.3 - 6.5 V | Fixed 3.3 V | 2.0 A | Ultra-low-noise LDO, $V_{\text{do}} = 172\text{ mV}$, external soft-start |
| **BD33HC5VEFJ-ME2** | 4.5 - 8.0 V | Fixed 3.3 V | 1.5 A | Automotive LDO, $V_{\text{do}} = 0.60\text{ V}$, HTSOP-J8 |
| **LT3030HUFD** | 1.8 - 20 V | 1.22 - 19.5 V | 0.75 A | Dual adjustable low-noise LDO (750/250 mA), $V_{\text{do}} = 300\text{ mV}$ |
| **TLE4473GV53AUMA2** | 4.5 - 42 V | Fixed 3.3 V | 0.30 A | Dual fixed 3.3 V (300 mA) / 5 V (180 mA) automotive LDO |

## Requirements

- Python 3.8+ (with `tkinter` included)
- `matplotlib >= 3.8.0`
- `numpy >= 1.26.0`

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

4. Select a power IC, adjust operating and PCB parameters using the sliders or text fields, click **CALCULATE** to update results and plots, and optionally click **PDF REPORT** to save a full report.

## Author & Version

- **Author:** Rostislav Varzar
- **Contact:** vrxfile@mail.ru, vrxfile1987@gmail.com
- **Version:** 2.0.0
- **AI Assistance:** Created using **Google AI Studio (Neon 4)**