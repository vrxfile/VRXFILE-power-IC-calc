# Program: VRXFILE-power-IC-calc.py — DC-DC Converter External Components Calculator
# Author: Rostislav Varzar
# Email: vrxfile@mail.ru, vrxfile1987@gmail.com
# Version: 2.0.0

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import math
from datetime import datetime
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.backends.backend_pdf import PdfPages

class TPS54561CalculatorApp:
    def __init__(self, root):
        self.root = root
        self.author_name = "Rostislav Varzar"
        self.author_emails = "vrxfile@mail.ru, vrxfile1987@gmail.com"
        self.app_version = "2.0.0"
        self.lang = "en"
        self.is_cleared = False
        self.last_output_lines = []
        self.last_plot_data = None
        self.ic_profiles = self.build_ic_profiles()
        self.translations = self.build_translations()

        self.root.title(self.translations[self.lang]["window_title"].format(ic="TPS54561DPR (DC-DC)"))
        self.root.geometry("1260x920")
        # 1. Standard Windows window, disable maximize and resizing
        self.root.resizable(False, False)
        self.root.configure(bg="#000000")

        # Color scheme: black, blue, white
        self.bg_color = "#000000"
        self.fg_color = "#FFFFFF"
        self.blue_color = "#0055FF"
        self.blue_active = "#0033AA"
        self.entry_bg = "#111122"

        self.setup_styles()
        self.create_variables()
        self.create_widgets()
        self.calculate()

    def build_ic_profiles(self):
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
                "mode_note_en": "Dual adj. 750/250 mA low-noise LDO, Vref=1.22 V, Vdo=300 mV, QFN-28",
                "mode_note_ru": "Двойной рег. 750/250 мА малошум. LDO, Vref=1.22 В, Vdo=300 мВ, QFN-28"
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
                "mode_note_en": "Dual fixed 3.3 V (300 mA) / 5 V (180 mA) auto LDO, Vdo=500 mV, DSO-12",
                "mode_note_ru": "Двойной фиксир. 3.3 В (300 мА) / 5 В (180 мА) автом. LDO, DSO-12"
            }
        }

    def build_translations(self):
        return {
            "en": {
                "window_title": "Power IC Calculator — {ic}",
                "ic_frame": " Power Regulator IC (DC-DC / LDO) ",
                "ic_label": "Select IC:",
                "input_frame": " Input Parameters ",
                "pcb_frame": " PCB Parameters ",
                "res_frame": " Calculation Results ",
                "vin_min": "Min. Input Voltage Vin_min (V):",
                "vin_nom": "Nom. Input Voltage Vin_nom (V):",
                "vin_max": "Max. Input Voltage Vin_max (V):",
                "vout": "Output Voltage Vout (V):",
                "iout": "Max. Output Current Iout_max (A):",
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
                "fb_fixed": "   • Not required (internal fixed Vout = {:.2f} V)",
                "cff_note": "   • Feedforward cap (C_FF):   22 pF across R_HS (Vout < 2 V)",
                "sec7": "2. OUTPUT INDUCTOR (L1):",
                "l_min": "   • Min. inductance (Lo):     {:.2f} uH",
                "l_int": "   • Integrated shielded L1:   {:.1f} uH (internal module)",
                "l_ldo": "   • Not required (linear LDO regulator)",
                "ldo_vdo": "   • Typ. dropout (Vdo):       {:.3f} V (at max. Iout)",
                "i_l": "   • Max. current (Peak/RMS):  {:.2f} A / {:.2f} A",
                "i_sat": "   • Saturation current (Isat): >= {:.2f} A",
                "sec8": "3. INPUT CAPACITOR (Cin):",
                "cin_cap": "   • Min. capacitance:         {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • Min. capacitance:         {:.2f} uF (low-ESR ceramic)",
                "v_rating": "   • Voltage rating:           >= {} V",
                "diel_type": "   • Dielectric type:          {}",
                "sec9": "4. OUTPUT CAPACITOR (Cout):",
                "cout_cap": "   • Min. capacitance:         {:.2f} uF",
                "sec10": "5. OUTPUT SCHOTTKY DIODE (D1):",
                "v_rev": "   • Reverse voltage:          >= {:.1f} V",
                "i_diode": "   • Maximum current:          >= {:.2f} A",
                "v_fd": "   • Forward voltage (Vf):     {:.2f} V",
                "sync_rect": "   • Not required (internal sync LS-FET: {:.0f} mOhm)",
                "ldo_diode": "   • Not required (linear LDO regulator)",
                "sec11": "6. FREQUENCY RESISTOR (RT/CLK):",
                "r_t": "   • Resistance (R_T):         {:.2f} kOhm",
                "fixed_fsw": "   • Not required (internal fixed fsw = {:.0f} kHz)",
                "ldo_fsw": "   • Not required (linear LDO — DC operation)",
                "sec12": "7. SOFT-START CAPACITOR (SS/TR):",
                "c_ss": "   • Capacitance (C_SS):       {:.2f} nF",
                "int_ss": "   • Not required (internal soft-start ~{:.1f} ms)",
                "sec13": "8. EFFICIENCY AND POWER AT MAX. LOAD:",
                "eff_line": "   • Efficiency (at Vin={:.1f} V): {:.2f} %",
                "pd_line": "   • Power dissipation (Tot/IC): {:.2f} W / {:.2f} W",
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
                "author_body": "VRXFILE-power-IC-calc.py — Power IC External Components Calculator\nSupported ICs (DC-DC): MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, TPS54561DPR, TPSM5601R5HRDAR\nSupported ICs (LDO): ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, LT3030HUFD, TLE4473GV53AUMA2\n\nAuthor: {author}\nEmail: {emails}\nVersion: {version}",
                "pdf_dialog_title": "Save PDF Report",
                "pdf_report_title": "{ic} Power IC Calculation Report",
                "pdf_meta_line": "Author: {author} | Email: {emails} | Version: {version} | Date: {date}",
                "pdf_inputs_header": "INPUT PARAMETERS:",
                "pdf_results_header": "CALCULATION RESULTS:",
                "pdf_plots_title": "{ic} Performance Curves (0% - 100% Load)",
                "pdf_saved_title": "PDF Report Saved",
                "pdf_saved_msg": "PDF report successfully saved to:\n{}",
                "pdf_error_title": "PDF Export Error",
                "pdf_error_msg": "Failed to generate PDF report:\n{}"
            },
            "ru": {
                "window_title": "Калькулятор ИС питания — {ic}",
                "ic_frame": " Выбор микросхемы (DC-DC / LDO) ",
                "ic_label": "Микросхема:",
                "input_frame": " Входные параметры ",
                "pcb_frame": " Параметры печатной платы (PCB) ",
                "res_frame": " Результаты расчета обвязки ",
                "vin_min": "Мин. входное напряжение Vin_min (В):",
                "vin_nom": "Ном. входное напряжение Vin_nom (В):",
                "vin_max": "Макс. входное напряжение Vin_max (В):",
                "vout": "Выходное напряжение Vout (В):",
                "iout": "Макс. выходной ток Iout_max (А):",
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
                "fb_fixed": "   • Не требуется (фиксир. внутр. Vout = {:.2f} В)",
                "cff_note": "   • Конденсатор опережения (C_FF): 22 пФ паралл. R_HS (Vout < 2 В)",
                "sec7": "2. ВЫХОДНОЙ ДРОССЕЛЬ (L1):",
                "l_min": "   • Мин. индуктивность (Lo):  {:.2f} мкГн",
                "l_int": "   • Встроенный дроссель L1:   {:.1f} мкГн (интегрирован в модуль)",
                "l_ldo": "   • Не требуется (линейный стабилизатор LDO)",
                "ldo_vdo": "   • Тип. падение (Vdo):       {:.3f} В (при макс. Iout)",
                "i_l": "   • Макс. ток (I_peak / RMS): {:.2f} А / {:.2f} А",
                "i_sat": "   • Ток насыщения (I_sat):    >= {:.2f} А",
                "sec8": "3. ВХОДНОЙ КОНДЕНСАТОР (Cin):",
                "cin_cap": "   • Мин. емкость:             {:.2f} мкФ (I_rms={:.2f}А)",
                "cin_ldo": "   • Мин. емкость:             {:.2f} мкФ (керамический low-ESR)",
                "v_rating": "   • Рабочее напряжение:       >= {} В",
                "diel_type": "   • Тип диэлектрика:          {}",
                "sec9": "4. ВЫХОДНОЙ КОНДЕНСАТОР (Cout):",
                "cout_cap": "   • Мин. емкость:             {:.2f} мкФ",
                "sec10": "5. ВЫХОДНОЙ ДИОД ШОТТКИ (D1):",
                "v_rev": "   • Обратное напряжение:      >= {:.1f} В",
                "i_diode": "   • Максимальный ток:         >= {:.2f} А",
                "v_fd": "   • Падение напряжения (Vf):  {:.2f} В",
                "sync_rect": "   • Не требуется (встроенный синхронный LS-FET: {:.0f} мОм)",
                "ldo_diode": "   • Не требуется (линейный стабилизатор LDO)",
                "sec11": "6. РЕЗИСТОР ЧАСТОТЫ (RT/CLK):",
                "r_t": "   • Сопротивление (R_T):      {:.2f} кОм",
                "fixed_fsw": "   • Не требуется (фиксированная внутр. fsw = {:.0f} кГц)",
                "ldo_fsw": "   • Не требуется (линейный LDO — постоянный ток)",
                "sec12": "7. КОНДЕНСАТОР СОФТ-СТАРТА (SS/TR):",
                "c_ss": "   • Емкость (C_SS):           {:.2f} нФ",
                "int_ss": "   • Не требуется (встроенный софт-старт ~{:.1f} мс)",
                "sec13": "8. КПД И МОЩНОСТЬ ПРИ МАКС. НАГРУЗКЕ:",
                "eff_line": "   • КПД (при Vin={:.1f} В):      {:.2f} %",
                "pd_line": "   • Тепловыделение (общ/IC):  {:.2f} Вт / {:.2f} Вт",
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
                "author_body": "VRXFILE-power-IC-calc.py — Калькулятор обвязки ИС питания\nПоддерживаемые ИС (DC-DC): MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, TPS54561DPR, TPSM5601R5HRDAR\nПоддерживаемые ИС (LDO): ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, LT3030HUFD, TLE4473GV53AUMA2\n\nАвтор: {author}\nEmail: {emails}\nВерсия: {version}",
                "pdf_dialog_title": "Сохранить отчет PDF",
                "pdf_report_title": "Отчет по расчету ИС питания {ic}",
                "pdf_meta_line": "Автор: {author} | Email: {emails} | Версия: {version} | Дата: {date}",
                "pdf_inputs_header": "ВХОДНЫЕ ПАРАМЕТРЫ:",
                "pdf_results_header": "РЕЗУЛЬТАТЫ РАСЧЕТА:",
                "pdf_plots_title": "Графики характеристик {ic} (Нагрузка 0% - 100%)",
                "pdf_saved_title": "Отчет PDF сохранен",
                "pdf_saved_msg": "Отчет PDF успешно сохранен в файл:\n{}",
                "pdf_error_title": "Ошибка экспорта PDF",
                "pdf_error_msg": "Не удалось сформировать отчет PDF:\n{}"
            }
        }

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
                        fieldbackground=self.entry_bg,
                        background=self.blue_color,
                        foreground=self.fg_color,
                        arrowcolor=self.fg_color,
                        bordercolor=self.blue_color)
        style.map("TCombobox",
                  fieldbackground=[("readonly", self.entry_bg)],
                  selectbackground=[("readonly", self.blue_color)],
                  selectforeground=[("readonly", self.fg_color)])

    def create_variables(self):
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
        # 4. Switching frequency (100 kHz - 2500 kHz)
        self.fsw_var = tk.DoubleVar(value=400.0)
        # 5. Soft-start time (0.5 ms - 50 ms)
        self.tss_var = tk.DoubleVar(value=3.5)

        # PCB parameters for ground polygon calculation
        self.layers_var = tk.StringVar(value=self.translations[self.lang]["layers_values"][1])
        self.copper_var = tk.StringVar(value=self.translations[self.lang]["copper_values"][2])

    def create_slider_row(self, parent, label_text, var, min_val, max_val, step, row):
        lbl = tk.Label(parent, text=label_text, bg=self.bg_color, fg=self.fg_color,
                       font=("Segoe UI", 9, "bold"), anchor="w")
        lbl.grid(row=row, column=0, columnspan=2, sticky="w", padx=8, pady=(4, 0))
        self.slider_labels.append(lbl)

        entry = tk.Entry(parent, bg=self.entry_bg, fg=self.fg_color,
                         insertbackground=self.fg_color, font=("Consolas", 10, "bold"),
                         width=8, justify="right", bd=1, relief="solid",
                         highlightbackground=self.blue_color, highlightcolor=self.blue_color, highlightthickness=1)
        entry.grid(row=row+1, column=0, padx=8, pady=(0, 4), sticky="w")
        entry.insert(0, f"{var.get():.2f}")

        def on_scale_change(val):
            v = float(val)
            var.set(round(v, 2))
            entry.delete(0, tk.END)
            entry.insert(0, f"{v:.2f}")

        scale = tk.Scale(parent, variable=var, from_=min_val, to=max_val, resolution=step,
                         orient=tk.HORIZONTAL, bg=self.bg_color, fg=self.fg_color,
                         troughcolor=self.entry_bg, activebackground=self.blue_color,
                         highlightthickness=0, bd=0, showvalue=False, length=230,
                         command=on_scale_change)
        scale.grid(row=row+1, column=1, padx=8, pady=(0, 4), sticky="ew")

        def on_entry_change(event=None):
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
        t = self.translations[self.lang]

        # Left panel: Input parameters and Calculation results
        left_panel = tk.Frame(self.root, bg=self.bg_color, width=420)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        left_panel.pack_propagate(False)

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

        # Primary control buttons (Calculate, Clear, Exit) - Blue color
        btn_frame = tk.Frame(left_panel, bg=self.bg_color)
        btn_frame.pack(fill=tk.X, pady=(0, 6))

        btn_calc = tk.Button(btn_frame, text=t["btn_calc"], bg=self.blue_color, fg=self.fg_color,
                             activebackground=self.blue_active, activeforeground=self.fg_color,
                             font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                             command=self.calculate)
        btn_calc.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))
        self.btn_calc = btn_calc

        btn_clear = tk.Button(btn_frame, text=t["btn_clear"], bg=self.blue_color, fg=self.fg_color,
                              activebackground=self.blue_active, activeforeground=self.fg_color,
                              font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                              command=self.clear_results)
        btn_clear.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)
        self.btn_clear = btn_clear

        btn_exit = tk.Button(btn_frame, text=t["btn_exit"], bg=self.blue_color, fg=self.fg_color,
                             activebackground=self.blue_active, activeforeground=self.fg_color,
                             font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                             command=self.root.destroy)
        btn_exit.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(4, 0))
        self.btn_exit = btn_exit

        # Secondary control buttons (Language switch, Author info, PDF report) - Blue color
        btn_frame_extra = tk.Frame(left_panel, bg=self.bg_color)
        btn_frame_extra.pack(fill=tk.X, pady=(0, 8))

        self.btn_lang = tk.Button(btn_frame_extra, text=t["btn_lang"], bg=self.blue_color, fg=self.fg_color,
                                  activebackground=self.blue_active, activeforeground=self.fg_color,
                                  font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                  command=self.toggle_language)
        self.btn_lang.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))

        self.btn_author = tk.Button(btn_frame_extra, text=t["btn_author"], bg=self.blue_color, fg=self.fg_color,
                                    activebackground=self.blue_active, activeforeground=self.fg_color,
                                    font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                    command=self.show_author_info)
        self.btn_author.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)

        self.btn_pdf = tk.Button(btn_frame_extra, text=t["btn_pdf"], bg=self.blue_color, fg=self.fg_color,
                                 activebackground=self.blue_active, activeforeground=self.fg_color,
                                 font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                 command=self.export_pdf_report)
        self.btn_pdf.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(4, 0))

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

        self.fig = Figure(figsize=(8.0, 8.0), dpi=100, facecolor="#FFFFFF")
        self.ax_eff = self.fig.add_subplot(311, facecolor="#FFFFFF")
        self.ax_iin = self.fig.add_subplot(312, facecolor="#FFFFFF")
        self.ax_pd = self.fig.add_subplot(313, facecolor="#FFFFFF")

        self.canvas = FigureCanvasTkAgg(self.fig, master=right_panel)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def get_selected_ic_name(self):
        return self.ic_var.get().split(" (")[0]

    def on_ic_change(self, event=None):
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
            scale.config(from_=lo, to=hi)
            var.set(default_val)
            scale.set(default_val)
            entry.delete(0, tk.END)
            entry.insert(0, f"{default_val:.2f}")
            if locked:
                entry.config(state=tk.DISABLED)
                scale.config(state=tk.DISABLED)

        self.calculate()

    def toggle_language(self):
        old_lang = self.lang
        new_lang = "ru" if self.lang == "en" else "en"

        # Preserve selected combobox indices across language switch
        old_layers_list = self.translations[old_lang]["layers_values"]
        old_copper_list = self.translations[old_lang]["copper_values"]
        layer_idx = old_layers_list.index(self.layers_var.get()) if self.layers_var.get() in old_layers_list else 1
        copper_idx = old_copper_list.index(self.copper_var.get()) if self.copper_var.get() in old_copper_list else 2

        self.lang = new_lang
        t = self.translations[self.lang]

        self.root.title(t["window_title"].format(ic=self.ic_var.get()))
        self.ic_frame.config(text=t["ic_frame"])
        self.lbl_ic.config(text=t["ic_label"])
        self.input_frame.config(text=t["input_frame"])
        self.pcb_frame.config(text=t["pcb_frame"])
        self.res_frame.config(text=t["res_frame"])

        label_keys = ["vin_min", "vin_nom", "vin_max", "vout", "iout", "fsw", "tss"]
        for lbl, key in zip(self.slider_labels, label_keys):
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

        if self.is_cleared:
            self.clear_results()
        else:
            self.calculate()

    def show_author_info(self):
        t = self.translations[self.lang]
        messagebox.showinfo(
            t["author_title"],
            t["author_body"].format(
                author=self.author_name,
                emails=self.author_emails,
                version=self.app_version
            )
        )

    def export_pdf_report(self):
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

            input_summary = [
                f"   • {t['ic_label']} {ic_label_full}",
                f"   • {t['vin_min']} {self.vin_min_var.get():.2f}",
                f"   • {t['vin_nom']} {self.vin_nom_var.get():.2f}",
                f"   • {t['vin_max']} {self.vin_max_var.get():.2f}",
                f"   • {t['vout']} {self.vout_var.get():.2f}",
                f"   • {t['iout']} {self.iout_var.get():.2f}",
                f"   • {t['fsw']} {self.fsw_var.get():.2f}",
                f"   • {t['tss']} {self.tss_var.get():.2f}",
                f"   • {t['layers_label']} {self.layers_var.get()} | {t['copper_label']} {self.copper_var.get()}"
            ]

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

                # Page 2: All 3 Converter Performance Plots
                fig_page2 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor="#FFFFFF")
                fig_page2.suptitle(t["pdf_plots_title"].format(ic=ic_name), fontsize=12, fontweight="bold",
                                   color="#000000", y=0.97, family="DejaVu Sans")

                ax1 = fig_page2.add_subplot(311, facecolor="#FFFFFF")
                ax1.plot(load_pct, eff_arr, color=self.blue_color, linewidth=2.0)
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
                ax3.plot(load_pct, pd_arr, color=self.blue_color, linewidth=2.0)
                ax3.set_title(t["plot_pd_title"].format(ic=ic_name), fontsize=10, fontweight="bold", color="#000000")
                ax3.set_xlabel(t["plot_xlabel"], fontsize=9, color="#000000")
                ax3.set_ylabel(t["plot_pd_ylabel"], fontsize=9, color="#000000")
                ax3.set_xlim(0, 100)
                ax3.grid(True, linestyle="--", alpha=0.6, color="#AAAAAA")

                fig_page2.tight_layout(rect=[0.03, 0.03, 0.97, 0.94], pad=2.0)
                pdf.savefig(fig_page2)

            messagebox.showinfo(t["pdf_saved_title"], t["pdf_saved_msg"].format(file_path))
        except Exception as exc:
            messagebox.showerror(t["pdf_error_title"], t["pdf_error_msg"].format(exc))

    def clear_results(self):
        t = self.translations[self.lang]
        self.is_cleared = True
        self.last_output_lines = []
        self.last_plot_data = None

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
        t = self.translations[self.lang]
        ic_name = self.get_selected_ic_name()
        ic_cfg = self.ic_profiles[ic_name]

        vin_min = self.vin_min_var.get()
        vin_nom = self.vin_nom_var.get()
        vin_max = self.vin_max_var.get()
        vout = ic_cfg["def_vout"] if ic_cfg["fixed_vout"] else self.vout_var.get()
        iout_max = self.iout_var.get()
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
            min_required_vin = vout + ic_cfg["v_dropout"]
            if vin_min < min_required_vin:
                messagebox.showwarning(t["warn_title"], t["warn_ldo_dropout"].format(min_required_vin))
                return
        elif vout >= vin_min:
            messagebox.showwarning(t["warn_title"], t["warn_buck"])
            return

        fsw_hz = fsw_khz * 1e3
        vref = ic_cfg["vref"]  # Internal reference voltage from selected IC datasheet
        std_voltages = [6.3, 10, 16, 25, 35, 50, 63, 100]

        # 1. Feedback resistors calculation
        r_ls = ic_cfg["r_ls"]  # kOhm (standard lower divider resistor from datasheet)
        r_hs = 0.0 if ic_cfg["fixed_vout"] else max(0.0, r_ls * ((vout - vref) / vref))

        # 2. Output inductor calculation (DC-DC only; linear LDO requires no inductor)
        k_ind = 0.3  # Inductor ripple current ratio (0.3 for ceramic capacitors)
        if ic_cfg["is_ldo"]:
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
        if ic_cfg["is_ldo"]:
            cin_uf = ic_cfg["cin_min_floor"]
            i_cin_rms = 0.0
        else:
            delta_vin_target = max(0.03 * vin_min, 0.25)
            cin_calc_uf = (iout_max * 0.25) / (delta_vin_target * fsw_hz) * 1e6
            cin_uf = max(cin_calc_uf, ic_cfg["cin_min_floor"])
            i_cin_rms = iout_max * math.sqrt((vout / vin_min) * ((vin_min - vout) / vin_min))
        cin_v_rating = next((v for v in std_voltages if v >= vin_max * 1.25), 100)
        cin_dielectric = t["dielectric"]

        # 4. Output capacitor calculation
        if ic_cfg["is_ldo"]:
            cout_min_uf = ic_cfg["cout_min_floor"]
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
        cout_dielectric = t["dielectric"]

        # 5. Output Schottky diode calculation (asynchronous buck only)
        v_diode_rev = max(60.0, vin_max * 1.2)
        i_diode_max = i_l_peak
        v_fd = 0.52  # Forward voltage drop of Schottky diode (PDS760-13: 0.52 V)
        c_j_diode = 180e-12

        # 6. RT/CLK timing resistor calculation
        rt_kohm = 0.0 if (ic_cfg["is_ldo"] or fsw_khz <= 0.0) else (101756.0 / (fsw_khz ** 1.008))

        # 7. SS/TR soft-start capacitor calculation
        i_ss_ua = 1.7  # Soft-start charging current 1.7 uA (TPS54561DPR)
        if ic_cfg["ss_nf_per_ms"] > 0.0:
            css_nf = tss_ms * ic_cfg["ss_nf_per_ms"]
        else:
            css_nf = (tss_ms * i_ss_ua) / (vref * 0.8)

        # 8. Losses, efficiency, input current, and power dissipation
        rds_on = ic_cfg["rds_on"]
        q_g = ic_cfg["q_g"]
        i_q = ic_cfg["i_q"]
        r_dcr = ic_cfg["r_dcr"]
        t_rise_s = (vin_nom * ic_cfg["t_rise_slope"] + ic_cfg["t_rise_base"]) * 1e-9

        def calc_converter_metrics(i_load):
            if i_load <= 1e-6:
                p_q_only = vin_nom * i_q
                return 0.0, i_q, p_q_only, p_q_only

            if ic_cfg["is_ldo"]:
                # Linear LDO power dissipation: pass element drop + ground current loss
                i_in = i_load + i_q
                p_out = vout * i_load
                p_in = vin_nom * i_in
                p_loss_total = max(0.0, p_in - p_out)
                p_ic_total = p_loss_total
                eff = (p_out / p_in) * 100.0 if p_in > 0.0 else 0.0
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

        eff_max, iin_max, pd_total_max, pd_ic_max = calc_converter_metrics(iout_max)

        # 9. Ground polygon area calculation for maximum load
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
            output_lines.append(t["fb_fixed"].format(vout))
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
        else:
            output_lines.append(t["cin_cap"].format(cin_uf, i_cin_rms))
        output_lines.extend([
            t["v_rating"].format(cin_v_rating),
            t["diel_type"].format(cin_dielectric),
            "",
            t["sec9"],
            t["cout_cap"].format(cout_min_uf),
            t["v_rating"].format(cout_v_rating),
            t["diel_type"].format(cout_dielectric),
            "",
            t["sec10"],
        ])
        if ic_cfg["is_ldo"]:
            output_lines.append(t["ldo_diode"])
        elif ic_cfg["is_synchronous"]:
            output_lines.append(t["sync_rect"].format(ic_cfg["rds_ls"] * 1000.0))
        else:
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
            "",
            t["sec17"],
            t["pcb_line"].format(self.layers_var.get(), self.copper_var.get()),
            t["poly_area"].format(polygon_area_mm2, polygon_area_cm2),
            t["tj_line"].format(tj_est)
        ])
        self.res_text.insert(tk.END, "\n".join(output_lines))
        self.res_text.config(state=tk.DISABLED)

        # Generate plots for load from 0% to 100%
        load_pct = np.linspace(0, 100, 101)
        eff_arr = []
        iin_arr = []
        pd_arr = []

        for pct in load_pct:
            i_load = (pct / 100.0) * iout_max
            e, iin, pd_tot, _ = calc_converter_metrics(i_load)
            eff_arr.append(e)
            iin_arr.append(iin)
            pd_arr.append(pd_tot)

        self.is_cleared = False
        self.last_output_lines = output_lines
        self.last_plot_data = (load_pct, eff_arr, iin_arr, pd_arr)

        # Efficiency plot
        self.ax_eff.clear()
        self.ax_eff.set_facecolor("#FFFFFF")
        self.ax_eff.plot(load_pct, eff_arr, color=self.blue_color, linewidth=2.2)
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
        self.ax_pd.plot(load_pct, pd_arr, color=self.blue_color, linewidth=2.2)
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
