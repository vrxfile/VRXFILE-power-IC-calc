# Program: VRXFILE-power-IC-calc.py — DC-DC Converter External Components Calculator
# Author: Rostislav Varzar
# Email: vrxfile@mail.ru, vrxfile1987@gmail.com
# Version: 2.0.0

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import math
import textwrap
from datetime import datetime
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
import matplotlib.patches as patches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.backends.backend_pdf import PdfPages

class TPS54561CalculatorApp:
    """Tkinter desktop application for sizing external components of DC-DC and LDO power ICs."""

    def __init__(self, root):
        """Initialize application state, IC profiles, translations, window geometry, and widgets."""
        self.root = root
        self.author_name = "Rostislav Varzar"
        self.author_emails = "vrxfile@mail.ru, vrxfile1987@gmail.com"
        self.app_version = "2.0.0"
        self.lang = "en"
        self.theme = "dark"
        self.is_cleared = False
        self.last_output_lines = []
        self.last_plot_data = None
        self.last_schematic_data = None
        self.ic_profiles = self.build_ic_profiles()
        self.ic_datasheet_meta = self.build_ic_datasheet_meta()
        self.translations = self.build_translations()

        self.root.title(self.translations[self.lang]["window_title"].format(ic="TPS54561DPR (DC-DC)"))
        self.root.geometry("1260x920+10+10")
        # 1. Standard Windows window, disable maximize and resizing
        self.root.resizable(False, False)

        # Initialize active theme palette (defaults to dark theme)
        palette = self.get_theme_palette(self.theme)
        self.bg_color = palette["bg"]
        self.fg_color = palette["fg"]
        self.blue_color = palette["blue"]
        self.blue_active = palette["blue_active"]
        self.entry_bg = palette["entry_bg"]
        self.root.configure(bg=self.bg_color)

        self.setup_styles()
        self.create_variables()
        self.create_widgets()
        self.calculate()

    def get_theme_palette(self, theme_name=None):
        """Return the color palette dictionary for the requested dark or light UI theme."""
        mode = self.theme if theme_name is None else theme_name
        if mode == "light":
            return {
                "bg": "#F1F5F9",
                "fg": "#0F172A",
                "blue": "#0055FF",
                "blue_active": "#0033AA",
                "entry_bg": "#FFFFFF",
                "disabled_bg": "#E2E8F0",
                "disabled_fg": "#64748B",
                "trough_bg": "#CBD5E1",
                "btn_secondary_bg": "#CBD5E1",
                "btn_secondary_fg": "#0F172A",
                "btn_secondary_active": "#94A3B8",
                "specs_header_bg": "#E2E8F0",
                "specs_header_fg": "#0F172A",
                "tree_bg": "#FFFFFF",
                "tree_fg": "#0F172A",
                "tree_head_bg": "#E2E8F0",
                "tree_head_fg": "#0055FF",
                "tree_even_bg": "#FFFFFF",
                "tree_odd_bg": "#F8FAFC",
            }
        return {
            "bg": "#000000",
            "fg": "#FFFFFF",
            "blue": "#0055FF",
            "blue_active": "#0033AA",
            "entry_bg": "#111122",
            "disabled_bg": "#1A1A2E",
            "disabled_fg": "#94A3B8",
            "trough_bg": "#111122",
            "btn_secondary_bg": "#222233",
            "btn_secondary_fg": "#FFFFFF",
            "btn_secondary_active": "#333355",
            "specs_header_bg": "#0B1120",
            "specs_header_fg": "#FFFFFF",
            "tree_bg": "#0E1320",
            "tree_fg": "#FFFFFF",
            "tree_head_bg": "#131C31",
            "tree_head_fg": "#38BDF8",
            "tree_even_bg": "#0B101C",
            "tree_odd_bg": "#111827",
        }

    def build_ic_profiles(self):
        """Return datasheet parameter profiles for all 32 supported DC-DC and LDO power ICs."""
        return {
            "TPS54561DPR": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 4.5,
                "vin_max_lim": 60.0,
                "vout_min_lim": 0.8,
                "vout_max_lim": 58.8,
                "iout_min_lim": 0.1,
                "iout_max_lim": 5.0,
                "fsw_min_lim": 100.0,
                "fsw_max_lim": 2500.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 50.0,
                "def_vin_min": 7.0,
                "def_vin_nom": 12.0,
                "def_vin_max": 60.0,
                "def_vout": 5.0,
                "def_iout": 5.0,
                "def_fsw": 400.0,
                "def_tss": 3.5,
                "vref": 0.8,
                "r_ls": 10.2,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": False,
                "internal_ss": False,
                "rds_on": 0.087,
                "rds_ls": 0.0,
                "q_g": 3e-9,
                "i_q": 152e-6,
                "r_dcr": 0.015,
                "t_rise_slope": 0.16,
                "t_rise_base": 3.0,
                "cin_min_floor": 4.7,
                "cout_min_floor": 0.0,
                "i_sat_floor": 7.5,
                "base_area_ref": 661.0,
                "pd_ref": 1.1,
                "r_theta_base": 35.1,
                "cff_vout_thresh": 0.0,
                "mode_note_en": "External inductor & Schottky diode (Async Buck)",
                "mode_note_ru": "Внешний дроссель и диод Шоттки (Асинхр. Buck)"
            },
            "MPM3551GQWE-AEC1": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 3.3,
                "vin_max_lim": 36.0,
                "vout_min_lim": 0.8,
                "vout_max_lim": 34.2,
                "iout_min_lim": 0.1,
                "iout_max_lim": 3.0,
                "fsw_min_lim": 2200.0,
                "fsw_max_lim": 2200.0,
                "tss_min_lim": 1.5,
                "tss_max_lim": 1.5,
                "def_vin_min": 6.0,
                "def_vin_nom": 12.0,
                "def_vin_max": 36.0,
                "def_vout": 5.0,
                "def_iout": 3.0,
                "def_fsw": 2200.0,
                "def_tss": 1.5,
                "vref": 0.8,
                "r_ls": 10.0,
                "has_integrated_inductor": True,
                "l_int_uh": 1.0,
                "is_synchronous": True,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.070,
                "rds_ls": 0.050,
                "q_g": 2.0e-9,
                "i_q": 20e-6,
                "r_dcr": 0.030,
                "t_rise_slope": 0.05,
                "t_rise_base": 1.5,
                "cin_min_floor": 10.0,
                "cout_min_floor": 22.0,
                "i_sat_floor": 4.5,
                "base_area_ref": 500.0,
                "pd_ref": 1.0,
                "r_theta_base": 34.8,
                "cff_vout_thresh": 0.0,
                "mode_note_en": "Integrated 1.0 uH inductor, Sync Buck, AAM, 2.2 MHz FSS",
                "mode_note_ru": "Встроенный дроссель 1.0 мкГн, Синхр. Buck, AAM, 2.2 МГц FSS"
            },
            "MPM3551CGQWE-AEC1": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 3.3,
                "vin_max_lim": 36.0,
                "vout_min_lim": 0.8,
                "vout_max_lim": 34.2,
                "iout_min_lim": 0.1,
                "iout_max_lim": 3.0,
                "fsw_min_lim": 2200.0,
                "fsw_max_lim": 2200.0,
                "tss_min_lim": 1.5,
                "tss_max_lim": 1.5,
                "def_vin_min": 6.0,
                "def_vin_nom": 12.0,
                "def_vin_max": 36.0,
                "def_vout": 5.0,
                "def_iout": 3.0,
                "def_fsw": 2200.0,
                "def_tss": 1.5,
                "vref": 0.8,
                "r_ls": 10.0,
                "has_integrated_inductor": True,
                "l_int_uh": 1.0,
                "is_synchronous": True,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.070,
                "rds_ls": 0.050,
                "q_g": 2.0e-9,
                "i_q": 600e-6,
                "r_dcr": 0.030,
                "t_rise_slope": 0.05,
                "t_rise_base": 1.5,
                "cin_min_floor": 10.0,
                "cout_min_floor": 22.0,
                "i_sat_floor": 4.5,
                "base_area_ref": 500.0,
                "pd_ref": 1.0,
                "r_theta_base": 34.8,
                "cff_vout_thresh": 0.0,
                "mode_note_en": "Integrated 1.0 uH inductor, Sync Buck, FCCM, 2.2 MHz FSS",
                "mode_note_ru": "Встроенный дроссель 1.0 мкГн, Синхр. Buck, FCCM, 2.2 МГц FSS"
            },
            "RPX-1.5Q": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 4.0,
                "vin_max_lim": 36.0,
                "vout_min_lim": 0.8,
                "vout_max_lim": 30.0,
                "iout_min_lim": 0.1,
                "iout_max_lim": 1.5,
                "fsw_min_lim": 2200.0,
                "fsw_max_lim": 2200.0,
                "tss_min_lim": 1.0,
                "tss_max_lim": 1.0,
                "def_vin_min": 6.0,
                "def_vin_nom": 12.0,
                "def_vin_max": 36.0,
                "def_vout": 5.0,
                "def_iout": 1.5,
                "def_fsw": 2200.0,
                "def_tss": 1.0,
                "vref": 0.807,
                "r_ls": 10.0,
                "has_integrated_inductor": True,
                "l_int_uh": 2.2,
                "is_synchronous": True,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.140,
                "rds_ls": 0.090,
                "q_g": 1.5e-9,
                "i_q": 600e-6,
                "r_dcr": 0.065,
                "t_rise_slope": 0.06,
                "t_rise_base": 1.5,
                "cin_min_floor": 10.0,
                "cout_min_floor": 10.0,
                "i_sat_floor": 2.2,
                "base_area_ref": 400.0,
                "pd_ref": 0.8,
                "r_theta_base": 46.0,
                "cff_vout_thresh": 2.0,
                "mode_note_en": "Integrated 2.2 uH inductor, Sync Buck, 1.8-2.6 MHz",
                "mode_note_ru": "Встроенный дроссель 2.2 мкГн, Синхр. Buck, 1.8-2.6 МГц"
            },
            "RPX-4.0-R": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 3.8,
                "vin_max_lim": 36.0,
                "vout_min_lim": 1.0,
                "vout_max_lim": 7.0,
                "iout_min_lim": 0.1,
                "iout_max_lim": 4.0,
                "fsw_min_lim": 1000.0,
                "fsw_max_lim": 1000.0,
                "tss_min_lim": 2.0,
                "tss_max_lim": 2.0,
                "def_vin_min": 6.0,
                "def_vin_nom": 12.0,
                "def_vin_max": 36.0,
                "def_vout": 5.0,
                "def_iout": 4.0,
                "def_fsw": 1000.0,
                "def_tss": 2.0,
                "vref": 1.0,
                "r_ls": 10.0,
                "has_integrated_inductor": True,
                "l_int_uh": 2.2,
                "is_synchronous": True,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.075,
                "rds_ls": 0.045,
                "q_g": 3.0e-9,
                "i_q": 250e-6,
                "r_dcr": 0.045,
                "t_rise_slope": 0.10,
                "t_rise_base": 2.5,
                "cin_min_floor": 20.0,
                "cout_min_floor": 35.0,
                "i_sat_floor": 5.5,
                "base_area_ref": 600.0,
                "pd_ref": 1.5,
                "r_theta_base": 28.0,
                "cff_vout_thresh": 0.0,
                "mode_note_en": "Integrated 2.2 uH inductor, Sync Buck, adaptive ~1 MHz",
                "mode_note_ru": "Встроенный дроссель 2.2 мкГн, Синхр. Buck, адапт. ~1 МГц"
            },
            "RPL-10-T": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 4.0,
                "vin_max_lim": 16.0,
                "vout_min_lim": 0.6,
                "vout_max_lim": 5.5,
                "iout_min_lim": 0.1,
                "iout_max_lim": 10.0,
                "fsw_min_lim": 800.0,
                "fsw_max_lim": 800.0,
                "tss_min_lim": 2.0,
                "tss_max_lim": 2.0,
                "def_vin_min": 5.0,
                "def_vin_nom": 12.0,
                "def_vin_max": 16.0,
                "def_vout": 3.3,
                "def_iout": 10.0,
                "def_fsw": 800.0,
                "def_tss": 2.0,
                "vref": 0.6,
                "r_ls": 10.0,
                "has_integrated_inductor": True,
                "l_int_uh": 1.0,
                "is_synchronous": True,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.015,
                "rds_ls": 0.008,
                "q_g": 6.0e-9,
                "i_q": 800e-6,
                "r_dcr": 0.010,
                "t_rise_slope": 0.05,
                "t_rise_base": 1.5,
                "cin_min_floor": 44.0,
                "cout_min_floor": 100.0,
                "i_sat_floor": 13.0,
                "base_area_ref": 800.0,
                "pd_ref": 2.0,
                "r_theta_base": 18.5,
                "cff_vout_thresh": 0.0,
                "mode_note_en": "Integrated 1.0 uH inductor, Sync Buck, 10 A LGA, 800 kHz",
                "mode_note_ru": "Встроенный дроссель 1.0 мкГн, Синхр. Buck, 10 А LGA, 800 кГц"
            },
            "TPSM5601R5HRDAR": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 4.2,
                "vin_max_lim": 60.0,
                "vout_min_lim": 1.0,
                "vout_max_lim": 16.0,
                "iout_min_lim": 0.1,
                "iout_max_lim": 1.5,
                "fsw_min_lim": 1000.0,
                "fsw_max_lim": 1000.0,
                "tss_min_lim": 4.5,
                "tss_max_lim": 4.5,
                "def_vin_min": 7.0,
                "def_vin_nom": 24.0,
                "def_vin_max": 60.0,
                "def_vout": 5.0,
                "def_iout": 1.5,
                "def_fsw": 1000.0,
                "def_tss": 4.5,
                "vref": 1.0,
                "r_ls": 10.0,
                "has_integrated_inductor": True,
                "l_int_uh": 10.0,
                "is_synchronous": True,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.260,
                "rds_ls": 0.150,
                "q_g": 2.0e-9,
                "i_q": 26e-6,
                "r_dcr": 0.180,
                "t_rise_slope": 0.14,
                "t_rise_base": 2.5,
                "cin_min_floor": 4.7,
                "cout_min_floor": 22.0,
                "i_sat_floor": 2.5,
                "base_area_ref": 450.0,
                "pd_ref": 1.0,
                "r_theta_base": 31.0,
                "cff_vout_thresh": 0.0,
                "mode_note_en": "Integrated 10.0 uH inductor, Sync Buck, HotRod QFN, 1 MHz",
                "mode_note_ru": "Встроенный дроссель 10.0 мкГн, Синхр. Buck, HotRod QFN, 1 МГц"
            },
            "TPSM5601R5HEXTRDAR": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 4.2,
                "vin_max_lim": 60.0,
                "vout_min_lim": 1.0,
                "vout_max_lim": 16.0,
                "iout_min_lim": 0.1,
                "iout_max_lim": 1.5,
                "fsw_min_lim": 1000.0,
                "fsw_max_lim": 1000.0,
                "tss_min_lim": 4.5,
                "tss_max_lim": 4.5,
                "def_vin_min": 7.0,
                "def_vin_nom": 24.0,
                "def_vin_max": 60.0,
                "def_vout": 5.0,
                "def_iout": 1.5,
                "def_fsw": 1000.0,
                "def_tss": 4.5,
                "vref": 1.0,
                "r_ls": 10.0,
                "has_integrated_inductor": True,
                "l_int_uh": 15.0,
                "is_synchronous": True,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.250,
                "rds_ls": 0.145,
                "q_g": 2.0e-9,
                "i_q": 26e-6,
                "r_dcr": 0.160,
                "t_rise_slope": 0.22,
                "t_rise_base": 3.0,
                "cin_min_floor": 9.4,
                "cout_min_floor": 47.0,
                "i_sat_floor": 2.5,
                "base_area_ref": 450.0,
                "pd_ref": 1.0,
                "r_theta_base": 36.3,
                "cff_vout_thresh": 0.0,
                "mode_note_en": "Integrated 15.0 uH inductor, Sync Buck, -55 to 125C, 1 MHz",
                "mode_note_ru": "Встроенный дроссель 15.0 мкГн, Синхр. Buck, -55..125°C, 1 МГц"
            },
            "51028500-S": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 21.0,
                "vin_max_lim": 38.0,
                "vout_min_lim": 4.0,
                "vout_max_lim": 5.0,
                "iout_min_lim": 0.1,
                "iout_max_lim": 10.0,
                "fsw_min_lim": 433.0,
                "fsw_max_lim": 433.0,
                "tss_min_lim": 2.1,
                "tss_max_lim": 50.0,
                "def_vin_min": 21.0,
                "def_vin_nom": 28.0,
                "def_vin_max": 38.0,
                "def_vout": 5.0,
                "def_iout": 10.0,
                "def_fsw": 433.0,
                "def_tss": 2.5,
                "vref": 5.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": False,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.042,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 22.0,
                "cout_min_floor": 2000.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 900.0,
                "pd_ref": 3.7,
                "r_theta_base": 8.0,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 200,
                "trim_mode": "frontgrade",
                "ss_mode": "frontgrade",
                "vout_nom": 5.0,
                "iso_k_lin": 0.026,
                "iso_r_eq": 0.0125,
                "cin_iso_note": "11 uF int. + ext. bulk / EMI",
                "cout_iso_note": "2 mF typ. (0-4 mF max) low-ESR",
                "iso_ctrl_active_low": True,
                "iso_pins": {"vin_pos": "+VIN", "vin_neg": "-VIN", "ctrl": "EN", "vout_pos": "VOUT+", "vout_neg": "VOUT-"},
                "mode_note_en": "Isolated 200 VDC, 50 W space-grade module, OS 4.0-5.0 V, ext. C_SS",
                "mode_note_ru": "Изолир. 200 В DC, 50 Вт косм. модуль, OS 4.0-5.0 В, внешн. C_SS"
            },
            "RSDW08F-03": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": True,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 9.0,
                "vin_max_lim": 36.0,
                "vout_min_lim": 3.3,
                "vout_max_lim": 3.3,
                "iout_min_lim": 0.05,
                "iout_max_lim": 2.0,
                "fsw_min_lim": 100.0,
                "fsw_max_lim": 100.0,
                "tss_min_lim": 5.0,
                "tss_max_lim": 5.0,
                "def_vin_min": 9.0,
                "def_vin_nom": 24.0,
                "def_vin_max": 36.0,
                "def_vout": 3.3,
                "def_iout": 2.0,
                "def_fsw": 100.0,
                "def_tss": 5.0,
                "vref": 3.3,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.010,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 20.0,
                "cout_min_floor": 47.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 350.0,
                "pd_ref": 1.66,
                "r_theta_base": 24.0,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 1500,
                "iso_k_lin": 0.12,
                "iso_r_eq": 0.156,
                "cin_iso_note": "2 x 10 uF/50V MLCC (+3.3 uH EMI)",
                "cout_iso_note": "47 uF || 0.1 uF (2000 uF max)",
                "iso_pins": {"vin_pos": "+Vin", "vin_neg": "-Vin", "ctrl": "R.C.", "vout_pos": "+Vout", "vout_neg": "-Vout"},
                "mode_note_en": "Isolated 1500 VDC, 8 W railway fixed 3.3 V SMD module, 100 kHz",
                "mode_note_ru": "Изолир. 1500 В DC, 8 Вт ж/д фиксир. 3.3 В SMD модуль, 100 кГц"
            },
            "SN6507DGQR": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 3.0,
                "vin_max_lim": 36.0,
                "vout_min_lim": 3.3,
                "vout_max_lim": 30.0,
                "iout_min_lim": 0.05,
                "iout_max_lim": 0.5,
                "fsw_min_lim": 100.0,
                "fsw_max_lim": 2000.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 20.0,
                "def_vin_min": 18.0,
                "def_vin_nom": 24.0,
                "def_vin_max": 30.0,
                "def_vout": 15.0,
                "def_iout": 0.2,
                "def_fsw": 1000.0,
                "def_tss": 2.0,
                "vref": 0.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": False,
                "internal_ss": False,
                "rds_on": 0.45,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.002,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 10.0,
                "cout_min_floor": 1.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 420.0,
                "pd_ref": 0.8,
                "r_theta_base": 48.2,
                "cff_vout_thresh": 0.0,
                "is_push_pull_driver": True,
                "ss_mode": "sn6507",
                "cin_iso_note": "10 uF || 0.1 uF MLCC",
                "cout_iso_note": "1-10 uF MLCC (< 10 x C_SS)",
                "mode_note_en": "36 V / 0.5 A isolated push-pull transformer driver, 100 kHz-2 MHz",
                "mode_note_ru": "36 В / 0.5 А изолир. двухтактный драйвер трансформатора, 0.1-2 МГц"
            },
            "MGDS-10-J-C": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": True,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 16.0,
                "vin_max_lim": 40.0,
                "vout_min_lim": 5.0,
                "vout_max_lim": 5.0,
                "iout_min_lim": 0.1,
                "iout_max_lim": 2.0,
                "fsw_min_lim": 480.0,
                "fsw_max_lim": 480.0,
                "tss_min_lim": 30.0,
                "tss_max_lim": 30.0,
                "def_vin_min": 16.0,
                "def_vin_nom": 28.0,
                "def_vin_max": 40.0,
                "def_vout": 5.0,
                "def_iout": 2.0,
                "def_fsw": 480.0,
                "def_tss": 30.0,
                "vref": 5.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.020,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 10.0,
                "cout_min_floor": 22.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 400.0,
                "pd_ref": 2.0,
                "r_theta_base": 12.0,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 1500,
                "iso_k_lin": 0.09,
                "iso_r_eq": 0.145,
                "y_cap_nf": 10.0,
                "cin_iso_note": "internal LC EMI filter",
                "cout_iso_note": "mandatory tantalum/electrolytic",
                "iso_pins": {"vin_pos": "+Vi", "vin_neg": "-Gi", "ctrl": "Gate", "vout_pos": "Vo", "vout_neg": "Go"},
                "mode_note_en": "Isolated 1500 VDC, 10 W fixed 5 V module, 480 kHz",
                "mode_note_ru": "Изолир. 1500 В DC, 10 Вт фиксир. 5 В модуль, 480 кГц"
            },
            "RSK-2412SRUW/H3/ADJ": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 4.5,
                "vin_max_lim": 36.0,
                "vout_min_lim": 3.3,
                "vout_max_lim": 17.0,
                "iout_min_lim": 0.01,
                "iout_max_lim": 0.17,
                "fsw_min_lim": 250.0,
                "fsw_max_lim": 250.0,
                "tss_min_lim": 10.0,
                "tss_max_lim": 10.0,
                "def_vin_min": 4.5,
                "def_vin_nom": 24.0,
                "def_vin_max": 36.0,
                "def_vout": 12.0,
                "def_iout": 0.17,
                "def_fsw": 250.0,
                "def_tss": 10.0,
                "vref": 0.596,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.0025,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 10.0,
                "cout_min_floor": 10.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 300.0,
                "pd_ref": 0.6,
                "r_theta_base": 36.0,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 3000,
                "trim_mode": "rsk",
                "vout_nom": 12.0,
                "trim_r1_kohm": 200.0,
                "trim_r2_kohm": 10.5,
                "iso_k_lin": 0.21,
                "iso_r_eq": 3.0,
                "cin_iso_note": "low-ESR MLCC",
                "cout_iso_note": "10 uF || 0.1 uF MLCC",
                "iso_pins": {"vin_pos": "+Vin", "vin_neg": "-Vin", "ctrl": "CTRL", "vout_pos": "+Vout", "vout_neg": "-Vout"},
                "mode_note_en": "Isolated 3000 VDC, 2 W 8:1 SIP8 module, TRIM 3.3-17 V",
                "mode_note_ru": "Изолир. 3000 В DC, 2 Вт 8:1 SIP8 модуль, TRIM 3.3-17 В"
            },
            "VDMC25B05": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 9.0,
                "vin_max_lim": 40.0,
                "vout_min_lim": 4.0,
                "vout_max_lim": 5.5,
                "iout_min_lim": 0.1,
                "iout_max_lim": 5.0,
                "fsw_min_lim": 500.0,
                "fsw_max_lim": 500.0,
                "tss_min_lim": 30.0,
                "tss_max_lim": 30.0,
                "def_vin_min": 9.0,
                "def_vin_nom": 28.0,
                "def_vin_max": 40.0,
                "def_vout": 5.0,
                "def_iout": 5.0,
                "def_fsw": 500.0,
                "def_tss": 30.0,
                "vref": 5.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.022,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 51.7,
                "cout_min_floor": 110.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 700.0,
                "pd_ref": 3.0,
                "r_theta_base": 14.0,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 2000,
                "trim_mode": "vdmc",
                "vout_nom": 5.0,
                "trim_k1": 3.83,
                "trim_k2": 4.6,
                "trim_k3": 7.87,
                "iso_k_lin": 0.085,
                "iso_r_eq": 0.052,
                "cin_iso_note": "47 uF tant. || 4.7 uF MLCC",
                "cout_iso_note": "100 uF poly. || 10 uF MLCC",
                "iso_pins": {"vin_pos": "+IN", "vin_neg": "-IN", "ctrl": "ON/OFF", "vout_pos": "+OUT", "vout_neg": "-OUT"},
                "mode_note_en": "Isolated 2000 VDC, 25 W 1/32 Brick module, TRIM 4.0-5.5 V",
                "mode_note_ru": "Изолир. 2000 В DC, 25 Вт 1/32 Brick модуль, TRIM 4.0-5.5 В"
            },
            "VDN5V05": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": True,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 18.0,
                "vin_max_lim": 40.0,
                "vout_min_lim": 5.0,
                "vout_max_lim": 5.0,
                "iout_min_lim": 0.05,
                "iout_max_lim": 1.0,
                "fsw_min_lim": 600.0,
                "fsw_max_lim": 600.0,
                "tss_min_lim": 100.0,
                "tss_max_lim": 100.0,
                "def_vin_min": 18.0,
                "def_vin_nom": 24.0,
                "def_vin_max": 40.0,
                "def_vout": 5.0,
                "def_iout": 1.0,
                "def_fsw": 600.0,
                "def_tss": 100.0,
                "vref": 5.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.010,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 14.7,
                "cout_min_floor": 14.7,
                "i_sat_floor": 0.0,
                "base_area_ref": 420.0,
                "pd_ref": 1.1,
                "r_theta_base": 42.0,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 1500,
                "iso_k_lin": 0.13,
                "iso_r_eq": 0.21,
                "cin_iso_note": "10 uF tant. || 4.7 uF MLCC",
                "cout_iso_note": "10 uF tant. || 4.7 uF MLCC",
                "iso_pins": {"vin_pos": "+IN", "vin_neg": "-IN", "ctrl": "ON/OFF", "vout_pos": "+OUT", "vout_neg": "-OUT"},
                "mode_note_en": "Isolated 1500 VDC, 5 W fixed 5 V SIP-8 module, 600 kHz",
                "mode_note_ru": "Изолир. 1500 В DC, 5 Вт фиксир. 5 В SIP-8 модуль, 600 кГц"
            },
            "TPSM33606S3QRDNRQ1": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 3.0,
                "vin_max_lim": 36.0,
                "vout_min_lim": 1.0,
                "vout_max_lim": 7.0,
                "iout_min_lim": 0.05,
                "iout_max_lim": 0.6,
                "fsw_min_lim": 2200.0,
                "fsw_max_lim": 2200.0,
                "tss_min_lim": 3.5,
                "tss_max_lim": 3.5,
                "def_vin_min": 4.5,
                "def_vin_nom": 12.0,
                "def_vin_max": 36.0,
                "def_vout": 3.3,
                "def_iout": 0.6,
                "def_fsw": 2200.0,
                "def_tss": 3.5,
                "vref": 1.0,
                "r_ls": 10.0,
                "has_integrated_inductor": True,
                "l_int_uh": 3.3,
                "is_synchronous": True,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.132,
                "rds_ls": 0.075,
                "q_g": 1.2e-9,
                "i_q": 1.2e-6,
                "r_dcr": 0.08,
                "t_rise_slope": 0.05,
                "t_rise_base": 1.5,
                "cin_min_floor": 4.7,
                "cout_min_floor": 22.0,
                "i_sat_floor": 1.5,
                "base_area_ref": 400.0,
                "pd_ref": 0.8,
                "r_theta_base": 42.0,
                "cff_vout_thresh": 0.0,
                "c_vcc_uf": 1.0,
                "ldo_aux_bypass_note": "C_VCC=1.0 uF (16 V X7R, VCC to GND)",
                "mode_note_en": "Auto Sync Buck Module, 3.3 uH int. L, 3.3 V / 1-7 V, 0.6 A, 2.2 MHz",
                "mode_note_ru": "Автом. Синхр. Buck модуль, встр. L 3.3 мкГн, 3.3 В / 1-7 В, 0.6 А, 2.2 МГц"
            },
            "VDN5V09": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": True,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 18.0,
                "vin_max_lim": 40.0,
                "vout_min_lim": 9.0,
                "vout_max_lim": 9.0,
                "iout_min_lim": 0.05,
                "iout_max_lim": 0.56,
                "fsw_min_lim": 600.0,
                "fsw_max_lim": 600.0,
                "tss_min_lim": 100.0,
                "tss_max_lim": 100.0,
                "def_vin_min": 18.0,
                "def_vin_nom": 24.0,
                "def_vin_max": 40.0,
                "def_vout": 9.0,
                "def_iout": 0.56,
                "def_fsw": 600.0,
                "def_tss": 100.0,
                "vref": 9.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.010,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 14.7,
                "cout_min_floor": 14.7,
                "i_sat_floor": 0.0,
                "base_area_ref": 420.0,
                "pd_ref": 1.1,
                "r_theta_base": 42.0,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 1500,
                "iso_k_lin": 0.125,
                "iso_r_eq": 0.40,
                "cin_iso_note": "10 uF tant. || 4.7 uF MLCC",
                "cout_iso_note": "10 uF tant. || 4.7 uF MLCC (1700 uF max)",
                "iso_pins": {"vin_pos": "+IN", "vin_neg": "-IN", "ctrl": "ON/OFF", "vout_pos": "+OUT", "vout_neg": "-OUT"},
                "mode_note_en": "Isolated 1500 VDC, 5 W fixed 9 V SIP-8 module, 600 kHz",
                "mode_note_ru": "Изолир. 1500 В DC, 5 Вт фиксир. 9 В SIP-8 модуль, 600 кГц"
            },
            "VDR10V05": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": True,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 17.0,
                "vin_max_lim": 36.0,
                "vout_min_lim": 5.0,
                "vout_max_lim": 5.0,
                "iout_min_lim": 0.2,
                "iout_max_lim": 2.0,
                "fsw_min_lim": 540.0,
                "fsw_max_lim": 540.0,
                "tss_min_lim": 100.0,
                "tss_max_lim": 100.0,
                "def_vin_min": 17.0,
                "def_vin_nom": 28.0,
                "def_vin_max": 36.0,
                "def_vout": 5.0,
                "def_iout": 2.0,
                "def_fsw": 540.0,
                "def_tss": 100.0,
                "vref": 5.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.022,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 11.5,
                "cout_min_floor": 100.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 500.0,
                "pd_ref": 2.5,
                "r_theta_base": 28.0,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 750,
                "iso_k_lin": 0.11,
                "iso_r_eq": 0.19,
                "y_cap_nf": 10.0,
                "cin_iso_note": "6.8 uF tant. || 4.7 uF MLCC (+8 mH CM)",
                "cout_iso_note": "100-1000 uF tant./elec. (1000 uF max)",
                "iso_pins": {"vin_pos": "+IN", "vin_neg": "-IN", "ctrl": "ON/OFF", "vout_pos": "+OUT", "vout_neg": "-OUT"},
                "mode_note_en": "Isolated 750 VDC, 10 W fixed 5 V module, 540 kHz",
                "mode_note_ru": "Изолир. 750 В DC, 10 Вт фиксир. 5 В модуль, 540 кГц"
            },
            "VDR250V09": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": True,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 17.0,
                "vin_max_lim": 36.0,
                "vout_min_lim": 9.0,
                "vout_max_lim": 9.0,
                "iout_min_lim": 0.5,
                "iout_max_lim": 27.7,
                "fsw_min_lim": 400.0,
                "fsw_max_lim": 400.0,
                "tss_min_lim": 100.0,
                "tss_max_lim": 100.0,
                "def_vin_min": 17.0,
                "def_vin_nom": 28.0,
                "def_vin_max": 36.0,
                "def_vout": 9.0,
                "def_iout": 27.7,
                "def_fsw": 400.0,
                "def_tss": 100.0,
                "vref": 9.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.14,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 215.0,
                "cout_min_floor": 600.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 1200.0,
                "pd_ref": 25.0,
                "r_theta_base": 5.3,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 750,
                "iso_k_lin": 0.075,
                "iso_r_eq": 0.012,
                "y_cap_nf": 10.0,
                "cin_iso_note": "200 uF tant. || 15 uF MLCC (+2 mH CM)",
                "cout_iso_note": "600 uF tant. (9-15 V out)",
                "iso_pins": {"vin_pos": "+IN", "vin_neg": "-IN", "ctrl": "ON/OFF", "vout_pos": "+OUT", "vout_neg": "-OUT"},
                "mode_note_en": "Isolated 750 VDC, 250 W 9 V (+/-5% trim) copper-flange module, 400 kHz",
                "mode_note_ru": "Изолир. 750 В DC, 250 Вт 9 В (+/-5% подстр.) фланц. модуль, 400 кГц"
            },
            "VDRI10W05": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": True,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 18.0,
                "vin_max_lim": 75.0,
                "vout_min_lim": 5.0,
                "vout_max_lim": 5.0,
                "iout_min_lim": 0.05,
                "iout_max_lim": 2.0,
                "fsw_min_lim": 450.0,
                "fsw_max_lim": 450.0,
                "tss_min_lim": 50.0,
                "tss_max_lim": 50.0,
                "def_vin_min": 18.0,
                "def_vin_nom": 48.0,
                "def_vin_max": 75.0,
                "def_vout": 5.0,
                "def_iout": 2.0,
                "def_fsw": 450.0,
                "def_tss": 50.0,
                "vref": 5.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.008,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 12.2,
                "cout_min_floor": 78.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 450.0,
                "pd_ref": 1.5,
                "r_theta_base": 34.0,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 1500,
                "iso_k_lin": 0.075,
                "iso_r_eq": 0.09,
                "y_cap_nf": 3.3,
                "cin_iso_note": "10 uF tant. || 2.2 uF MLCC (+2 mH CM)",
                "cout_iso_note": "68 uF tant. || 10 uF MLCC (3200 uF max)",
                "iso_pins": {"vin_pos": "+IN", "vin_neg": "-IN", "ctrl": "ON/OFF", "vout_pos": "+OUT", "vout_neg": "-OUT"},
                "mode_note_en": "Isolated 1500 VDC, 10 W fixed 5 V DIP-16 module, 450 kHz",
                "mode_note_ru": "Изолир. 1500 В DC, 10 Вт фиксир. 5 В DIP-16 модуль, 450 кГц"
            },
            "VDV50-1E12": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 9.0,
                "vin_max_lim": 70.0,
                "vout_min_lim": 11.4,
                "vout_max_lim": 12.6,
                "iout_min_lim": 0.2,
                "iout_max_lim": 4.16,
                "fsw_min_lim": 300.0,
                "fsw_max_lim": 300.0,
                "tss_min_lim": 100.0,
                "tss_max_lim": 100.0,
                "def_vin_min": 9.0,
                "def_vin_nom": 28.0,
                "def_vin_max": 70.0,
                "def_vout": 12.0,
                "def_iout": 4.16,
                "def_fsw": 300.0,
                "def_tss": 100.0,
                "vref": 12.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 0.06,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 66.0,
                "cout_min_floor": 85.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 900.0,
                "pd_ref": 10.0,
                "r_theta_base": 7.8,
                "cff_vout_thresh": 0.0,
                "is_isolated_module": True,
                "isolation_vdc": 500,
                "isolation_unit": "VAC",
                "trim_mode": "vdv",
                "vout_nom": 12.0,
                "iso_k_lin": 0.145,
                "iso_r_eq": 0.08,
                "y_cap_nf": 4.7,
                "cin_iso_note": "33-100 uF MLCC + 33-100 uF/100V tant. (+1 mH CM)",
                "cout_iso_note": "85 uF tant. (250 uF max @ 12 V)",
                "iso_pins": {"vin_pos": "+IN", "vin_neg": "-IN", "ctrl": "ON/OFF", "vout_pos": "+OUT", "vout_neg": "-OUT"},
                "mode_note_en": "Isolated 500 VAC, 50 W 9-70 V, TRIM 11.4-12.6 V (nom 12 V), 300 kHz",
                "mode_note_ru": "Изолир. 500 В AC, 50 Вт 9-70 В, TRIM 11.4-12.6 В (ном. 12 В), 300 кГц"
            },
            "ADM7150ACPZ-3.3": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.60,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 4.5,
                "vin_max_lim": 16.0,
                "vout_min_lim": 3.3,
                "vout_max_lim": 3.3,
                "iout_min_lim": 0.05,
                "iout_max_lim": 0.8,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 2.8,
                "tss_max_lim": 2.8,
                "def_vin_min": 4.5,
                "def_vin_nom": 5.0,
                "def_vin_max": 16.0,
                "def_vout": 3.3,
                "def_iout": 0.8,
                "def_fsw": 0.0,
                "def_tss": 2.8,
                "vref": 3.3,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 4.3e-3,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 10.0,
                "cout_min_floor": 10.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 550.0,
                "pd_ref": 1.0,
                "r_theta_base": 51.0,
                "cff_vout_thresh": 0.0,
                "ldo_aux_bypass_caps": True,
                "ldo_aux_bypass_note": "C_REG=10 uF (VREG), C_BYP=1 uF (BYP), C_REF=1 uF (REF)",
                "mode_note_en": "Fixed 3.3 V, 800 mA ultra-low-noise RF LDO, Vdo=0.60 V, LFCSP-8",
                "mode_note_ru": "Фиксир. 3.3 В, 800 мА сверхмалошум. ВЧ LDO, Vdo=0.60 В, LFCSP-8"
            },
            "ADM7172ACPZ-3.3-R7": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.172,
                "ss_nf_per_ms": 1.0,
                "vin_min_lim": 2.3,
                "vin_max_lim": 6.5,
                "vout_min_lim": 3.3,
                "vout_max_lim": 3.3,
                "iout_min_lim": 0.05,
                "iout_max_lim": 2.0,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.2,
                "tss_max_lim": 20.0,
                "def_vin_min": 3.8,
                "def_vin_nom": 5.0,
                "def_vin_max": 6.0,
                "def_vout": 3.3,
                "def_iout": 2.0,
                "def_fsw": 0.0,
                "def_tss": 1.0,
                "vref": 3.3,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": False,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 700e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 4.7,
                "cout_min_floor": 4.7,
                "i_sat_floor": 0.0,
                "base_area_ref": 550.0,
                "pd_ref": 1.0,
                "r_theta_base": 50.6,
                "cff_vout_thresh": 0.0,
                "mode_note_en": "Fixed 3.3 V, 2 A ultra-low-noise LDO, Vdo=172 mV, LFCSP-8",
                "mode_note_ru": "Фиксир. 3.3 В, 2 А малошум. LDO, Vdo=172 мВ, LFCSP-8"
            },
            "BD33HC5VEFJ-ME2": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.60,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 4.5,
                "vin_max_lim": 8.0,
                "vout_min_lim": 3.3,
                "vout_max_lim": 3.3,
                "iout_min_lim": 0.05,
                "iout_max_lim": 1.5,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 4.5,
                "def_vin_nom": 5.0,
                "def_vin_max": 8.0,
                "def_vout": 3.3,
                "def_iout": 1.5,
                "def_fsw": 0.0,
                "def_tss": 0.5,
                "vref": 3.3,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 800e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 1.0,
                "cout_min_floor": 1.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 600.0,
                "pd_ref": 1.0,
                "r_theta_base": 55.5,
                "cff_vout_thresh": 0.0,
                "mode_note_en": "Fixed 3.3 V, 1.5 A automotive LDO, Vdo=0.60 V, HTSOP-J8",
                "mode_note_ru": "Фиксир. 3.3 В, 1.5 А автом. LDO, Vdo=0.60 В, HTSOP-J8"
            },
            "HX1118D-5033RG": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 1.30,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 6.5,
                "vin_max_lim": 12.0,
                "vout_min_lim": 5.0,
                "vout_max_lim": 5.0,
                "iout_min_lim": 0.05,
                "iout_max_lim": 1.0,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 6.5,
                "def_vin_nom": 9.0,
                "def_vin_max": 12.0,
                "def_vout": 5.0,
                "def_iout": 0.8,
                "def_fsw": 0.0,
                "def_tss": 0.5,
                "vref": 5.0,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 10e-3,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 10.0,
                "cout_min_floor": 10.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 600.0,
                "pd_ref": 1.0,
                "r_theta_base": 50.0,
                "cff_vout_thresh": 0.0,
                "is_dual_output": True,
                "vout2_min_lim": 3.3,
                "vout2_max_lim": 3.3,
                "iout2_min_lim": 0.05,
                "iout2_max_lim": 1.0,
                "def_vout2": 3.3,
                "def_iout2": 0.8,
                "r_ls2": 0.0,
                "cout2_min_floor": 10.0,
                "v_dropout2": 1.30,
                "dual_no_enable": True,
                "mode_note_en": "Dual fixed 5.0 V (1 A) / 3.3 V (1 A) LDO, Vdo=1.30 V, ESOP-8",
                "mode_note_ru": "Двойной фиксир. 5.0 В (1 А) / 3.3 В (1 А) LDO, Vdo=1.30 В, ESOP-8"
            },
            "LT3030HUFD": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": False,
                "v_dropout": 0.30,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 1.8,
                "vin_max_lim": 20.0,
                "vout_min_lim": 1.22,
                "vout_max_lim": 19.5,
                "iout_min_lim": 0.05,
                "iout_max_lim": 0.75,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 4.0,
                "def_vin_nom": 5.0,
                "def_vin_max": 12.0,
                "def_vout": 3.3,
                "def_iout": 0.75,
                "def_fsw": 0.0,
                "def_tss": 0.5,
                "vref": 1.22,
                "r_ls": 10.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 120e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 10.0,
                "cout_min_floor": 10.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 480.0,
                "pd_ref": 1.0,
                "r_theta_base": 34.0,
                "cff_vout_thresh": 0.0,
                "is_dual_output": True,
                "vout2_min_lim": 1.22,
                "vout2_max_lim": 19.5,
                "iout2_min_lim": 0.05,
                "iout2_max_lim": 0.25,
                "def_vout2": 1.8,
                "def_iout2": 0.25,
                "r_ls2": 10.0,
                "cout2_min_floor": 3.3,
                "v_dropout2": 0.30,
                "mode_note_en": "Dual adj. 750/250 mA low-noise LDO, Vref=1.22 V, Vdo=300 mV, QFN-28",
                "mode_note_ru": "Двойной рег. 750/250 мА малошум. LDO, Vref=1.22 В, Vdo=300 мВ, QFN-28"
            },
            "NCV8187AMLE330TCG": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.135,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 1.5,
                "vin_max_lim": 5.5,
                "vout_min_lim": 3.3,
                "vout_max_lim": 3.3,
                "iout_min_lim": 0.05,
                "iout_max_lim": 1.0,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 3.8,
                "def_vin_nom": 5.0,
                "def_vin_max": 5.5,
                "def_vout": 3.3,
                "def_iout": 1.0,
                "def_fsw": 0.0,
                "def_tss": 0.5,
                "vref": 3.3,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 30e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 1.0,
                "cout_min_floor": 10.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 520.0,
                "pd_ref": 1.0,
                "r_theta_base": 69.0,
                "cff_vout_thresh": 0.0,
                "ldo_pg_pin": True,
                "mode_note_en": "Fixed 3.3 V, 1 A ultra-low-dropout auto LDO with PG, Vdo=135 mV, WDFNW8",
                "mode_note_ru": "Фиксир. 3.3 В, 1 А сверхнизк. падения автом. LDO с PG, Vdo=135 мВ, WDFNW8"
            },
            "TLE4473GV53AUMA2": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.50,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 4.5,
                "vin_max_lim": 42.0,
                "vout_min_lim": 3.3,
                "vout_max_lim": 3.3,
                "iout_min_lim": 0.05,
                "iout_max_lim": 0.30,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 1.0,
                "tss_max_lim": 1.0,
                "def_vin_min": 6.0,
                "def_vin_nom": 12.0,
                "def_vin_max": 40.0,
                "def_vout": 3.3,
                "def_iout": 0.30,
                "def_fsw": 0.0,
                "def_tss": 1.0,
                "vref": 3.3,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 250e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 1.0,
                "cout_min_floor": 10.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 650.0,
                "pd_ref": 1.0,
                "r_theta_base": 65.0,
                "cff_vout_thresh": 0.0,
                "is_dual_output": True,
                "vout2_min_lim": 5.0,
                "vout2_max_lim": 5.0,
                "iout2_min_lim": 0.02,
                "iout2_max_lim": 0.18,
                "def_vout2": 5.0,
                "def_iout2": 0.18,
                "r_ls2": 0.0,
                "cout2_min_floor": 10.0,
                "v_dropout2": 0.50,
                "mode_note_en": "Dual fixed 3.3 V (300 mA) / 5 V (180 mA) auto LDO, Vdo=500 mV, DSO-12",
                "mode_note_ru": "Двойной фиксир. 3.3 В (300 мА) / 5 В (180 мА) автом. LDO, DSO-12"
            },
            "TPS70936QDBVRQ1": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.93,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 2.7,
                "vin_max_lim": 30.0,
                "vout_min_lim": 3.6,
                "vout_max_lim": 3.6,
                "iout_min_lim": 0.01,
                "iout_max_lim": 0.15,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 4.8,
                "def_vin_nom": 5.0,
                "def_vin_max": 30.0,
                "def_vout": 3.6,
                "def_iout": 0.15,
                "def_fsw": 0.0,
                "def_tss": 0.5,
                "vref": 3.6,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 1.4e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 1.0,
                "cout_min_floor": 2.2,
                "i_sat_floor": 0.0,
                "base_area_ref": 750.0,
                "pd_ref": 0.5,
                "r_theta_base": 210.9,
                "cff_vout_thresh": 0.0,
                "ldo_en_floating": True,
                "ldo_no_sense": True,
                "ldo_no_epad": True,
                "mode_note_en": "Fixed 3.6 V, 150 mA 30 V ultra-low-Iq (1.4 uA) auto LDO, SOT-23-5",
                "mode_note_ru": "Фиксир. 3.6 В, 150 мА 30 В сверхмалый Iq (1.4 мкА) автом. LDO, SOT-23-5"
            },
            "MCP1700T-1802E/TT": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.15,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 2.3,
                "vin_max_lim": 6.0,
                "vout_min_lim": 1.8,
                "vout_max_lim": 1.8,
                "iout_min_lim": 0.01,
                "iout_max_lim": 0.2,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 2.3,
                "def_vin_nom": 3.3,
                "def_vin_max": 5.0,
                "def_vout": 1.8,
                "def_iout": 0.15,
                "def_fsw": 0.0,
                "def_tss": 0.5,
                "vref": 1.8,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 1.6e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 1.0,
                "cout_min_floor": 1.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 300.0,
                "pd_ref": 0.4,
                "r_theta_base": 212.0,
                "cff_vout_thresh": 0.0,
                "ldo_no_en": True,
                "ldo_no_sense": True,
                "ldo_no_epad": True,
                "mode_note_en": "Fixed 1.8 V, 200 mA low-Iq (1.6 uA) LDO, Vdo=150 mV, SOT-23-3",
                "mode_note_ru": "Фиксир. 1.8 В, 200 мА малый Iq (1.6 мкА) LDO, Vdo=150 мВ, SOT-23-3"
            },
            "MCP1700T-3302E/TT": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.178,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 2.3,
                "vin_max_lim": 6.0,
                "vout_min_lim": 3.3,
                "vout_max_lim": 3.3,
                "iout_min_lim": 0.01,
                "iout_max_lim": 0.25,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 3.8,
                "def_vin_nom": 5.0,
                "def_vin_max": 6.0,
                "def_vout": 3.3,
                "def_iout": 0.25,
                "def_fsw": 0.0,
                "def_tss": 0.5,
                "vref": 3.3,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 1.6e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 1.0,
                "cout_min_floor": 1.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 300.0,
                "pd_ref": 0.4,
                "r_theta_base": 212.0,
                "cff_vout_thresh": 0.0,
                "ldo_no_en": True,
                "ldo_no_sense": True,
                "ldo_no_epad": True,
                "mode_note_en": "Fixed 3.3 V, 250 mA low-Iq (1.6 uA) LDO, Vdo=178 mV, SOT-23-3",
                "mode_note_ru": "Фиксир. 3.3 В, 250 мА малый Iq (1.6 мкА) LDO, Vdo=178 мВ, SOT-23-3"
            },
            "XC6206P182MR": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.20,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 1.8,
                "vin_max_lim": 8.0,
                "vout_min_lim": 1.8,
                "vout_max_lim": 1.8,
                "iout_min_lim": 0.01,
                "iout_max_lim": 0.25,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 2.5,
                "def_vin_nom": 3.3,
                "def_vin_max": 5.0,
                "def_vout": 1.8,
                "def_iout": 0.1,
                "def_fsw": 0.0,
                "def_tss": 0.5,
                "vref": 1.8,
                "r_ls": 0.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 7.0e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 1.0,
                "cout_min_floor": 1.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 280.0,
                "pd_ref": 0.3,
                "r_theta_base": 200.0,
                "cff_vout_thresh": 0.0,
                "ldo_no_en": True,
                "ldo_no_sense": True,
                "ldo_no_epad": True,
                "mode_note_en": "Fixed 1.8 V, 250 mA low-Iq (7 uA) LDO, Vdo=200 mV, SOT-23-3",
                "mode_note_ru": "Фиксир. 1.8 В, 250 мА малый Iq (7 мкА) LDO, Vdo=200 мВ, SOT-23-3"
            }
        }

    def build_translations(self):
        """Return English (en) and Russian (ru) UI strings, labels, and report templates."""
        return {
            "en": {
                "window_title": "Power IC Calculator — {ic}",
                "ic_frame": " Power Regulator IC (DC-DC / LDO) ",
                "ic_label": "Select IC:",
                "input_frame": " Input Parameters ",
                "ch2_frame": " Channel 2 Output (VOUT2) ",
                "pcb_frame": " PCB Parameters ",
                "res_frame": " Calculation Results ",
                "vin_min": "Min. Input Voltage Vin_min (V):",
                "vin_nom": "Nom. Input Voltage Vin_nom (V):",
                "vin_max": "Max. Input Voltage Vin_max (V):",
                "vout": "Output Voltage Vout (V):",
                "vout1": "CH1 Output Voltage Vout1 (V):",
                "vout2": "CH2 Output Voltage Vout2 (V):",
                "iout": "Max. Output Current Iout_max (A):",
                "iout1": "CH1 Max. Current Iout1_max (A):",
                "iout2": "CH2 Max. Current Iout2_max (A):",
                "fsw": "Switching Frequency fsw (kHz):",
                "tss": "Soft-Start Time Tss (ms):",
                "layers_label": "Number of Layers:",
                "copper_label": "Copper Thickness:",
                "layers_values": [
                    "1 layer", "2 layers", "4 layers", "6 layers",
                    "8 layers", "12 layers", "14 layers", "16 layers", "20 layers"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "btn_calc": "CALCULATE",
                "btn_clear": "CLEAR",
                "btn_exit": "EXIT",
                "btn_lang": "LANG: RU",
                "btn_author": "AUTHOR",
                "btn_pdf": "PDF REPORT",
                "btn_schematic": "SCHEMATIC (PNG)",
                "btn_specs": "IC SPECS",
                "btn_theme_light": "THEME: LIGHT",
                "btn_theme_dark": "THEME: DARK",
                "specs_win_title": "Technical Specifications — {ic}",
                "specs_col_param": "Parameter",
                "specs_col_value": "Specification",
                "specs_btn_close": "CLOSE",
                "pdf_specs_title": "{ic} — Technical Specifications",
                "specs_labels": {
                    "part_number": "Part Number",
                    "manufacturer": "Manufacturer",
                    "regulator_type": "Regulator Type",
                    "topology": "Topology",
                    "package": "Package",
                    "temp_range": "Operating Temperature",
                    "vin_range": "Input Voltage Range (Vin)",
                    "vout_range": "Output Voltage (Vout)",
                    "iout_max": "Max. Output Current (Iout)",
                    "pout_nom_max": "Nominal Max. Output Power",
                    "fsw": "Switching Frequency (fsw)",
                    "v_dropout": "Typ. Dropout Voltage (Vdo)",
                    "isolation": "Galvanic Isolation",
                    "integrated_l": "Integrated Inductor (L1)",
                    "vref": "Reference Voltage (Vref)",
                    "rds_on": "MOSFET Rds(on)",
                    "quiescent_current": "Quiescent Current (Iq)",
                    "soft_start": "Soft-Start (Tss)",
                    "min_caps": "Min. Recommended Cin / Cout",
                    "r_theta_ja": "Base Thermal Resistance (RthetaJA)",
                    "features": "Key Features",
                    "fixed": "fixed",
                    "adjustable": "adjustable",
                    "nominal": "nom.",
                    "programmable": "programmable",
                    "internal": "internal",
                    "calculated": "calc. by ripple",
                    "ldo_dc": "Linear LDO (DC)",
                    "unit_mohm": "mOhm",
                    "unit_degc": "°C"
                },
                "cleared_msg": "Results and plots have been cleared.\nPress \"CALCULATE\" to run the calculation.",
                "err_input_title": "Input Error",
                "err_vin_range": "Minimum input voltage (Vin_min) cannot be greater than maximum input voltage (Vin_max)!",
                "warn_title": "Warning",
                "warn_buck": "For a step-down (Buck) converter, Vout must be less than Vin_min!",
                "warn_ldo_dropout": "For this LDO, Vin_min must be at least Vout + Vdo ({:.2f} V)!",
                "dielectric": "X7R or X5R (ceramic)",
                "sec6": "1. FEEDBACK RESISTORS (FB):",
                "r_ls": "   • Bottom resistor (R_LS):   {:.2f} kOhm",
                "r_hs": "   • Top resistor (R_HS):      {:.2f} kOhm",
                "r_ls1": "   • CH1 bottom (R_LS1):       {:.2f} kOhm",
                "r_hs1": "   • CH1 top (R_HS1):          {:.2f} kOhm",
                "r_ls2": "   • CH2 bottom (R_LS2):       {:.2f} kOhm",
                "r_hs2": "   • CH2 top (R_HS2):          {:.2f} kOhm",
                "fb_fixed": "   • Not required (internal fixed Vout = {:.2f} V)",
                "fb_fixed_ch1": "   • CH1 (OUT1): internal fixed Vout1 = {:.2f} V",
                "fb_fixed_ch2": "   • CH2 (OUT2): internal fixed Vout2 = {:.2f} V",
                "cff_note": "   • Feedforward cap (C_FF):   22 pF across R_HS (Vout < 2 V)",
                "trim_up": "   • TRIM UP (TRIM to -OUT):   {:.2f} kOhm (1%)",
                "trim_down": "   • TRIM DOWN (TRIM to +OUT): {:.2f} kOhm (1%)",
                "trim_os_down": "   • OS trim-down (OS-VOUT-):  {:.2f} kOhm (0.1%)",
                "trim_open": "   • TRIM pin:                 Open / NC (nominal Vout = {:.2f} V)",
                "trim_snubber": "   • TRIM RC snubber (<=3.5V): 820 Ohm + 220 pF (TRIM to -Vout)",
                "pp_ilim": "   • Current limit (R_ILIM):   {:.2f} kOhm (1%, SS/ILIM)",
                "pp_dc": "   • Duty cycle (R_DC):        {:.2f} kOhm (DC to GND)",
                "pp_dc_open": "   • Duty cycle (DC pin):      Open / NC (48% fixed)",
                "sec7": "2. OUTPUT INDUCTOR (L1):",
                "l_min": "   • Min. inductance (Lo):     {:.2f} uH",
                "l_int": "   • Integrated shielded L1:   {:.1f} uH (internal module)",
                "l_ldo": "   • Not required (linear LDO regulator)",
                "ldo_vdo": "   • Typ. dropout (Vdo):       {:.3f} V (at max. Iout)",
                "l_iso": "   • Isolation stage:          Internal isolated transformer",
                "iso_vdc": "   • Galvanic isolation:       {} {}",
                "xfmr_ext": "   • External transformer:     Center-tapped push-pull (T1)",
                "xfmr_ratio": "   • Turns ratio (1 : N):      1 : {:.2f}",
                "xfmr_vt": "   • Min. volt-sec (Vt_min):   >= {:.1f} V*us",
                "i_l": "   • Max. current (Peak/RMS):  {:.2f} A / {:.2f} A",
                "i_sat": "   • Saturation current (Isat): >= {:.2f} A",
                "sec8": "3. INPUT CAPACITOR (Cin):",
                "cin_cap": "   • Min. capacitance:         {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • Min. capacitance:         {:.2f} uF (low-ESR ceramic)",
                "cin_iso": "   • Min. capacitance:         {:.2f} uF ({})",
                "v_rating": "   • Voltage rating:           >= {} V",
                "diel_type": "   • Dielectric type:          {}",
                "sec9": "4. OUTPUT CAPACITOR (Cout):",
                "cout_cap": "   • Min. capacitance:         {:.2f} uF",
                "cout_iso": "   • Min. capacitance:         {:.2f} uF ({})",
                "y_cap_line": "   • EMI common-mode Y-cap:    {} nF (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • Aux bypass caps:          {}",
                "cout1_cap": "   • CH1 (Cout1):              {:.2f} uF, >= {} V",
                "cout2_cap": "   • CH2 (Cout2):              {:.2f} uF, >= {} V",
                "sec10": "5. OUTPUT SCHOTTKY DIODE (D1):",
                "v_rev": "   • Reverse voltage:          >= {:.1f} V",
                "i_diode": "   • Maximum current:          >= {:.2f} A",
                "v_fd": "   • Forward voltage (Vf):     {:.2f} V",
                "pp_diodes": "   • Configuration:            2 x Schottky (D1, D2 center-tap)",
                "sync_rect": "   • Not required (internal sync LS-FET: {:.0f} mOhm)",
                "ldo_diode": "   • Not required (linear LDO regulator)",
                "iso_rect": "   • Not required (internal isolated rectifier)",
                "sec11": "6. FREQUENCY RESISTOR (RT/CLK):",
                "r_t": "   • Resistance (R_T):         {:.2f} kOhm",
                "r_clk": "   • Clock resistor (R_CLK):   {:.2f} kOhm",
                "fixed_fsw": "   • Not required (internal fixed fsw = {:.0f} kHz)",
                "ldo_fsw": "   • Not required (linear LDO — DC operation)",
                "sec12": "7. SOFT-START CAPACITOR (SS/TR):",
                "c_ss": "   • Capacitance (C_SS):       {:.2f} nF",
                "int_ss": "   • Not required (internal soft-start ~{:.1f} ms)",
                "sec13": "8. EFFICIENCY AND POWER AT MAX. LOAD:",
                "eff_line": "   • Efficiency (at Vin={:.1f} V): {:.2f} %",
                "pd_line": "   • Power dissipation (Tot/IC): {:.2f} W / {:.2f} W",
                "pd_ch_line": "   • Channel loss (CH1 / CH2): {:.2f} W / {:.2f} W",
                "sec17": "9. GROUND POLYGON AREA (GND):",
                "pcb_line": "   • PCB: {}, copper {}",
                "poly_area": "   • Recommended area:         {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Est. junction temp T_j:   {:.1f} °C (at T_A=25°C)",
                "plot_eff_title": "{ic}: Efficiency vs. Load (0% - 100%)",
                "plot_iin_title": "{ic}: Input Current vs. Load (0% - 100%)",
                "plot_pd_title": "{ic}: Power Dissipation vs. Load (0% - 100%)",
                "plot_xlabel": "Load (%)",
                "plot_eff_ylabel": "Efficiency (%)",
                "plot_iin_ylabel": "I_in (A)",
                "plot_pd_ylabel": "Power Loss (W)",
                "author_title": "Author Information",
                "author_body": "VRXFILE-power-IC-calc.py — Power IC External Components Calculator\nSupported ICs (DC-DC): 51028500-S, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nSupported ICs (LDO): ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, XC6206P182MR\n\nAuthor: {author}\nEmail: {emails}\nVersion: {version}",
                "pdf_dialog_title": "Save PDF Report",
                "pdf_report_title": "{ic} Power IC Calculation Report",
                "pdf_meta_line": "Author: {author} | Email: {emails} | Version: {version} | Date: {date}",
                "pdf_inputs_header": "INPUT PARAMETERS:",
                "pdf_results_header": "CALCULATION RESULTS:",
                "pdf_plots_title": "{ic} Performance Curves (0% - 100% Load)",
                "pdf_schematic_title": "{ic} Typical Application Schematic",
                "pdf_saved_title": "PDF Report Saved",
                "pdf_saved_msg": "PDF report successfully saved to:\n{}",
                "pdf_error_title": "PDF Export Error",
                "pdf_error_msg": "Failed to generate PDF report:\n{}",
                "schematic_win_title": "Typical Application Schematic — {ic}",
                "schematic_title": "{ic} — Typical Application Schematic",
                "schematic_btn_save": "SAVE IMAGE (PNG)",
                "schematic_btn_close": "CLOSE",
                "schematic_dialog_title": "Save Schematic Image",
                "schematic_saved_title": "Schematic Saved",
                "schematic_saved_msg": "Schematic image successfully saved to:\n{}",
                "schematic_error_title": "Schematic Export Error",
                "schematic_error_msg": "Failed to generate schematic image:\n{}",
                "sch_topo_async": "Async Buck (External L1 & D1)",
                "sch_topo_module": "Sync Buck Module (Integrated L1)",
                "sch_topo_ldo_fixed": "Linear LDO (Fixed Vout)",
                "sch_topo_ldo_adj": "Linear LDO (Adjustable Vout)",
                "sch_topo_ldo_dual_fixed": "Dual Linear LDO (Fixed Vout1 & Vout2)",
                "sch_topo_ldo_dual_adj": "Dual Linear LDO (Adjustable Vout1 & Vout2)",
                "sch_topo_iso_fixed": "Isolated DC-DC Module (Fixed Vout)",
                "sch_topo_iso_trim": "Isolated DC-DC Module (TRIM Adjustable)",
                "sch_topo_push_pull": "Isolated Push-Pull Driver (Ext. T1)",
                "sch_gnd_note": "GND thermal polygon",
                "sch_int_l": "Internal L1",
                "sch_int_ss": "Internal SS",
                "sch_fixed_vout": "Fixed Vout",
                "sch_sync_fet": "Sync FET",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "GALVANIC ISOLATION",
                "sch_trim_open": "Open (Nom.)",
                "sch_unit_v": "V",
                "sch_unit_mv": "mV",
                "sch_unit_a": "A",
                "sch_unit_khz": "kHz",
                "sch_unit_ms": "ms",
                "sch_unit_kohm": "kOhm",
                "sch_unit_uh": "uH",
                "sch_unit_uf": "uF",
                "sch_unit_nf": "nF",
                "sch_unit_w": "W",
                "sch_unit_mm2": "mm²",
                "sch_unit_cm2": "cm²"
            },
            "ru": {
                "window_title": "Калькулятор ИС питания — {ic}",
                "ic_frame": " Выбор микросхемы (DC-DC / LDO) ",
                "ic_label": "Микросхема:",
                "input_frame": " Входные параметры ",
                "ch2_frame": " Выход 2 (VOUT2) ",
                "pcb_frame": " Параметры печатной платы (PCB) ",
                "res_frame": " Результаты расчета обвязки ",
                "vin_min": "Мин. входное напряжение Vin_min (В):",
                "vin_nom": "Ном. входное напряжение Vin_nom (В):",
                "vin_max": "Макс. входное напряжение Vin_max (В):",
                "vout": "Выходное напряжение Vout (В):",
                "vout1": "Напряжение выхода 1 Vout1 (В):",
                "vout2": "Напряжение выхода 2 Vout2 (В):",
                "iout": "Макс. выходной ток Iout_max (А):",
                "iout1": "Макс. ток выхода 1 Iout1_max (А):",
                "iout2": "Макс. ток выхода 2 Iout2_max (А):",
                "fsw": "Рабочая частота fsw (кГц):",
                "tss": "Время софт-старта Tss (мс):",
                "layers_label": "Количество слоев:",
                "copper_label": "Толщина меди:",
                "layers_values": [
                    "1 слой", "2 слоя", "4 слоя", "6 слоев",
                    "8 слоев", "12 слоев", "14 слоев", "16 слоев", "20 слоев"
                ],
                "copper_values": ["0.5 oz (18 мкм)", "1 oz (35 мкм)", "2 oz (70 мкм)", "3 oz (105 мкм)"],
                "btn_calc": "РАССЧИТАТЬ",
                "btn_clear": "ОЧИСТИТЬ",
                "btn_exit": "ВЫХОД",
                "btn_lang": "ЯЗЫК: EN",
                "btn_author": "АВТОР",
                "btn_pdf": "ОТЧЕТ PDF",
                "btn_schematic": "СХЕМА (PNG)",
                "btn_specs": "ХАРАКТЕРИСТИКИ",
                "btn_theme_light": "ТЕМА: СВЕТЛАЯ",
                "btn_theme_dark": "ТЕМА: ТЕМНАЯ",
                "specs_win_title": "Технические характеристики — {ic}",
                "specs_col_param": "Параметр",
                "specs_col_value": "Значение",
                "specs_btn_close": "ЗАКРЫТЬ",
                "pdf_specs_title": "{ic} — Технические характеристики",
                "specs_labels": {
                    "part_number": "Модель микросхемы",
                    "manufacturer": "Производитель",
                    "regulator_type": "Тип стабилизатора",
                    "topology": "Топология",
                    "package": "Корпус",
                    "temp_range": "Рабочая температура",
                    "vin_range": "Входное напряжение (Vin)",
                    "vout_range": "Выходное напряжение (Vout)",
                    "iout_max": "Макс. выходной ток (Iout)",
                    "pout_nom_max": "Номинальная макс. мощность",
                    "fsw": "Частота переключения (fsw)",
                    "v_dropout": "Тип. падение напряжения (Vdo)",
                    "isolation": "Гальваническая изоляция",
                    "integrated_l": "Встроенный дроссель (L1)",
                    "vref": "Опорное напряжение (Vref)",
                    "rds_on": "Сопротивление ключей Rds(on)",
                    "quiescent_current": "Ток потребления (Iq)",
                    "soft_start": "Мягкий пуск (Tss)",
                    "min_caps": "Мин. рекомендуемые Cin / Cout",
                    "r_theta_ja": "Баз. тепловое сопр. (RthetaJA)",
                    "features": "Основные особенности",
                    "fixed": "фиксир.",
                    "adjustable": "регулир.",
                    "nominal": "ном.",
                    "programmable": "программир.",
                    "internal": "встроенный",
                    "calculated": "по расчету пульсаций",
                    "ldo_dc": "Линейный LDO (DC)",
                    "unit_mohm": "мОм",
                    "unit_degc": "°C"
                },
                "cleared_msg": "Поля результатов и графики очищены.\nНажмите «РАССЧИТАТЬ» для выполнения расчета.",
                "err_input_title": "Ошибка ввода",
                "err_vin_range": "Минимальное входное напряжение (Vin_min) не может быть больше максимального (Vin_max)!",
                "warn_title": "Предупреждение",
                "warn_buck": "Для понижающего преобразователя (Buck) Vout должно быть меньше Vin_min!",
                "warn_ldo_dropout": "Для данного LDO напряжение Vin_min должно быть не меньше Vout + Vdo ({:.2f} В)!",
                "dielectric": "X7R или X5R (керамический)",
                "sec6": "1. РЕЗИСТОРЫ ОБРАТНОЙ СВЯЗИ (FB):",
                "r_ls": "   • Нижний резистор (R_LS):   {:.2f} кОм",
                "r_hs": "   • Верхний резистор (R_HS):  {:.2f} кОм",
                "r_ls1": "   • CH1 нижний (R_LS1):       {:.2f} кОм",
                "r_hs1": "   • CH1 верхний (R_HS1):      {:.2f} кОм",
                "r_ls2": "   • CH2 нижний (R_LS2):       {:.2f} кОм",
                "r_hs2": "   • CH2 верхний (R_HS2):      {:.2f} кОм",
                "fb_fixed": "   • Не требуется (фиксир. внутр. Vout = {:.2f} В)",
                "fb_fixed_ch1": "   • CH1 (OUT1): фиксир. внутр. Vout1 = {:.2f} В",
                "fb_fixed_ch2": "   • CH2 (OUT2): фиксир. внутр. Vout2 = {:.2f} В",
                "cff_note": "   • Конденсатор опережения (C_FF): 22 пФ паралл. R_HS (Vout < 2 В)",
                "trim_up": "   • TRIM UP (TRIM к -OUT):    {:.2f} кОм (1%)",
                "trim_down": "   • TRIM DOWN (TRIM к +OUT):  {:.2f} кОм (1%)",
                "trim_os_down": "   • Подстройка вниз (OS-VOUT-): {:.2f} кОм (0.1%)",
                "trim_open": "   • Вывод TRIM:               Свободен (ном. Vout = {:.2f} В)",
                "trim_snubber": "   • RC-снаббер TRIM (<=3.5В): 820 Ом + 220 пФ (TRIM к -Vout)",
                "pp_ilim": "   • Ограничение тока (R_ILIM): {:.2f} кОм (1%, SS/ILIM)",
                "pp_dc": "   • Скважность (R_DC):        {:.2f} кОм (DC к GND)",
                "pp_dc_open": "   • Вывод DC:                 Свободен (фикс. 48%)",
                "sec7": "2. ВЫХОДНОЙ ДРОССЕЛЬ (L1):",
                "l_min": "   • Мин. индуктивность (Lo):  {:.2f} мкГн",
                "l_int": "   • Встроенный дроссель L1:   {:.1f} мкГн (интегрирован в модуль)",
                "l_ldo": "   • Не требуется (линейный стабилизатор LDO)",
                "ldo_vdo": "   • Тип. падение (Vdo):       {:.3f} В (при макс. Iout)",
                "l_iso": "   • Развязка:                 Встроенный изолир. трансформатор",
                "iso_vdc": "   • Напряжение изоляции:      {} {}",
                "xfmr_ext": "   • Внешний трансформатор:    Двухтактный с отводом (T1)",
                "xfmr_ratio": "   • Коэфф. трансформации:     1 : {:.2f}",
                "xfmr_vt": "   • Мин. вольт-сек. (Vt_min): >= {:.1f} В*мкс",
                "i_l": "   • Макс. ток (I_peak / RMS): {:.2f} А / {:.2f} А",
                "i_sat": "   • Ток насыщения (I_sat):    >= {:.2f} А",
                "sec8": "3. ВХОДНОЙ КОНДЕНСАТОР (Cin):",
                "cin_cap": "   • Мин. емкость:             {:.2f} мкФ (I_rms={:.2f}А)",
                "cin_ldo": "   • Мин. емкость:             {:.2f} мкФ (керамический low-ESR)",
                "cin_iso": "   • Мин. емкость:             {:.2f} мкФ ({})",
                "v_rating": "   • Рабочее напряжение:       >= {} В",
                "diel_type": "   • Тип диэлектрика:          {}",
                "sec9": "4. ВЫХОДНОЙ КОНДЕНСАТОР (Cout):",
                "cout_cap": "   • Мин. емкость:             {:.2f} мкФ",
                "cout_iso": "   • Мин. емкость:             {:.2f} мкФ ({})",
                "y_cap_line": "   • Синфазный Y-конд. ЭМС:    {} нФ (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • Доп. фильтрующие конд.:   {}",
                "cout1_cap": "   • CH1 (Cout1):              {:.2f} мкФ, >= {} В",
                "cout2_cap": "   • CH2 (Cout2):              {:.2f} мкФ, >= {} В",
                "sec10": "5. ВЫХОДНОЙ ДИОД ШОТТКИ (D1):",
                "v_rev": "   • Обратное напряжение:      >= {:.1f} В",
                "i_diode": "   • Максимальный ток:         >= {:.2f} А",
                "v_fd": "   • Падение напряжения (Vf):  {:.2f} В",
                "pp_diodes": "   • Схема выпрямителя:        2 x Шоттки (D1, D2 со ср. точкой)",
                "sync_rect": "   • Не требуется (встроенный синхронный LS-FET: {:.0f} мОм)",
                "ldo_diode": "   • Не требуется (линейный стабилизатор LDO)",
                "iso_rect": "   • Не требуется (встроенный выпрямитель модуля)",
                "sec11": "6. РЕЗИСТОР ЧАСТОТЫ (RT/CLK):",
                "r_t": "   • Сопротивление (R_T):      {:.2f} кОм",
                "r_clk": "   • Резистор частоты (R_CLK): {:.2f} кОм",
                "fixed_fsw": "   • Не требуется (фиксированная внутр. fsw = {:.0f} кГц)",
                "ldo_fsw": "   • Не требуется (линейный LDO — постоянный ток)",
                "sec12": "7. КОНДЕНСАТОР СОФТ-СТАРТА (SS/TR):",
                "c_ss": "   • Емкость (C_SS):           {:.2f} нФ",
                "int_ss": "   • Не требуется (встроенный софт-старт ~{:.1f} мс)",
                "sec13": "8. КПД И МОЩНОСТЬ ПРИ МАКС. НАГРУЗКЕ:",
                "eff_line": "   • КПД (при Vin={:.1f} В):      {:.2f} %",
                "pd_line": "   • Тепловыделение (общ/IC):  {:.2f} Вт / {:.2f} Вт",
                "pd_ch_line": "   • Потери по каналам (1/2):  {:.2f} Вт / {:.2f} Вт",
                "sec17": "9. ПЛОЩАДЬ ЗЕМЛЯНОГО ПОЛИГОНА (GND):",
                "pcb_line": "   • Плата: {}, медь {}",
                "poly_area": "   • Рекомендуемая площадь:    {:.0f} мм² ({:.2f} см²)",
                "tj_line": "   • Оценка T_j кристалла:     {:.1f} °C (при T_A=25°C)",
                "plot_eff_title": "{ic}: КПД в зависимости от нагрузки (0% - 100%)",
                "plot_iin_title": "{ic}: Входной ток в зависимости от нагрузки (0% - 100%)",
                "plot_pd_title": "{ic}: Тепловыделение в зависимости от нагрузки (0% - 100%)",
                "plot_xlabel": "Нагрузка (%)",
                "plot_eff_ylabel": "КПД (%)",
                "plot_iin_ylabel": "I_in (А)",
                "plot_pd_ylabel": "Мощность потерь (Вт)",
                "author_title": "Информация об авторе",
                "author_body": "VRXFILE-power-IC-calc.py — Калькулятор обвязки ИС питания\nПоддерживаемые ИС (DC-DC): 51028500-S, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nПоддерживаемые ИС (LDO): ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, XC6206P182MR\n\nАвтор: {author}\nEmail: {emails}\nВерсия: {version}",
                "pdf_dialog_title": "Сохранить отчет PDF",
                "pdf_report_title": "Отчет по расчету ИС питания {ic}",
                "pdf_meta_line": "Автор: {author} | Email: {emails} | Версия: {version} | Дата: {date}",
                "pdf_inputs_header": "ВХОДНЫЕ ПАРАМЕТРЫ:",
                "pdf_results_header": "РЕЗУЛЬТАТЫ РАСЧЕТА:",
                "pdf_plots_title": "Графики характеристик {ic} (Нагрузка 0% - 100%)",
                "pdf_schematic_title": "Типовая схема подключения {ic}",
                "pdf_saved_title": "Отчет PDF сохранен",
                "pdf_saved_msg": "Отчет PDF успешно сохранен в файл:\n{}",
                "pdf_error_title": "Ошибка экспорта PDF",
                "pdf_error_msg": "Не удалось сформировать отчет PDF:\n{}",
                "schematic_win_title": "Типовая схема подключения — {ic}",
                "schematic_title": "{ic} — Типовая схема подключения",
                "schematic_btn_save": "СОХРАНИТЬ PNG",
                "schematic_btn_close": "ЗАКРЫТЬ",
                "schematic_dialog_title": "Сохранить схему подключения",
                "schematic_saved_title": "Схема сохранена",
                "schematic_saved_msg": "Картинка со схемой успешно сохранена в файл:\n{}",
                "schematic_error_title": "Ошибка сохранения схемы",
                "schematic_error_msg": "Не удалось сформировать картинку со схемой:\n{}",
                "sch_topo_async": "Асинхр. Buck (внешн. L1 и D1)",
                "sch_topo_module": "Синхр. Buck модуль (встр. L1)",
                "sch_topo_ldo_fixed": "Линейный LDO (фиксир. Vout)",
                "sch_topo_ldo_adj": "Линейный LDO (регулир. Vout)",
                "sch_topo_ldo_dual_fixed": "Двойной LDO (фиксир. Vout1 и Vout2)",
                "sch_topo_ldo_dual_adj": "Двойной LDO (регулир. Vout1 и Vout2)",
                "sch_topo_iso_fixed": "Изолир. DC-DC модуль (фиксир. Vout)",
                "sch_topo_iso_trim": "Изолир. DC-DC модуль (подстройка TRIM)",
                "sch_topo_push_pull": "Изолир. двухтактный драйвер (внешн. T1)",
                "sch_gnd_note": "Земляной полигон GND",
                "sch_int_l": "Встр. L1",
                "sch_int_ss": "Встр. SS",
                "sch_fixed_vout": "Фиксир. Vout",
                "sch_sync_fet": "Синхр. FET",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "ГАЛЬВ. РАЗВЯЗКА",
                "sch_trim_open": "Свободен (Ном.)",
                "sch_unit_v": "В",
                "sch_unit_mv": "мВ",
                "sch_unit_a": "А",
                "sch_unit_khz": "кГц",
                "sch_unit_ms": "мс",
                "sch_unit_kohm": "кОм",
                "sch_unit_uh": "мкГн",
                "sch_unit_uf": "мкФ",
                "sch_unit_nf": "нФ",
                "sch_unit_w": "Вт",
                "sch_unit_mm2": "мм²",
                "sch_unit_cm2": "см²"
            }
        }

    def setup_styles(self):
        """Configure ttk combobox and Treeview styles matching the active dark or light theme."""
        palette = self.get_theme_palette()
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
                        fieldbackground=palette["entry_bg"],
                        background=palette["blue"],
                        foreground=palette["fg"],
                        arrowcolor="#FFFFFF",
                        bordercolor=palette["blue"])
        style.map("TCombobox",
                  fieldbackground=[("readonly", palette["entry_bg"])],
                  foreground=[("readonly", palette["fg"])],
                  selectbackground=[("readonly", palette["blue"])],
                  selectforeground=[("readonly", "#FFFFFF")])
        style.configure("Specs.Treeview",
                        background=palette["tree_bg"],
                        fieldbackground=palette["tree_bg"],
                        foreground=palette["tree_fg"],
                        rowheight=28,
                        font=("Consolas", 9))
        style.configure("Specs.Treeview.Heading",
                        background=palette["tree_head_bg"],
                        foreground=palette["tree_head_fg"],
                        font=("Segoe UI", 9, "bold"))
        style.map("Specs.Treeview",
                  background=[("selected", "#1D4ED8")],
                  foreground=[("selected", "#FFFFFF")])

    def create_variables(self):
        """Create sorted IC display entries and initialize Tkinter input and PCB state variables."""
        # Selected power IC list sorted by regulator type (DC-DC, then LDO) and alphabetically
        sorted_ic_items = sorted(
            self.ic_profiles.items(),
            key=lambda item: (0 if item[1]["regulator_type"] == "DC-DC" else 1, item[0].upper())
        )
        self.ic_display_list = [
            f"{name} ({cfg['regulator_type']})" for name, cfg in sorted_ic_items
        ]
        self.ic_var = tk.StringVar(value="TPS54561DPR (DC-DC)")

        # 1. Input voltage range (4.5 V - 60 V)
        self.vin_min_var = tk.DoubleVar(value=7.0)
        self.vin_nom_var = tk.DoubleVar(value=12.0)
        self.vin_max_var = tk.DoubleVar(value=60.0)
        # 2. Output voltage (0.8 V - 58.8 V)
        self.vout_var = tk.DoubleVar(value=5.0)
        # 3. Maximum output current (0.1 A - 5.0 A)
        self.iout_var = tk.DoubleVar(value=5.0)
        # Dual-output Channel 2 parameters (used for HX1118D-5033RG, LT3030HUFD, TLE4473GV53AUMA2)
        self.vout2_var = tk.DoubleVar(value=0.0)
        self.iout2_var = tk.DoubleVar(value=0.0)
        # 4. Switching frequency (100 kHz - 2500 kHz)
        self.fsw_var = tk.DoubleVar(value=400.0)
        # 5. Soft-start time (0.5 ms - 50 ms)
        self.tss_var = tk.DoubleVar(value=3.5)

        # PCB parameters for ground polygon calculation
        self.layers_var = tk.StringVar(value=self.translations[self.lang]["layers_values"][1])
        self.copper_var = tk.StringVar(value=self.translations[self.lang]["copper_values"][2])

    def create_slider_row(self, parent, label_text, var, min_val, max_val, step, row):
        """Build a synchronized numeric entry and horizontal slider row for a parameter."""
        lbl = tk.Label(parent, text=label_text, bg=self.bg_color, fg=self.fg_color,
                       font=("Segoe UI", 9, "bold"), anchor="w")
        lbl.grid(row=row, column=0, columnspan=2, sticky="w", padx=8, pady=(4, 0))
        self.slider_labels.append(lbl)

        palette = self.get_theme_palette()
        entry = tk.Entry(parent, bg=self.entry_bg, fg=self.fg_color,
                         disabledbackground=palette["disabled_bg"],
                         disabledforeground=palette["disabled_fg"],
                         insertbackground=self.fg_color, font=("Consolas", 10, "bold"),
                         width=8, justify="right", bd=1, relief="solid",
                         highlightbackground=self.blue_color, highlightcolor=self.blue_color, highlightthickness=1)
        entry.grid(row=row+1, column=0, padx=8, pady=(0, 4), sticky="w")
        entry.insert(0, f"{var.get():.2f}")

        def on_scale_change(val):
            """Synchronize the numeric text entry when the slider position changes."""
            v = float(val)
            var.set(round(v, 2))
            entry.delete(0, tk.END)
            entry.insert(0, f"{v:.2f}")

        scale = tk.Scale(parent, variable=var, from_=min_val, to=max_val, resolution=step,
                         orient=tk.HORIZONTAL, bg=self.bg_color, fg=self.fg_color,
                         troughcolor=palette["trough_bg"], activebackground=self.blue_color,
                         highlightthickness=0, bd=0, showvalue=False, length=230,
                         command=on_scale_change)
        scale.grid(row=row+1, column=1, padx=8, pady=(0, 4), sticky="ew")

        def on_entry_change(event=None):
            """Validate, clamp, and apply manual text input to both the variable and slider."""
            try:
                cur_min = float(scale.cget("from"))
                cur_max = float(scale.cget("to"))
                v = float(entry.get().replace(",", "."))
                if v < cur_min:
                    v = cur_min
                elif v > cur_max:
                    v = cur_max
                var.set(v)
                scale.set(v)
                entry.delete(0, tk.END)
                entry.insert(0, f"{v:.2f}")
            except ValueError:
                entry.delete(0, tk.END)
                entry.insert(0, f"{var.get():.2f}")

        entry.bind("<Return>", on_entry_change)
        entry.bind("<FocusOut>", on_entry_change)
        return entry, scale

    def create_widgets(self):
        """Construct the main two-column Tkinter layout, input controls, action buttons, and plot canvas."""
        t = self.translations[self.lang]

        # Left panel: Input parameters and Calculation results
        left_panel = tk.Frame(self.root, bg=self.bg_color, width=420)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        left_panel.pack_propagate(False)
        self.left_panel = left_panel

        # IC selection frame
        ic_frame = tk.LabelFrame(left_panel, text=t["ic_frame"], bg=self.bg_color,
                                 fg=self.fg_color, font=("Segoe UI", 10, "bold"),
                                 bd=1, relief="solid", highlightbackground=self.blue_color)
        ic_frame.pack(fill=tk.X, pady=(0, 8))
        self.ic_frame = ic_frame

        self.lbl_ic = tk.Label(ic_frame, text=t["ic_label"], bg=self.bg_color, fg=self.fg_color,
                               font=("Segoe UI", 9, "bold"))
        self.lbl_ic.grid(row=0, column=0, sticky="w", padx=8, pady=5)
        self.cb_ic = ttk.Combobox(ic_frame, textvariable=self.ic_var,
                                  values=self.ic_display_list, state="readonly", width=27)
        self.cb_ic.grid(row=0, column=1, padx=8, pady=5, sticky="e")
        self.cb_ic.bind("<<ComboboxSelected>>", self.on_ic_change)

        # Input parameters frame
        input_frame = tk.LabelFrame(left_panel, text=t["input_frame"], bg=self.bg_color,
                                    fg=self.fg_color, font=("Segoe UI", 10, "bold"),
                                    bd=1, relief="solid", highlightbackground=self.blue_color)
        input_frame.pack(fill=tk.X, pady=(0, 8))
        self.input_frame = input_frame

        self.entries = []
        self.slider_labels = []
        r = 0
        self.entries.append(self.create_slider_row(input_frame, t["vin_min"], self.vin_min_var, 4.5, 60.0, 0.1, r)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["vin_nom"], self.vin_nom_var, 4.5, 60.0, 0.1, r)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["vin_max"], self.vin_max_var, 4.5, 60.0, 0.1, r)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["vout"], self.vout_var, 0.8, 58.8, 0.1, r)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["iout"], self.iout_var, 0.1, 5.0, 0.05, r)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["fsw"], self.fsw_var, 100.0, 2500.0, 10.0, r)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["tss"], self.tss_var, 0.5, 50.0, 0.1, r)); r += 2

        # Channel 2 output frame (shown dynamically for dual-output ICs)
        ch2_frame = tk.LabelFrame(left_panel, text=t["ch2_frame"], bg=self.bg_color,
                                  fg=self.fg_color, font=("Segoe UI", 10, "bold"),
                                  bd=1, relief="solid", highlightbackground=self.blue_color)
        self.ch2_frame = ch2_frame
        saved_slider_labels_len = len(self.slider_labels)
        self.ch2_entries = []
        self.ch2_entries.append(self.create_slider_row(ch2_frame, t["vout2"], self.vout2_var, 1.22, 19.5, 0.1, 0))
        self.ch2_entries.append(self.create_slider_row(ch2_frame, t["iout2"], self.iout2_var, 0.02, 0.5, 0.01, 2))
        self.ch2_labels = self.slider_labels[saved_slider_labels_len:]
        self.slider_labels = self.slider_labels[:saved_slider_labels_len]

        # PCB parameters (Item 17)
        pcb_frame = tk.LabelFrame(left_panel, text=t["pcb_frame"], bg=self.bg_color,
                                  fg=self.fg_color, font=("Segoe UI", 10, "bold"),
                                  bd=1, relief="solid")
        pcb_frame.pack(fill=tk.X, pady=(0, 8))
        self.pcb_frame = pcb_frame

        self.lbl_layers = tk.Label(pcb_frame, text=t["layers_label"], bg=self.bg_color, fg=self.fg_color,
                                   font=("Segoe UI", 9, "bold"))
        self.lbl_layers.grid(row=0, column=0, sticky="w", padx=8, pady=4)
        cb_layers = ttk.Combobox(pcb_frame, textvariable=self.layers_var,
                                 values=t["layers_values"], state="readonly", width=18)
        cb_layers.grid(row=0, column=1, padx=8, pady=4, sticky="e")
        self.cb_layers = cb_layers

        self.lbl_copper = tk.Label(pcb_frame, text=t["copper_label"], bg=self.bg_color, fg=self.fg_color,
                                   font=("Segoe UI", 9, "bold"))
        self.lbl_copper.grid(row=1, column=0, sticky="w", padx=8, pady=4)
        cb_copper = ttk.Combobox(pcb_frame, textvariable=self.copper_var,
                                 values=t["copper_values"],
                                 state="readonly", width=18)
        cb_copper.grid(row=1, column=1, padx=8, pady=4, sticky="e")
        self.cb_copper = cb_copper

        # Primary control buttons (Calculate - sky blue, Clear - red, Exit - red)
        btn_frame = tk.Frame(left_panel, bg=self.bg_color)
        btn_frame.pack(fill=tk.X, pady=(0, 6))
        self.btn_frame = btn_frame

        btn_calc = tk.Button(btn_frame, text=t["btn_calc"], bg="#38BDF8", fg="#000000",
                             activebackground="#0EA5E9", activeforeground="#000000",
                             font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                             command=self.calculate)
        btn_calc.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))
        self.btn_calc = btn_calc

        btn_clear = tk.Button(btn_frame, text=t["btn_clear"], bg="#DC2626", fg="#FFFFFF",
                              activebackground="#B91C1C", activeforeground="#FFFFFF",
                              font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                              command=self.clear_results)
        btn_clear.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)
        self.btn_clear = btn_clear

        btn_exit = tk.Button(btn_frame, text=t["btn_exit"], bg="#DC2626", fg="#FFFFFF",
                             activebackground="#B91C1C", activeforeground="#FFFFFF",
                             font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                             command=self.root.destroy)
        btn_exit.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(4, 0))
        self.btn_exit = btn_exit

        # Secondary control buttons (Language switch - blue, Author info - blue, PDF report - Lime)
        btn_frame_extra = tk.Frame(left_panel, bg=self.bg_color)
        btn_frame_extra.pack(fill=tk.X, pady=(0, 8))
        self.btn_frame_extra = btn_frame_extra

        self.btn_lang = tk.Button(btn_frame_extra, text=t["btn_lang"], bg=self.blue_color, fg="#FFFFFF",
                                  activebackground=self.blue_active, activeforeground="#FFFFFF",
                                  font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                  command=self.toggle_language)
        self.btn_lang.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))

        self.btn_author = tk.Button(btn_frame_extra, text=t["btn_author"], bg=self.blue_color, fg="#FFFFFF",
                                    activebackground=self.blue_active, activeforeground="#FFFFFF",
                                    font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                    command=self.show_author_info)
        self.btn_author.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)

        self.btn_pdf = tk.Button(btn_frame_extra, text=t["btn_pdf"], bg="#00FF00", fg="#000000",
                                 activebackground="#32CD32", activeforeground="#000000",
                                 font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                 command=self.export_pdf_report)
        self.btn_pdf.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(4, 0))

        # Schematic (yellow), IC technical specifications (blue), and Dark/Light theme toggle (blue)
        btn_frame_schematic = tk.Frame(left_panel, bg=self.bg_color)
        btn_frame_schematic.pack(fill=tk.X, pady=(0, 8))
        self.btn_frame_schematic = btn_frame_schematic

        self.btn_schematic = tk.Button(btn_frame_schematic, text=t["btn_schematic"], bg="#FACC15", fg="#000000",
                                       activebackground="#EAB308", activeforeground="#000000",
                                       font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                       command=self.show_schematic_window)
        self.btn_schematic.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))

        self.btn_specs = tk.Button(btn_frame_schematic, text=t["btn_specs"], bg=self.blue_color, fg="#FFFFFF",
                                   activebackground=self.blue_active, activeforeground="#FFFFFF",
                                   font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                   command=self.show_ic_specs_window)
        self.btn_specs.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)

        theme_btn_text = t["btn_theme_light"] if self.theme == "dark" else t["btn_theme_dark"]
        self.btn_theme = tk.Button(btn_frame_schematic, text=theme_btn_text, bg=self.blue_color, fg="#FFFFFF",
                                   activebackground=self.blue_active, activeforeground="#FFFFFF",
                                   font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                   command=self.toggle_theme)
        self.btn_theme.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(4, 0))

        # Results output text box
        res_frame = tk.LabelFrame(left_panel, text=t["res_frame"], bg=self.bg_color,
                                  fg=self.fg_color, font=("Segoe UI", 10, "bold"), bd=1, relief="solid")
        res_frame.pack(fill=tk.BOTH, expand=True)
        self.res_frame = res_frame

        self.res_text = tk.Text(res_frame, bg=self.entry_bg, fg=self.fg_color,
                                font=("Consolas", 9), bd=0, highlightthickness=0, wrap=tk.WORD)
        self.res_text.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # Right panel: 3 plots with white background
        right_panel = tk.Frame(self.root, bg=self.bg_color)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 10), pady=10)
        self.right_panel = right_panel

        self.fig = Figure(figsize=(8.0, 8.0), dpi=100, facecolor="#FFFFFF")
        self.ax_eff = self.fig.add_subplot(311, facecolor="#FFFFFF")
        self.ax_iin = self.fig.add_subplot(312, facecolor="#FFFFFF")
        self.ax_pd = self.fig.add_subplot(313, facecolor="#FFFFFF")

        self.canvas = FigureCanvasTkAgg(self.fig, master=right_panel)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def get_selected_ic_name(self):
        """Extract the raw IC part number from the combobox display string."""
        return self.ic_var.get().split(" (")[0]

    def on_ic_change(self, event=None):
        """Load datasheet limits and defaults for the newly selected IC and trigger recalculation."""
        ic_name = self.get_selected_ic_name()
        ic_cfg = self.ic_profiles[ic_name]
        t = self.translations[self.lang]
        self.root.title(t["window_title"].format(ic=self.ic_var.get()))

        specs = [
            (0, self.vin_min_var, ic_cfg["vin_min_lim"], ic_cfg["vin_max_lim"], ic_cfg["def_vin_min"], False),
            (1, self.vin_nom_var, ic_cfg["vin_min_lim"], ic_cfg["vin_max_lim"], ic_cfg["def_vin_nom"], False),
            (2, self.vin_max_var, ic_cfg["vin_min_lim"], ic_cfg["vin_max_lim"], ic_cfg["def_vin_max"], False),
            (3, self.vout_var, ic_cfg["vout_min_lim"], ic_cfg["vout_max_lim"], ic_cfg["def_vout"], ic_cfg["fixed_vout"]),
            (4, self.iout_var, ic_cfg["iout_min_lim"], ic_cfg["iout_max_lim"], ic_cfg["def_iout"], False),
            (5, self.fsw_var, ic_cfg["fsw_min_lim"], ic_cfg["fsw_max_lim"], ic_cfg["def_fsw"], ic_cfg["fixed_fsw"]),
            (6, self.tss_var, ic_cfg["tss_min_lim"], ic_cfg["tss_max_lim"], ic_cfg["def_tss"], ic_cfg["internal_ss"]),
        ]

        for idx, var, lo, hi, default_val, locked in specs:
            entry, scale = self.entries[idx]
            entry.config(state=tk.NORMAL)
            scale.config(state=tk.NORMAL)
            if idx == 4:
                scale.config(from_=lo, to=hi, resolution=0.01 if hi <= 0.5 else 0.05)
            else:
                scale.config(from_=lo, to=hi)
            var.set(default_val)
            scale.set(default_val)
            entry.delete(0, tk.END)
            entry.insert(0, f"{default_val:.2f}")
            if locked:
                entry.config(state=tk.DISABLED)
                scale.config(state=tk.DISABLED)

        is_dual = ic_cfg.get("is_dual_output", False)
        self.slider_labels[3].config(text=t["vout1"] if is_dual else t["vout"])
        self.slider_labels[4].config(text=t["iout1"] if is_dual else t["iout"])

        if is_dual:
            ch2_specs = [
                (0, self.vout2_var, ic_cfg["vout2_min_lim"], ic_cfg["vout2_max_lim"], ic_cfg["def_vout2"], ic_cfg["fixed_vout"]),
                (1, self.iout2_var, ic_cfg["iout2_min_lim"], ic_cfg["iout2_max_lim"], ic_cfg["def_iout2"], False),
            ]
            for idx, var, lo, hi, default_val, locked in ch2_specs:
                entry, scale = self.ch2_entries[idx]
                entry.config(state=tk.NORMAL)
                scale.config(state=tk.NORMAL)
                scale.config(from_=lo, to=hi)
                var.set(default_val)
                scale.set(default_val)
                entry.delete(0, tk.END)
                entry.insert(0, f"{default_val:.2f}")
                if locked:
                    entry.config(state=tk.DISABLED)
                    scale.config(state=tk.DISABLED)
            if not self.ch2_frame.winfo_ismapped():
                self.ch2_frame.pack(fill=tk.X, pady=(0, 8), after=self.input_frame)
        else:
            self.vout2_var.set(0.0)
            self.iout2_var.set(0.0)
            if self.ch2_frame.winfo_ismapped():
                self.ch2_frame.pack_forget()

        self.calculate()

    def toggle_language(self):
        """Switch the interface language between English and Russian while preserving current selections."""
        old_lang = self.lang
        new_lang = "ru" if self.lang == "en" else "en"

        # Preserve selected combobox indices across language switch
        old_layers_list = self.translations[old_lang]["layers_values"]
        old_copper_list = self.translations[old_lang]["copper_values"]
        layer_idx = old_layers_list.index(self.layers_var.get()) if self.layers_var.get() in old_layers_list else 1
        copper_idx = old_copper_list.index(self.copper_var.get()) if self.copper_var.get() in old_copper_list else 2

        self.lang = new_lang
        t = self.translations[self.lang]
        ic_cfg = self.ic_profiles[self.get_selected_ic_name()]
        is_dual = ic_cfg.get("is_dual_output", False)

        self.root.title(t["window_title"].format(ic=self.ic_var.get()))
        self.ic_frame.config(text=t["ic_frame"])
        self.lbl_ic.config(text=t["ic_label"])
        self.input_frame.config(text=t["input_frame"])
        self.ch2_frame.config(text=t["ch2_frame"])
        self.pcb_frame.config(text=t["pcb_frame"])
        self.res_frame.config(text=t["res_frame"])

        label_keys = [
            "vin_min", "vin_nom", "vin_max",
            "vout1" if is_dual else "vout",
            "iout1" if is_dual else "iout",
            "fsw", "tss"
        ]
        for lbl, key in zip(self.slider_labels, label_keys):
            lbl.config(text=t[key])
        for lbl, key in zip(self.ch2_labels, ["vout2", "iout2"]):
            lbl.config(text=t[key])

        self.lbl_layers.config(text=t["layers_label"])
        self.lbl_copper.config(text=t["copper_label"])
        self.cb_layers.config(values=t["layers_values"])
        self.cb_copper.config(values=t["copper_values"])
        self.layers_var.set(t["layers_values"][layer_idx])
        self.copper_var.set(t["copper_values"][copper_idx])

        self.btn_calc.config(text=t["btn_calc"])
        self.btn_clear.config(text=t["btn_clear"])
        self.btn_exit.config(text=t["btn_exit"])
        self.btn_lang.config(text=t["btn_lang"])
        self.btn_author.config(text=t["btn_author"])
        self.btn_pdf.config(text=t["btn_pdf"])
        self.btn_schematic.config(text=t["btn_schematic"])
        self.btn_specs.config(text=t["btn_specs"])
        self.btn_theme.config(text=t["btn_theme_light"] if self.theme == "dark" else t["btn_theme_dark"])

        if self.is_cleared:
            self.clear_results()
        else:
            self.calculate()

    def apply_theme(self):
        """Apply the active dark or light palette to all main window containers, inputs, labels, and ttk styles."""
        palette = self.get_theme_palette()
        self.bg_color = palette["bg"]
        self.fg_color = palette["fg"]
        self.blue_color = palette["blue"]
        self.blue_active = palette["blue_active"]
        self.entry_bg = palette["entry_bg"]

        self.root.configure(bg=self.bg_color)
        for frame in (
            self.left_panel,
            self.right_panel,
            self.btn_frame,
            self.btn_frame_extra,
            self.btn_frame_schematic,
        ):
            frame.configure(bg=self.bg_color)

        for lframe in (self.ic_frame, self.input_frame, self.ch2_frame, self.pcb_frame, self.res_frame):
            lframe.configure(bg=self.bg_color, fg=self.fg_color)

        for lbl in [self.lbl_ic, self.lbl_layers, self.lbl_copper] + self.slider_labels + self.ch2_labels:
            lbl.configure(bg=self.bg_color, fg=self.fg_color)

        for entry, scale in self.entries + self.ch2_entries:
            entry.configure(
                bg=self.entry_bg,
                fg=self.fg_color,
                disabledbackground=palette["disabled_bg"],
                disabledforeground=palette["disabled_fg"],
                insertbackground=self.fg_color,
                highlightbackground=self.blue_color,
                highlightcolor=self.blue_color,
            )
            scale.configure(
                bg=self.bg_color,
                fg=self.fg_color,
                troughcolor=palette["trough_bg"],
                activebackground=self.blue_color,
            )

        self.res_text.configure(bg=self.entry_bg, fg=self.fg_color)
        self.setup_styles()

        t = self.translations[self.lang]
        self.btn_theme.config(text=t["btn_theme_light"] if self.theme == "dark" else t["btn_theme_dark"])

    def toggle_theme(self):
        """Toggle the desktop interface between dark and light themes."""
        self.theme = "light" if self.theme == "dark" else "dark"
        self.apply_theme()

    def show_author_info(self):
        """Display the author, contact emails, version, and supported IC catalog dialog."""
        t = self.translations[self.lang]
        messagebox.showinfo(
            t["author_title"],
            t["author_body"].format(
                author=self.author_name,
                emails=self.author_emails,
                version=self.app_version
            )
        )

    def build_ic_datasheet_meta(self):
        """Return static manufacturer, package, temperature, topology, and feature metadata for all 32 ICs."""
        return {
            "51028500-S": {
                "manufacturer": "Frontgrade",
                "package": "Hermetic Metal Flange (Space-Grade)",
                "temp_range": "-55°C to +125°C",
                "topology_en": "Isolated DC-DC Converter Module (OS Trim-Down)",
                "topology_ru": "Изолированный DC-DC модуль (подстройка OS вниз)",
                "features_en": "Radiation hardened, 200 VDC isolation, external C_SS, remote sense, inhibit",
                "features_ru": "Радиационно стойкий, изоляция 200 В DC, внешн. C_SS, remote sense, inhibit"
            },
            "MGDS-10-J-C": {
                "manufacturer": "GAIA Converter",
                "package": "Low-Profile Metallic Case (10 W)",
                "temp_range": "-40°C to +105°C",
                "topology_en": "Isolated Fixed-Output DC-DC Module",
                "topology_ru": "Изолированный DC-DC модуль (фиксированный выход)",
                "features_en": "1500 VDC isolation, EMI Y-cap support, ON/OFF control, OCP & short-circuit protection",
                "features_ru": "Изоляция 1500 В DC, поддержка Y-конд. ЭМС, вход ON/OFF, защита от КЗ и перегрузки"
            },
            "MPM3551CGQWE-AEC1": {
                "manufacturer": "MPS",
                "package": "QFN-19 (3 mm x 5 mm, Wettable Flank)",
                "temp_range": "-40°C to +125°C (AEC-Q100)",
                "topology_en": "Synchronous Buck Module (FCCM, Integrated Inductor)",
                "topology_ru": "Синхронный Buck модуль (FCCM, встроенный дроссель)",
                "features_en": "AEC-Q100, forced continuous conduction mode (low ripple), integrated 1.0 uH L1, PG",
                "features_ru": "AEC-Q100, режим FCCM (низкие пульсации), встроенный дроссель 1.0 мкГн, выход PG"
            },
            "MPM3551GQWE-AEC1": {
                "manufacturer": "MPS",
                "package": "QFN-19 (3 mm x 5 mm, Wettable Flank)",
                "temp_range": "-40°C to +125°C (AEC-Q100)",
                "topology_en": "Synchronous Buck Module (AAM, Integrated Inductor)",
                "topology_ru": "Синхронный Buck модуль (AAM, встроенный дроссель)",
                "features_en": "AEC-Q100, high light-load efficiency (AAM), integrated 1.0 uH L1, PG, internal SS",
                "features_ru": "AEC-Q100, высокий КПД на малой нагрузке (AAM), встроенный дроссель 1.0 мкГн, PG"
            },
            "RPL-10-T": {
                "manufacturer": "RECOM Power",
                "package": "LGA-21 (5 mm x 5 mm x 1.6 mm)",
                "temp_range": "-40°C to +125°C",
                "topology_en": "Synchronous Buck Power Module (Integrated Inductor)",
                "topology_ru": "Синхронный Buck модуль (встроенный дроссель)",
                "features_en": "10 A high-density LGA module, integrated 1.0 uH inductor, OCP, OVP, OTP, PG",
                "features_ru": "Высокоплотный модуль 10 А в LGA, встроенный дроссель 1.0 мкГн, OCP/OVP/OTP, PG"
            },
            "RPX-1.5Q": {
                "manufacturer": "RECOM Power",
                "package": "QFN-11 (3 mm x 5 mm x 1.6 mm)",
                "temp_range": "-40°C to +125°C (AEC-Q100)",
                "topology_en": "Synchronous Buck Module (Integrated Inductor)",
                "topology_ru": "Синхронный Buck модуль (встроенный дроссель)",
                "features_en": "AEC-Q100, integrated 2.2 uH shielded inductor, C_FF for Vout < 2 V, PG, EN",
                "features_ru": "AEC-Q100, встроенный экранированный дроссель 2.2 мкГн, C_FF при Vout < 2 В, PG"
            },
            "RPX-4.0-R": {
                "manufacturer": "RECOM Power",
                "package": "QFN-24 (5 mm x 5.5 mm x 4.1 mm)",
                "temp_range": "-40°C to +105°C",
                "topology_en": "Synchronous Buck Module (Integrated Inductor)",
                "topology_ru": "Синхронный Buck модуль (встроенный дроссель)",
                "features_en": "4 A output, integrated 2.2 uH inductor, COT control, PG, UVLO, OCP, OTP",
                "features_ru": "Ток 4 А, встроенный дроссель 2.2 мкГн, управление COT, PG, UVLO, OCP, OTP"
            },
            "RSDW08F-03": {
                "manufacturer": "MEAN WELL",
                "package": "DIP-24 (31.8 mm x 20.3 mm)",
                "temp_range": "-40°C to +85°C (EN50155 Railway)",
                "topology_en": "Isolated Railway DC-DC Module (Fixed 3.3 V)",
                "topology_ru": "Изолированный ж/д DC-DC модуль (фиксир. 3.3 В)",
                "features_en": "EN50155 railway certified, 4:1 input, 1500 VDC isolation, remote ON/OFF, OCP/OVP",
                "features_ru": "Ж/д стандарт EN50155, вход 4:1, изоляция 1500 В DC, вход ON/OFF, защита OCP/OVP"
            },
            "RSK-2412SRUW/H3/ADJ": {
                "manufacturer": "RECOM Power",
                "package": "SIP-8 (21.8 mm x 9.2 mm x 11.1 mm)",
                "temp_range": "-40°C to +95°C",
                "topology_en": "Isolated 8:1 Wide-Input DC-DC Module (TRIM)",
                "topology_ru": "Изолированный DC-DC модуль 8:1 (подстройка TRIM)",
                "features_en": "8:1 ultra-wide input (4.5-36 V), 3000 VDC isolation, TRIM 3.3-17 V, remote CTRL",
                "features_ru": "Сверхширокий вход 8:1 (4.5-36 В), изоляция 3000 В DC, TRIM 3.3-17 В, вход CTRL"
            },
            "SN6507DGQR": {
                "manufacturer": "Texas Instruments",
                "package": "HVSSOP-10 (DGQ, Thermal Pad)",
                "temp_range": "-40°C to +125°C",
                "topology_en": "Isolated Push-Pull Transformer Driver",
                "topology_ru": "Изолированный Push-Pull драйвер трансформатора",
                "features_en": "36 V / 0.5 A push-pull driver, programmable R_CLK, R_ILIM, C_SS, duty-cycle R_DC",
                "features_ru": "Драйвер 36 В / 0.5 А, программируемые R_CLK, R_ILIM, C_SS и скважность R_DC"
            },
            "TPS54561DPR": {
                "manufacturer": "Texas Instruments",
                "package": "WSON-10 (DPR, 4 mm x 4 mm Thermal Pad)",
                "temp_range": "-40°C to +150°C (Tj)",
                "topology_en": "Asynchronous Step-Down Buck (External L1 & D1)",
                "topology_ru": "Асинхронный понижающий Buck (внешн. L1 и D1)",
                "features_en": "Eco-mode pulse skipping, programmable fsw (RT/CLK) & Tss (SS/TR), 60 V / 5 A",
                "features_ru": "Режим Eco-mode, программируемые fsw (RT/CLK) и Tss (SS/TR), 60 В / 5 А"
            },
            "TPSM33606S3QRDNRQ1": {
                "manufacturer": "Texas Instruments",
                "package": "HotRod QFN-11 (RDN, 3.5 mm x 4.5 mm)",
                "temp_range": "-40°C to +125°C (AEC-Q100)",
                "topology_en": "Automotive Synchronous Buck Module (Integrated L1)",
                "topology_ru": "Автомобильный синхронный Buck модуль (встр. L1)",
                "features_en": "AEC-Q100, ultra-low 1.2 uA Iq, integrated 3.3 uH L1, 2.2 MHz, C_VCC=1 uF, PG",
                "features_ru": "AEC-Q100, сверхнизкий Iq 1.2 мкА, встр. дроссель 3.3 мкГн, 2.2 МГц, C_VCC=1 мкФ"
            },
            "TPSM5601R5HEXTRDAR": {
                "manufacturer": "Texas Instruments",
                "package": "QFN-15 (RDA, 5 mm x 5.5 mm)",
                "temp_range": "-55°C to +125°C (Extended Temp)",
                "topology_en": "Synchronous Buck Module (Extended Temp, Integrated L1)",
                "topology_ru": "Синхронный Buck модуль (расш. темп., встр. L1)",
                "features_en": "-55°C..+125°C extended temp, 60 V input, integrated 15 uH L1, 1 MHz, PG",
                "features_ru": "Расширенный диапазон -55..+125°C, вход 60 В, встроенный дроссель 15 мкГн, 1 МГц"
            },
            "TPSM5601R5HRDAR": {
                "manufacturer": "Texas Instruments",
                "package": "HotRod QFN-15 (RDA, 5 mm x 5.5 mm)",
                "temp_range": "-40°C to +125°C",
                "topology_en": "Synchronous Buck HotRod Module (Integrated L1)",
                "topology_ru": "Синхронный Buck модуль HotRod (встр. L1)",
                "features_en": "60 V / 1.5 A HotRod module, integrated 10 uH shielded L1, low EMI, 1 MHz, PG",
                "features_ru": "Модуль HotRod 60 В / 1.5 А, встр. дроссель 10 мкГн, низкие ЭМП, 1 МГц, PG"
            },
            "VDMC25B05": {
                "manufacturer": "Voltbricks",
                "package": "1/32 Brick (23.4 mm x 19.1 mm)",
                "temp_range": "-40°C to +100°C",
                "topology_en": "Isolated DC-DC Brick Module (TRIM Adjustable)",
                "topology_ru": "Изолированный DC-DC модуль 1/32 Brick (TRIM)",
                "features_en": "25 W output, 2000 VDC isolation, TRIM 4.0-5.5 V, remote ON/OFF, OCP/OVP/OTP",
                "features_ru": "Мощность 25 Вт, изоляция 2000 В DC, подстройка 4.0-5.5 В, ON/OFF, OCP/OVP/OTP"
            },
            "VDN5V05": {
                "manufacturer": "Voltbricks",
                "package": "SIP-8 (21.8 mm x 9.6 mm x 11.2 mm)",
                "temp_range": "-40°C to +105°C",
                "topology_en": "Isolated Fixed-Output DC-DC Module (5 V)",
                "topology_ru": "Изолированный DC-DC модуль (фиксир. 5 В)",
                "features_en": "5 W output, 1500 VDC isolation, compact SIP-8, ON/OFF control, short-circuit protection",
                "features_ru": "Мощность 5 Вт, изоляция 1500 В DC, компактный SIP-8, вход ON/OFF, защита от КЗ"
            },
            "VDN5V09": {
                "manufacturer": "Voltbricks",
                "package": "SIP-8 (21.8 mm x 9.6 mm x 11.2 mm)",
                "temp_range": "-40°C to +105°C",
                "topology_en": "Isolated Fixed-Output DC-DC Module (9 V)",
                "topology_ru": "Изолированный DC-DC модуль (фиксир. 9 В)",
                "features_en": "5 W output, 1500 VDC isolation, 600 kHz, compact SIP-8, ON/OFF control",
                "features_ru": "Мощность 5 Вт, изоляция 1500 В DC, 600 кГц, компактный SIP-8, вход ON/OFF"
            },
            "VDR10V05": {
                "manufacturer": "Voltbricks",
                "package": "DIP-24 / Shielded Metal Case (10 W)",
                "temp_range": "-40°C to +100°C",
                "topology_en": "Isolated Fixed-Output DC-DC Module (5 V)",
                "topology_ru": "Изолированный DC-DC модуль (фиксир. 5 В)",
                "features_en": "10 W output, 750 VDC isolation, 10 nF EMI Y-cap, remote ON/OFF, OCP/SCP",
                "features_ru": "Мощность 10 Вт, изоляция 750 В DC, Y-конд. 10 нФ, вход ON/OFF, защита от КЗ"
            },
            "VDR250V09": {
                "manufacturer": "Voltbricks",
                "package": "High-Power Copper-Flange Case (250 W)",
                "temp_range": "-40°C to +100°C (Baseplate)",
                "topology_en": "High-Power Isolated DC-DC Module (9 V)",
                "topology_ru": "Мощный изолированный DC-DC модуль (9 В)",
                "features_en": "250 W / 27.7 A output, 750 VDC isolation, copper flange heatsink mount, 10 nF Y-cap",
                "features_ru": "Мощность 250 Вт / 27.7 А, изоляция 750 В DC, медный фланец под радиатор, Y-конд. 10 нФ"
            },
            "VDRI10W05": {
                "manufacturer": "Voltbricks",
                "package": "DIP-16 (23.8 mm x 13.7 mm)",
                "temp_range": "-40°C to +100°C",
                "topology_en": "Isolated 4:1 Wide-Input DC-DC Module (5 V)",
                "topology_ru": "Изолированный DC-DC модуль 4:1 (фиксир. 5 В)",
                "features_en": "18-75 V wide input (4:1), 10 W, 1500 VDC isolation, 3.3 nF Y-cap, ON/OFF",
                "features_ru": "Широкий вход 18-75 В (4:1), 10 Вт, изоляция 1500 В DC, Y-конд. 3.3 нФ, ON/OFF"
            },
            "VDV50-1E12": {
                "manufacturer": "Voltbricks",
                "package": "Low-Profile Metal Case (50 W)",
                "temp_range": "-40°C to +100°C",
                "topology_en": "Ultra-Wide Input Isolated DC-DC Module (TRIM)",
                "topology_ru": "Изолированный DC-DC модуль со сверхшироким входом (TRIM)",
                "features_en": "9-70 V input, 50 W / 4.16 A, 500 VAC isolation, TRIM ±5% (11.4-12.6 V), 4.7 nF Y-cap",
                "features_ru": "Вход 9-70 В, 50 Вт / 4.16 А, изоляция 500 В AC, TRIM ±5% (11.4-12.6 В), Y-конд. 4.7 нФ"
            },
            "ADM7150ACPZ-3.3": {
                "manufacturer": "Analog Devices",
                "package": "LFCSP-8 (3 mm x 3 mm, Exposed Pad)",
                "temp_range": "-40°C to +125°C",
                "topology_en": "Ultralow-Noise High-PSRR RF Linear LDO",
                "topology_ru": "Ультрамалошумящий RF линейный LDO (высокий PSRR)",
                "features_en": "1.0 uVrms output noise, >90 dB PSRR, requires C_REG/C_BYP=10 uF and C_REF=1 uF",
                "features_ru": "Шум 1.0 мкВrms, PSRR >90 дБ, требуются C_REG/C_BYP=10 мкФ и C_REF=1 мкФ"
            },
            "ADM7172ACPZ-3.3-R7": {
                "manufacturer": "Analog Devices",
                "package": "LFCSP-8 (3 mm x 3 mm, Exposed Pad)",
                "temp_range": "-40°C to +125°C",
                "topology_en": "High-PSRR Low-Noise Linear LDO (Adj. Soft-Start)",
                "topology_ru": "Малошумящий линейный LDO (настраиваемый мягкий пуск)",
                "features_en": "2 A output, 172 mV dropout, programmable C_SS soft-start, SENSE pin, 5 uVrms noise",
                "features_ru": "Ток 2 А, падение 172 мВ, внешний C_SS, вывод SENSE, низкий шум 5 мкВrms"
            },
            "BD33HC5VEFJ-ME2": {
                "manufacturer": "ROHM Semiconductor",
                "package": "HTSOP-J8 (Exposed Thermal Pad)",
                "temp_range": "-40°C to +125°C (AEC-Q100)",
                "topology_en": "Automotive Fixed-Output Linear LDO",
                "topology_ru": "Автомобильный линейный LDO (фиксир. выход)",
                "features_en": "AEC-Q100 automotive grade, 1.5 A output, EN pin, OCP and thermal shutdown (TSD)",
                "features_ru": "Автомобильный AEC-Q100, ток 1.5 А, вход EN, защита от перегрузки по току и перегрева"
            },
            "HX1118D-5033RG": {
                "manufacturer": "HGC",
                "package": "ESOP-8 (Exposed Thermal Pad)",
                "temp_range": "-40°C to +125°C",
                "topology_en": "Dual Fixed-Output Linear LDO (5.0 V & 3.3 V)",
                "topology_ru": "Двойной линейный LDO (фиксир. 5.0 В и 3.3 В)",
                "features_en": "Two independent 1 A fixed rails (5.0 V / 3.3 V), current limit & thermal protection",
                "features_ru": "Два независимых канала по 1 А (5.0 В / 3.3 В), ограничение тока и термозащита"
            },
            "LT3030HUFD": {
                "manufacturer": "Analog Devices",
                "package": "QFN-28 (4 mm x 5 mm, Exposed Pad)",
                "temp_range": "-40°C to +150°C (H-Grade)",
                "topology_en": "Dual Adjustable Low-Noise Linear LDO",
                "topology_ru": "Двойной регулируемый малошумящий линейный LDO",
                "features_en": "Dual independent 750 mA / 250 mA channels, Vref=1.22 V, independent SHDN1/SHDN2",
                "features_ru": "Два независимых канала 750 мА / 250 мА, Vref=1.22 В, раздельные SHDN1/SHDN2"
            },
            "MCP1700T-1802E/TT": {
                "manufacturer": "Microchip",
                "package": "SOT-23-3 (3-Pin)",
                "temp_range": "-40°C to +125°C",
                "topology_en": "Ultralow-Iq Fixed Linear LDO (1.8 V)",
                "topology_ru": "Линейный LDO со сверхнизким Iq (фиксир. 1.8 В)",
                "features_en": "1.6 uA quiescent current, 150 mV dropout, stable with 1 uF ceramic Cin/Cout, 3-pin",
                "features_ru": "Ток потребления 1.6 мкА, падение 150 мВ, стабилен с 1 мкФ керамикой, 3 вывода"
            },
            "MCP1700T-3302E/TT": {
                "manufacturer": "Microchip",
                "package": "SOT-23-3 (3-Pin)",
                "temp_range": "-40°C to +125°C",
                "topology_en": "Ultralow-Iq Fixed Linear LDO (3.3 V)",
                "topology_ru": "Линейный LDO со сверхнизким Iq (фиксир. 3.3 В)",
                "features_en": "1.6 uA quiescent current, 178 mV dropout, 250 mA max, stable with 1 uF ceramic caps",
                "features_ru": "Ток потребления 1.6 мкА, падение 178 мВ, до 250 мА, стабилен с 1 мкФ керамикой"
            },
            "NCV8187AMLE330TCG": {
                "manufacturer": "onsemi",
                "package": "DFNW8 (3 mm x 3 mm, Wettable Flank)",
                "temp_range": "-40°C to +125°C (AEC-Q100)",
                "topology_en": "Automotive Ultra-Low-Dropout Linear LDO (3.3 V)",
                "topology_ru": "Автомобильный LDO со сверхмалым падением (3.3 В)",
                "features_en": "AEC-Q100, 135 mV dropout @ 1 A, 30 uA Iq, open-drain Power Good (PG), EN pin",
                "features_ru": "AEC-Q100, падение 135 мВ при 1 А, Iq 30 мкА, выход Power Good (PG), вход EN"
            },
            "TLE4473GV53AUMA2": {
                "manufacturer": "Infineon Technologies",
                "package": "PG-DSO-12 (Exposed Thermal Pad)",
                "temp_range": "-40°C to +150°C (AEC-Q100)",
                "topology_en": "Automotive Dual Fixed-Output Linear LDO (3.3 V / 5.0 V)",
                "topology_ru": "Автомобильный двойной LDO (фиксир. 3.3 В / 5.0 В)",
                "features_en": "42 V automotive input, dual rails (3.3 V @ 300 mA & 5.0 V @ 180 mA), independent EN",
                "features_ru": "Автом. вход до 42 В, 2 выхода (3.3 В / 300 мА и 5.0 В / 180 мА), раздельные EN"
            },
            "TPS70936QDBVRQ1": {
                "manufacturer": "Texas Instruments",
                "package": "SOT-23-5 (DBV)",
                "temp_range": "-40°C to +125°C (AEC-Q100)",
                "topology_en": "High-Voltage Ultra-Low-Iq Automotive Linear LDO",
                "topology_ru": "Высоковольтный автом. LDO со сверхнизким Iq",
                "features_en": "30 V input rating, 1.4 uA Iq, reverse-current protection, EN internal pull-up (<=6.5 V)",
                "features_ru": "Вход до 30 В, Iq 1.4 мкА, защита от обратного тока, EN с внутр. подтяжкой (<=6.5 В)"
            },
            "XC6206P182MR": {
                "manufacturer": "UMW",
                "package": "SOT-23-3 (3-Pin)",
                "temp_range": "-40°C to +85°C",
                "topology_en": "Low-Power CMOS Fixed Linear LDO (1.8 V)",
                "topology_ru": "Малопотребляющий КМОП линейный LDO (фиксир. 1.8 В)",
                "features_en": "Ultra-compact 3-pin SOT-23, 7 uA Iq, 200 mV dropout, 250 mA max, current limiting",
                "features_ru": "Компактный 3-выв. SOT-23, Iq 7 мкА, падение 200 мВ, до 250 мА, защита по току"
            }
        }

    def build_ic_specs_rows(self, ic_name, lang=None):
        """Build an ordered list of (parameter, value) technical specification tuples for an IC."""
        active_lang = lang or self.lang
        t = self.translations[active_lang]
        sp = t["specs_labels"]
        cfg = self.ic_profiles[ic_name]
        meta = self.ic_datasheet_meta[ic_name]

        u_v = t["sch_unit_v"]
        u_mv = t["sch_unit_mv"]
        u_a = t["sch_unit_a"]
        u_khz = t["sch_unit_khz"]
        u_ms = t["sch_unit_ms"]
        u_uh = t["sch_unit_uh"]
        u_uf = t["sch_unit_uf"]
        u_w = t["sch_unit_w"]
        u_mohm = sp["unit_mohm"]
        u_degc = sp["unit_degc"]

        is_dual = cfg.get("is_dual_output", False)
        is_iso = cfg.get("is_isolated_module", False)
        is_pp = cfg.get("is_push_pull_driver", False)

        rows = [
            (sp["part_number"], f"{ic_name} ({cfg['regulator_type']})"),
            (sp["manufacturer"], meta["manufacturer"]),
            (sp["regulator_type"], cfg["regulator_type"]),
            (sp["topology"], meta["topology_ru"] if active_lang == "ru" else meta["topology_en"]),
            (sp["package"], meta["package"]),
            (sp["temp_range"], meta["temp_range"]),
            (sp["vin_range"], f"{cfg['vin_min_lim']} - {cfg['vin_max_lim']} {u_v}")
        ]

        if is_dual:
            if cfg["fixed_vout"]:
                vout_val = (
                    f"CH1: {cfg['def_vout']:.2f} {u_v} ({sp['fixed']}) | "
                    f"CH2: {cfg['def_vout2']:.2f} {u_v} ({sp['fixed']})"
                )
            else:
                vout_val = (
                    f"CH1: {cfg['vout_min_lim']}-{cfg['vout_max_lim']} {u_v} | "
                    f"CH2: {cfg['vout2_min_lim']}-{cfg['vout2_max_lim']} {u_v}"
                )
        elif cfg["fixed_vout"]:
            vout_val = f"{cfg['def_vout']:.2f} {u_v} ({sp['fixed']})"
        elif is_iso and cfg.get("trim_mode"):
            vout_val = f"{cfg['vout_min_lim']} - {cfg['vout_max_lim']} {u_v} ({sp['nominal']}: {cfg['def_vout']} {u_v}, TRIM)"
        else:
            vout_val = f"{cfg['vout_min_lim']} - {cfg['vout_max_lim']} {u_v} ({sp['adjustable']})"
        rows.append((sp["vout_range"], vout_val))

        if is_dual:
            iout_val = f"CH1: {cfg['iout_max_lim']} {u_a} | CH2: {cfg['iout2_max_lim']} {u_a}"
            p_max_nom = cfg["def_vout"] * cfg["iout_max_lim"] + cfg["def_vout2"] * cfg["iout2_max_lim"]
        else:
            iout_val = f"{cfg['iout_max_lim']} {u_a}"
            p_max_nom = cfg["def_vout"] * cfg["iout_max_lim"]
        rows.append((sp["iout_max"], iout_val))
        rows.append((sp["pout_nom_max"], f"{p_max_nom:.1f} {u_w}" if p_max_nom >= 10 else f"{p_max_nom:.2f} {u_w}"))

        if cfg["is_ldo"]:
            fsw_val = sp["ldo_dc"]
        elif cfg["fixed_fsw"]:
            fsw_val = f"{cfg['def_fsw']:.0f} {u_khz} ({sp['fixed']})"
        else:
            fsw_val = f"{cfg['fsw_min_lim']:.0f} - {cfg['fsw_max_lim']:.0f} {u_khz} ({sp['programmable']})"
        rows.append((sp["fsw"], fsw_val))

        if cfg["is_ldo"]:
            vdo = cfg["v_dropout"]
            rows.append((sp["v_dropout"], f"{round(vdo * 1000)} {u_mv} ({vdo:.3f} {u_v})"))

        if is_iso:
            iso_v = cfg.get("isolation_vdc", 1500)
            iso_u = cfg.get("isolation_unit", "VDC")
            rows.append((sp["isolation"], f"{iso_v} {iso_u}"))

        if cfg["has_integrated_inductor"]:
            rows.append((sp["integrated_l"], f"{cfg['l_int_uh']:.1f} {u_uh} ({sp['internal']})"))

        if not cfg["fixed_vout"] and not is_iso and not is_pp and cfg["vref"] > 0:
            rows.append((sp["vref"], f"{cfg['vref']} {u_v}"))

        if not cfg["is_ldo"] and not is_iso and cfg["rds_on"] > 0:
            if cfg["is_synchronous"] and cfg["rds_ls"] > 0:
                rds_txt = f"HS: {round(cfg['rds_on'] * 1000)} {u_mohm} / LS: {round(cfg['rds_ls'] * 1000)} {u_mohm}"
            else:
                rds_txt = f"{round(cfg['rds_on'] * 1000)} {u_mohm}"
            rows.append((sp["rds_on"], rds_txt))

        iq = cfg["i_q"]
        if iq < 1e-3:
            iq_ua = iq * 1e6
            iq_str = f"{iq_ua:.1f} {'мкА' if active_lang == 'ru' else 'uA'}" if iq_ua < 10 else f"{round(iq_ua)} {'мкА' if active_lang == 'ru' else 'uA'}"
        else:
            iq_ma = iq * 1e3
            iq_str = f"{iq_ma:.1f} {'мА' if active_lang == 'ru' else 'mA'}" if iq_ma < 10 else f"{iq_ma:.0f} {'мА' if active_lang == 'ru' else 'mA'}"
        rows.append((sp["quiescent_current"], iq_str))

        if cfg["internal_ss"]:
            ss_val = f"{sp['internal']} (~{cfg['def_tss']} {u_ms})"
        else:
            ss_val = f"{cfg['tss_min_lim']} - {cfg['tss_max_lim']} {u_ms} ({sp['programmable']})"
        rows.append((sp["soft_start"], ss_val))

        if is_dual:
            cout_str = f"{cfg['cout_min_floor']} / {cfg.get('cout2_min_floor', cfg['cout_min_floor'])} {u_uf}"
        elif cfg["cout_min_floor"] > 0:
            cout_str = f"{cfg['cout_min_floor']} {u_uf}"
        else:
            cout_str = sp["calculated"]
        rows.append((sp["min_caps"], f"Cin >= {cfg['cin_min_floor']} {u_uf} | Cout >= {cout_str}"))

        rows.append((sp["r_theta_ja"], f"{cfg['r_theta_base']:.1f} {u_degc}/{u_w}"))
        rows.append((sp["features"], meta["features_ru"] if active_lang == "ru" else meta["features_en"]))
        return rows

    def show_ic_specs_window(self):
        """Open a themed dialog window displaying the technical specifications table for the selected IC."""
        t = self.translations[self.lang]
        palette = self.get_theme_palette()
        ic_name = self.get_selected_ic_name()
        ic_label_full = self.ic_var.get()
        rows = self.build_ic_specs_rows(ic_name, self.lang)

        win = tk.Toplevel(self.root)
        win.title(t["specs_win_title"].format(ic=ic_label_full))
        win.geometry("760x580+80+60")
        win.configure(bg=palette["bg"])
        win.transient(self.root)

        header = tk.Label(
            win,
            text=t["specs_win_title"].format(ic=ic_label_full),
            bg=palette["specs_header_bg"],
            fg=palette["specs_header_fg"],
            font=("Segoe UI", 11, "bold"),
            anchor="w",
            padx=14,
            pady=10
        )
        header.pack(fill=tk.X)

        table_frame = tk.Frame(win, bg=palette["bg"])
        table_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        tree = ttk.Treeview(
            table_frame,
            columns=("param", "value"),
            show="headings",
            style="Specs.Treeview"
        )
        tree.heading("param", text=t["specs_col_param"], anchor="w")
        tree.heading("value", text=t["specs_col_value"], anchor="w")
        tree.column("param", width=270, anchor="w", stretch=False)
        tree.column("value", width=445, anchor="w", stretch=True)

        yscroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=yscroll.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        yscroll.pack(side=tk.RIGHT, fill=tk.Y)

        tree.tag_configure("even", background=palette["tree_even_bg"], foreground=palette["tree_fg"])
        tree.tag_configure("odd", background=palette["tree_odd_bg"], foreground=palette["tree_fg"])

        for idx, (param, val) in enumerate(rows):
            tag = "even" if idx % 2 == 0 else "odd"
            tree.insert("", tk.END, values=(param, val), tags=(tag,))

        footer = tk.Frame(win, bg=palette["bg"])
        footer.pack(fill=tk.X, padx=12, pady=(0, 12))
        btn_close = tk.Button(
            footer,
            text=t["specs_btn_close"],
            bg=palette["blue"],
            fg="#FFFFFF",
            activebackground=palette["blue_active"],
            activeforeground="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            padx=18,
            pady=6,
            cursor="hand2",
            command=win.destroy
        )
        btn_close.pack(side=tk.RIGHT)
        win.bind("<Escape>", lambda _e: win.destroy())

    def draw_ic_specs_page(self, fig, ic_name, ic_label_full, t):
        """Render the IC technical specifications table onto an A4 Matplotlib figure for PDF export."""
        rows = self.build_ic_specs_rows(ic_name, self.lang)
        fig.text(
            0.06, 0.955,
            t["pdf_specs_title"].format(ic=ic_label_full),
            fontsize=13, fontweight="bold", color="#000000", family="DejaVu Sans"
        )
        ax_tbl = fig.add_axes([0.06, 0.06, 0.88, 0.865])
        ax_tbl.axis("off")

        cell_text = []
        for param, val in rows:
            wrapped_param = "\n".join(textwrap.wrap(param, width=28))
            wrapped_val = "\n".join(textwrap.wrap(val, width=48))
            cell_text.append([wrapped_param, wrapped_val])

        table = ax_tbl.table(
            cellText=cell_text,
            colLabels=[t["specs_col_param"], t["specs_col_value"]],
            colWidths=[0.36, 0.64],
            cellLoc="left",
            colLoc="left",
            loc="upper center"
        )
        table.auto_set_font_size(False)
        table.set_fontsize(8.5)

        for (r_idx, c_idx), cell in table.get_celld().items():
            cell.set_edgecolor("#CBD5E1")
            cell.set_linewidth(0.8)
            if r_idx == 0:
                cell.set_facecolor("#0F172A")
                cell.get_text().set_color("#FFFFFF")
                cell.get_text().set_fontweight("bold")
                cell.get_text().set_family("DejaVu Sans")
                cell.set_height(0.042)
            else:
                cell.set_facecolor("#FFFFFF" if r_idx % 2 == 1 else "#F8FAFC")
                cell.get_text().set_color("#0F172A" if c_idx == 1 else "#334155")
                cell.get_text().set_family("DejaVu Sans Mono" if c_idx == 1 else "DejaVu Sans")
                if c_idx == 0:
                    cell.get_text().set_fontweight("bold")
                n_lines = max(cell_text[r_idx - 1][0].count("\n"), cell_text[r_idx - 1][1].count("\n")) + 1
                cell.set_height(0.038 if n_lines == 1 else 0.038 + 0.018 * (n_lines - 1))

    def export_pdf_report(self):
        """Generate and save a 4-page PDF engineering report containing results, IC technical specs, plots, and schematic."""
        t = self.translations[self.lang]
        if self.is_cleared or not self.last_output_lines or self.last_plot_data is None:
            self.calculate()
            if self.is_cleared or not self.last_output_lines or self.last_plot_data is None:
                return

        ic_name = self.get_selected_ic_name()
        ic_label_full = self.ic_var.get()
        file_path = filedialog.asksaveasfilename(
            title=t["pdf_dialog_title"],
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"{ic_name}_Report.pdf"
        )
        if not file_path:
            return

        try:
            load_pct, eff_arr, iin_arr, pd_arr = self.last_plot_data
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            ic_cfg = self.ic_profiles[ic_name]
            is_dual = ic_cfg.get("is_dual_output", False)
            input_summary = [
                f"   • {t['ic_label']} {ic_label_full}",
                f"   • {t['vin_min']} {self.vin_min_var.get():.2f}",
                f"   • {t['vin_nom']} {self.vin_nom_var.get():.2f}",
                f"   • {t['vin_max']} {self.vin_max_var.get():.2f}",
                f"   • {t['vout1'] if is_dual else t['vout']} {self.vout_var.get():.2f}",
                f"   • {t['iout1'] if is_dual else t['iout']} {self.iout_var.get():.2f}",
            ]
            if is_dual:
                input_summary.extend([
                    f"   • {t['vout2']} {self.vout2_var.get():.2f}",
                    f"   • {t['iout2']} {self.iout2_var.get():.2f}",
                ])
            input_summary.extend([
                f"   • {t['fsw']} {self.fsw_var.get():.2f}",
                f"   • {t['tss']} {self.tss_var.get():.2f}",
                f"   • {t['layers_label']} {self.layers_var.get()} | {t['copper_label']} {self.copper_var.get()}"
            ])

            with PdfPages(file_path) as pdf:
                # Page 1: Summary, Input Parameters, and All Calculation Results
                fig_page1 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor="#FFFFFF")
                fig_page1.text(0.06, 0.95, t["pdf_report_title"].format(ic=ic_name), fontsize=13, fontweight="bold",
                               color="#000000", family="DejaVu Sans")
                fig_page1.text(
                    0.06, 0.925,
                    t["pdf_meta_line"].format(
                        author=self.author_name,
                        emails=self.author_emails,
                        version=self.app_version,
                        date=timestamp
                    ),
                    fontsize=8, color="#333333", family="DejaVu Sans"
                )

                body_text = (
                    t["pdf_inputs_header"] + "\n"
                    + "\n".join(input_summary) + "\n\n"
                    + t["pdf_results_header"] + "\n"
                    + "\n".join(self.last_output_lines)
                )
                fig_page1.text(0.06, 0.895, body_text, fontsize=8.5, color="#000000",
                               family="DejaVu Sans Mono", va="top")
                pdf.savefig(fig_page1)

                # Page 2: IC Technical Specifications Table
                fig_page_specs = Figure(figsize=(8.27, 11.69), dpi=150, facecolor="#FFFFFF")
                self.draw_ic_specs_page(fig_page_specs, ic_name, ic_label_full, t)
                pdf.savefig(fig_page_specs)

                # Page 3: All 3 Converter Performance Plots
                fig_page2 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor="#FFFFFF")
                fig_page2.suptitle(t["pdf_plots_title"].format(ic=ic_name), fontsize=12, fontweight="bold",
                                   color="#000000", y=0.97, family="DejaVu Sans")

                ax1 = fig_page2.add_subplot(311, facecolor="#FFFFFF")
                ax1.plot(load_pct, eff_arr, color="#16A34A", linewidth=2.0)
                ax1.set_title(t["plot_eff_title"].format(ic=ic_name), fontsize=10, fontweight="bold", color="#000000")
                ax1.set_xlabel(t["plot_xlabel"], fontsize=9, color="#000000")
                ax1.set_ylabel(t["plot_eff_ylabel"], fontsize=9, color="#000000")
                ax1.set_xlim(0, 100)
                ax1.set_ylim(0, 100)
                ax1.grid(True, linestyle="--", alpha=0.6, color="#AAAAAA")

                ax2 = fig_page2.add_subplot(312, facecolor="#FFFFFF")
                ax2.plot(load_pct, iin_arr, color=self.blue_color, linewidth=2.0)
                ax2.set_title(t["plot_iin_title"].format(ic=ic_name), fontsize=10, fontweight="bold", color="#000000")
                ax2.set_xlabel(t["plot_xlabel"], fontsize=9, color="#000000")
                ax2.set_ylabel(t["plot_iin_ylabel"], fontsize=9, color="#000000")
                ax2.set_xlim(0, 100)
                ax2.grid(True, linestyle="--", alpha=0.6, color="#AAAAAA")

                ax3 = fig_page2.add_subplot(313, facecolor="#FFFFFF")
                ax3.plot(load_pct, pd_arr, color="#DC2626", linewidth=2.0)
                ax3.set_title(t["plot_pd_title"].format(ic=ic_name), fontsize=10, fontweight="bold", color="#000000")
                ax3.set_xlabel(t["plot_xlabel"], fontsize=9, color="#000000")
                ax3.set_ylabel(t["plot_pd_ylabel"], fontsize=9, color="#000000")
                ax3.set_xlim(0, 100)
                ax3.grid(True, linestyle="--", alpha=0.6, color="#AAAAAA")

                fig_page2.tight_layout(rect=[0.03, 0.03, 0.97, 0.94], pad=2.0)
                pdf.savefig(fig_page2)

                # Page 4: Typical Application Schematic with Calculated Component Values
                if self.last_schematic_data is not None:
                    fig_page3 = Figure(figsize=(11.69, 8.27), dpi=150, facecolor="#FFFFFF")
                    ax_sch = fig_page3.add_axes([0.02, 0.03, 0.96, 0.94])
                    self.draw_schematic_on_axes(ax_sch, self.last_schematic_data, t)
                    pdf.savefig(fig_page3)

            messagebox.showinfo(t["pdf_saved_title"], t["pdf_saved_msg"].format(file_path))
        except Exception as exc:
            messagebox.showerror(t["pdf_error_title"], t["pdf_error_msg"].format(exc))

    def draw_schematic_on_axes(self, ax, data, t):
        """Render the typical application schematic diagram with calculated values onto a Matplotlib axes."""
        ax.clear()
        ax.set_xlim(0, 1600)
        ax.set_ylim(0, 960)
        ax.invert_yaxis()
        ax.axis("off")
        ax.set_facecolor("#FFFFFF")

        ic_name = data["ic_name"]
        ic_label_full = data["ic_label_full"]
        ic_cfg = data["ic_cfg"]

        c_wire = "#0F172A"
        c_power = "#0055FF"
        c_ic_fill = "#F1F5F9"
        c_value = "#0044CC"
        c_muted = "#475569"
        c_fb = "#0284C7"

        def wire(pts, color=c_wire, lw=2.0):
            """Draw a polyline schematic wire connecting the given (x, y) coordinates."""
            xs = [pt[0] for pt in pts]
            ys = [pt[1] for pt in pts]
            ax.plot(xs, ys, color=color, linewidth=lw, solid_capstyle="round", solid_joinstyle="round", zorder=2)

        def junction(x, y, color=c_wire):
            """Draw a filled electrical connection node dot at (x, y)."""
            ax.add_patch(patches.Circle((x, y), 5.5, facecolor=color, edgecolor=color, zorder=5))

        def port(x, y, color=c_power):
            """Draw a hollow terminal port circle at (x, y)."""
            ax.add_patch(patches.Circle((x, y), 8.5, facecolor="#FFFFFF", edgecolor=color, linewidth=2.2, zorder=6))

        def gnd(x, y):
            """Draw a standard three-bar ground symbol anchored at (x, y)."""
            wire([(x, y), (x, y + 14)], c_wire, 1.8)
            wire([(x - 18, y + 14), (x + 18, y + 14)], c_wire, 1.8)
            wire([(x - 12, y + 22), (x + 12, y + 22)], c_wire, 1.8)
            wire([(x - 6, y + 30), (x + 6, y + 30)], c_wire, 1.8)

        def cap_v(x, y_top, y_bot, side, des, val1, val2=None, y_center=None):
            """Draw a vertical capacitor symbol with designator and value annotations."""
            ym = y_center if y_center is not None else (y_top + y_bot) / 2.0
            gap = 8.0
            ph = 22.0
            wire([(x, y_top), (x, ym - gap)], c_wire, 1.8)
            wire([(x, ym + gap), (x, y_bot)], c_wire, 1.8)
            wire([(x - ph, ym - gap), (x + ph, ym - gap)], c_wire, 2.4)
            wire([(x - ph, ym + gap), (x + ph, ym + gap)], c_wire, 2.4)
            tx = x - 28 if side == "left" else x + 28
            ha = "right" if side == "left" else "left"
            ax.text(tx, ym - 15, des, fontsize=8.8, fontweight="bold", color=c_wire, ha=ha, va="center", family="DejaVu Sans")
            ax.text(tx, ym + 6, val1, fontsize=8.2, fontweight="bold", color=c_value, ha=ha, va="center", family="DejaVu Sans Mono")
            if val2:
                ax.text(tx, ym + 27, val2, fontsize=7.2, color=c_muted, ha=ha, va="center", family="DejaVu Sans Mono")

        def cap_h(x_left, x_right, y, des, val1):
            """Draw a horizontal capacitor symbol with centered labels above the plates."""
            xm = (x_left + x_right) / 2.0
            gap = 7.0
            ph = 18.0
            wire([(x_left, y), (xm - gap, y)], c_wire, 1.8)
            wire([(xm + gap, y), (x_right, y)], c_wire, 1.8)
            wire([(xm - gap, y - ph), (xm - gap, y + ph)], c_wire, 2.2)
            wire([(xm + gap, y - ph), (xm + gap, y + ph)], c_wire, 2.2)
            ax.text(xm, y - 40, des, fontsize=8.5, fontweight="bold", color=c_wire, ha="center", va="center", family="DejaVu Sans")
            ax.text(xm, y - 22, val1, fontsize=8, fontweight="bold", color=c_value, ha="center", va="center", family="DejaVu Sans Mono")

        def res_v(x, y_top, y_bot, side, des, val1, val2=None, body_h=66.0):
            """Draw a vertical IEC rectangular resistor symbol with side labels."""
            ym = (y_top + y_bot) / 2.0
            bh = body_h
            bw = 24.0
            wire([(x, y_top), (x, ym - bh / 2.0)], c_wire, 1.8)
            wire([(x, ym + bh / 2.0), (x, y_bot)], c_wire, 1.8)
            ax.add_patch(patches.Rectangle((x - bw / 2.0, ym - bh / 2.0), bw, bh,
                                           facecolor="#FFFFFF", edgecolor=c_wire, linewidth=1.9, zorder=3))
            tx = x - 18 if side == "left" else x + 18
            ha = "right" if side == "left" else "left"
            ax.text(tx, ym - 11, des, fontsize=8.5, fontweight="bold", color=c_wire, ha=ha, va="center", family="DejaVu Sans")
            ax.text(tx, ym + 10, val1, fontsize=8.2, fontweight="bold", color=c_value, ha=ha, va="center", family="DejaVu Sans Mono")
            if val2:
                ax.text(tx, ym + 29, val2, fontsize=7.2, color=c_muted, ha=ha, va="center", family="DejaVu Sans Mono")

        def inductor_h(x_left, x_right, y, des, val1, val2=None):
            """Draw a horizontal shielded power inductor symbol with coil arcs and core bars."""
            coils = 4
            rad = 16.0
            total_w = coils * 2.0 * rad
            xm = (x_left + x_right) / 2.0
            sx = xm - total_w / 2.0
            ex = xm + total_w / 2.0
            wire([(x_left, y), (sx, y)], c_power, 2.3)
            wire([(ex, y), (x_right, y)], c_power, 2.3)
            for i in range(coils):
                cx = sx + rad + i * 2.0 * rad
                theta = np.linspace(np.pi, 0.0, 24)
                ax.plot(cx + rad * np.cos(theta), y - rad * np.sin(theta), color=c_power, linewidth=2.3, zorder=3)
            wire([(sx, y - rad - 8), (ex, y - rad - 8)], c_wire, 1.5)
            wire([(sx, y - rad - 14), (ex, y - rad - 14)], c_wire, 1.5)
            ax.text(xm, y - 62, des, fontsize=8.8, fontweight="bold", color=c_wire, ha="center", va="center", family="DejaVu Sans")
            ax.text(xm, y - 41, val1, fontsize=8.2, fontweight="bold", color=c_value, ha="center", va="center", family="DejaVu Sans Mono")
            if val2:
                ax.text(xm, y + 28, val2, fontsize=7.2, color=c_muted, ha="center", va="center", family="DejaVu Sans Mono")

        def schottky_up(x, y_top, y_bot, des, val1, val2=None):
            """Draw a vertical upward-pointing freewheeling Schottky diode symbol."""
            ym = (y_top + y_bot) / 2.0
            th = 30.0
            tw = 19.0
            wire([(x, y_top), (x, ym - th / 2.0)], c_wire, 1.8)
            wire([(x, ym + th / 2.0), (x, y_bot)], c_wire, 1.8)
            tri = patches.Polygon([(x, ym - th / 2.0), (x - tw, ym + th / 2.0), (x + tw, ym + th / 2.0)],
                                  closed=True, facecolor="#FFFFFF", edgecolor=c_wire, linewidth=1.9, zorder=3)
            ax.add_patch(tri)
            ybar = ym - th / 2.0
            wire([(x - tw, ybar + 6), (x - tw, ybar), (x + tw, ybar), (x + tw, ybar - 6)], c_wire, 1.9)
            ax.text(x + 26, ym - 14, des, fontsize=8.5, fontweight="bold", color=c_wire, ha="left", va="center", family="DejaVu Sans")
            ax.text(x + 26, ym + 7, val1, fontsize=7.8, fontweight="bold", color=c_value, ha="left", va="center", family="DejaVu Sans Mono")
            if val2:
                ax.text(x + 26, ym + 28, val2, fontsize=7.2, color=c_muted, ha="left", va="center", family="DejaVu Sans Mono")

        def schottky_right(x_left, x_right, y, label_pos, des, val1):
            """Draw a horizontal right-pointing secondary rectifier Schottky diode symbol."""
            xm = (x_left + x_right) / 2.0
            tw = 30.0
            th = 18.0
            wire([(x_left, y), (xm - tw / 2.0, y)], c_power, 2.0)
            wire([(xm + tw / 2.0, y), (x_right, y)], c_power, 2.0)
            tri = patches.Polygon([(xm + tw / 2.0, y), (xm - tw / 2.0, y - th), (xm - tw / 2.0, y + th)],
                                  closed=True, facecolor="#FFFFFF", edgecolor=c_wire, linewidth=1.9, zorder=3)
            ax.add_patch(tri)
            xbar = xm + tw / 2.0
            wire([(xbar - 6, y - th), (xbar, y - th), (xbar, y + th), (xbar + 6, y + th)], c_wire, 1.9)
            y_des = y - 48 if label_pos == "above" else y + 40
            y_val = y - 26 if label_pos == "above" else y + 62
            ax.text(xm, y_des, des, fontsize=8.5, fontweight="bold", color=c_wire, ha="center", va="center", family="DejaVu Sans")
            ax.text(xm, y_val, val1, fontsize=7.5, fontweight="bold", color=c_value, ha="center", va="center", family="DejaVu Sans Mono")

        def ic_box(x, y, w, h, title, sub, left_pins, right_pins, bot_pins, badges=None, badge_offset_y=106):
            """Draw the main IC package rectangle with header bar, pin names, and internal spec badges."""
            ax.add_patch(patches.Rectangle((x, y), w, h, facecolor=c_ic_fill, edgecolor=c_wire, linewidth=2.2, zorder=3))
            ax.add_patch(patches.Rectangle((x, y), w, 52, facecolor="#0B1120", edgecolor=c_wire, linewidth=1.0, zorder=4))
            ax.text(x + w / 2.0, y + 26, title, fontsize=9.2, fontweight="bold", color="#FFFFFF",
                    ha="center", va="center", family="DejaVu Sans Mono", zorder=5)
            ax.text(x + w / 2.0, y + 74, sub, fontsize=7.6, color=c_muted,
                    ha="center", va="center", family="DejaVu Sans", zorder=5)
            if badges:
                pad_x = 84 if w >= 380 else 66
                bx, bw, by = x + pad_x, w - pad_x * 2, y + badge_offset_y
                bh = len(badges) * 30 + 20
                ax.add_patch(patches.Rectangle((bx, by), bw, bh, facecolor="#FFFFFF", edgecolor="#94A3B8",
                                               linewidth=1.2, linestyle="--", zorder=4))
                for idx_b, line_b in enumerate(badges):
                    ax.text(x + w / 2.0, by + 24 + idx_b * 30, line_b, fontsize=7.4, fontweight="bold",
                            color=c_value, ha="center", va="center", family="DejaVu Sans Mono", zorder=5)
            for lbl, py in left_pins:
                ax.text(x + 10, py, lbl, fontsize=7.5, fontweight="bold", color=c_wire,
                        ha="left", va="center", family="DejaVu Sans Mono", zorder=5)
            for lbl, py in right_pins:
                ax.text(x + w - 10, py, lbl, fontsize=7.5, fontweight="bold", color=c_wire,
                        ha="right", va="center", family="DejaVu Sans Mono", zorder=5)
            for lbl, px in bot_pins:
                ax.text(px, y + h - 14, lbl, fontsize=7.5, fontweight="bold", color=c_wire,
                        ha="center", va="center", family="DejaVu Sans Mono", zorder=5)

        # Light drafting grid and border
        for gx in range(40, 1600, 40):
            ax.plot([gx, gx], [96, 858], color="#EEF2F7", linewidth=0.6, zorder=0)
        for gy in range(120, 860, 40):
            ax.plot([20, 1580], [gy, gy], color="#EEF2F7", linewidth=0.6, zorder=0)
        ax.add_patch(patches.Rectangle((20, 20), 1560, 920, facecolor="none", edgecolor="#CBD5E1", linewidth=1.6, zorder=1))

        # Determine topology
        is_dual = data.get("is_dual_output", False)
        is_isolated = data.get("is_isolated_module", False)
        is_push_pull = data.get("is_push_pull_driver", False)
        if ic_cfg["is_ldo"]:
            if is_dual:
                topo = "ldo-dual-fixed" if ic_cfg["fixed_vout"] else "ldo-dual-adj"
            else:
                topo = "ldo-fixed" if ic_cfg["fixed_vout"] else "ldo-adj"
        elif is_push_pull:
            topo = "push-pull-iso"
        elif is_isolated:
            topo = "isolated-fixed" if ic_cfg["fixed_vout"] else "isolated-trim"
        elif ic_cfg["has_integrated_inductor"]:
            topo = "sync-module"
        else:
            topo = "async-buck"

        topo_label_map = {
            "async-buck": t["sch_topo_async"],
            "sync-module": t["sch_topo_module"],
            "ldo-fixed": t["sch_topo_ldo_fixed"],
            "ldo-adj": t["sch_topo_ldo_adj"],
            "ldo-dual-fixed": t["sch_topo_ldo_dual_fixed"],
            "ldo-dual-adj": t["sch_topo_ldo_dual_adj"],
            "isolated-fixed": t["sch_topo_iso_fixed"],
            "isolated-trim": t["sch_topo_iso_trim"],
            "push-pull-iso": t["sch_topo_push_pull"],
        }

        # Top title banner
        ax.add_patch(patches.Rectangle((20, 20), 1560, 72, facecolor="#0B1120", edgecolor="none", zorder=2))
        ax.add_patch(patches.Rectangle((20, 92), 1560, 5, facecolor=c_power, edgecolor="none", zorder=2))
        ax.text(44, 56, t["schematic_title"].format(ic=ic_label_full), fontsize=11.5, fontweight="bold",
                color="#FFFFFF", ha="left", va="center", family="DejaVu Sans", zorder=3)
        ax.text(1556, 56, topo_label_map[topo], fontsize=8.8, fontweight="bold",
                color="#93C5FD", ha="right", va="center", family="DejaVu Sans Mono", zorder=3)

        uv = t["sch_unit_v"]
        umv = t["sch_unit_mv"]
        ua = t["sch_unit_a"]
        ukhz = t["sch_unit_khz"]
        ums = t["sch_unit_ms"]
        ukohm = t["sch_unit_kohm"]
        uuh = t["sch_unit_uh"]
        uuf = t["sch_unit_uf"]
        unf = t["sch_unit_nf"]
        uw = t["sch_unit_w"]
        umm2 = t["sch_unit_mm2"]
        ucm2 = t["sch_unit_cm2"]

        y_rail = 265 if is_dual else (285 if is_push_pull else 300)
        y_gnd = 740
        x_vin = 76
        x_vout = 1520

        if not is_isolated:
            port(x_vin, y_rail, c_power)
            ax.text(x_vin - 14, y_rail - 44, "VIN", fontsize=9.5, fontweight="bold", color=c_power,
                    ha="left", va="center", family="DejaVu Sans Mono")
            ax.text(x_vin - 14, y_rail - 20, f"{data['vin_min']:.1f}-{data['vin_max']:.1f} {uv}",
                    fontsize=8, color=c_wire, ha="left", va="center", family="DejaVu Sans Mono")

        if topo == "async-buck":
            ic_x, ic_y, ic_w, ic_h = 485, 185, 300, 385
            x_cin = 188
            y_en, y_rt, y_ss = 370, 445, 520
            y_boot, y_sw, y_fb = 285, 350, 480
            x_gnd_ic = ic_x + ic_w / 2.0

            wire([(x_vin + 8, y_rail), (ic_x, y_rail)], c_power, 2.3)
            junction(x_cin, y_rail, c_power)
            cap_v(x_cin, y_rail, y_gnd, "left", "Cin", f"{data['cin_uf']:.2f} {uuf}",
                  f">={data['cin_v_rating']}{uv} {t['sch_ceramic']}", 495)
            gnd(x_cin, y_gnd)

            x_en = 395
            junction(x_en, y_rail, c_power)
            wire([(x_en, y_rail), (x_en, y_en), (ic_x, y_en)], c_wire, 1.7)

            x_rt = 328
            wire([(ic_x, y_rt), (x_rt, y_rt)], c_wire, 1.8)
            res_v(x_rt, y_rt, y_gnd, "left", "R_T", f"{data['rt_kohm']:.1f} {ukohm}", f"{data['fsw_khz']:.0f} {ukhz}")
            gnd(x_rt, y_gnd)

            x_ss = 415
            wire([(ic_x, y_ss), (x_ss, y_ss)], c_wire, 1.8)
            cap_v(x_ss, y_ss, y_gnd, "right", "C_SS", f"{data['css_nf']:.2f} {unf}", f"{data['tss_ms']:.1f} {ums}", 640)
            gnd(x_ss, y_gnd)

            wire([(x_gnd_ic, ic_y + ic_h), (x_gnd_ic, y_gnd)], c_wire, 1.9)
            gnd(x_gnd_ic, y_gnd)

            x_sw, x_l_r, x_cout, x_fb = 885, 1095, 1190, 1365
            wire([(ic_x + ic_w, y_boot), (x_sw, y_boot)], c_wire, 1.7)
            cap_h(ic_x + ic_w + 10, x_sw - 10, y_boot, "C_BOOT", "0.1 uF")
            wire([(x_sw, y_boot), (x_sw, y_sw)], c_wire, 1.7)

            wire([(ic_x + ic_w, y_sw), (x_sw, y_sw)], c_power, 2.3)
            junction(x_sw, y_sw, c_power)
            schottky_up(x_sw, y_sw, y_gnd, "D1",
                        f">={data['v_diode_rev']:.0f}{uv}, >={data['i_diode_max']:.1f}{ua}",
                        f"Vf={data['v_fd']:.2f}{uv}")
            gnd(x_sw, y_gnd)

            inductor_h(x_sw, x_l_r, y_sw, "L1", f"{data['l_min_uh']:.2f} {uuh}", f"Isat>={data['i_sat_rec']:.2f} {ua}")
            wire([(x_l_r, y_sw), (x_vout - 8, y_sw)], c_power, 2.3)

            junction(x_cout, y_sw, c_power)
            cap_v(x_cout, y_sw, y_gnd, "left", "Cout", f"{data['cout_min_uf']:.2f} {uuf}",
                  f">={data['cout_v_rating']}{uv} {t['sch_ceramic']}", 465)
            gnd(x_cout, y_gnd)

            y_fb_node = 535
            junction(x_fb, y_sw, c_power)
            res_v(x_fb, y_sw, y_fb_node, "right", "R_HS", f"{data['r_hs']:.2f} {ukohm}", "1%")
            junction(x_fb, y_fb_node, c_wire)
            res_v(x_fb, y_fb_node, y_gnd, "right", "R_LS", f"{data['r_ls']:.2f} {ukohm}", "1%")
            gnd(x_fb, y_gnd)

            wire([(x_fb, y_fb_node), (1300, y_fb_node), (1300, 672), (830, 672), (830, y_fb), (ic_x + ic_w, y_fb)], c_fb, 1.8)

            ic_box(ic_x, ic_y, ic_w, ic_h, ic_name, "DC-DC Buck",
                   [("VIN", y_rail), ("EN", y_en), ("RT/CLK", y_rt), ("SS/TR", y_ss)],
                   [("BOOT", y_boot), ("SW", y_sw), ("FB", y_fb)],
                   [("GND / EPAD", x_gnd_ic)],
                   [f"Vref = {ic_cfg['vref']:.2f} {uv}", f"fsw = {data['fsw_khz']:.0f} {ukhz}"])

            port(x_vout, y_sw, c_power)
            ax.text(x_vout + 10, y_sw - 44, "VOUT", fontsize=9.5, fontweight="bold", color=c_power,
                    ha="right", va="center", family="DejaVu Sans Mono")
            ax.text(x_vout + 10, y_sw - 20, f"{data['vout']:.2f} {uv} / {data['iout_max']:.2f} {ua}",
                    fontsize=8, color=c_wire, ha="right", va="center", family="DejaVu Sans Mono")

        elif topo == "sync-module":
            ic_x, ic_y, ic_w, ic_h = 460, 190, 400, 380
            x_cin = 225
            y_en, y_vout_pin, y_fb_pin = 400, 300, 465
            x_gnd_ic = ic_x + ic_w / 2.0

            wire([(x_vin + 8, y_rail), (ic_x, y_rail)], c_power, 2.3)
            junction(x_cin, y_rail, c_power)
            cap_v(x_cin, y_rail, y_gnd, "left", "Cin", f"{data['cin_uf']:.2f} {uuf}",
                  f">={data['cin_v_rating']}{uv} {t['sch_ceramic']}", 500)
            gnd(x_cin, y_gnd)

            x_en = 370
            junction(x_en, y_rail, c_power)
            wire([(x_en, y_rail), (x_en, y_en), (ic_x, y_en)], c_wire, 1.7)

            sync_left_pins = [("VIN", y_rail), ("EN", y_en)]
            c_vcc_uf = ic_cfg.get("c_vcc_uf", 0.0)
            if c_vcc_uf > 0.0:
                y_vcc = 505
                sync_left_pins.append(("VCC", y_vcc))
                wire([(ic_x, y_vcc), (x_en, y_vcc)], c_wire, 1.8)
                cap_v(x_en, y_vcc, y_gnd, "right", "C_VCC", f"{c_vcc_uf:.2f} {uuf}",
                      f"16{uv} {t['sch_ceramic']}", 635)
                gnd(x_en, y_gnd)

            wire([(x_gnd_ic, ic_y + ic_h), (x_gnd_ic, y_gnd)], c_wire, 1.9)
            gnd(x_gnd_ic, y_gnd)

            x_cout, x_fb, y_fb_node = 1075, 1320, 520
            wire([(ic_x + ic_w, y_vout_pin), (x_vout - 8, y_vout_pin)], c_power, 2.3)
            junction(x_cout, y_vout_pin, c_power)
            cap_v(x_cout, y_vout_pin, y_gnd, "left", "Cout", f"{data['cout_min_uf']:.2f} {uuf}",
                  f">={data['cout_v_rating']}{uv} {t['sch_ceramic']}", 460)
            gnd(x_cout, y_gnd)

            junction(x_fb, y_vout_pin, c_power)
            res_v(x_fb, y_vout_pin, y_fb_node, "right", "R_HS", f"{data['r_hs']:.2f} {ukohm}", "1%")
            junction(x_fb, y_fb_node, c_wire)
            res_v(x_fb, y_fb_node, y_gnd, "right", "R_LS", f"{data['r_ls']:.2f} {ukohm}", "1%")
            gnd(x_fb, y_gnd)

            if ic_cfg["cff_vout_thresh"] > 0.0 and data["vout"] < ic_cfg["cff_vout_thresh"]:
                x_cff = x_fb - 95
                wire([(x_fb, y_vout_pin + 28), (x_cff, y_vout_pin + 28)], c_wire, 1.6)
                wire([(x_fb, y_fb_node - 28), (x_cff, y_fb_node - 28)], c_wire, 1.6)
                junction(x_fb, y_vout_pin + 28, c_wire)
                junction(x_fb, y_fb_node - 28, c_wire)
                cap_v(x_cff, y_vout_pin + 28, y_fb_node - 28, "left", "C_FF", "22 pF")

            wire([(x_fb, y_fb_node), (1245, y_fb_node), (1245, 660), (920, 660), (920, y_fb_pin), (ic_x + ic_w, y_fb_pin)], c_fb, 1.8)

            ic_box(ic_x, ic_y, ic_w, ic_h, ic_name, "DC-DC Power Module",
                   sync_left_pins,
                   [("VOUT", y_vout_pin), ("FB", y_fb_pin)],
                   [("GND / EPAD", x_gnd_ic)],
                   [f"{t['sch_int_l']}: {data['l_min_uh']:.1f} {uuh}",
                    f"{t['sch_sync_fet']} | {data['fsw_khz']:.0f} {ukhz}",
                    f"{t['sch_int_ss']} ~{data['tss_ms']:.1f} {ums}"])

            port(x_vout, y_vout_pin, c_power)
            ax.text(x_vout + 10, y_vout_pin - 44, "VOUT", fontsize=9.5, fontweight="bold", color=c_power,
                    ha="right", va="center", family="DejaVu Sans Mono")
            ax.text(x_vout + 10, y_vout_pin - 20, f"{data['vout']:.2f} {uv} / {data['iout_max']:.2f} {ua}",
                    fontsize=8, color=c_wire, ha="right", va="center", family="DejaVu Sans Mono")

        elif topo in ("ldo-fixed", "ldo-adj"):
            is_fixed = (topo == "ldo-fixed")
            has_aux_caps = bool(ic_cfg.get("ldo_aux_bypass_caps"))
            has_pg_pin = bool(ic_cfg.get("ldo_pg_pin"))
            is_en_floating = bool(ic_cfg.get("ldo_en_floating"))
            has_no_en = bool(ic_cfg.get("ldo_no_en"))
            has_no_sense = bool(ic_cfg.get("ldo_no_sense"))
            has_no_epad = bool(ic_cfg.get("ldo_no_epad"))

            ic_x, ic_y, ic_w, ic_h = 470, 190, 400, 380
            x_cin = 195 if has_aux_caps else (205 if is_en_floating else 225)
            y_en = 385 if has_aux_caps else 395
            y_ss = 505
            y_vout_pin = 300
            y_sense = 395 if has_aux_caps else 460
            x_gnd_ic = ic_x + ic_w / 2.0

            wire([(x_vin + 8, y_rail), (ic_x, y_rail)], c_power, 2.3)
            junction(x_cin, y_rail, c_power)
            cap_v(x_cin, y_rail, y_gnd, "left", "Cin", f"{data['cin_uf']:.2f} {uuf}",
                  f">={data['cin_v_rating']}{uv} {t['sch_ceramic']}", 500)
            gnd(x_cin, y_gnd)

            x_en = 370
            left_pins = [("VIN", y_rail)]
            if not has_no_en:
                if is_en_floating:
                    x_en_stub = 385
                    wire([(ic_x, y_en), (x_en_stub, y_en)], c_wire, 1.7)
                    port(x_en_stub, y_en, c_wire)
                    ax.text(x_en_stub - 14, y_en - 10, "Open=ON", fontsize=7.6, fontweight="bold",
                            color=c_muted, ha="right", va="center", family="DejaVu Sans Mono")
                    ax.text(x_en_stub - 14, y_en + 12, "(<=6.5V)", fontsize=7.2,
                            color=c_muted, ha="right", va="center", family="DejaVu Sans Mono")
                else:
                    junction(x_en, y_rail, c_power)
                    wire([(x_en, y_rail), (x_en, y_en), (ic_x, y_en)], c_wire, 1.7)
                left_pins.append(("EN", y_en))
            if has_aux_caps:
                left_pins.append(("BYP", y_ss))
                wire([(ic_x, y_ss), (x_en, y_ss)], c_wire, 1.8)
                cap_v(x_en, y_ss, y_gnd, "right", "C_BYP", f"1.00 {uuf}", t["sch_ceramic"], 640)
                gnd(x_en, y_gnd)
            elif not ic_cfg["internal_ss"]:
                left_pins.append(("SS", y_ss))
                wire([(ic_x, y_ss), (x_en, y_ss)], c_wire, 1.8)
                cap_v(x_en, y_ss, y_gnd, "right", "C_SS", f"{data['css_nf']:.2f} {unf}", f"{data['tss_ms']:.1f} {ums}", 635)
                gnd(x_en, y_gnd)

            wire([(x_gnd_ic, ic_y + ic_h), (x_gnd_ic, y_gnd)], c_wire, 1.9)
            gnd(x_gnd_ic, y_gnd)

            x_cout = 1335 if has_aux_caps else (1185 if has_pg_pin else (1155 if is_fixed else 1085))
            wire([(ic_x + ic_w, y_vout_pin), (x_vout - 8, y_vout_pin)], c_power, 2.3)
            junction(x_cout, y_vout_pin, c_power)
            cap_v(x_cout, y_vout_pin, y_gnd, "right" if is_fixed else "left", "Cout",
                  f"{data['cout_min_uf']:.2f} {uuf}", f">={data['cout_v_rating']}{uv} {t['sch_ceramic']}",
                  470 if has_aux_caps else (500 if is_fixed else 460))
            gnd(x_cout, y_gnd)

            right_pins = [("VOUT", y_vout_pin)]
            if is_fixed:
                if not has_no_sense:
                    x_sense = 950 if has_aux_caps else 980
                    junction(x_sense, y_vout_pin, c_power)
                    wire([(x_sense, y_vout_pin), (x_sense, y_sense), (ic_x + ic_w, y_sense)], c_fb, 1.8)
                    sense_label = "VOUT_S" if has_aux_caps else ("SNS" if has_pg_pin else "SENSE")
                    right_pins.append((sense_label, y_sense))
                if has_aux_caps:
                    y_vreg, y_ref = 470, 535
                    x_vreg, x_ref = 950, 1110
                    wire([(ic_x + ic_w, y_vreg), (x_vreg, y_vreg)], c_wire, 1.8)
                    cap_v(x_vreg, y_vreg, y_gnd, "left", "C_REG", f"10.00 {uuf}", t["sch_ceramic"], 640)
                    gnd(x_vreg, y_gnd)
                    wire([(ic_x + ic_w, y_ref), (x_ref, y_ref)], c_wire, 1.8)
                    cap_v(x_ref, y_ref, y_gnd, "right", "C_REF", f"1.00 {uuf}", t["sch_ceramic"], 640)
                    gnd(x_ref, y_gnd)
                    right_pins.append(("VREG", y_vreg))
                    right_pins.append(("REF", y_ref))
                if has_pg_pin:
                    y_pg = 525
                    x_pg_stub = 965
                    wire([(ic_x + ic_w, y_pg), (x_pg_stub, y_pg)], c_wire, 1.7)
                    port(x_pg_stub, y_pg, c_wire)
                    ax.text(x_pg_stub + 14, y_pg, "PG (Open-Drain)", fontsize=7.4, fontweight="bold",
                            color=c_muted, ha="left", va="center", family="DejaVu Sans Mono")
                    right_pins.append(("PG", y_pg))
            else:
                x_fb, y_fb_node = 1320, 520
                junction(x_fb, y_vout_pin, c_power)
                res_v(x_fb, y_vout_pin, y_fb_node, "right", "R_HS", f"{data['r_hs']:.2f} {ukohm}", "1%")
                junction(x_fb, y_fb_node, c_wire)
                res_v(x_fb, y_fb_node, y_gnd, "right", "R_LS", f"{data['r_ls']:.2f} {ukohm}", "1%")
                gnd(x_fb, y_gnd)
                wire([(x_fb, y_fb_node), (1245, y_fb_node), (1245, 660), (930, 660), (930, y_sense), (ic_x + ic_w, y_sense)], c_fb, 1.8)
                right_pins.append(("ADJ", y_sense))

            badges = [
                f"{t['sch_fixed_vout']}: {data['vout']:.2f} {uv}" if is_fixed else f"Vref = {ic_cfg['vref']:.2f} {uv}",
                f"Vdo = {ic_cfg['v_dropout'] * 1000.0:.0f} {umv}",
                f"{t['sch_int_ss']} ~{data['tss_ms']:.1f} {ums}" if ic_cfg["internal_ss"] else f"C_SS = {data['css_nf']:.2f} {unf}",
            ]
            ic_box(ic_x, ic_y, ic_w, ic_h, ic_name, "Linear LDO",
                   left_pins,
                   right_pins,
                   [("GND" if has_no_epad else "GND / EPAD", x_gnd_ic)],
                   badges)

            port(x_vout, y_vout_pin, c_power)
            ax.text(x_vout + 10, y_vout_pin - 44, "VOUT", fontsize=9.5, fontweight="bold", color=c_power,
                    ha="right", va="center", family="DejaVu Sans Mono")
            ax.text(x_vout + 10, y_vout_pin - 20, f"{data['vout']:.2f} {uv} / {data['iout_max']:.2f} {ua}",
                    fontsize=8, color=c_wire, ha="right", va="center", family="DejaVu Sans Mono")

        elif topo in ("ldo-dual-fixed", "ldo-dual-adj"):
            # Dual-Output Linear LDO (both CH1 and CH2 circuits)
            is_fixed = (topo == "ldo-dual-fixed")
            is_dual_no_enable = bool(ic_cfg.get("dual_no_enable"))
            ic_x, ic_y, ic_w, ic_h = 420, 145, 380, 560
            x_cin, y_cin_gnd = 195, 465
            x_gnd_ic = ic_x + ic_w / 2.0

            wire([(x_vin + 8, y_rail), (ic_x, y_rail)], c_power, 2.3)
            junction(x_cin, y_rail, c_power)
            cap_v(x_cin, y_rail, y_cin_gnd, "left", "Cin", f"{data['cin_uf']:.2f} {uuf}",
                  f">={data['cin_v_rating']}{uv} {t['sch_ceramic']}", 365)
            gnd(x_cin, y_cin_gnd)

            if is_dual_no_enable:
                y_vin2 = 430
                x_vin2 = 335
                junction(x_vin2, y_rail, c_power)
                wire([(x_vin2, y_rail), (x_vin2, y_vin2), (ic_x, y_vin2)], c_power, 2.1)
                left_pins = [("VIN1", y_rail), ("VIN2", y_vin2)]
            elif is_fixed:
                y_inh1, y_inh2, x_en = 430, 530, 320
                junction(x_en, y_rail, c_power)
                wire([(x_en, y_rail), (x_en, y_inh2), (ic_x, y_inh2)], c_wire, 1.7)
                junction(x_en, y_inh1, c_wire)
                wire([(x_en, y_inh1), (ic_x, y_inh1)], c_wire, 1.7)
                left_pins = [("VIN", y_rail), ("INH1", y_inh1), ("INH2", y_inh2)]
            else:
                y_in2, y_shdn1, y_shdn2 = 355, 540, 630
                x_in2, x_en = 350, 290
                junction(x_in2, y_rail, c_power)
                wire([(x_in2, y_rail), (x_in2, y_in2), (ic_x, y_in2)], c_power, 2.1)
                junction(x_en, y_rail, c_power)
                wire([(x_en, y_rail), (x_en, y_shdn2), (ic_x, y_shdn2)], c_wire, 1.7)
                junction(x_en, y_shdn1, c_wire)
                wire([(x_en, y_shdn1), (ic_x, y_shdn1)], c_wire, 1.7)
                left_pins = [("IN1", y_rail), ("IN2", y_in2), ("SHDN1", y_shdn1), ("SHDN2", y_shdn2)]

            wire([(x_gnd_ic, ic_y + ic_h), (x_gnd_ic, 765)], c_wire, 1.9)
            gnd(x_gnd_ic, 765)

            def draw_vout_lbl(y_pos, name, v_val, i_val):
                """Draw a right-side output terminal port and voltage/current annotation for a dual-LDO rail."""
                port(x_vout, y_pos, c_power)
                ax.text(x_vout + 10, y_pos - 40, name, fontsize=9.2, fontweight="bold", color=c_power,
                        ha="right", va="center", family="DejaVu Sans Mono")
                ax.text(x_vout + 10, y_pos - 16, f"{v_val:.2f} {uv} / {i_val:.2f} {ua}",
                        fontsize=7.8, color=c_wire, ha="right", va="center", family="DejaVu Sans Mono")

            if is_fixed:
                y_out1, y_sense1, y_gnd1 = 265, 365, 445
                y_out2, y_sense2, y_gnd2 = 545, 645, 745
                x_sense, x_cout = 925, 1135

                wire([(ic_x + ic_w, y_out1), (x_vout - 8, y_out1)], c_power, 2.3)
                if not is_dual_no_enable:
                    junction(x_sense, y_out1, c_power)
                    wire([(x_sense, y_out1), (x_sense, y_sense1), (ic_x + ic_w, y_sense1)], c_fb, 1.8)
                junction(x_cout, y_out1, c_power)
                cap_v(x_cout, y_out1, y_gnd1, "right", "Cout1", f"{data['cout_min_uf']:.2f} {uuf}",
                      f">={data['cout_v_rating']}{uv} {t['sch_ceramic']}", 355)
                gnd(x_cout, y_gnd1)
                draw_vout_lbl(y_out1, "VOUT1", data["vout"], data["iout_max"])

                wire([(ic_x + ic_w, y_out2), (x_vout - 8, y_out2)], c_power, 2.3)
                if not is_dual_no_enable:
                    junction(x_sense, y_out2, c_power)
                    wire([(x_sense, y_out2), (x_sense, y_sense2), (ic_x + ic_w, y_sense2)], c_fb, 1.8)
                junction(x_cout, y_out2, c_power)
                cap_v(x_cout, y_out2, y_gnd2, "right", "Cout2", f"{data['cout2_min_uf']:.2f} {uuf}",
                      f">={data['cout2_v_rating']}{uv} {t['sch_ceramic']}", 645)
                gnd(x_cout, y_gnd2)
                draw_vout_lbl(y_out2, "VOUT2", data["vout2"], data["iout2_max"])

                if is_dual_no_enable:
                    right_pins = [("VOUT1", y_out1), ("VOUT2", y_out2)]
                else:
                    right_pins = [("OUT1", y_out1), ("SENSE1", y_sense1), ("OUT2", y_out2), ("SENSE2", y_sense2)]
            else:
                x_cout, x_fb = 1045, 1290
                y_out1, y_adj1, y_fb_node1, y_gnd1 = 245, 365, 340, 435
                y_out2, y_adj2, y_fb_node2, y_gnd2 = 540, 655, 635, 735

                wire([(ic_x + ic_w, y_out1), (x_vout - 8, y_out1)], c_power, 2.3)
                junction(x_cout, y_out1, c_power)
                cap_v(x_cout, y_out1, y_gnd1, "left", "Cout1", f"{data['cout_min_uf']:.2f} {uuf}",
                      f">={data['cout_v_rating']}{uv} {t['sch_ceramic']}", 325)
                gnd(x_cout, y_gnd1)

                junction(x_fb, y_out1, c_power)
                res_v(x_fb, y_out1, y_fb_node1, "right", "R_HS1", f"{data['r_hs']:.2f} {ukohm}", "1%", 48.0)
                junction(x_fb, y_fb_node1, c_wire)
                res_v(x_fb, y_fb_node1, y_gnd1, "right", "R_LS1", f"{data['r_ls']:.2f} {ukohm}", "1%", 48.0)
                gnd(x_fb, y_gnd1)
                wire([(x_fb, y_fb_node1), (1210, y_fb_node1), (1210, 412), (870, 412), (870, y_adj1), (ic_x + ic_w, y_adj1)], c_fb, 1.8)
                draw_vout_lbl(y_out1, "VOUT1", data["vout"], data["iout_max"])

                wire([(ic_x + ic_w, y_out2), (x_vout - 8, y_out2)], c_power, 2.3)
                junction(x_cout, y_out2, c_power)
                cap_v(x_cout, y_out2, y_gnd2, "left", "Cout2", f"{data['cout2_min_uf']:.2f} {uuf}",
                      f">={data['cout2_v_rating']}{uv} {t['sch_ceramic']}", 618)
                gnd(x_cout, y_gnd2)

                junction(x_fb, y_out2, c_power)
                res_v(x_fb, y_out2, y_fb_node2, "right", "R_HS2", f"{data['r_hs2']:.2f} {ukohm}", "1%", 48.0)
                junction(x_fb, y_fb_node2, c_wire)
                res_v(x_fb, y_fb_node2, y_gnd2, "right", "R_LS2", f"{data['r_ls2']:.2f} {ukohm}", "1%", 48.0)
                gnd(x_fb, y_gnd2)
                wire([(x_fb, y_fb_node2), (1210, y_fb_node2), (1210, 712), (870, 712), (870, y_adj2), (ic_x + ic_w, y_adj2)], c_fb, 1.8)
                draw_vout_lbl(y_out2, "VOUT2", data["vout2"], data["iout2_max"])

                right_pins = [("OUT1", y_out1), ("ADJ1", y_adj1), ("OUT2", y_out2), ("ADJ2", y_adj2)]

            dual_badges = (
                [
                    f"CH1: {data['vout']:.2f} {uv}",
                    f"CH2: {data['vout2']:.2f} {uv}",
                    f"Vdo = {ic_cfg['v_dropout'] * 1000.0:.0f} {umv}",
                    f"{t['sch_int_ss']} ~{data['tss_ms']:.1f} {ums}",
                ]
                if is_fixed
                else [
                    f"Vref = {ic_cfg['vref']:.2f} {uv}",
                    f"CH1: {data['vout']:.2f} {uv}",
                    f"CH2: {data['vout2']:.2f} {uv}",
                    f"Vdo = {ic_cfg['v_dropout'] * 1000.0:.0f} {umv}",
                ]
            )
            ic_box(ic_x, ic_y, ic_w, ic_h, ic_name, "Dual Linear LDO",
                   left_pins, right_pins,
                   [("GND1 / GND2" if is_dual_no_enable else "GND / EPAD", x_gnd_ic)],
                   dual_badges, 190)

        elif topo in ("isolated-fixed", "isolated-trim"):
            # Galvanically isolated DC-DC converter module schematic
            is_trim = (topo == "isolated-trim")
            ic_x, ic_y, ic_w, ic_h = 500, 185, 460, 470
            y_pos, y_ctrl, y_neg = 290, 440, 590
            x_cin = 270
            x_iso = ic_x + ic_w / 2.0
            pins = ic_cfg.get("iso_pins", {"vin_pos": "+VIN", "vin_neg": "-VIN", "ctrl": "CTRL", "vout_pos": "+VOUT", "vout_neg": "-VOUT"})
            iso_vdc = ic_cfg.get("isolation_vdc", 1500)
            iso_unit = ic_cfg.get("isolation_unit", "VDC")

            # Primary +VIN / -VIN ports and rails
            port(x_vin, y_pos, c_power)
            ax.text(x_vin - 14, y_pos - 42, pins["vin_pos"], fontsize=9.5, fontweight="bold", color=c_power,
                    ha="left", va="center", family="DejaVu Sans Mono")
            ax.text(x_vin - 14, y_pos - 18, f"{data['vin_min']:.1f}-{data['vin_max']:.1f} {uv}",
                    fontsize=8, color=c_wire, ha="left", va="center", family="DejaVu Sans Mono")
            wire([(x_vin + 8, y_pos), (ic_x, y_pos)], c_power, 2.3)

            port(x_vin, y_neg, c_wire)
            ax.text(x_vin - 14, y_neg + 26, f"{pins['vin_neg']} (PRI RTN)", fontsize=8.5, fontweight="bold", color=c_wire,
                    ha="left", va="center", family="DejaVu Sans Mono")
            wire([(x_vin + 8, y_neg), (ic_x, y_neg)], c_wire, 2.1)

            # Input capacitor across +VIN and -VIN
            junction(x_cin, y_pos, c_power)
            junction(x_cin, y_neg, c_wire)
            cap_v(x_cin, y_pos, y_neg, "left", "Cin", f"{data['cin_uf']:.2f} {uuf}",
                  f">={data['cin_v_rating']}{uv} {t['sch_ceramic']}", 440)

            # CTRL / ON-OFF pin
            x_ctrl = 395
            wire([(ic_x, y_ctrl), (x_ctrl, y_ctrl)], c_wire, 1.7)
            port(x_ctrl, y_ctrl, c_muted)
            ctrl_note = "Low=ON" if ic_cfg.get("iso_ctrl_active_low", False) else "Open=ON"
            ax.text(x_ctrl - 14, y_ctrl, ctrl_note, fontsize=7.6, color=c_muted,
                    ha="right", va="center", family="DejaVu Sans Mono")

            # Secondary +VOUT / -VOUT rails and ports
            wire([(ic_x + ic_w, y_pos), (x_vout - 8, y_pos)], c_power, 2.3)
            wire([(ic_x + ic_w, y_neg), (x_vout - 8, y_neg)], c_wire, 2.1)

            port(x_vout, y_pos, c_power)
            ax.text(x_vout + 10, y_pos - 42, pins["vout_pos"], fontsize=9.5, fontweight="bold", color=c_power,
                    ha="right", va="center", family="DejaVu Sans Mono")
            ax.text(x_vout + 10, y_pos - 18, f"{data['vout']:.2f} {uv} / {data['iout_max']:.2f} {ua}",
                    fontsize=8, color=c_wire, ha="right", va="center", family="DejaVu Sans Mono")

            port(x_vout, y_neg, c_wire)
            ax.text(x_vout + 10, y_neg + 26, f"{pins['vout_neg']} (ISO RTN)", fontsize=8.5, fontweight="bold", color=c_wire,
                    ha="right", va="center", family="DejaVu Sans Mono")

            # Output capacitor across +VOUT and -VOUT
            x_cout = 1320 if is_trim else 1230
            junction(x_cout, y_pos, c_power)
            junction(x_cout, y_neg, c_wire)
            cap_v(x_cout, y_pos, y_neg, "right", "Cout", f"{data['cout_min_uf']:.2f} {uuf}",
                  f">={data['cout_v_rating']}{uv} {t['sch_ceramic']}", 440)

            # TRIM / OS network (isolated-trim only)
            is_frontgrade = ic_cfg.get("trim_mode") == "frontgrade"
            right_pins = [(pins["vout_pos"], y_pos), (pins["vout_neg"], y_neg)]
            if is_trim:
                right_pins = [(pins["vout_pos"], y_pos), ("OS" if is_frontgrade else "TRIM", y_ctrl), (pins["vout_neg"], y_neg)]
                trim_dir = data.get("trim_direction", "none")
                trim_r = data.get("trim_resistor_kohm", 0.0)
                x_trim = 1105
                if trim_dir == "up":
                    wire([(ic_x + ic_w, y_ctrl), (x_trim, y_ctrl)], c_fb, 1.8)
                    junction(x_trim, y_neg, c_wire)
                    res_v(x_trim, y_ctrl, y_neg, "right", "R_up", f"{trim_r:.2f} {ukohm}", "1%", 62.0)
                elif trim_dir == "down":
                    wire([(ic_x + ic_w, y_ctrl), (x_trim, y_ctrl)], c_fb, 1.8)
                    if is_frontgrade:
                        junction(x_trim, y_neg, c_wire)
                        res_v(x_trim, y_ctrl, y_neg, "right", "R_os", f"{trim_r:.2f} {ukohm}", "0.1%", 62.0)
                    else:
                        junction(x_trim, y_pos, c_power)
                        res_v(x_trim, y_pos, y_ctrl, "right", "R_down", f"{trim_r:.2f} {ukohm}", "1%", 62.0)
                    if data.get("needs_snubber", False):
                        ax.text(x_trim + 25, y_ctrl + 38, "+ R_SNUB 820 Ohm\n+ C_SNUB 220 pF -> -Vout",
                                fontsize=7.2, fontweight="bold", color=c_muted, ha="center", va="center", family="DejaVu Sans Mono")
                else:
                    wire([(ic_x + ic_w, y_ctrl), (1055, y_ctrl)], c_fb, 1.8)
                    port(1055, y_ctrl, c_fb)
                    ax.text(1072, y_ctrl, t["sch_trim_open"], fontsize=7.8, fontweight="bold", color=c_fb,
                            ha="left", va="center", family="DejaVu Sans Mono")

            # Optional external soft-start capacitor on secondary side (51028500-S)
            bot_pins = []
            if not ic_cfg["internal_ss"]:
                x_ss_pin, y_ss_bus, x_ss_ret = 855, 735, 1045
                bot_pins.append(("SS", x_ss_pin))
                wire([(x_ss_pin, ic_y + ic_h), (x_ss_pin, y_ss_bus), (875, y_ss_bus)], c_wire, 1.7)
                cap_h(875, 995, y_ss_bus, "C_SS", f"{data['css_nf']:.1f} {unf}")
                wire([(995, y_ss_bus), (x_ss_ret, y_ss_bus), (x_ss_ret, y_neg)], c_wire, 1.7)
                junction(x_ss_ret, y_neg, c_wire)

            # Optional EMI common-mode Y-cap bridging primary -VIN and secondary -VOUT (MGDS-10-J-C)
            y_cap_nf = ic_cfg.get("y_cap_nf", 0.0)
            if y_cap_nf > 0.0:
                y_ycap = 735
                x_y_l, x_y_r = 415, 1045
                y_cap_str = f"{y_cap_nf:.0f}" if float(y_cap_nf).is_integer() else f"{y_cap_nf:.1f}"
                junction(x_y_l, y_neg, c_wire)
                junction(x_y_r, y_neg, c_wire)
                wire([(x_y_l, y_neg), (x_y_l, y_ycap), (x_iso - 60, y_ycap)], c_wire, 1.7)
                cap_h(x_iso - 60, x_iso + 60, y_ycap, "C_c (Y-Cap)", f"{y_cap_str} {unf} / {iso_vdc} {iso_unit}")
                wire([(x_iso + 60, y_ycap), (x_y_r, y_ycap), (x_y_r, y_neg)], c_wire, 1.7)

            # Isolated DC-DC module box + vertical galvanic isolation barrier
            iso_badges = [
                f"ISO: {iso_vdc} {iso_unit}",
                f"fsw = {data['fsw_khz']:.0f} {ukhz}",
                (f"{'OS' if is_frontgrade else 'TRIM'}: {ic_cfg['vout_min_lim']:.1f}-{ic_cfg['vout_max_lim']:.1f} {uv}"
                 if is_trim else f"{t['sch_fixed_vout']}: {data['vout']:.2f} {uv}"),
                (f"{t['sch_int_ss']} ~{data['tss_ms']:.0f} {ums}"
                 if ic_cfg["internal_ss"] else f"C_SS = {data['css_nf']:.1f} {unf}"),
            ]
            ic_box(ic_x, ic_y, ic_w, ic_h, ic_name, "Isolated DC-DC Module",
                   [(pins["vin_pos"], y_pos), (pins["ctrl"], y_ctrl), (pins["vin_neg"], y_neg)],
                   right_pins, bot_pins, iso_badges, 170)
            ax.plot([x_iso, x_iso], [ic_y + 92, ic_y + 162], color="#DC2626", linewidth=2.0, linestyle="--", zorder=5)
            ax.plot([x_iso, x_iso], [ic_y + 322, ic_y + ic_h - 14], color="#DC2626", linewidth=2.0, linestyle="--", zorder=5)
            ax.text(x_iso, ic_y + 126, t["sch_iso_barrier"], fontsize=7.2, fontweight="bold", color="#DC2626",
                    ha="center", va="center", family="DejaVu Sans Mono",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="#FEF2F2", edgecolor="#FCA5A5", linewidth=0.9), zorder=6)

        elif topo == "push-pull-iso":
            # Isolated push-pull transformer driver schematic (SN6507DGQR)
            ic_x, ic_y, ic_w, ic_h = 455, 185, 270, 395
            x_cin, y_cin_gnd = 185, 465
            y_en, y_dc, y_clk, y_ss = 335, 385, 460, 530
            y_sw1, y_sw2, y_ct = 305, 525, 415
            x_gnd_ic = 650

            # Input power rail and Cin
            wire([(x_vin + 8, y_rail), (ic_x, y_rail)], c_power, 2.3)
            junction(x_cin, y_rail, c_power)
            cap_v(x_cin, y_rail, y_cin_gnd, "left", "Cin", f"{data['cin_uf']:.1f} {uuf}",
                  f">={data['cin_v_rating']}{uv} {t['sch_ceramic']}", 375)
            gnd(x_cin, y_cin_gnd)

            # Tap for EN and transformer primary center-tap
            x_tap, x_pri, x_sec, x_iso = 415, 875, 970, 923
            junction(x_tap, y_rail, c_power)
            wire([(x_tap, y_rail), (x_tap, y_en), (ic_x, y_en)], c_wire, 1.7)
            wire([(x_tap, y_rail), (x_tap, 145), (800, 145), (800, y_ct), (x_pri, y_ct)], c_power, 2.2)

            # DC pin resistor / open stub
            x_dc_port = 375
            wire([(ic_x, y_dc), (x_dc_port, y_dc)], c_wire, 1.6)
            port(x_dc_port, y_dc, c_muted)
            r_dc_val = data.get("r_dc_kohm", 0.0)
            ax.text(x_dc_port - 15, y_dc - 8, "R_DC -> GND" if r_dc_val > 0.0 else "DC Pin",
                    fontsize=7.3, fontweight="bold", color=c_wire, ha="right", va="center", family="DejaVu Sans")
            ax.text(x_dc_port - 15, y_dc + 12,
                    f"{r_dc_val:.1f} {ukohm}" if r_dc_val > 0.0 else "Open (48%)",
                    fontsize=7.3, fontweight="bold", color=c_value if r_dc_val > 0.0 else c_muted,
                    ha="right", va="center", family="DejaVu Sans Mono")

            # CLK resistor R_CLK to GND
            x_clk = 215
            wire([(ic_x, y_clk), (x_clk, y_clk)], c_wire, 1.7)
            res_v(x_clk, y_clk, y_gnd, "left", "R_CLK", f"{data['rt_kohm']:.2f} {ukohm}", f"{data['fsw_khz']:.0f} {ukhz}")
            gnd(x_clk, y_gnd)

            # SS/ILIM parallel R_ILIM and C_SS to GND
            x_ilim, x_css = 355, 435
            wire([(ic_x, y_ss), (x_ilim, y_ss)], c_wire, 1.7)
            junction(x_css, y_ss, c_wire)
            res_v(x_ilim, y_ss, y_gnd, "left", "R_ILIM", f"{data.get('r_ilim_kohm', 49.0):.1f} {ukohm}", "1%", 58.0)
            gnd(x_ilim, y_gnd)
            cap_v(x_css, y_ss, y_gnd, "right", "C_SS", f"{data['css_nf']:.0f} {unf}", f"{data['tss_ms']:.1f} {ums}", 655)
            gnd(x_css, y_gnd)

            # IC GND
            wire([(x_gnd_ic, ic_y + ic_h), (x_gnd_ic, y_gnd)], c_wire, 1.9)
            gnd(x_gnd_ic, y_gnd)

            # SW1 / SW2 to primary winding ends
            wire([(ic_x + ic_w, y_sw1), (x_pri, y_sw1)], c_power, 2.2)
            wire([(ic_x + ic_w, y_sw2), (x_pri, y_sw2)], c_power, 2.2)

            def vert_winding(x_w, y_start, y_end, curve_right):
                """Draw a vertical three-coil transformer winding section facing left or right."""
                coils = 3
                rad = (y_end - y_start) / (coils * 2.0)
                for idx_c in range(coils):
                    cy = y_start + rad + idx_c * 2.0 * rad
                    theta = np.linspace(-np.pi / 2.0, np.pi / 2.0, 24) if curve_right else np.linspace(np.pi / 2.0, 1.5 * np.pi, 24)
                    ax.plot(x_w + rad * np.cos(theta), cy + rad * np.sin(theta), color=c_power, linewidth=2.2, zorder=3)

            # Transformer primary and secondary windings
            vert_winding(x_pri, y_sw1, 405, True)
            wire([(x_pri, 405), (x_pri, 425)], c_power, 2.2)
            junction(x_pri, y_ct, c_power)
            vert_winding(x_pri, 425, y_sw2, True)

            vert_winding(x_sec, y_sw1, 405, False)
            wire([(x_sec, 405), (x_sec, 425)], c_power, 2.2)
            junction(x_sec, y_ct, c_wire)
            vert_winding(x_sec, 425, y_sw2, False)

            # Transformer core bars and galvanic isolation barrier
            wire([(910, 295), (910, 535)], c_wire, 2.0)
            wire([(936, 295), (936, 535)], c_wire, 2.0)
            ax.plot([x_iso, x_iso], [155, 280], color="#DC2626", linewidth=2.0, linestyle="--", zorder=5)
            ax.plot([x_iso, x_iso], [550, 572], color="#DC2626", linewidth=2.0, linestyle="--", zorder=5)
            ax.plot([x_iso, x_iso], [650, 760], color="#DC2626", linewidth=2.0, linestyle="--", zorder=5)
            ax.text(x_iso, 129, t["sch_iso_barrier"], fontsize=7.2, fontweight="bold", color="#DC2626",
                    ha="center", va="center", family="DejaVu Sans Mono",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="#FEF2F2", edgecolor="#FCA5A5", linewidth=0.9), zorder=6)

            n_ratio = data.get("turns_ratio_n", 1.0)
            vt_min = data.get("vt_min_vus", 15.0)
            ax.text(x_iso, 600, f"T1 (1 : {n_ratio:.2f})", fontsize=8.5, fontweight="bold", color=c_wire,
                    ha="center", va="center", family="DejaVu Sans")
            ax.text(x_iso, 626, f"Vt >= {vt_min:.1f} V*us", fontsize=7.6, fontweight="bold", color=c_value,
                    ha="center", va="center", family="DejaVu Sans Mono")

            # Secondary full-wave Schottky diodes (D1, D2) and Cout
            x_d_l, x_d_r, x_cath, y_iso_rtn, x_cout = 1045, 1195, 1225, 650, 1320
            wire([(x_sec, y_sw1), (x_d_l, y_sw1)], c_power, 2.0)
            schottky_right(x_d_l, x_d_r, y_sw1, "above", "D1",
                           f">={data['v_diode_rev']:.0f}{uv} / {data['i_diode_max']:.2f}{ua}")
            wire([(x_d_r, y_sw1), (x_vout - 8, y_sw1)], c_power, 2.3)

            wire([(x_sec, y_sw2), (x_d_l, y_sw2)], c_power, 2.0)
            schottky_right(x_d_l, x_d_r, y_sw2, "below", "D2",
                           f">={data['v_diode_rev']:.0f}{uv} / {data['i_diode_max']:.2f}{ua}")
            wire([(x_d_r, y_sw2), (x_cath, y_sw2), (x_cath, y_sw1)], c_power, 2.2)
            junction(x_cath, y_sw1, c_power)

            wire([(x_sec, y_ct), (1015, y_ct), (1015, y_iso_rtn), (x_vout - 8, y_iso_rtn)], c_wire, 2.1)
            junction(x_cout, y_sw1, c_power)
            junction(x_cout, y_iso_rtn, c_wire)
            cap_v(x_cout, y_sw1, y_iso_rtn, "right", "Cout", f"{data['cout_min_uf']:.2f} {uuf}",
                  f">={data['cout_v_rating']}{uv} {t['sch_ceramic']}", 475)

            ic_box(ic_x, ic_y, ic_w, ic_h, ic_name, "Push-Pull Driver",
                   [("VCC", y_rail), ("EN", y_en), ("DC", y_dc), ("CLK", y_clk), ("SS/ILIM", y_ss)],
                   [("SW1", y_sw1), ("SW2", y_sw2)],
                   [("GND", x_gnd_ic)],
                   [f"fsw={data['fsw_khz']:.0f} {ukhz}", f"1 : {n_ratio:.2f}"], 118)

            port(x_vout, y_sw1, c_power)
            ax.text(x_vout + 10, y_sw1 - 42, "+VOUT", fontsize=9.5, fontweight="bold", color=c_power,
                    ha="right", va="center", family="DejaVu Sans Mono")
            ax.text(x_vout + 10, y_sw1 - 18, f"{data['vout']:.2f} {uv} / {data['iout_max']:.2f} {ua}",
                    fontsize=8, color=c_wire, ha="right", va="center", family="DejaVu Sans Mono")
            port(x_vout, y_iso_rtn, c_wire)
            ax.text(x_vout + 10, y_iso_rtn + 26, "-VOUT (ISO RTN)", fontsize=8.5, fontweight="bold", color=c_wire,
                    ha="right", va="center", family="DejaVu Sans Mono")

        # Bottom engineering summary strip (clean 2-column layout, zero overlap)
        ax.add_patch(patches.Rectangle((21, 858), 1558, 81, facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.2, zorder=2))
        gnd_line = (
            f"{t['sch_gnd_note']}: >= {data['polygon_area_mm2']:.0f} {umm2} ({data['polygon_area_cm2']:.2f} {ucm2}), "
            f"{data['layers_text']}, {data['copper_text']} | Tj~{data['tj_est']:.1f} °C"
        )
        if is_dual:
            summary_line = (
                f"VIN={data['vin_min']:.1f}..{data['vin_max']:.1f} {uv} (Nom {data['vin_nom']:.1f}{uv}) | "
                f"OUT1={data['vout']:.2f}{uv}@{data['iout_max']:.2f}{ua} | "
                f"OUT2={data['vout2']:.2f}{uv}@{data['iout2_max']:.2f}{ua} | "
                f"Eff={data['eff_max']:.1f}% | P_loss={data['pd_total_max']:.2f}{uw}"
            )
        else:
            summary_line = (
                f"VIN={data['vin_min']:.1f}..{data['vin_max']:.1f} {uv} (Nom {data['vin_nom']:.1f} {uv}) | "
                f"VOUT={data['vout']:.2f} {uv} @ {data['iout_max']:.2f} {ua} | "
                f"Eff={data['eff_max']:.1f}% | P_loss={data['pd_total_max']:.2f} {uw}"
            )
        ax.text(44, 886, gnd_line, fontsize=7.8, fontweight="bold", color=c_wire,
                ha="left", va="center", family="DejaVu Sans Mono", zorder=3)
        ax.text(44, 918, summary_line, fontsize=7.5, color=c_muted,
                ha="left", va="center", family="DejaVu Sans Mono", zorder=3)
        ax.text(1556, 886, f"VRXFILE-power-IC-calc v{self.app_version}",
                fontsize=7.4, fontweight="bold", color=c_muted, ha="right", va="center", family="DejaVu Sans Mono", zorder=3)
        ax.text(1556, 918, self.author_name,
                fontsize=7.4, color=c_muted, ha="right", va="center", family="DejaVu Sans Mono", zorder=3)

    def export_schematic_image(self, parent_window=None):
        """Prompt for a file path and save the rendered schematic diagram as PNG or SVG."""
        t = self.translations[self.lang]
        if self.is_cleared or self.last_schematic_data is None:
            self.calculate()
            if self.is_cleared or self.last_schematic_data is None:
                return

        ic_name = self.last_schematic_data["ic_name"]
        file_path = filedialog.asksaveasfilename(
            parent=parent_window if parent_window is not None else self.root,
            title=t["schematic_dialog_title"],
            defaultextension=".png",
            filetypes=[("PNG image", "*.png"), ("SVG vector", "*.svg")],
            initialfile=f"{ic_name}_Schematic.png"
        )
        if not file_path:
            return

        try:
            fig_sch = Figure(figsize=(12.0, 7.2), dpi=200, facecolor="#FFFFFF")
            ax_sch = fig_sch.add_axes([0.0, 0.0, 1.0, 1.0])
            self.draw_schematic_on_axes(ax_sch, self.last_schematic_data, t)
            fig_sch.savefig(file_path, dpi=200, facecolor="#FFFFFF")
            messagebox.showinfo(t["schematic_saved_title"], t["schematic_saved_msg"].format(file_path),
                                parent=parent_window if parent_window is not None else self.root)
        except Exception as exc:
            messagebox.showerror(t["schematic_error_title"], t["schematic_error_msg"].format(exc),
                                 parent=parent_window if parent_window is not None else self.root)

    def show_schematic_window(self):
        """Open a modal preview window displaying the generated schematic with PNG/SVG export controls."""
        t = self.translations[self.lang]
        if self.is_cleared or self.last_schematic_data is None:
            self.calculate()
            if self.is_cleared or self.last_schematic_data is None:
                return

        win = tk.Toplevel(self.root)
        win.title(t["schematic_win_title"].format(ic=self.last_schematic_data["ic_label_full"]))
        win.geometry("1120x730")
        win.configure(bg=self.bg_color)
        win.transient(self.root)

        fig_sch = Figure(figsize=(11.0, 6.6), dpi=100, facecolor="#FFFFFF")
        ax_sch = fig_sch.add_axes([0.0, 0.0, 1.0, 1.0])
        self.draw_schematic_on_axes(ax_sch, self.last_schematic_data, t)

        canvas_sch = FigureCanvasTkAgg(fig_sch, master=win)
        canvas_sch.draw()
        canvas_sch.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 6))

        palette = self.get_theme_palette()
        btn_bar = tk.Frame(win, bg=palette["bg"])
        btn_bar.pack(fill=tk.X, padx=10, pady=(0, 10))

        btn_save = tk.Button(btn_bar, text=t["schematic_btn_save"], bg=palette["blue"], fg="#FFFFFF",
                             activebackground=palette["blue_active"], activeforeground="#FFFFFF",
                             font=("Segoe UI", 9, "bold"), bd=0, padx=16, pady=7, cursor="hand2",
                             command=lambda: self.export_schematic_image(win))
        btn_save.pack(side=tk.LEFT, padx=(0, 8))

        btn_close = tk.Button(btn_bar, text=t["schematic_btn_close"], bg=palette["btn_secondary_bg"],
                              fg=palette["btn_secondary_fg"],
                              activebackground=palette["btn_secondary_active"],
                              activeforeground=palette["btn_secondary_fg"],
                              font=("Segoe UI", 9, "bold"), bd=0, padx=16, pady=7, cursor="hand2",
                              command=win.destroy)
        btn_close.pack(side=tk.RIGHT)

    def clear_results(self):
        """Reset displayed calculation text, clear all three Matplotlib plots, and discard cached report data."""
        t = self.translations[self.lang]
        self.is_cleared = True
        self.last_output_lines = []
        self.last_plot_data = None
        self.last_schematic_data = None

        self.res_text.config(state=tk.NORMAL)
        self.res_text.delete(1.0, tk.END)
        self.res_text.insert(tk.END, t["cleared_msg"])
        self.res_text.config(state=tk.DISABLED)

        for ax in (self.ax_eff, self.ax_iin, self.ax_pd):
            ax.clear()
            ax.set_facecolor("#FFFFFF")
            ax.grid(True, linestyle="--", alpha=0.5, color="#CCCCCC")
        self.fig.tight_layout(pad=2.0)
        self.canvas.draw()

    def calculate(self):
        """Validate user inputs, compute external component values and loss curves, and refresh UI plots."""
        t = self.translations[self.lang]
        ic_name = self.get_selected_ic_name()
        ic_cfg = self.ic_profiles[ic_name]
        is_dual = ic_cfg.get("is_dual_output", False)
        is_isolated = ic_cfg.get("is_isolated_module", False)
        is_push_pull = ic_cfg.get("is_push_pull_driver", False)

        vin_min = self.vin_min_var.get()
        vin_nom = self.vin_nom_var.get()
        vin_max = self.vin_max_var.get()
        vout = ic_cfg["def_vout"] if ic_cfg["fixed_vout"] else self.vout_var.get()
        iout_max = self.iout_var.get()
        vout2 = (ic_cfg["def_vout2"] if ic_cfg["fixed_vout"] else self.vout2_var.get()) if is_dual else 0.0
        iout2_max = self.iout2_var.get() if is_dual else 0.0
        fsw_khz = ic_cfg["def_fsw"] if ic_cfg["fixed_fsw"] else self.fsw_var.get()
        tss_ms = ic_cfg["def_tss"] if ic_cfg["internal_ss"] else self.tss_var.get()

        # Range validity checks
        if vin_min > vin_max:
            messagebox.showwarning(t["err_input_title"], t["err_vin_range"])
            return
        if not (vin_min <= vin_nom <= vin_max):
            vin_nom = max(vin_min, min(vin_nom, vin_max))
            self.vin_nom_var.set(vin_nom)
        if ic_cfg["is_ldo"]:
            min_req_ch1 = vout + ic_cfg["v_dropout"]
            min_req_ch2 = (vout2 + ic_cfg.get("v_dropout2", ic_cfg["v_dropout"])) if is_dual else 0.0
            min_required_vin = max(min_req_ch1, min_req_ch2)
            if vin_min < min_required_vin:
                messagebox.showwarning(t["warn_title"], t["warn_ldo_dropout"].format(min_required_vin))
                return
        elif (not is_isolated) and (not is_push_pull) and vout >= vin_min:
            messagebox.showwarning(t["warn_title"], t["warn_buck"])
            return

        fsw_hz = fsw_khz * 1e3
        vref = ic_cfg["vref"]  # Internal reference voltage from selected IC datasheet
        std_voltages = [6.3, 10, 16, 25, 35, 50, 63, 100]

        # 1. Feedback resistors, isolated module TRIM/OS resistor, or push-pull R_ILIM / R_DC
        r_ls = ic_cfg["r_ls"]  # kOhm (standard lower divider resistor from datasheet)
        r_hs = 0.0
        trim_direction = "none"
        trim_resistor_kohm = 0.0
        needs_snubber = False
        turns_ratio_n = 0.0
        vt_min_vus = 0.0
        r_ilim_kohm = 0.0
        r_dc_kohm = 0.0

        if is_isolated:
            r_ls = 0.0
            r_hs = 0.0
            trim_mode = ic_cfg.get("trim_mode")
            if (not ic_cfg["fixed_vout"]) and trim_mode == "rsk":
                v_nom = ic_cfg.get("vout_nom", 12.0)
                r1_trim = ic_cfg.get("trim_r1_kohm", 200.0)
                r2_trim = ic_cfg.get("trim_r2_kohm", 10.5)
                if abs(vout - v_nom) >= 0.06:
                    if vout > v_nom:
                        trim_direction = "up"
                        denom = max(0.01, vout * r2_trim - r1_trim * vref - r2_trim * vref)
                        trim_resistor_kohm = (vref * r1_trim * r2_trim) / denom
                    else:
                        trim_direction = "down"
                        denom = max(0.01, r1_trim * vref - r2_trim * (vout - vref))
                        trim_resistor_kohm = (r1_trim * r2_trim * (vout - vref)) / denom
                needs_snubber = vout <= 3.5
            elif (not ic_cfg["fixed_vout"]) and trim_mode == "vdmc":
                v_nom = ic_cfg.get("vout_nom", 5.0)
                k1 = ic_cfg.get("trim_k1", 3.83)
                k2 = ic_cfg.get("trim_k2", 4.6)
                k3 = ic_cfg.get("trim_k3", 7.87)
                if abs(vout - v_nom) >= 0.02:
                    if vout > v_nom:
                        trim_direction = "up"
                        trim_resistor_kohm = max(0.0, k2 / (vout - v_nom) - k3)
                    else:
                        trim_direction = "down"
                        trim_resistor_kohm = max(0.0, (vout * k1 - k2) / (v_nom - vout) - k3)
            elif (not ic_cfg["fixed_vout"]) and trim_mode == "frontgrade":
                v_nom = ic_cfg.get("vout_nom", 5.0)
                if vout < v_nom - 0.02:
                    trim_direction = "down"
                    rp_ohm = (vout * 200.0) / max(0.01, 1.01 * v_nom - vout)
                    ros_ohm = (20000.0 * rp_ohm) / max(1.0, 20000.0 - rp_ohm)
                    trim_resistor_kohm = ros_ohm / 1000.0
            elif (not ic_cfg["fixed_vout"]) and trim_mode == "vdv":
                v_nom = ic_cfg.get("vout_nom", 12.0)
                if abs(vout - v_nom) >= 0.02:
                    if vout > v_nom:
                        trim_direction = "up"
                        trim_resistor_kohm = max(1.0, 22.0 / (vout - v_nom) - 18.0)
                    else:
                        trim_direction = "down"
                        trim_resistor_kohm = max(1.0, 115.0 / (v_nom - vout) - 70.0)
        elif is_push_pull:
            r_ls = 0.0
            r_hs = 0.0
        else:
            r_hs = 0.0 if ic_cfg["fixed_vout"] else max(0.0, r_ls * ((vout - vref) / vref))

        r_ls2 = ic_cfg.get("r_ls2", r_ls) if is_dual else 0.0
        r_hs2 = 0.0 if (not is_dual or ic_cfg["fixed_vout"]) else max(0.0, r_ls2 * ((vout2 - vref) / vref))

        # 6. RT/CLK timing resistor calculation (precomputed for SN6507 R_DC and C_SS)
        rt_kohm = 0.0
        if is_push_pull:
            rt_kohm = max(4.0, min(111.0, 18248.0 / (fsw_khz ** 1.096)))
            i_pri_est = (vout * iout_max) / max(1.0, vin_min * 0.85)
            i_lim_target = max(0.10, min(1.30, max(i_pri_est * 1.6, 0.50)))
            r_ilim_kohm = max(18.0, min(261.0, 24.5 / i_lim_target))
            f_min_khz = 0.85 * fsw_khz
            vt_min_vus = (vin_max * 1000.0) / (2.0 * f_min_khz)
            v_p_min = max(0.5, vin_min - 1.0 * min(0.5, i_pri_est))
            v_s_min = 0.5 + vout
            turns_ratio_n = 1.03 * (v_s_min / v_p_min)
            if vin_max / vin_min > 1.15:
                r_dc_kohm = max(0.0, 0.816 * 0.25 * vin_nom * (rt_kohm + 1.0) - 1.0)
        elif (not ic_cfg["is_ldo"]) and (not is_isolated) and fsw_khz > 0.0:
            rt_kohm = 101756.0 / (fsw_khz ** 1.008)

        # 7. SS/TR soft-start capacitor calculation (precomputed for SN6507 Cout < 10*Css rule)
        i_ss_ua = 1.7  # Soft-start charging current 1.7 uA (TPS54561DPR)
        ss_mode = ic_cfg.get("ss_mode")
        if ss_mode == "frontgrade":
            css_nf = max(0.0, (tss_ms / 4.4 - 0.47) * 1000.0)
        elif ss_mode == "sn6507":
            css_nf = max(50.0, min(5000.0, tss_ms * (275.0 - 600.0 / r_ilim_kohm)))
        elif ic_cfg["ss_nf_per_ms"] > 0.0:
            css_nf = tss_ms * ic_cfg["ss_nf_per_ms"]
        else:
            css_nf = (tss_ms * i_ss_ua) / (vref * 0.8) if vref > 0.0 else 0.0

        # 2. Output inductor calculation (non-isolated DC-DC only)
        k_ind = 0.3  # Inductor ripple current ratio (0.3 for ceramic capacitors)
        if ic_cfg["is_ldo"] or is_isolated or is_push_pull:
            l_min_uh = 0.0
            i_ripple = 0.0
            i_l_rms = iout_max
            i_l_peak = iout_max
            i_sat_rec = 0.0
        else:
            if ic_cfg["has_integrated_inductor"]:
                l_min_uh = ic_cfg["l_int_uh"]
                l_min_h = l_min_uh * 1e-6
            else:
                l_min_h = ((vin_max - vout) / (iout_max * k_ind)) * (vout / (vin_max * fsw_hz))
                l_min_uh = max(l_min_h * 1e6, 0.47)
            i_ripple = (vout * (vin_max - vout)) / (vin_max * (l_min_uh * 1e-6) * fsw_hz)
            i_l_rms = math.sqrt(iout_max**2 + (1.0 / 12.0) * (i_ripple**2))
            i_l_peak = iout_max + (i_ripple / 2.0)
            i_sat_rec = max(i_l_peak * 1.25, ic_cfg["i_sat_floor"])

        # 3. Input capacitor calculation
        if ic_cfg["is_ldo"] or is_isolated or is_push_pull:
            cin_uf = ic_cfg["cin_min_floor"]
            i_cin_rms = 0.0
        else:
            delta_vin_target = max(0.03 * vin_min, 0.25)
            cin_calc_uf = (iout_max * 0.25) / (delta_vin_target * fsw_hz) * 1e6
            cin_uf = max(cin_calc_uf, ic_cfg["cin_min_floor"])
            i_cin_rms = iout_max * math.sqrt((vout / vin_min) * ((vin_min - vout) / vin_min))
        cin_v_min_target = max(16.0, vin_max * 1.25) if is_push_pull else vin_max * 1.25
        cin_v_rating = next((v for v in std_voltages if v >= cin_v_min_target), 100)
        cin_dielectric = t["dielectric"]

        # 4. Output capacitor calculation (CH1 and optional CH2 for dual-output ICs)
        if ic_cfg["is_ldo"]:
            cout_min_uf = ic_cfg["cout_min_floor"]
        elif is_isolated:
            cout_min_uf = 44.0 if (ic_cfg.get("trim_mode") == "rsk" and vout <= 3.5) else ic_cfg["cout_min_floor"]
        elif is_push_pull:
            cout_min_uf = min(10.0, max(1.0, (css_nf / 1000.0) * 8.0))
        else:
            delta_iout = 0.5 * iout_max
            delta_vout = 0.04 * vout
            cout_eq35_uf = (2.0 * delta_iout) / (fsw_hz * delta_vout) * 1e6
            i_oh = 0.75 * iout_max
            i_ol = 0.25 * iout_max
            v_f = 1.04 * vout
            v_i = vout
            cout_eq36_uf = (l_min_uh * 1e-6) * ((i_oh**2 - i_ol**2) / (v_f**2 - v_i**2)) * 1e6
            v_oripple = 0.005 * vout
            cout_eq37_uf = (1.0 / (8.0 * fsw_hz)) * (i_ripple / v_oripple) * 1e6
            cout_min_uf = max(cout_eq35_uf, cout_eq36_uf, cout_eq37_uf, ic_cfg["cout_min_floor"])
        cout_v_rating = next((v for v in std_voltages if v >= vout * 1.5), 100)
        cout2_min_uf = ic_cfg.get("cout2_min_floor", ic_cfg["cout_min_floor"]) if is_dual else 0.0
        cout2_v_rating = next((v for v in std_voltages if v >= vout2 * 1.5), 100) if is_dual else 0
        cout_dielectric = t["dielectric"]

        # 5. Output Schottky diode(s) calculation
        v_diode_rev = max(40.0, 1.5 * 2.0 * turns_ratio_n * vin_max) if is_push_pull else max(60.0, vin_max * 1.2)
        i_diode_max = iout_max if is_push_pull else i_l_peak
        v_fd = 0.50 if is_push_pull else 0.52  # Forward voltage drop of Schottky diode
        c_j_diode = 180e-12

        # 8. Losses, efficiency, input current, and power dissipation
        rds_on = ic_cfg["rds_on"]
        q_g = ic_cfg["q_g"]
        i_q = ic_cfg["i_q"]
        r_dcr = ic_cfg["r_dcr"]
        t_rise_s = (vin_nom * ic_cfg["t_rise_slope"] + ic_cfg["t_rise_base"]) * 1e-9

        def calc_converter_metrics(i_load, i_load2=0.0):
            """Compute efficiency, input current, total power loss, and IC loss at a given load point."""
            i_total = i_load + (i_load2 if is_dual else 0.0)
            if i_total <= 1e-6:
                i_no_load = (0.002 + 0.003 * (fsw_khz / 1000.0)) if is_push_pull else i_q
                p_q_only = vin_nom * i_no_load
                return 0.0, i_no_load, p_q_only, p_q_only

            if ic_cfg["is_ldo"]:
                # Linear LDO power dissipation: pass element drop across CH1 (+ CH2 if dual) + ground current loss
                i_in = i_total + i_q
                p_out = vout * i_load + (vout2 * i_load2 if is_dual else 0.0)
                p_in = vin_nom * i_in
                p_loss_total = max(0.0, p_in - p_out)
                p_ic_total = p_loss_total
                eff = (p_out / p_in) * 100.0 if p_in > 0.0 else 0.0
                return eff, i_in, p_loss_total, p_ic_total

            if is_isolated:
                # Isolated DC-DC module empirical loss model calibrated to datasheet efficiency curves
                p_out = vout * i_load
                p_loss_total = (
                    vin_nom * i_q
                    + ic_cfg.get("iso_k_lin", 0.1) * p_out
                    + ic_cfg.get("iso_r_eq", 0.1) * (i_load ** 2)
                )
                p_in = p_out + p_loss_total
                eff = (p_out / p_in) * 100.0 if p_in > 0.0 else 0.0
                i_in = p_in / vin_nom
                return eff, i_in, p_loss_total, p_loss_total

            if is_push_pull:
                # Isolated push-pull driver + external transformer + 2x Schottky diode loss model
                i_cc = 0.002 + 0.003 * (fsw_khz / 1000.0)
                p_out = vout * i_load
                i_pri = p_out / max(1.0, vin_nom * 0.92)
                p_ic_total = (
                    (i_pri ** 2) * rds_on
                    + vin_nom * i_cc
                    + 0.5 * vin_nom * i_pri * (vin_nom / 350e6) * fsw_hz
                )
                p_loss_total = p_ic_total + v_fd * i_load + 0.03 * p_out
                p_in = p_out + p_loss_total
                eff = (p_out / p_in) * 100.0 if p_in > 0.0 else 0.0
                i_in = p_in / vin_nom
                return eff, i_in, p_loss_total, p_ic_total

            p_cond_ic = (i_load ** 2) * rds_on * (vout / vin_nom)
            p_sw_ic = vin_nom * fsw_hz * i_load * t_rise_s
            p_gd_ic = vin_nom * q_g * fsw_hz
            p_q_ic = vin_nom * i_q

            if ic_cfg["is_synchronous"]:
                p_ls_ic = (i_load ** 2) * ic_cfg["rds_ls"] * ((vin_nom - vout) / vin_nom)
                p_ic_total = p_cond_ic + p_ls_ic + p_sw_ic + p_gd_ic + p_q_ic
                p_diode = 0.0
            else:
                p_ic_total = p_cond_ic + p_sw_ic + p_gd_ic + p_q_ic
                p_diode = ((vin_nom - vout) * i_load * v_fd) / vin_nom + 0.5 * c_j_diode * fsw_hz * ((vin_nom + v_fd) ** 2)

            p_ind = (i_load ** 2) * r_dcr
            if ic_cfg["has_integrated_inductor"]:
                p_ic_total = p_ic_total + p_ind
                p_loss_total = p_ic_total
            else:
                p_loss_total = p_ic_total + p_diode + p_ind

            p_out = vout * i_load
            p_in = p_out + p_loss_total
            eff = (p_out / p_in) * 100.0
            i_in = p_in / vin_nom
            return eff, i_in, p_loss_total, p_ic_total

        eff_max, iin_max, pd_total_max, pd_ic_max = calc_converter_metrics(iout_max, iout2_max)
        pd_ch1_max = max(0.0, (vin_nom - vout) * iout_max) if ic_cfg["is_ldo"] else pd_total_max
        pd_ch2_max = max(0.0, (vin_nom - vout2) * iout2_max) if (is_dual and ic_cfg["is_ldo"]) else 0.0

        # 9. Ground polygon area calculation for maximum load (combined CH1 + CH2 thermal dissipation)
        layers_factor = {
            "1 layer": 1.35, "2 layers": 1.0, "4 layers": 0.72, "6 layers": 0.60,
            "8 layers": 0.54, "12 layers": 0.48, "14 layers": 0.46, "16 layers": 0.44, "20 layers": 0.41,
            "1 слой": 1.35, "2 слоя": 1.0, "4 слоя": 0.72, "6 слоев": 0.60,
            "8 слоев": 0.54, "12 слоев": 0.48, "14 слоев": 0.46, "16 слоев": 0.44, "20 слоев": 0.41
        }[self.layers_var.get()]
        copper_factor = {
            "0.5 oz (18 um)": 1.30, "1 oz (35 um)": 1.0, "2 oz (70 um)": 0.78, "3 oz (105 um)": 0.65,
            "0.5 oz (18 мкм)": 1.30, "1 oz (35 мкм)": 1.0, "2 oz (70 мкм)": 0.78, "3 oz (105 мкм)": 0.65
        }[self.copper_var.get()]

        base_area_mm2 = ic_cfg["base_area_ref"] * (pd_total_max / ic_cfg["pd_ref"]) * layers_factor * copper_factor
        polygon_area_mm2 = max(100.0, base_area_mm2)
        polygon_area_cm2 = polygon_area_mm2 / 100.0
        r_theta_eff = ic_cfg["r_theta_base"] * layers_factor * copper_factor
        tj_est = 25.0 + pd_ic_max * r_theta_eff

        # Display text calculation results (numbered 1 through 9)
        self.res_text.config(state=tk.NORMAL)
        self.res_text.delete(1.0, tk.END)
        output_lines = [t["sec6"]]
        if ic_cfg["fixed_vout"]:
            if is_dual:
                output_lines.append(t["fb_fixed_ch1"].format(vout))
                output_lines.append(t["fb_fixed_ch2"].format(vout2))
            else:
                output_lines.append(t["fb_fixed"].format(vout))
        elif is_isolated:
            if trim_direction == "up":
                output_lines.append(t["trim_up"].format(trim_resistor_kohm))
            elif trim_direction == "down":
                if ic_cfg.get("trim_mode") == "frontgrade":
                    output_lines.append(t["trim_os_down"].format(trim_resistor_kohm))
                else:
                    output_lines.append(t["trim_down"].format(trim_resistor_kohm))
            else:
                output_lines.append(t["trim_open"].format(vout))
            if needs_snubber:
                output_lines.append(t["trim_snubber"])
        elif is_push_pull:
            output_lines.append(t["pp_ilim"].format(r_ilim_kohm))
            if r_dc_kohm > 0.0:
                output_lines.append(t["pp_dc"].format(r_dc_kohm))
            else:
                output_lines.append(t["pp_dc_open"])
        elif is_dual:
            output_lines.append(t["r_ls1"].format(r_ls))
            output_lines.append(t["r_hs1"].format(r_hs))
            output_lines.append(t["r_ls2"].format(r_ls2))
            output_lines.append(t["r_hs2"].format(r_hs2))
        else:
            output_lines.append(t["r_ls"].format(r_ls))
            output_lines.append(t["r_hs"].format(r_hs))
            if ic_cfg["cff_vout_thresh"] > 0.0 and vout < ic_cfg["cff_vout_thresh"]:
                output_lines.append(t["cff_note"])

        output_lines.append("")
        output_lines.append(t["sec7"])
        if ic_cfg["is_ldo"]:
            output_lines.append(t["l_ldo"])
            output_lines.append(t["ldo_vdo"].format(ic_cfg["v_dropout"]))
        elif is_isolated:
            output_lines.append(t["l_iso"])
            iso_unit_raw = ic_cfg.get("isolation_unit", "VDC")
            iso_unit_disp = ("В AC" if iso_unit_raw == "VAC" else "В DC") if self.lang == "ru" else iso_unit_raw
            output_lines.append(t["iso_vdc"].format(ic_cfg.get("isolation_vdc", 1500), iso_unit_disp))
        elif is_push_pull:
            output_lines.append(t["xfmr_ext"])
            output_lines.append(t["xfmr_ratio"].format(turns_ratio_n))
            output_lines.append(t["xfmr_vt"].format(vt_min_vus))
        elif ic_cfg["has_integrated_inductor"]:
            output_lines.append(t["l_int"].format(l_min_uh))
            output_lines.append(t["i_l"].format(i_l_peak, i_l_rms))
        else:
            output_lines.append(t["l_min"].format(l_min_uh))
            output_lines.append(t["i_l"].format(i_l_peak, i_l_rms))
            output_lines.append(t["i_sat"].format(i_sat_rec))

        output_lines.append("")
        output_lines.append(t["sec8"])
        if ic_cfg["is_ldo"]:
            output_lines.append(t["cin_ldo"].format(cin_uf))
        elif is_isolated or is_push_pull:
            output_lines.append(t["cin_iso"].format(cin_uf, ic_cfg.get("cin_iso_note", "low-ESR")))
        else:
            output_lines.append(t["cin_cap"].format(cin_uf, i_cin_rms))
        output_lines.extend([
            t["v_rating"].format(cin_v_rating),
            t["diel_type"].format(cin_dielectric),
            "",
            t["sec9"],
        ])
        if is_dual:
            output_lines.extend([
                t["cout1_cap"].format(cout_min_uf, cout_v_rating),
                t["cout2_cap"].format(cout2_min_uf, cout2_v_rating),
                t["diel_type"].format(cout_dielectric),
            ])
        else:
            if is_isolated or is_push_pull:
                cout_note = "2 x 22 uF" if (ic_cfg.get("trim_mode") == "rsk" and vout <= 3.5) else ic_cfg.get("cout_iso_note", "low-ESR")
                output_lines.append(t["cout_iso"].format(cout_min_uf, cout_note))
            else:
                output_lines.append(t["cout_cap"].format(cout_min_uf))
            output_lines.extend([
                t["v_rating"].format(cout_v_rating),
                t["diel_type"].format(cout_dielectric),
            ])
            if ic_cfg.get("y_cap_nf", 0.0) > 0.0:
                y_val = ic_cfg["y_cap_nf"]
                y_str = f"{y_val:.0f}" if float(y_val).is_integer() else f"{y_val:.1f}"
                iso_unit_raw = ic_cfg.get("isolation_unit", "VDC")
                iso_unit_disp = ("В AC" if iso_unit_raw == "VAC" else "В DC") if self.lang == "ru" else iso_unit_raw
                output_lines.append(t["y_cap_line"].format(y_str, ic_cfg.get("isolation_vdc", 1500), iso_unit_disp))
            if ic_cfg.get("ldo_aux_bypass_note"):
                output_lines.append(t["aux_bypass_line"].format(ic_cfg["ldo_aux_bypass_note"]))
        output_lines.extend(["", t["sec10"]])
        if ic_cfg["is_ldo"]:
            output_lines.append(t["ldo_diode"])
        elif is_isolated:
            output_lines.append(t["iso_rect"])
        elif ic_cfg["is_synchronous"]:
            output_lines.append(t["sync_rect"].format(ic_cfg["rds_ls"] * 1000.0))
        else:
            if is_push_pull:
                output_lines.append(t["pp_diodes"])
            output_lines.extend([
                t["v_rev"].format(v_diode_rev),
                t["i_diode"].format(i_diode_max),
                t["v_fd"].format(v_fd),
            ])

        output_lines.append("")
        output_lines.append(t["sec11"])
        if ic_cfg["is_ldo"]:
            output_lines.append(t["ldo_fsw"])
        elif ic_cfg["fixed_fsw"]:
            output_lines.append(t["fixed_fsw"].format(fsw_khz))
        elif is_push_pull:
            output_lines.append(t["r_clk"].format(rt_kohm))
        else:
            output_lines.append(t["r_t"].format(rt_kohm))

        output_lines.append("")
        output_lines.append(t["sec12"])
        if ic_cfg["internal_ss"]:
            output_lines.append(t["int_ss"].format(tss_ms))
        else:
            output_lines.append(t["c_ss"].format(css_nf))

        output_lines.extend([
            "",
            t["sec13"],
            t["eff_line"].format(vin_nom, eff_max),
            t["pd_line"].format(pd_total_max, pd_ic_max),
        ])
        if is_dual:
            output_lines.append(t["pd_ch_line"].format(pd_ch1_max, pd_ch2_max))
        output_lines.extend([
            "",
            t["sec17"],
            t["pcb_line"].format(self.layers_var.get(), self.copper_var.get()),
            t["poly_area"].format(polygon_area_mm2, polygon_area_cm2),
            t["tj_line"].format(tj_est)
        ])
        self.res_text.insert(tk.END, "\n".join(output_lines))
        self.res_text.config(state=tk.DISABLED)

        # Generate plots for load from 0% to 100% (scaling both channels for dual-output ICs)
        load_pct = np.linspace(0, 100, 101)
        eff_arr = []
        iin_arr = []
        pd_arr = []

        for pct in load_pct:
            frac = pct / 100.0
            i_load = frac * iout_max
            i_load2 = frac * iout2_max if is_dual else 0.0
            e, iin, pd_tot, _ = calc_converter_metrics(i_load, i_load2)
            eff_arr.append(e)
            iin_arr.append(iin)
            pd_arr.append(pd_tot)

        self.is_cleared = False
        self.last_output_lines = output_lines
        self.last_plot_data = (load_pct, eff_arr, iin_arr, pd_arr)
        self.last_schematic_data = {
            "ic_name": ic_name,
            "ic_label_full": self.ic_var.get(),
            "ic_cfg": ic_cfg,
            "is_dual_output": is_dual,
            "is_isolated_module": is_isolated,
            "is_push_pull_driver": is_push_pull,
            "trim_direction": trim_direction,
            "trim_resistor_kohm": trim_resistor_kohm,
            "needs_snubber": needs_snubber,
            "turns_ratio_n": turns_ratio_n,
            "vt_min_vus": vt_min_vus,
            "r_ilim_kohm": r_ilim_kohm,
            "r_dc_kohm": r_dc_kohm,
            "vin_min": vin_min,
            "vin_nom": vin_nom,
            "vin_max": vin_max,
            "vout": vout,
            "iout_max": iout_max,
            "vout2": vout2,
            "iout2_max": iout2_max,
            "fsw_khz": fsw_khz,
            "tss_ms": tss_ms,
            "r_ls": r_ls,
            "r_hs": r_hs,
            "r_ls2": r_ls2,
            "r_hs2": r_hs2,
            "l_min_uh": l_min_uh,
            "i_l_peak": i_l_peak,
            "i_l_rms": i_l_rms,
            "i_sat_rec": i_sat_rec,
            "cin_uf": cin_uf,
            "cin_v_rating": cin_v_rating,
            "cout_min_uf": cout_min_uf,
            "cout_v_rating": cout_v_rating,
            "cout2_min_uf": cout2_min_uf,
            "cout2_v_rating": cout2_v_rating,
            "v_diode_rev": v_diode_rev,
            "i_diode_max": i_diode_max,
            "v_fd": v_fd,
            "rt_kohm": rt_kohm,
            "css_nf": css_nf,
            "eff_max": eff_max,
            "pd_total_max": pd_total_max,
            "pd_ic_max": pd_ic_max,
            "pd_ch1_max": pd_ch1_max,
            "pd_ch2_max": pd_ch2_max,
            "polygon_area_mm2": polygon_area_mm2,
            "polygon_area_cm2": polygon_area_cm2,
            "tj_est": tj_est,
            "layers_text": self.layers_var.get(),
            "copper_text": self.copper_var.get(),
        }

        # Efficiency plot
        self.ax_eff.clear()
        self.ax_eff.set_facecolor("#FFFFFF")
        self.ax_eff.plot(load_pct, eff_arr, color="#16A34A", linewidth=2.2)
        self.ax_eff.set_title(t["plot_eff_title"].format(ic=ic_name), fontsize=10, fontweight="bold", color="#000000")
        self.ax_eff.set_xlabel(t["plot_xlabel"], fontsize=9, color="#000000")
        self.ax_eff.set_ylabel(t["plot_eff_ylabel"], fontsize=9, color="#000000")
        self.ax_eff.set_xlim(0, 100)
        self.ax_eff.set_ylim(0, 100)
        self.ax_eff.grid(True, linestyle="--", alpha=0.6, color="#AAAAAA")

        # Input current plot
        self.ax_iin.clear()
        self.ax_iin.set_facecolor("#FFFFFF")
        self.ax_iin.plot(load_pct, iin_arr, color=self.blue_color, linewidth=2.2)
        self.ax_iin.set_title(t["plot_iin_title"].format(ic=ic_name), fontsize=10, fontweight="bold", color="#000000")
        self.ax_iin.set_xlabel(t["plot_xlabel"], fontsize=9, color="#000000")
        self.ax_iin.set_ylabel(t["plot_iin_ylabel"], fontsize=9, color="#000000")
        self.ax_iin.set_xlim(0, 100)
        self.ax_iin.grid(True, linestyle="--", alpha=0.6, color="#AAAAAA")

        # Converter power dissipation plot
        self.ax_pd.clear()
        self.ax_pd.set_facecolor("#FFFFFF")
        self.ax_pd.plot(load_pct, pd_arr, color="#DC2626", linewidth=2.2)
        self.ax_pd.set_title(t["plot_pd_title"].format(ic=ic_name), fontsize=10, fontweight="bold", color="#000000")
        self.ax_pd.set_xlabel(t["plot_xlabel"], fontsize=9, color="#000000")
        self.ax_pd.set_ylabel(t["plot_pd_ylabel"], fontsize=9, color="#000000")
        self.ax_pd.set_xlim(0, 100)
        self.ax_pd.grid(True, linestyle="--", alpha=0.6, color="#AAAAAA")

        self.fig.tight_layout(pad=2.0)
        self.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = TPS54561CalculatorApp(root)
    root.mainloop()
