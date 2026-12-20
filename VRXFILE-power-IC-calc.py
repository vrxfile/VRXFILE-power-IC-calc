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
        self.lang_order = ["en", "ru", "de", "fr", "it", "es", "pl", "zh", "he", "ar", "fa"]
        self.lang_native_names = {
            "en": "English",
            "ru": "Русский",
            "de": "Deutsch",
            "fr": "Français",
            "it": "Italiano",
            "es": "Español",
            "pl": "Polski",
            "zh": "简体中文",
            "he": "עברית",
            "ar": "العربية",
            "fa": "فارسی",
        }
        self.lang = "en"
        self.theme_order = ["dark", "light", "gta", "fallout", "umbrella", "metro2033"]
        self.theme = "dark"
        self.is_cleared = False
        self.last_output_lines = []
        self.last_plot_data = None
        self.last_schematic_data = None
        self.ic_profiles = self.build_ic_profiles()
        self.ic_datasheet_meta = self.build_ic_datasheet_meta()
        self.ic_specs_european = self.build_ic_specs_european()
        self.ic_specs_global = self.build_ic_specs_global()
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
        self.accent_fg = palette["accent_fg"]
        self.entry_bg = palette["entry_bg"]
        self.root.configure(bg=self.bg_color)

        self.setup_styles()
        self.create_variables()
        self.create_widgets()
        self.calculate()

    def get_theme_palette(self, theme_name=None):
        """Return the color palette dictionary for any of the six supported UI themes."""
        mode = self.theme if theme_name is None else theme_name
        palettes = {
            "dark": {
                "bg": "#000000",
                "fg": "#FFFFFF",
                "blue": "#0055FF",
                "blue_active": "#0033AA",
                "accent_fg": "#FFFFFF",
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
            },
            "light": {
                "bg": "#F1F5F9",
                "fg": "#0F172A",
                "blue": "#0055FF",
                "blue_active": "#0033AA",
                "accent_fg": "#FFFFFF",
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
            },
            "gta": {
                "bg": "#140726",
                "fg": "#FFF5FB",
                "blue": "#FF2E93",
                "blue_active": "#D91C79",
                "accent_fg": "#FFFFFF",
                "entry_bg": "#1F0C3A",
                "disabled_bg": "#2A114B",
                "disabled_fg": "#C084FC",
                "trough_bg": "#3D1C66",
                "btn_secondary_bg": "#321656",
                "btn_secondary_fg": "#FFF5FB",
                "btn_secondary_active": "#472178",
                "specs_header_bg": "#281048",
                "specs_header_fg": "#22D3EE",
                "tree_bg": "#1A0A31",
                "tree_fg": "#FFF5FB",
                "tree_head_bg": "#2B124E",
                "tree_head_fg": "#22D3EE",
                "tree_even_bg": "#1A0A31",
                "tree_odd_bg": "#240E42",
            },
            "fallout": {
                "bg": "#061208",
                "fg": "#8CFF7A",
                "blue": "#22C55E",
                "blue_active": "#16A34A",
                "accent_fg": "#041506",
                "entry_bg": "#0B1F0F",
                "disabled_bg": "#102C16",
                "disabled_fg": "#4ADE80",
                "trough_bg": "#143A1C",
                "btn_secondary_bg": "#113318",
                "btn_secondary_fg": "#8CFF7A",
                "btn_secondary_active": "#1A4D24",
                "specs_header_bg": "#0D2612",
                "specs_header_fg": "#39FF14",
                "tree_bg": "#08190B",
                "tree_fg": "#8CFF7A",
                "tree_head_bg": "#113018",
                "tree_head_fg": "#39FF14",
                "tree_even_bg": "#08190B",
                "tree_odd_bg": "#0D2411",
            },
            "umbrella": {
                "bg": "#0C0E12",
                "fg": "#FFFFFF",
                "blue": "#DC143C",
                "blue_active": "#B01030",
                "accent_fg": "#FFFFFF",
                "entry_bg": "#141820",
                "disabled_bg": "#1D222D",
                "disabled_fg": "#98A2B3",
                "trough_bg": "#242A36",
                "btn_secondary_bg": "#232936",
                "btn_secondary_fg": "#FFFFFF",
                "btn_secondary_active": "#323A4A",
                "specs_header_bg": "#1A1217",
                "specs_header_fg": "#FF4D6D",
                "tree_bg": "#12161E",
                "tree_fg": "#FFFFFF",
                "tree_head_bg": "#22161C",
                "tree_head_fg": "#FF4D6D",
                "tree_even_bg": "#12161E",
                "tree_odd_bg": "#1A1F29",
            },
            "metro2033": {
                "bg": "#12100E",
                "fg": "#F6ECDE",
                "blue": "#EA580C",
                "blue_active": "#C2410C",
                "accent_fg": "#FFFFFF",
                "entry_bg": "#1D1916",
                "disabled_bg": "#27211C",
                "disabled_fg": "#B8A590",
                "trough_bg": "#332B24",
                "btn_secondary_bg": "#2B241E",
                "btn_secondary_fg": "#F6ECDE",
                "btn_secondary_active": "#3F342B",
                "specs_header_bg": "#231D18",
                "specs_header_fg": "#F59E0B",
                "tree_bg": "#181411",
                "tree_fg": "#F6ECDE",
                "tree_head_bg": "#29221C",
                "tree_head_fg": "#F59E0B",
                "tree_even_bg": "#181411",
                "tree_odd_bg": "#221C17",
            },
        }
        return palettes.get(mode, palettes["dark"])

    def get_pdf_theme_palette(self, theme_name=None):
        """Return the color and typography palette used to render the 4-page PDF report in the active UI theme."""
        mode = self.theme if theme_name is None else theme_name
        pdf_palettes = {
            "dark": {
                "page_bg": "#07090E",
                "header_bg": "#0D121F",
                "accent_bar": "#0055FF",
                "header_title": "#FFFFFF",
                "header_meta": "#CBD5E1",
                "section_heading": "#60A5FA",
                "divider": "#1E293B",
                "strong_border": "#334155",
                "card_bg": "#0F1627",
                "card_alt_bg": "#131C31",
                "table_head_bg": "#131C31",
                "table_head_fg": "#60A5FA",
                "text_primary": "#FFFFFF",
                "text_secondary": "#CBD5E1",
                "text_muted": "#94A3B8",
                "font_sans": "DejaVu Sans",
                "font_mono": "DejaVu Sans Mono",
            },
            "light": {
                "page_bg": "#FFFFFF",
                "header_bg": "#0B1120",
                "accent_bar": "#0055FF",
                "header_title": "#FFFFFF",
                "header_meta": "#CBD5E1",
                "section_heading": "#0055FF",
                "divider": "#CBD5E1",
                "strong_border": "#1E293B",
                "card_bg": "#FFFFFF",
                "card_alt_bg": "#F8FAFC",
                "table_head_bg": "#0F172A",
                "table_head_fg": "#FFFFFF",
                "text_primary": "#0F172A",
                "text_secondary": "#334155",
                "text_muted": "#64748B",
                "font_sans": "DejaVu Sans",
                "font_mono": "DejaVu Sans Mono",
            },
            "gta": {
                "page_bg": "#140726",
                "header_bg": "#281048",
                "accent_bar": "#FF2E93",
                "header_title": "#FFF5FB",
                "header_meta": "#F5D0FE",
                "section_heading": "#22D3EE",
                "divider": "#4E1F82",
                "strong_border": "#C026D3",
                "card_bg": "#1F0C3A",
                "card_alt_bg": "#2B114F",
                "table_head_bg": "#361563",
                "table_head_fg": "#22D3EE",
                "text_primary": "#FFF5FB",
                "text_secondary": "#F5D0FE",
                "text_muted": "#67E8F9",
                "font_sans": "DejaVu Sans",
                "font_mono": "DejaVu Sans Mono",
            },
            "fallout": {
                "page_bg": "#061208",
                "header_bg": "#0D2612",
                "accent_bar": "#39FF14",
                "header_title": "#8CFF7A",
                "header_meta": "#56E350",
                "section_heading": "#39FF14",
                "divider": "#1E5C29",
                "strong_border": "#32A846",
                "card_bg": "#0B1F0F",
                "card_alt_bg": "#102D15",
                "table_head_bg": "#143A1C",
                "table_head_fg": "#39FF14",
                "text_primary": "#8CFF7A",
                "text_secondary": "#56E350",
                "text_muted": "#39B543",
                "font_sans": "DejaVu Sans Mono",
                "font_mono": "DejaVu Sans Mono",
            },
            "umbrella": {
                "page_bg": "#0C0E12",
                "header_bg": "#1A1217",
                "accent_bar": "#DC143C",
                "header_title": "#FFFFFF",
                "header_meta": "#D8DEE9",
                "section_heading": "#FF4D6D",
                "divider": "#2B313E",
                "strong_border": "#B91C3A",
                "card_bg": "#141820",
                "card_alt_bg": "#1B202B",
                "table_head_bg": "#22161C",
                "table_head_fg": "#FF4D6D",
                "text_primary": "#FFFFFF",
                "text_secondary": "#D8DEE9",
                "text_muted": "#98A2B3",
                "font_sans": "DejaVu Sans",
                "font_mono": "DejaVu Sans Mono",
            },
            "metro2033": {
                "page_bg": "#12100E",
                "header_bg": "#231D18",
                "accent_bar": "#EA580C",
                "header_title": "#F6ECDE",
                "header_meta": "#D7C3AA",
                "section_heading": "#F59E0B",
                "divider": "#44362B",
                "strong_border": "#8C5327",
                "card_bg": "#1D1916",
                "card_alt_bg": "#27211C",
                "table_head_bg": "#31261E",
                "table_head_fg": "#F59E0B",
                "text_primary": "#F6ECDE",
                "text_secondary": "#D7C3AA",
                "text_muted": "#B8956E",
                "font_sans": "DejaVu Sans",
                "font_mono": "DejaVu Sans Mono",
            },
        }
        return pdf_palettes.get(mode, pdf_palettes["dark"])

    def build_ic_profiles(self):
        """Return datasheet parameter profiles for all 36 supported DC-DC and LDO power ICs."""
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
            },
            "LMR14050SDDA": {
                "regulator_type": "DC-DC",
                "is_ldo": False,
                "fixed_vout": False,
                "v_dropout": 0.0,
                "ss_nf_per_ms": 4.0,
                "rt_mode": "lmr14050",
                "vin_min_lim": 4.0,
                "vin_max_lim": 40.0,
                "vout_min_lim": 0.8,
                "vout_max_lim": 28.0,
                "iout_min_lim": 0.1,
                "iout_max_lim": 5.0,
                "fsw_min_lim": 200.0,
                "fsw_max_lim": 2500.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 50.0,
                "def_vin_min": 7.0,
                "def_vin_nom": 12.0,
                "def_vin_max": 36.0,
                "def_vout": 5.0,
                "def_iout": 5.0,
                "def_fsw": 300.0,
                "def_tss": 5.0,
                "vref": 0.75,
                "r_ls": 10.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": False,
                "internal_ss": False,
                "rds_on": 0.09,
                "rds_ls": 0.0,
                "q_g": 2.5e-9,
                "i_q": 40e-6,
                "r_dcr": 0.015,
                "t_rise_slope": 0.18,
                "t_rise_base": 3.0,
                "cin_min_floor": 4.7,
                "cout_min_floor": 0.0,
                "i_sat_floor": 7.5,
                "base_area_ref": 661.0,
                "pd_ref": 1.1,
                "r_theta_base": 43.2,
                "cff_vout_thresh": 0.0,
                "mode_note_en": "4-40 V / 5 A Async Buck, 40 uA sleep Iq, RT/SYNC & ext. SS, HSOIC-8",
                "mode_note_ru": "4-40 В / 5 А асинхр. Buck, Iq 40 мкА, RT/SYNC и внеш. SS, HSOIC-8"
            },
            "NCV5663DSADJR4G": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": False,
                "v_dropout": 1.3,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 2.0,
                "vin_max_lim": 9.0,
                "vout_min_lim": 0.9,
                "vout_max_lim": 7.7,
                "iout_min_lim": 0.01,
                "iout_max_lim": 3.0,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 3.3,
                "def_vin_nom": 3.3,
                "def_vin_max": 5.5,
                "def_vout": 1.8,
                "def_iout": 2.0,
                "def_fsw": 0.0,
                "def_tss": 0.5,
                "vref": 0.9,
                "r_ls": 10.0,
                "has_integrated_inductor": False,
                "l_int_uh": 0.0,
                "is_synchronous": False,
                "fixed_fsw": True,
                "internal_ss": True,
                "rds_on": 0.0,
                "rds_ls": 0.0,
                "q_g": 0.0,
                "i_q": 1.3e-3,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 150.0,
                "cout_min_floor": 33.0,
                "i_sat_floor": 0.0,
                "base_area_ref": 625.0,
                "pd_ref": 1.5,
                "r_theta_base": 45.0,
                "cff_vout_thresh": 0.0,
                "ldo_no_en": False,
                "ldo_no_sense": True,
                "ldo_no_epad": False,
                "mode_note_en": "Adj. 0.9-7.7 V, 3 A ultra-fast auto LDO, Vref=0.9 V, Vdo=1.3 V, D2PAK-5",
                "mode_note_ru": "Рег. 0.9-7.7 В, 3 А сверхбыстр. автом. LDO, Vref=0.9 В, Vdo=1.3 В, D2PAK-5"
            },
            "TPS7A2433DBVR": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.25,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 2.4,
                "vin_max_lim": 18.0,
                "vout_min_lim": 3.3,
                "vout_max_lim": 3.3,
                "iout_min_lim": 0.001,
                "iout_max_lim": 0.2,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 3.8,
                "def_vin_nom": 5.3,
                "def_vin_max": 18.0,
                "def_vout": 3.3,
                "def_iout": 0.2,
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
                "i_q": 2.0e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 1.0,
                "cout_min_floor": 2.2,
                "i_sat_floor": 0.0,
                "base_area_ref": 400.0,
                "pd_ref": 0.5,
                "r_theta_base": 167.8,
                "cff_vout_thresh": 0.0,
                "ldo_no_en": False,
                "ldo_no_sense": True,
                "ldo_no_epad": True,
                "mode_note_en": "Fixed 3.3 V, 200 mA 18 V ultra-low-Iq (2.0 uA) LDO, Vdo=250 mV, SOT-23-5",
                "mode_note_ru": "Фиксир. 3.3 В, 200 мА 18 В сверхмалый Iq (2.0 мкА) LDO, Vdo=250 мВ, SOT-23-5"
            },
            "TPS7B8633QDDAR": {
                "regulator_type": "LDO",
                "is_ldo": True,
                "fixed_vout": True,
                "v_dropout": 0.535,
                "ss_nf_per_ms": 0.0,
                "vin_min_lim": 3.0,
                "vin_max_lim": 40.0,
                "vout_min_lim": 3.3,
                "vout_max_lim": 3.3,
                "iout_min_lim": 0.001,
                "iout_max_lim": 0.5,
                "fsw_min_lim": 0.0,
                "fsw_max_lim": 0.0,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_vin_min": 4.5,
                "def_vin_nom": 13.5,
                "def_vin_max": 40.0,
                "def_vout": 3.3,
                "def_iout": 0.5,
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
                "i_q": 17e-6,
                "r_dcr": 0.0,
                "t_rise_slope": 0.0,
                "t_rise_base": 0.0,
                "cin_min_floor": 1.0,
                "cout_min_floor": 2.2,
                "i_sat_floor": 0.0,
                "base_area_ref": 550.0,
                "pd_ref": 1.0,
                "r_theta_base": 41.8,
                "cff_vout_thresh": 0.0,
                "ldo_no_en": False,
                "ldo_no_sense": True,
                "ldo_no_epad": False,
                "ldo_pg_pin": False,
                "mode_note_en": "Fixed 3.3 V, 500 mA 40 V auto LDO, 17 uA Iq, Vdo=535 mV, HSOIC-8 PowerPAD",
                "mode_note_ru": "Фиксир. 3.3 В, 500 мА 40 В автом. LDO, Iq 17 мкА, Vdo=535 мВ, HSOIC-8 PowerPAD"
            }
        }

    def build_translations(self):
        """Return localized UI strings, labels, and report templates for all eleven supported languages."""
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
                "btn_lang": "LANG: EN",
                "btn_author": "AUTHOR",
                "btn_pdf": "PDF REPORT",
                "btn_schematic": "SCHEMATIC (PNG)",
                "btn_specs": "IC SPECS",
                "btn_theme": "THEME: {name}",
                "btn_theme_light": "THEME: LIGHT",
                "btn_theme_dark": "THEME: DARK",
                "theme_names": {
                    "dark": "Dark",
                    "light": "Light",
                    "gta": "GTA (Miami)",
                    "fallout": "Fallout (Pip-Boy)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "Metro 2033"
                },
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
                "author_body": "VRXFILE-power-IC-calc.py — Power IC External Components Calculator\nSupported ICs (DC-DC): 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nSupported ICs (LDO): ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\nAuthor: {author}\nEmail: {emails}\nVersion: {version}",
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
                "btn_lang": "ЯЗЫК: RU",
                "btn_author": "АВТОР",
                "btn_pdf": "ОТЧЕТ PDF",
                "btn_schematic": "СХЕМА (PNG)",
                "btn_specs": "ХАРАКТЕРИСТИКИ",
                "btn_theme": "ТЕМА: {name}",
                "btn_theme_light": "ТЕМА: СВЕТЛАЯ",
                "btn_theme_dark": "ТЕМА: ТЕМНАЯ",
                "theme_names": {
                    "dark": "Темная",
                    "light": "Светлая",
                    "gta": "GTA (Майами)",
                    "fallout": "Fallout (Пип-Бой)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "Метро 2033"
                },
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
                "author_body": "VRXFILE-power-IC-calc.py — Калькулятор обвязки ИС питания\nПоддерживаемые ИС (DC-DC): 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nПоддерживаемые ИС (LDO): ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\nАвтор: {author}\nEmail: {emails}\nВерсия: {version}",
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
            },
            "de": {
                "window_title": "Leistungs-IC-Rechner — {ic}",
                "ic_frame": " Spannungsregler-IC (DC-DC / LDO) ",
                "ic_label": "IC auswählen:",
                "input_frame": " Eingangsparameter ",
                "ch2_frame": " Kanal 2 Ausgang (VOUT2) ",
                "pcb_frame": " Leiterplattenparameter (PCB) ",
                "res_frame": " Berechnungsergebnisse ",
                "vin_min": "Min. Eingangsspannung Vin_min (V):",
                "vin_nom": "Nom. Eingangsspannung Vin_nom (V):",
                "vin_max": "Max. Eingangsspannung Vin_max (V):",
                "vout": "Ausgangsspannung Vout (V):",
                "vout1": "CH1 Ausgangsspannung Vout1 (V):",
                "vout2": "CH2 Ausgangsspannung Vout2 (V):",
                "iout": "Max. Ausgangsstrom Iout_max (A):",
                "iout1": "CH1 Max. Strom Iout1_max (A):",
                "iout2": "CH2 Max. Strom Iout2_max (A):",
                "fsw": "Schaltfrequenz fsw (kHz):",
                "tss": "Soft-Start-Zeit Tss (ms):",
                "layers_label": "Lagenanzahl:",
                "copper_label": "Kupferstärke:",
                "layers_values": [
                    "1 Lage", "2 Lagen", "4 Lagen", "6 Lagen",
                    "8 Lagen", "12 Lagen", "14 Lagen", "16 Lagen", "20 Lagen"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "btn_calc": "BERECHNEN",
                "btn_clear": "LEEREN",
                "btn_exit": "BEENDEN",
                "btn_lang": "SPRACHE: DE",
                "btn_author": "AUTOR",
                "btn_pdf": "PDF-BERICHT",
                "btn_schematic": "SCHALTPLAN (PNG)",
                "btn_specs": "IC-SPEZIF.",
                "btn_theme": "DESIGN: {name}",
                "btn_theme_light": "DESIGN: HELL",
                "btn_theme_dark": "DESIGN: DUNKEL",
                "theme_names": {
                    "dark": "Dunkel",
                    "light": "Hell",
                    "gta": "GTA (Miami)",
                    "fallout": "Fallout (Pip-Boy)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "Metro 2033"
                },
                "specs_win_title": "Technische Spezifikationen — {ic}",
                "specs_col_param": "Parameter",
                "specs_col_value": "Spezifikation",
                "specs_btn_close": "SCHLIESSEN",
                "pdf_specs_title": "{ic} — Technische Spezifikationen",
                "specs_labels": {
                    "part_number": "Bauteilnummer",
                    "manufacturer": "Hersteller",
                    "regulator_type": "Reglertyp",
                    "topology": "Topologie",
                    "package": "Gehäuse",
                    "temp_range": "Betriebstemperatur",
                    "vin_range": "Eingangsspannung (Vin)",
                    "vout_range": "Ausgangsspannung (Vout)",
                    "iout_max": "Max. Ausgangsstrom (Iout)",
                    "pout_nom_max": "Nom. max. Ausgangsleistung",
                    "fsw": "Schaltfrequenz (fsw)",
                    "v_dropout": "Typ. Dropout-Spannung (Vdo)",
                    "isolation": "Galvanische Trennung",
                    "integrated_l": "Integrierte Induktivität (L1)",
                    "vref": "Referenzspannung (Vref)",
                    "rds_on": "MOSFET Rds(on)",
                    "quiescent_current": "Ruhestrom (Iq)",
                    "soft_start": "Soft-Start (Tss)",
                    "min_caps": "Min. empfohlene Cin / Cout",
                    "r_theta_ja": "Basis-Wärmewiderstand (RthetaJA)",
                    "features": "Hauptmerkmale",
                    "fixed": "fest",
                    "adjustable": "einstellbar",
                    "nominal": "Nom.",
                    "programmable": "programmierbar",
                    "internal": "intern",
                    "calculated": "nach Welligkeit ber.",
                    "ldo_dc": "Linear-LDO (DC)",
                    "unit_mohm": "mOhm",
                    "unit_degc": "°C"
                },
                "cleared_msg": "Ergebnisse und Diagramme wurden gelöscht.\nDrücken Sie \"BERECHNEN\", um die Berechnung zu starten.",
                "err_input_title": "Eingabefehler",
                "err_vin_range": "Minimale Eingangsspannung (Vin_min) darf nicht größer als maximale (Vin_max) sein!",
                "warn_title": "Warnung",
                "warn_buck": "Für einen Abwärtswandler (Buck) muss Vout kleiner als Vin_min sein!",
                "warn_ldo_dropout": "Für diesen LDO muss Vin_min mindestens Vout + Vdo ({:.2f} V) betragen!",
                "dielectric": "X7R oder X5R (Keramik)",
                "sec6": "1. RÜCKKOPPLUNGSWIDERSTÄNDE (FB):",
                "r_ls": "   • Unterer Widerstand (R_LS): {:.2f} kOhm",
                "r_hs": "   • Oberer Widerstand (R_HS):  {:.2f} kOhm",
                "r_ls1": "   • CH1 unten (R_LS1):         {:.2f} kOhm",
                "r_hs1": "   • CH1 oben (R_HS1):          {:.2f} kOhm",
                "r_ls2": "   • CH2 unten (R_LS2):         {:.2f} kOhm",
                "r_hs2": "   • CH2 oben (R_HS2):          {:.2f} kOhm",
                "fb_fixed": "   • Nicht erforderlich (intern fest Vout = {:.2f} V)",
                "fb_fixed_ch1": "   • CH1 (OUT1): intern fest Vout1 = {:.2f} V",
                "fb_fixed_ch2": "   • CH2 (OUT2): intern fest Vout2 = {:.2f} V",
                "cff_note": "   • Feedforward-Kond. (C_FF):  22 pF parallel zu R_HS (Vout < 2 V)",
                "trim_up": "   • TRIM UP (TRIM an -OUT):    {:.2f} kOhm (1%)",
                "trim_down": "   • TRIM DOWN (TRIM an +OUT):  {:.2f} kOhm (1%)",
                "trim_os_down": "   • OS Trim-Down (OS-VOUT-):   {:.2f} kOhm (0.1%)",
                "trim_open": "   • TRIM-Pin:                  Offen / NC (Nom. Vout = {:.2f} V)",
                "trim_snubber": "   • TRIM RC-Snubber (<=3.5V):  820 Ohm + 220 pF (TRIM an -Vout)",
                "pp_ilim": "   • Strombegrenzung (R_ILIM):  {:.2f} kOhm (1%, SS/ILIM)",
                "pp_dc": "   • Tastgrad (R_DC):           {:.2f} kOhm (DC an GND)",
                "pp_dc_open": "   • Tastgrad (DC-Pin):         Offen / NC (48% fest)",
                "sec7": "2. AUSGANGSINDUKTIVITÄT (L1):",
                "l_min": "   • Min. Induktivität (Lo):    {:.2f} uH",
                "l_int": "   • Integrierte Spule L1:      {:.1f} uH (internes Modul)",
                "l_ldo": "   • Nicht erforderlich (Linear-LDO-Regler)",
                "ldo_vdo": "   • Typ. Dropout (Vdo):        {:.3f} V (bei max. Iout)",
                "l_iso": "   • Trennstufe:                Interner Trenntransformator",
                "iso_vdc": "   • Galvanische Trennung:      {} {}",
                "xfmr_ext": "   • Externer Übertrager:       Push-Pull mit Mittelanzapfung (T1)",
                "xfmr_ratio": "   • Übersetzungsverh. (1:N):   1 : {:.2f}",
                "xfmr_vt": "   • Min. Volt-Sek. (Vt_min):   >= {:.1f} V*us",
                "i_l": "   • Max. Strom (Peak/RMS):     {:.2f} A / {:.2f} A",
                "i_sat": "   • Sättigungsstrom (Isat):    >= {:.2f} A",
                "sec8": "3. EINGANGSKONDENSATOR (Cin):",
                "cin_cap": "   • Min. Kapazität:            {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • Min. Kapazität:            {:.2f} uF (Low-ESR-Keramik)",
                "cin_iso": "   • Min. Kapazität:            {:.2f} uF ({})",
                "v_rating": "   • Spannungsfestigkeit:       >= {} V",
                "diel_type": "   • Dielektrikumstyp:          {}",
                "sec9": "4. AUSGANGSKONDENSATOR (Cout):",
                "cout_cap": "   • Min. Kapazität:            {:.2f} uF",
                "cout_iso": "   • Min. Kapazität:            {:.2f} uF ({})",
                "y_cap_line": "   • EMV-Gleichtakt-Y-Kond.:    {} nF (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • Zusätzliche Bypass-Kond.:  {}",
                "cout1_cap": "   • CH1 (Cout1):               {:.2f} uF, >= {} V",
                "cout2_cap": "   • CH2 (Cout2):               {:.2f} uF, >= {} V",
                "sec10": "5. AUSGANGS-SCHOTTKY-DIODE (D1):",
                "v_rev": "   • Sperrspannung:             >= {:.1f} V",
                "i_diode": "   • Maximalstrom:              >= {:.2f} A",
                "v_fd": "   • Durchlassspannung (Vf):    {:.2f} V",
                "pp_diodes": "   • Konfiguration:             2 x Schottky (D1, D2 Mittelanzapf.)",
                "sync_rect": "   • Nicht erforderlich (interner Synchr.-LS-FET: {:.0f} mOhm)",
                "ldo_diode": "   • Nicht erforderlich (Linear-LDO-Regler)",
                "iso_rect": "   • Nicht erforderlich (interner isolierter Gleichrichter)",
                "sec11": "6. FREQUENZWIDERSTAND (RT/CLK):",
                "r_t": "   • Widerstand (R_T):          {:.2f} kOhm",
                "r_clk": "   • Taktwiderstand (R_CLK):    {:.2f} kOhm",
                "fixed_fsw": "   • Nicht erforderlich (intern feste fsw = {:.0f} kHz)",
                "ldo_fsw": "   • Nicht erforderlich (Linear-LDO — DC-Betrieb)",
                "sec12": "7. SOFT-START-KONDENSATOR (SS/TR):",
                "c_ss": "   • Kapazität (C_SS):          {:.2f} nF",
                "int_ss": "   • Nicht erforderlich (interner Soft-Start ~{:.1f} ms)",
                "sec13": "8. WIRKUNGSGRAD & LEISTUNG BEI MAX. LAST:",
                "eff_line": "   • Wirkungsgrad (Vin={:.1f} V): {:.2f} %",
                "pd_line": "   • Verlustleistung (Ges/IC):  {:.2f} W / {:.2f} W",
                "pd_ch_line": "   • Kanalverluste (CH1 / CH2): {:.2f} W / {:.2f} W",
                "sec17": "9. MASSEPOLYGONFLÄCHE (GND):",
                "pcb_line": "   • PCB: {}, Kupfer {}",
                "poly_area": "   • Empfohlene Fläche:         {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Gesch. Sperrschicht T_j:   {:.1f} °C (bei T_A=25°C)",
                "plot_eff_title": "{ic}: Wirkungsgrad vs. Last (0% - 100%)",
                "plot_iin_title": "{ic}: Eingangsstrom vs. Last (0% - 100%)",
                "plot_pd_title": "{ic}: Verlustleistung vs. Last (0% - 100%)",
                "plot_xlabel": "Last (%)",
                "plot_eff_ylabel": "Wirkungsgrad (%)",
                "plot_iin_ylabel": "I_in (A)",
                "plot_pd_ylabel": "Verlustleistung (W)",
                "author_title": "Autor-Informationen",
                "author_body": "VRXFILE-power-IC-calc.py — Berechnungsprogramm für externe Bauteile von Leistungs-ICs\nUnterstützte ICs (DC-DC): 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nUnterstützte ICs (LDO): ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\nAutor: {author}\nE-Mail: {emails}\nVersion: {version}",
                "pdf_dialog_title": "PDF-Bericht speichern",
                "pdf_report_title": "{ic} Berechnungsbericht Leistungs-IC",
                "pdf_meta_line": "Autor: {author} | E-Mail: {emails} | Version: {version} | Datum: {date}",
                "pdf_inputs_header": "EINGANGSPARAMETER:",
                "pdf_results_header": "BERECHNUNGSERGEBNISSE:",
                "pdf_plots_title": "{ic} Kennlinien (0% - 100% Last)",
                "pdf_schematic_title": "{ic} Typischer Anwendungsschaltplan",
                "pdf_saved_title": "PDF-Bericht gespeichert",
                "pdf_saved_msg": "PDF-Bericht erfolgreich gespeichert unter:\n{}",
                "pdf_error_title": "PDF-Exportfehler",
                "pdf_error_msg": "PDF-Bericht konnte nicht erstellt werden:\n{}",
                "schematic_win_title": "Typischer Anwendungsschaltplan — {ic}",
                "schematic_title": "{ic} — Typischer Anwendungsschaltplan",
                "schematic_btn_save": "BILD SPEICHERN (PNG)",
                "schematic_btn_close": "SCHLIESSEN",
                "schematic_dialog_title": "Schaltplanbild speichern",
                "schematic_saved_title": "Schaltplan gespeichert",
                "schematic_saved_msg": "Schaltplanbild erfolgreich gespeichert unter:\n{}",
                "schematic_error_title": "Fehler beim Speichern",
                "schematic_error_msg": "Schaltplanbild konnte nicht erstellt werden:\n{}",
                "sch_topo_async": "Asynchr. Buck (ext. L1 & D1)",
                "sch_topo_module": "Synchr.-Buck-Modul (int. L1)",
                "sch_topo_ldo_fixed": "Linear-LDO (festes Vout)",
                "sch_topo_ldo_adj": "Linear-LDO (einstellb. Vout)",
                "sch_topo_ldo_dual_fixed": "Dual-LDO (festes Vout1 & Vout2)",
                "sch_topo_ldo_dual_adj": "Dual-LDO (einstellb. Vout1 & Vout2)",
                "sch_topo_iso_fixed": "Isoliertes DC-DC-Modul (festes Vout)",
                "sch_topo_iso_trim": "Isoliertes DC-DC-Modul (TRIM)",
                "sch_topo_push_pull": "Isolierter Push-Pull-Treiber (ext. T1)",
                "sch_gnd_note": "GND-Wärmepolygon",
                "sch_int_l": "Internes L1",
                "sch_int_ss": "Interner SS",
                "sch_fixed_vout": "Festes Vout",
                "sch_sync_fet": "Synchr.-FET",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "GALVANISCHE TRENNUNG",
                "sch_trim_open": "Offen (Nom.)",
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
            "fr": {
                "window_title": "Calculateur CI Alimentation — {ic}",
                "ic_frame": " CI Régulateur (DC-DC / LDO) ",
                "ic_label": "Sélectionner CI:",
                "input_frame": " Paramètres d'entrée ",
                "ch2_frame": " Sortie Canal 2 (VOUT2) ",
                "pcb_frame": " Paramètres du PCB ",
                "res_frame": " Résultats du calcul ",
                "vin_min": "Tension d'entrée min. Vin_min (V):",
                "vin_nom": "Tension d'entrée nom. Vin_nom (V):",
                "vin_max": "Tension d'entrée max. Vin_max (V):",
                "vout": "Tension de sortie Vout (V):",
                "vout1": "CH1 Tension de sortie Vout1 (V):",
                "vout2": "CH2 Tension de sortie Vout2 (V):",
                "iout": "Courant de sortie max. Iout_max (A):",
                "iout1": "CH1 Courant max. Iout1_max (A):",
                "iout2": "CH2 Courant max. Iout2_max (A):",
                "fsw": "Fréquence de découpage fsw (kHz):",
                "tss": "Démarrage progressif Tss (ms):",
                "layers_label": "Nombre de couches:",
                "copper_label": "Épaisseur du cuivre:",
                "layers_values": [
                    "1 couche", "2 couches", "4 couches", "6 couches",
                    "8 couches", "12 couches", "14 couches", "16 couches", "20 couches"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "btn_calc": "CALCULER",
                "btn_clear": "EFFACER",
                "btn_exit": "QUITTER",
                "btn_lang": "LANGUE: FR",
                "btn_author": "AUTEUR",
                "btn_pdf": "RAPPORT PDF",
                "btn_schematic": "SCHÉMA (PNG)",
                "btn_specs": "SPÉCIFS CI",
                "btn_theme": "THÈME: {name}",
                "btn_theme_light": "THÈME: CLAIR",
                "btn_theme_dark": "THÈME: SOMBRE",
                "theme_names": {
                    "dark": "Sombre",
                    "light": "Clair",
                    "gta": "GTA (Miami)",
                    "fallout": "Fallout (Pip-Boy)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "Metro 2033"
                },
                "specs_win_title": "Spécifications techniques — {ic}",
                "specs_col_param": "Paramètre",
                "specs_col_value": "Spécification",
                "specs_btn_close": "FERMER",
                "pdf_specs_title": "{ic} — Spécifications techniques",
                "specs_labels": {
                    "part_number": "Référence",
                    "manufacturer": "Fabricant",
                    "regulator_type": "Type de régulateur",
                    "topology": "Topologie",
                    "package": "Boîtier",
                    "temp_range": "Température de fonctionnement",
                    "vin_range": "Plage tension d'entrée (Vin)",
                    "vout_range": "Tension de sortie (Vout)",
                    "iout_max": "Courant de sortie max. (Iout)",
                    "pout_nom_max": "Puissance de sortie max. nom.",
                    "fsw": "Fréquence de découpage (fsw)",
                    "v_dropout": "Tension de déchet typ. (Vdo)",
                    "isolation": "Isolation galvanique",
                    "integrated_l": "Inductance intégrée (L1)",
                    "vref": "Tension de référence (Vref)",
                    "rds_on": "MOSFET Rds(on)",
                    "quiescent_current": "Courant de repos (Iq)",
                    "soft_start": "Démarrage progressif (Tss)",
                    "min_caps": "Cin / Cout min. recommandés",
                    "r_theta_ja": "Résistance thermique base (RthetaJA)",
                    "features": "Caractéristiques principales",
                    "fixed": "fixe",
                    "adjustable": "réglable",
                    "nominal": "nom.",
                    "programmable": "programmable",
                    "internal": "interne",
                    "calculated": "calc. selon ondulation",
                    "ldo_dc": "LDO linéaire (DC)",
                    "unit_mohm": "mOhm",
                    "unit_degc": "°C"
                },
                "cleared_msg": "Les résultats et graphiques ont été effacés.\nAppuyez sur \"CALCULER\" pour lancer le calcul.",
                "err_input_title": "Erreur de saisie",
                "err_vin_range": "La tension d'entrée min. (Vin_min) ne peut pas dépasser la tension max. (Vin_max) !",
                "warn_title": "Avertissement",
                "warn_buck": "Pour un convertisseur abaisseur (Buck), Vout doit être inférieur à Vin_min !",
                "warn_ldo_dropout": "Pour ce LDO, Vin_min doit être au moins égal à Vout + Vdo ({:.2f} V) !",
                "dielectric": "X7R ou X5R (céramique)",
                "sec6": "1. RÉSISTANCES DE CONTRE-RÉACTION (FB):",
                "r_ls": "   • Résistance basse (R_LS):   {:.2f} kOhm",
                "r_hs": "   • Résistance haute (R_HS):   {:.2f} kOhm",
                "r_ls1": "   • CH1 basse (R_LS1):         {:.2f} kOhm",
                "r_hs1": "   • CH1 haute (R_HS1):         {:.2f} kOhm",
                "r_ls2": "   • CH2 basse (R_LS2):         {:.2f} kOhm",
                "r_hs2": "   • CH2 haute (R_HS2):         {:.2f} kOhm",
                "fb_fixed": "   • Non requis (Vout fixe interne = {:.2f} V)",
                "fb_fixed_ch1": "   • CH1 (OUT1): Vout1 fixe interne = {:.2f} V",
                "fb_fixed_ch2": "   • CH2 (OUT2): Vout2 fixe interne = {:.2f} V",
                "cff_note": "   • Cond. d'avance (C_FF):     22 pF en parallèle R_HS (Vout < 2 V)",
                "trim_up": "   • TRIM UP (TRIM vers -OUT):  {:.2f} kOhm (1%)",
                "trim_down": "   • TRIM DOWN (TRIM vers +OUT): {:.2f} kOhm (1%)",
                "trim_os_down": "   • OS trim-down (OS-VOUT-):   {:.2f} kOhm (0.1%)",
                "trim_open": "   • Broche TRIM:               Ouverte / NC (Vout nom. = {:.2f} V)",
                "trim_snubber": "   • Snubber RC TRIM (<=3.5V):  820 Ohm + 220 pF (TRIM vers -Vout)",
                "pp_ilim": "   • Limite courant (R_ILIM):   {:.2f} kOhm (1%, SS/ILIM)",
                "pp_dc": "   • Rapport cyclique (R_DC):   {:.2f} kOhm (DC vers GND)",
                "pp_dc_open": "   • Rapport cyclique (DC):     Ouverte / NC (48% fixe)",
                "sec7": "2. INDUCTANCE DE SORTIE (L1):",
                "l_min": "   • Inductance min. (Lo):      {:.2f} uH",
                "l_int": "   • L1 blindée intégrée:       {:.1f} uH (module interne)",
                "l_ldo": "   • Non requis (régulateur LDO linéaire)",
                "ldo_vdo": "   • Dropout typ. (Vdo):        {:.3f} V (à Iout max.)",
                "l_iso": "   • Étage d'isolation:         Transformateur d'isolation interne",
                "iso_vdc": "   • Isolation galvanique:      {} {}",
                "xfmr_ext": "   • Transformateur externe:    Push-Pull à point milieu (T1)",
                "xfmr_ratio": "   • Rapport de spires (1:N):   1 : {:.2f}",
                "xfmr_vt": "   • Produit Vt min. (Vt_min):  >= {:.1f} V*us",
                "i_l": "   • Courant max. (Crête/RMS):  {:.2f} A / {:.2f} A",
                "i_sat": "   • Courant saturation (Isat): >= {:.2f} A",
                "sec8": "3. CONDENSATEUR D'ENTRÉE (Cin):",
                "cin_cap": "   • Capacité min.:             {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • Capacité min.:             {:.2f} uF (céramique faible ESR)",
                "cin_iso": "   • Capacité min.:             {:.2f} uF ({})",
                "v_rating": "   • Tension nominale:          >= {} V",
                "diel_type": "   • Type de diélectrique:      {}",
                "sec9": "4. CONDENSATEUR DE SORTIE (Cout):",
                "cout_cap": "   • Capacité min.:             {:.2f} uF",
                "cout_iso": "   • Capacité min.:             {:.2f} uF ({})",
                "y_cap_line": "   • Cond. Y mode commun CEM:   {} nF (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • Cond. découplage aux.:     {}",
                "cout1_cap": "   • CH1 (Cout1):               {:.2f} uF, >= {} V",
                "cout2_cap": "   • CH2 (Cout2):               {:.2f} uF, >= {} V",
                "sec10": "5. DIODE SCHOTTKY DE SORTIE (D1):",
                "v_rev": "   • Tension inverse:           >= {:.1f} V",
                "i_diode": "   • Courant maximal:           >= {:.2f} A",
                "v_fd": "   • Tension directe (Vf):      {:.2f} V",
                "pp_diodes": "   • Configuration:             2 x Schottky (D1, D2 point milieu)",
                "sync_rect": "   • Non requis (LS-FET synchrone interne: {:.0f} mOhm)",
                "ldo_diode": "   • Non requis (régulateur LDO linéaire)",
                "iso_rect": "   • Non requis (redresseur isolé interne)",
                "sec11": "6. RÉSISTANCE DE FRÉQUENCE (RT/CLK):",
                "r_t": "   • Résistance (R_T):          {:.2f} kOhm",
                "r_clk": "   • Résistance horloge (R_CLK): {:.2f} kOhm",
                "fixed_fsw": "   • Non requis (fsw fixe interne = {:.0f} kHz)",
                "ldo_fsw": "   • Non requis (LDO linéaire — courant continu)",
                "sec12": "7. CONDENSATEUR SOFT-START (SS/TR):",
                "c_ss": "   • Capacité (C_SS):           {:.2f} nF",
                "int_ss": "   • Non requis (démarrage progressif interne ~{:.1f} ms)",
                "sec13": "8. RENDEMENT ET PUISSANCE À CHARGE MAX.:",
                "eff_line": "   • Rendement (à Vin={:.1f} V): {:.2f} %",
                "pd_line": "   • Dissipation (Tot/CI):      {:.2f} W / {:.2f} W",
                "pd_ch_line": "   • Pertes canaux (CH1/CH2):   {:.2f} W / {:.2f} W",
                "sec17": "9. SURFACE DU POLYGONE DE MASSE (GND):",
                "pcb_line": "   • PCB: {}, cuivre {}",
                "poly_area": "   • Surface recommandée:       {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Temp. jonction T_j est.:   {:.1f} °C (à T_A=25°C)",
                "plot_eff_title": "{ic}: Rendement vs Charge (0% - 100%)",
                "plot_iin_title": "{ic}: Courant d'entrée vs Charge (0% - 100%)",
                "plot_pd_title": "{ic}: Dissipation thermique vs Charge (0% - 100%)",
                "plot_xlabel": "Charge (%)",
                "plot_eff_ylabel": "Rendement (%)",
                "plot_iin_ylabel": "I_in (A)",
                "plot_pd_ylabel": "Pertes de puissance (W)",
                "author_title": "Informations sur l'auteur",
                "author_body": "VRXFILE-power-IC-calc.py — Calculateur de composants externes pour CI d'alimentation\nCI pris en charge (DC-DC): 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nCI pris en charge (LDO): ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\nAuteur: {author}\nE-mail: {emails}\nVersion: {version}",
                "pdf_dialog_title": "Enregistrer le rapport PDF",
                "pdf_report_title": "{ic} Rapport de calcul CI d'alimentation",
                "pdf_meta_line": "Auteur: {author} | E-mail: {emails} | Version: {version} | Date: {date}",
                "pdf_inputs_header": "PARAMÈTRES D'ENTRÉE:",
                "pdf_results_header": "RÉSULTATS DU CALCUL:",
                "pdf_plots_title": "{ic} Courbes de performance (0% - 100% Charge)",
                "pdf_schematic_title": "{ic} Schéma d'application typique",
                "pdf_saved_title": "Rapport PDF enregistré",
                "pdf_saved_msg": "Le rapport PDF a été enregistré sous:\n{}",
                "pdf_error_title": "Erreur d'export PDF",
                "pdf_error_msg": "Échec de la génération du rapport PDF:\n{}",
                "schematic_win_title": "Schéma d'application typique — {ic}",
                "schematic_title": "{ic} — Schéma d'application typique",
                "schematic_btn_save": "ENREGISTRER (PNG)",
                "schematic_btn_close": "FERMER",
                "schematic_dialog_title": "Enregistrer l'image du schéma",
                "schematic_saved_title": "Schéma enregistré",
                "schematic_saved_msg": "L'image du schéma a été enregistrée sous:\n{}",
                "schematic_error_title": "Erreur d'export du schéma",
                "schematic_error_msg": "Échec de la génération de l'image du schéma:\n{}",
                "sch_topo_async": "Buck asynchr. (L1 & D1 ext.)",
                "sch_topo_module": "Module Buck synchr. (L1 int.)",
                "sch_topo_ldo_fixed": "LDO linéaire (Vout fixe)",
                "sch_topo_ldo_adj": "LDO linéaire (Vout réglable)",
                "sch_topo_ldo_dual_fixed": "Double LDO (Vout1 & Vout2 fixes)",
                "sch_topo_ldo_dual_adj": "Double LDO (Vout1 & Vout2 réglables)",
                "sch_topo_iso_fixed": "Module DC-DC isolé (Vout fixe)",
                "sch_topo_iso_trim": "Module DC-DC isolé (TRIM)",
                "sch_topo_push_pull": "Pilote Push-Pull isolé (T1 ext.)",
                "sch_gnd_note": "Polygone thermique GND",
                "sch_int_l": "L1 interne",
                "sch_int_ss": "SS interne",
                "sch_fixed_vout": "Vout fixe",
                "sch_sync_fet": "FET synchr.",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "ISOLATION GALVANIQUE",
                "sch_trim_open": "Ouvert (Nom.)",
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
            "it": {
                "window_title": "Calcolatore IC Potenza — {ic}",
                "ic_frame": " IC Regolatore (DC-DC / LDO) ",
                "ic_label": "Seleziona IC:",
                "input_frame": " Parametri di ingresso ",
                "ch2_frame": " Uscita Canale 2 (VOUT2) ",
                "pcb_frame": " Parametri PCB ",
                "res_frame": " Risultati del calcolo ",
                "vin_min": "Tensione ingresso min. Vin_min (V):",
                "vin_nom": "Tensione ingresso nom. Vin_nom (V):",
                "vin_max": "Tensione ingresso max. Vin_max (V):",
                "vout": "Tensione di uscita Vout (V):",
                "vout1": "CH1 Tensione di uscita Vout1 (V):",
                "vout2": "CH2 Tensione di uscita Vout2 (V):",
                "iout": "Corrente di uscita max. Iout_max (A):",
                "iout1": "CH1 Corrente max. Iout1_max (A):",
                "iout2": "CH2 Corrente max. Iout2_max (A):",
                "fsw": "Frequenza commutazione fsw (kHz):",
                "tss": "Tempo di soft-start Tss (ms):",
                "layers_label": "Numero di strati:",
                "copper_label": "Spessore del rame:",
                "layers_values": [
                    "1 strato", "2 strati", "4 strati", "6 strati",
                    "8 strati", "12 strati", "14 strati", "16 strati", "20 strati"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "btn_calc": "CALCOLA",
                "btn_clear": "CANCELLA",
                "btn_exit": "ESCI",
                "btn_lang": "LINGUA: IT",
                "btn_author": "AUTORE",
                "btn_pdf": "REPORT PDF",
                "btn_schematic": "SCHEMA (PNG)",
                "btn_specs": "SPECIFICHE IC",
                "btn_theme": "TEMA: {name}",
                "btn_theme_light": "TEMA: CHIARO",
                "btn_theme_dark": "TEMA: SCURO",
                "theme_names": {
                    "dark": "Scuro",
                    "light": "Chiaro",
                    "gta": "GTA (Miami)",
                    "fallout": "Fallout (Pip-Boy)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "Metro 2033"
                },
                "specs_win_title": "Specifiche tecniche — {ic}",
                "specs_col_param": "Parametro",
                "specs_col_value": "Specifica",
                "specs_btn_close": "CHIUDI",
                "pdf_specs_title": "{ic} — Specifiche tecniche",
                "specs_labels": {
                    "part_number": "Codice componente",
                    "manufacturer": "Produttore",
                    "regulator_type": "Tipo di regolatore",
                    "topology": "Topologia",
                    "package": "Package",
                    "temp_range": "Temperatura operativa",
                    "vin_range": "Intervallo tensione ingresso (Vin)",
                    "vout_range": "Tensione di uscita (Vout)",
                    "iout_max": "Corrente di uscita max. (Iout)",
                    "pout_nom_max": "Potenza max. nominale uscita",
                    "fsw": "Frequenza commutazione (fsw)",
                    "v_dropout": "Tensione dropout tip. (Vdo)",
                    "isolation": "Isolamento galvanico",
                    "integrated_l": "Induttore integrato (L1)",
                    "vref": "Tensione di riferimento (Vref)",
                    "rds_on": "MOSFET Rds(on)",
                    "quiescent_current": "Corrente di riposo (Iq)",
                    "soft_start": "Soft-Start (Tss)",
                    "min_caps": "Cin / Cout min. consigliati",
                    "r_theta_ja": "Resistenza termica base (RthetaJA)",
                    "features": "Caratteristiche principali",
                    "fixed": "fisso",
                    "adjustable": "regolabile",
                    "nominal": "nom.",
                    "programmable": "programmabile",
                    "internal": "interno",
                    "calculated": "calc. da ripple",
                    "ldo_dc": "LDO lineare (DC)",
                    "unit_mohm": "mOhm",
                    "unit_degc": "°C"
                },
                "cleared_msg": "Risultati e grafici sono stati cancellati.\nPremi \"CALCOLA\" per eseguire il calcolo.",
                "err_input_title": "Errore di inserimento",
                "err_vin_range": "La tensione minima di ingresso (Vin_min) non può superare la massima (Vin_max)!",
                "warn_title": "Avviso",
                "warn_buck": "Per un convertitore step-down (Buck), Vout deve essere inferiore a Vin_min!",
                "warn_ldo_dropout": "Per questo LDO, Vin_min deve essere almeno Vout + Vdo ({:.2f} V)!",
                "dielectric": "X7R o X5R (ceramico)",
                "sec6": "1. RESISTORI DI RETROAZIONE (FB):",
                "r_ls": "   • Resistore inferiore (R_LS): {:.2f} kOhm",
                "r_hs": "   • Resistore superiore (R_HS): {:.2f} kOhm",
                "r_ls1": "   • CH1 inferiore (R_LS1):      {:.2f} kOhm",
                "r_hs1": "   • CH1 superiore (R_HS1):      {:.2f} kOhm",
                "r_ls2": "   • CH2 inferiore (R_LS2):      {:.2f} kOhm",
                "r_hs2": "   • CH2 superiore (R_HS2):      {:.2f} kOhm",
                "fb_fixed": "   • Non richiesto (Vout fisso interno = {:.2f} V)",
                "fb_fixed_ch1": "   • CH1 (OUT1): Vout1 fisso interno = {:.2f} V",
                "fb_fixed_ch2": "   • CH2 (OUT2): Vout2 fisso interno = {:.2f} V",
                "cff_note": "   • Cond. feedforward (C_FF):   22 pF in parallelo R_HS (Vout < 2 V)",
                "trim_up": "   • TRIM UP (TRIM a -OUT):      {:.2f} kOhm (1%)",
                "trim_down": "   • TRIM DOWN (TRIM a +OUT):    {:.2f} kOhm (1%)",
                "trim_os_down": "   • OS trim-down (OS-VOUT-):    {:.2f} kOhm (0.1%)",
                "trim_open": "   • Pin TRIM:                   Aperto / NC (Vout nom. = {:.2f} V)",
                "trim_snubber": "   • Snubber RC TRIM (<=3.5V):   820 Ohm + 220 pF (TRIM a -Vout)",
                "pp_ilim": "   • Limite corrente (R_ILIM):   {:.2f} kOhm (1%, SS/ILIM)",
                "pp_dc": "   • Duty-cycle (R_DC):          {:.2f} kOhm (DC a GND)",
                "pp_dc_open": "   • Duty-cycle (pin DC):        Aperto / NC (48% fisso)",
                "sec7": "2. INDUTTORE DI USCITA (L1):",
                "l_min": "   • Induttanza min. (Lo):       {:.2f} uH",
                "l_int": "   • L1 schermato integrato:     {:.1f} uH (modulo interno)",
                "l_ldo": "   • Non richiesto (regolatore LDO lineare)",
                "ldo_vdo": "   • Dropout tip. (Vdo):         {:.3f} V (a Iout max.)",
                "l_iso": "   • Stadio di isolamento:       Trasformatore di isolamento interno",
                "iso_vdc": "   • Isolamento galvanico:       {} {}",
                "xfmr_ext": "   • Trasformatore esterno:      Push-Pull a presa centrale (T1)",
                "xfmr_ratio": "   • Rapporto spire (1 : N):     1 : {:.2f}",
                "xfmr_vt": "   • Prodotto Vt min. (Vt_min):  >= {:.1f} V*us",
                "i_l": "   • Corrente max. (Picco/RMS):  {:.2f} A / {:.2f} A",
                "i_sat": "   • Corrente saturazione (Isat): >= {:.2f} A",
                "sec8": "3. CONDENSATORE DI INGRESSO (Cin):",
                "cin_cap": "   • Capacità min.:              {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • Capacità min.:              {:.2f} uF (ceramico low-ESR)",
                "cin_iso": "   • Capacità min.:              {:.2f} uF ({})",
                "v_rating": "   • Tensione nominale:          >= {} V",
                "diel_type": "   • Tipo di dielettrico:        {}",
                "sec9": "4. CONDENSATORE DI USCITA (Cout):",
                "cout_cap": "   • Capacità min.:              {:.2f} uF",
                "cout_iso": "   • Capacità min.:              {:.2f} uF ({})",
                "y_cap_line": "   • Cond. Y modo comune EMI:    {} nF (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • Cond. bypass ausiliari:     {}",
                "cout1_cap": "   • CH1 (Cout1):                {:.2f} uF, >= {} V",
                "cout2_cap": "   • CH2 (Cout2):                {:.2f} uF, >= {} V",
                "sec10": "5. DIODO SCHOTTKY DI USCITA (D1):",
                "v_rev": "   • Tensione inversa:           >= {:.1f} V",
                "i_diode": "   • Corrente massima:           >= {:.2f} A",
                "v_fd": "   • Tensione diretta (Vf):      {:.2f} V",
                "pp_diodes": "   • Configurazione:             2 x Schottky (D1, D2 presa centr.)",
                "sync_rect": "   • Non richiesto (LS-FET sincrono interno: {:.0f} mOhm)",
                "ldo_diode": "   • Non richiesto (regolatore LDO lineare)",
                "iso_rect": "   • Non richiesto (raddrizzatore isolato interno)",
                "sec11": "6. RESISTORE DI FREQUENZA (RT/CLK):",
                "r_t": "   • Resistenza (R_T):           {:.2f} kOhm",
                "r_clk": "   • Resistore clock (R_CLK):    {:.2f} kOhm",
                "fixed_fsw": "   • Non richiesto (fsw fissa interna = {:.0f} kHz)",
                "ldo_fsw": "   • Non richiesto (LDO lineare — funzionamento DC)",
                "sec12": "7. CONDENSATORE SOFT-START (SS/TR):",
                "c_ss": "   • Capacità (C_SS):            {:.2f} nF",
                "int_ss": "   • Non richiesto (soft-start interno ~{:.1f} ms)",
                "sec13": "8. EFFICIENZA E POTENZA A CARICO MAX.:",
                "eff_line": "   • Efficienza (a Vin={:.1f} V): {:.2f} %",
                "pd_line": "   • Dissipazione (Tot/IC):      {:.2f} W / {:.2f} W",
                "pd_ch_line": "   • Perdite canali (CH1/CH2):   {:.2f} W / {:.2f} W",
                "sec17": "9. AREA POLIGONO DI MASSA (GND):",
                "pcb_line": "   • PCB: {}, rame {}",
                "poly_area": "   • Area consigliata:           {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Temp. giunzione T_j stim.:  {:.1f} °C (a T_A=25°C)",
                "plot_eff_title": "{ic}: Efficienza vs Carico (0% - 100%)",
                "plot_iin_title": "{ic}: Corrente di ingresso vs Carico (0% - 100%)",
                "plot_pd_title": "{ic}: Dissipazione di potenza vs Carico (0% - 100%)",
                "plot_xlabel": "Carico (%)",
                "plot_eff_ylabel": "Efficienza (%)",
                "plot_iin_ylabel": "I_in (A)",
                "plot_pd_ylabel": "Potenza dissipata (W)",
                "author_title": "Informazioni sull'autore",
                "author_body": "VRXFILE-power-IC-calc.py — Calcolatore componenti esterni per IC di potenza\nIC supportati (DC-DC): 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nIC supportati (LDO): ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\nAutore: {author}\nEmail: {emails}\nVersione: {version}",
                "pdf_dialog_title": "Salva report PDF",
                "pdf_report_title": "{ic} Report di calcolo IC di potenza",
                "pdf_meta_line": "Autore: {author} | Email: {emails} | Versione: {version} | Data: {date}",
                "pdf_inputs_header": "PARAMETRI DI INGRESSO:",
                "pdf_results_header": "RISULTATI DEL CALCOLO:",
                "pdf_plots_title": "{ic} Curve di prestazione (0% - 100% Carico)",
                "pdf_schematic_title": "{ic} Schema applicativo tipico",
                "pdf_saved_title": "Report PDF salvato",
                "pdf_saved_msg": "Report PDF salvato correttamente in:\n{}",
                "pdf_error_title": "Errore esportazione PDF",
                "pdf_error_msg": "Impossibile generare il report PDF:\n{}",
                "schematic_win_title": "Schema applicativo tipico — {ic}",
                "schematic_title": "{ic} — Schema applicativo tipico",
                "schematic_btn_save": "SALVA IMMAGINE (PNG)",
                "schematic_btn_close": "CHIUDI",
                "schematic_dialog_title": "Salva immagine dello schema",
                "schematic_saved_title": "Schema salvato",
                "schematic_saved_msg": "Immagine dello schema salvata correttamente in:\n{}",
                "schematic_error_title": "Errore esportazione schema",
                "schematic_error_msg": "Impossibile generare l'immagine dello schema:\n{}",
                "sch_topo_async": "Buck asincrono (L1 e D1 est.)",
                "sch_topo_module": "Modulo Buck sincrono (L1 int.)",
                "sch_topo_ldo_fixed": "LDO lineare (Vout fisso)",
                "sch_topo_ldo_adj": "LDO lineare (Vout regolabile)",
                "sch_topo_ldo_dual_fixed": "Doppio LDO (Vout1 e Vout2 fissi)",
                "sch_topo_ldo_dual_adj": "Doppio LDO (Vout1 e Vout2 regolabili)",
                "sch_topo_iso_fixed": "Modulo DC-DC isolato (Vout fisso)",
                "sch_topo_iso_trim": "Modulo DC-DC isolato (TRIM)",
                "sch_topo_push_pull": "Driver Push-Pull isolato (T1 est.)",
                "sch_gnd_note": "Poligono termico GND",
                "sch_int_l": "L1 interno",
                "sch_int_ss": "SS interno",
                "sch_fixed_vout": "Vout fisso",
                "sch_sync_fet": "FET sincrono",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "ISOLAMENTO GALVANICO",
                "sch_trim_open": "Aperto (Nom.)",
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
            "es": {
                "window_title": "Calculadora CI Potencia — {ic}",
                "ic_frame": " CI Regulador (DC-DC / LDO) ",
                "ic_label": "Seleccionar CI:",
                "input_frame": " Parámetros de entrada ",
                "ch2_frame": " Salida Canal 2 (VOUT2) ",
                "pcb_frame": " Parámetros de PCB ",
                "res_frame": " Resultados del cálculo ",
                "vin_min": "Tensión entrada mín. Vin_min (V):",
                "vin_nom": "Tensión entrada nom. Vin_nom (V):",
                "vin_max": "Tensión entrada máx. Vin_max (V):",
                "vout": "Tensión de salida Vout (V):",
                "vout1": "CH1 Tensión de salida Vout1 (V):",
                "vout2": "CH2 Tensión de salida Vout2 (V):",
                "iout": "Corriente salida máx. Iout_max (A):",
                "iout1": "CH1 Corriente máx. Iout1_max (A):",
                "iout2": "CH2 Corriente máx. Iout2_max (A):",
                "fsw": "Frecuencia conmutación fsw (kHz):",
                "tss": "Tiempo arranque suave Tss (ms):",
                "layers_label": "Número de capas:",
                "copper_label": "Espesor del cobre:",
                "layers_values": [
                    "1 capa", "2 capas", "4 capas", "6 capas",
                    "8 capas", "12 capas", "14 capas", "16 capas", "20 capas"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "btn_calc": "CALCULAR",
                "btn_clear": "LIMPIAR",
                "btn_exit": "SALIR",
                "btn_lang": "IDIOMA: ES",
                "btn_author": "AUTOR",
                "btn_pdf": "INFORME PDF",
                "btn_schematic": "ESQUEMA (PNG)",
                "btn_specs": "ESPECIF. CI",
                "btn_theme": "TEMA: {name}",
                "btn_theme_light": "TEMA: CLARO",
                "btn_theme_dark": "TEMA: OSCURO",
                "theme_names": {
                    "dark": "Oscuro",
                    "light": "Claro",
                    "gta": "GTA (Miami)",
                    "fallout": "Fallout (Pip-Boy)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "Metro 2033"
                },
                "specs_win_title": "Especificaciones técnicas — {ic}",
                "specs_col_param": "Parámetro",
                "specs_col_value": "Especificación",
                "specs_btn_close": "CERRAR",
                "pdf_specs_title": "{ic} — Especificaciones técnicas",
                "specs_labels": {
                    "part_number": "Número de pieza",
                    "manufacturer": "Fabricante",
                    "regulator_type": "Tipo de regulador",
                    "topology": "Topología",
                    "package": "Encapsulado",
                    "temp_range": "Temperatura de operación",
                    "vin_range": "Rango tensión entrada (Vin)",
                    "vout_range": "Tensión de salida (Vout)",
                    "iout_max": "Corriente salida máx. (Iout)",
                    "pout_nom_max": "Potencia máx. nominal salida",
                    "fsw": "Frecuencia conmutación (fsw)",
                    "v_dropout": "Caída de tensión típ. (Vdo)",
                    "isolation": "Aislamiento galvánico",
                    "integrated_l": "Inductor integrado (L1)",
                    "vref": "Tensión de referencia (Vref)",
                    "rds_on": "MOSFET Rds(on)",
                    "quiescent_current": "Corriente de reposo (Iq)",
                    "soft_start": "Arranque suave (Tss)",
                    "min_caps": "Cin / Cout mín. recomendados",
                    "r_theta_ja": "Resistencia térmica base (RthetaJA)",
                    "features": "Características principales",
                    "fixed": "fijo",
                    "adjustable": "ajustable",
                    "nominal": "nom.",
                    "programmable": "programable",
                    "internal": "interno",
                    "calculated": "calc. por rizado",
                    "ldo_dc": "LDO lineal (DC)",
                    "unit_mohm": "mOhm",
                    "unit_degc": "°C"
                },
                "cleared_msg": "Se han borrado los resultados y gráficos.\nPulsa \"CALCULAR\" para ejecutar el cálculo.",
                "err_input_title": "Error de entrada",
                "err_vin_range": "La tensión mínima de entrada (Vin_min) no puede ser mayor que la máxima (Vin_max)!",
                "warn_title": "Advertencia",
                "warn_buck": "Para un convertidor reductor (Buck), Vout debe ser menor que Vin_min!",
                "warn_ldo_dropout": "Para este LDO, Vin_min debe ser al menos Vout + Vdo ({:.2f} V)!",
                "dielectric": "X7R o X5R (cerámico)",
                "sec6": "1. RESISTENCIAS DE REALIMENTACIÓN (FB):",
                "r_ls": "   • Resistencia inferior (R_LS): {:.2f} kOhm",
                "r_hs": "   • Resistencia superior (R_HS): {:.2f} kOhm",
                "r_ls1": "   • CH1 inferior (R_LS1):       {:.2f} kOhm",
                "r_hs1": "   • CH1 superior (R_HS1):       {:.2f} kOhm",
                "r_ls2": "   • CH2 inferior (R_LS2):       {:.2f} kOhm",
                "r_hs2": "   • CH2 superior (R_HS2):       {:.2f} kOhm",
                "fb_fixed": "   • No requerida (Vout fijo interno = {:.2f} V)",
                "fb_fixed_ch1": "   • CH1 (OUT1): Vout1 fijo interno = {:.2f} V",
                "fb_fixed_ch2": "   • CH2 (OUT2): Vout2 fijo interno = {:.2f} V",
                "cff_note": "   • Cond. feedforward (C_FF):   22 pF en paralelo R_HS (Vout < 2 V)",
                "trim_up": "   • TRIM UP (TRIM a -OUT):      {:.2f} kOhm (1%)",
                "trim_down": "   • TRIM DOWN (TRIM a +OUT):    {:.2f} kOhm (1%)",
                "trim_os_down": "   • OS trim-down (OS-VOUT-):    {:.2f} kOhm (0.1%)",
                "trim_open": "   • Pin TRIM:                   Abierto / NC (Vout nom. = {:.2f} V)",
                "trim_snubber": "   • Snubber RC TRIM (<=3.5V):   820 Ohm + 220 pF (TRIM a -Vout)",
                "pp_ilim": "   • Límite corriente (R_ILIM):  {:.2f} kOhm (1%, SS/ILIM)",
                "pp_dc": "   • Ciclo de trabajo (R_DC):    {:.2f} kOhm (DC a GND)",
                "pp_dc_open": "   • Ciclo de trabajo (pin DC):  Abierto / NC (48% fijo)",
                "sec7": "2. INDUCTOR DE SALIDA (L1):",
                "l_min": "   • Inductancia mín. (Lo):      {:.2f} uH",
                "l_int": "   • L1 apantallado integrado:   {:.1f} uH (módulo interno)",
                "l_ldo": "   • No requerido (regulador LDO lineal)",
                "ldo_vdo": "   • Caída típ. (Vdo):           {:.3f} V (a Iout máx.)",
                "l_iso": "   • Etapa de aislamiento:       Transformador de aislamiento interno",
                "iso_vdc": "   • Aislamiento galvánico:      {} {}",
                "xfmr_ext": "   • Transformador externo:      Push-Pull con toma central (T1)",
                "xfmr_ratio": "   • Relación vueltas (1 : N):   1 : {:.2f}",
                "xfmr_vt": "   • Producto Vt mín. (Vt_min):  >= {:.1f} V*us",
                "i_l": "   • Corriente máx. (Pico/RMS):  {:.2f} A / {:.2f} A",
                "i_sat": "   • Corriente saturación (Isat): >= {:.2f} A",
                "sec8": "3. CONDENSADOR DE ENTRADA (Cin):",
                "cin_cap": "   • Capacidad mín.:             {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • Capacidad mín.:             {:.2f} uF (cerámico bajo ESR)",
                "cin_iso": "   • Capacidad mín.:             {:.2f} uF ({})",
                "v_rating": "   • Tensión nominal:            >= {} V",
                "diel_type": "   • Tipo de dieléctrico:        {}",
                "sec9": "4. CONDENSADOR DE SALIDA (Cout):",
                "cout_cap": "   • Capacidad mín.:             {:.2f} uF",
                "cout_iso": "   • Capacidad mín.:             {:.2f} uF ({})",
                "y_cap_line": "   • Cond. Y modo común EMI:     {} nF (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • Cond. desacoplo aux.:       {}",
                "cout1_cap": "   • CH1 (Cout1):                {:.2f} uF, >= {} V",
                "cout2_cap": "   • CH2 (Cout2):                {:.2f} uF, >= {} V",
                "sec10": "5. DIODO SCHOTTKY DE SALIDA (D1):",
                "v_rev": "   • Tensión inversa:            >= {:.1f} V",
                "i_diode": "   • Corriente máxima:           >= {:.2f} A",
                "v_fd": "   • Tensión directa (Vf):       {:.2f} V",
                "pp_diodes": "   • Configuración:              2 x Schottky (D1, D2 toma central)",
                "sync_rect": "   • No requerido (LS-FET síncrono interno: {:.0f} mOhm)",
                "ldo_diode": "   • No requerido (regulador LDO lineal)",
                "iso_rect": "   • No requerido (rectificador aislado interno)",
                "sec11": "6. RESISTENCIA DE FRECUENCIA (RT/CLK):",
                "r_t": "   • Resistencia (R_T):          {:.2f} kOhm",
                "r_clk": "   • Resistencia reloj (R_CLK):  {:.2f} kOhm",
                "fixed_fsw": "   • No requerida (fsw fija interna = {:.0f} kHz)",
                "ldo_fsw": "   • No requerida (LDO lineal — operación DC)",
                "sec12": "7. CONDENSADOR ARRANQUE SUAVE (SS/TR):",
                "c_ss": "   • Capacidad (C_SS):           {:.2f} nF",
                "int_ss": "   • No requerido (arranque suave interno ~{:.1f} ms)",
                "sec13": "8. EFICIENCIA Y POTENCIA A CARGA MÁX.:",
                "eff_line": "   • Eficiencia (a Vin={:.1f} V): {:.2f} %",
                "pd_line": "   • Disipación (Tot/CI):        {:.2f} W / {:.2f} W",
                "pd_ch_line": "   • Pérdidas canales (CH1/CH2): {:.2f} W / {:.2f} W",
                "sec17": "9. ÁREA DE POLÍGONO DE MASA (GND):",
                "pcb_line": "   • PCB: {}, cobre {}",
                "poly_area": "   • Área recomendada:           {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Temp. unión T_j est.:       {:.1f} °C (a T_A=25°C)",
                "plot_eff_title": "{ic}: Eficiencia vs Carga (0% - 100%)",
                "plot_iin_title": "{ic}: Corriente de entrada vs Carga (0% - 100%)",
                "plot_pd_title": "{ic}: Disipación de potencia vs Carga (0% - 100%)",
                "plot_xlabel": "Carga (%)",
                "plot_eff_ylabel": "Eficiencia (%)",
                "plot_iin_ylabel": "I_in (A)",
                "plot_pd_ylabel": "Pérdida de potencia (W)",
                "author_title": "Información del autor",
                "author_body": "VRXFILE-power-IC-calc.py — Calculadora de componentes externos para CI de potencia\nCI compatibles (DC-DC): 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nCI compatibles (LDO): ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\nAutor: {author}\nCorreo: {emails}\nVersión: {version}",
                "pdf_dialog_title": "Guardar informe PDF",
                "pdf_report_title": "{ic} Informe de cálculo CI de potencia",
                "pdf_meta_line": "Autor: {author} | Correo: {emails} | Versión: {version} | Fecha: {date}",
                "pdf_inputs_header": "PARÁMETROS DE ENTRADA:",
                "pdf_results_header": "RESULTADOS DEL CÁLCULO:",
                "pdf_plots_title": "{ic} Curvas de rendimiento (0% - 100% Carga)",
                "pdf_schematic_title": "{ic} Esquema de aplicación típico",
                "pdf_saved_title": "Informe PDF guardado",
                "pdf_saved_msg": "Informe PDF guardado correctamente en:\n{}",
                "pdf_error_title": "Error de exportación PDF",
                "pdf_error_msg": "No se pudo generar el informe PDF:\n{}",
                "schematic_win_title": "Esquema de aplicación típico — {ic}",
                "schematic_title": "{ic} — Esquema de aplicación típico",
                "schematic_btn_save": "GUARDAR IMAGEN (PNG)",
                "schematic_btn_close": "CERRAR",
                "schematic_dialog_title": "Guardar imagen del esquema",
                "schematic_saved_title": "Esquema guardado",
                "schematic_saved_msg": "Imagen del esquema guardada correctamente en:\n{}",
                "schematic_error_title": "Error al guardar esquema",
                "schematic_error_msg": "No se pudo generar la imagen del esquema:\n{}",
                "sch_topo_async": "Buck asíncrono (L1 y D1 ext.)",
                "sch_topo_module": "Módulo Buck síncrono (L1 int.)",
                "sch_topo_ldo_fixed": "LDO lineal (Vout fijo)",
                "sch_topo_ldo_adj": "LDO lineal (Vout ajustable)",
                "sch_topo_ldo_dual_fixed": "LDO doble (Vout1 y Vout2 fijos)",
                "sch_topo_ldo_dual_adj": "LDO doble (Vout1 y Vout2 ajustables)",
                "sch_topo_iso_fixed": "Módulo DC-DC aislado (Vout fijo)",
                "sch_topo_iso_trim": "Módulo DC-DC aislado (TRIM)",
                "sch_topo_push_pull": "Controlador Push-Pull aislado (T1 ext.)",
                "sch_gnd_note": "Polígono térmico GND",
                "sch_int_l": "L1 interno",
                "sch_int_ss": "SS interno",
                "sch_fixed_vout": "Vout fijo",
                "sch_sync_fet": "FET síncrono",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "AISLAMIENTO GALVÁNICO",
                "sch_trim_open": "Abierto (Nom.)",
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
            "pl": {
                "window_title": "Kalkulator układów zasilania IC — {ic}",
                "ic_frame": " Układ stabilizatora (DC-DC / LDO) ",
                "ic_label": "Wybierz układ IC:",
                "input_frame": " Parametry wejściowe ",
                "ch2_frame": " Wyjście kanału 2 (VOUT2) ",
                "pcb_frame": " Parametry płytki PCB ",
                "res_frame": " Wyniki obliczeń ",
                "vin_min": "Min. napięcie wejściowe Vin_min (V):",
                "vin_nom": "Nom. napięcie wejściowe Vin_nom (V):",
                "vin_max": "Maks. napięcie wejściowe Vin_max (V):",
                "vout": "Napięcie wyjściowe Vout (V):",
                "vout1": "Napięcie wyjściowe CH1 Vout1 (V):",
                "vout2": "Napięcie wyjściowe CH2 Vout2 (V):",
                "iout": "Maks. prąd wyjściowy Iout_max (A):",
                "iout1": "Maks. prąd CH1 Iout1_max (A):",
                "iout2": "Maks. prąd CH2 Iout2_max (A):",
                "fsw": "Częstotliwość przełączania fsw (kHz):",
                "tss": "Czas miękkiego startu Tss (ms):",
                "layers_label": "Liczba warstw:",
                "copper_label": "Grubość miedzi:",
                "layers_values": [
                    "1 warstwa", "2 warstwy", "4 warstwy", "6 warstw",
                    "8 warstw", "12 warstw", "14 warstw", "16 warstw", "20 warstw"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "btn_calc": "OBLICZ",
                "btn_clear": "WYCZYŚĆ",
                "btn_exit": "WYJŚCIE",
                "btn_lang": "JĘZYK: PL",
                "btn_author": "AUTOR",
                "btn_pdf": "RAPORT PDF",
                "btn_schematic": "SCHEMAT (PNG)",
                "btn_specs": "SPECYFIKACJA IC",
                "btn_theme": "MOTYW: {name}",
                "btn_theme_light": "MOTYW: JASNY",
                "btn_theme_dark": "MOTYW: CIEMNY",
                "theme_names": {
                    "dark": "Ciemny",
                    "light": "Jasny",
                    "gta": "GTA (Miami)",
                    "fallout": "Fallout (Pip-Boy)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "Metro 2033"
                },
                "specs_win_title": "Specyfikacja techniczna — {ic}",
                "specs_col_param": "Parametr",
                "specs_col_value": "Wartość",
                "specs_btn_close": "ZAMKNIJ",
                "pdf_specs_title": "{ic} — Specyfikacja techniczna",
                "specs_labels": {
                    "part_number": "Oznaczenie układu",
                    "manufacturer": "Producent",
                    "regulator_type": "Typ stabilizatora",
                    "topology": "Topologia",
                    "package": "Obudowa",
                    "temp_range": "Temperatura pracy",
                    "vin_range": "Zakres napięcia wejściowego (Vin)",
                    "vout_range": "Napięcie wyjściowe (Vout)",
                    "iout_max": "Maks. prąd wyjściowy (Iout)",
                    "pout_nom_max": "Nominalna maks. moc wyjściowa",
                    "fsw": "Częstotliwość przełączania (fsw)",
                    "v_dropout": "Typ. spadek napięcia (Vdo)",
                    "isolation": "Izolacja galwaniczna",
                    "integrated_l": "Wbudowany dławik (L1)",
                    "vref": "Napięcie odniesienia (Vref)",
                    "rds_on": "Rezystancja MOSFET Rds(on)",
                    "quiescent_current": "Prąd spoczynkowy (Iq)",
                    "soft_start": "Miękki start (Tss)",
                    "min_caps": "Min. zalecane Cin / Cout",
                    "r_theta_ja": "Bazowa rezystancja termiczna (RthetaJA)",
                    "features": "Kluczowe cechy",
                    "fixed": "stałe",
                    "adjustable": "regulowane",
                    "nominal": "nom.",
                    "programmable": "programowalne",
                    "internal": "wbudowany",
                    "calculated": "wg tętnień",
                    "ldo_dc": "Liniowy LDO (DC)",
                    "unit_mohm": "mOhm",
                    "unit_degc": "°C"
                },
                "cleared_msg": "Wyniki i wykresy zostały wyczyszczone.\nKliknij \"OBLICZ\", aby uruchomić obliczenia.",
                "err_input_title": "Błąd wprowadzania",
                "err_vin_range": "Minimalne napięcie wejściowe (Vin_min) nie może być większe niż maksymalne (Vin_max)!",
                "warn_title": "Ostrzeżenie",
                "warn_buck": "Dla przetwornicy obniżającej (Buck) napięcie Vout musi być mniejsze niż Vin_min!",
                "warn_ldo_dropout": "Dla tego układu LDO napięcie Vin_min musi wynosić co najmniej Vout + Vdo ({:.2f} V)!",
                "dielectric": "X7R lub X5R (ceramiczny)",
                "sec6": "1. REZYSTORY SPRZĘŻENIA ZWROTNEGO (FB):",
                "r_ls": "   • Dolny rezystor (R_LS):    {:.2f} kOhm",
                "r_hs": "   • Górny rezystor (R_HS):    {:.2f} kOhm",
                "r_ls1": "   • CH1 dolny (R_LS1):        {:.2f} kOhm",
                "r_hs1": "   • CH1 górny (R_HS1):        {:.2f} kOhm",
                "r_ls2": "   • CH2 dolny (R_LS2):        {:.2f} kOhm",
                "r_hs2": "   • CH2 górny (R_HS2):        {:.2f} kOhm",
                "fb_fixed": "   • Niewymagane (stałe wewn. Vout = {:.2f} V)",
                "fb_fixed_ch1": "   • CH1 (OUT1): stałe wewn. Vout1 = {:.2f} V",
                "fb_fixed_ch2": "   • CH2 (OUT2): stałe wewn. Vout2 = {:.2f} V",
                "cff_note": "   • Kondensator C_FF:         22 pF równol. z R_HS (Vout < 2 V)",
                "trim_up": "   • TRIM UP (TRIM do -OUT):   {:.2f} kOhm (1%)",
                "trim_down": "   • TRIM DOWN (TRIM do +OUT): {:.2f} kOhm (1%)",
                "trim_os_down": "   • OS w dół (OS-VOUT-):      {:.2f} kOhm (0.1%)",
                "trim_open": "   • Pin TRIM:                 Wolny / NC (nom. Vout = {:.2f} V)",
                "trim_snubber": "   • Układ RC TRIM (<=3.5V):   820 Ohm + 220 pF (TRIM do -Vout)",
                "pp_ilim": "   • Ograniczenie prądu (R_ILIM): {:.2f} kOhm (1%, SS/ILIM)",
                "pp_dc": "   • Wypełnienie (R_DC):       {:.2f} kOhm (DC do GND)",
                "pp_dc_open": "   • Wypełnienie (pin DC):     Wolny / NC (48% stałe)",
                "sec7": "2. DŁAWIK WYJŚCIOWY (L1):",
                "l_min": "   • Min. indukcyjność (Lo):   {:.2f} uH",
                "l_int": "   • Wbudowany dławik L1:      {:.1f} uH (moduł wewn.)",
                "l_ldo": "   • Niewymagany (liniowy stabilizator LDO)",
                "ldo_vdo": "   • Typ. spadek (Vdo):        {:.3f} V (przy maks. Iout)",
                "l_iso": "   • Stopień izolacji:         Wbudowany transformator izolujący",
                "iso_vdc": "   • Izolacja galwaniczna:     {} {}",
                "xfmr_ext": "   • Transformator zewn.:      Push-pull z odczepem środk. (T1)",
                "xfmr_ratio": "   • Przekładnia (1 : N):      1 : {:.2f}",
                "xfmr_vt": "   • Min. wolto-sekundy (Vt):  >= {:.1f} V*us",
                "i_l": "   • Maks. prąd (Szczyt/RMS):  {:.2f} A / {:.2f} A",
                "i_sat": "   • Prąd nasycenia (Isat):    >= {:.2f} A",
                "sec8": "3. KONDENSATOR WEJŚCIOWY (Cin):",
                "cin_cap": "   • Min. pojemność:           {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • Min. pojemność:           {:.2f} uF (ceramiczny low-ESR)",
                "cin_iso": "   • Min. pojemność:           {:.2f} uF ({})",
                "v_rating": "   • Napięcie znamionowe:      >= {} V",
                "diel_type": "   • Typ dielektryka:          {}",
                "sec9": "4. KONDENSATOR WYJŚCIOWY (Cout):",
                "cout_cap": "   • Min. pojemność:           {:.2f} uF",
                "cout_iso": "   • Min. pojemność:           {:.2f} uF ({})",
                "y_cap_line": "   • Kondensator Y EMI:        {} nF (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • Kondensatory blokujące:   {}",
                "cout1_cap": "   • CH1 (Cout1):              {:.2f} uF, >= {} V",
                "cout2_cap": "   • CH2 (Cout2):              {:.2f} uF, >= {} V",
                "sec10": "5. WYJŚCIOWA DIODA SCHOTTKY'EGO (D1):",
                "v_rev": "   • Napięcie wsteczne:        >= {:.1f} V",
                "i_diode": "   • Prąd maksymalny:          >= {:.2f} A",
                "v_fd": "   • Napięcie przewodz. (Vf):  {:.2f} V",
                "pp_diodes": "   • Konfiguracja:             2 x Schottky (D1, D2 pełnookres.)",
                "sync_rect": "   • Niewymagana (synchr. LS-FET: {:.0f} mOhm)",
                "ldo_diode": "   • Niewymagana (liniowy stabilizator LDO)",
                "iso_rect": "   • Niewymagana (wbudowany prostownik izol.)",
                "sec11": "6. REZYSTOR CZĘSTOTLIWOŚCI (RT/CLK):",
                "r_t": "   • Rezystancja (R_T):        {:.2f} kOhm",
                "r_clk": "   • Rezystor zegara (R_CLK):  {:.2f} kOhm",
                "fixed_fsw": "   • Niewymagany (stała wewn. fsw = {:.0f} kHz)",
                "ldo_fsw": "   • Niewymagany (liniowy LDO — tryb DC)",
                "sec12": "7. KONDENSATOR MIĘKKIEGO STARTU (SS/TR):",
                "c_ss": "   • Pojemność (C_SS):         {:.2f} nF",
                "int_ss": "   • Niewymagany (wbudowany miękki start ~{:.1f} ms)",
                "sec13": "8. SPRAWNOŚĆ I MOC PRZY MAKS. OBCIĄŻENIU:",
                "eff_line": "   • Sprawność (przy Vin={:.1f} V): {:.2f} %",
                "pd_line": "   • Straty mocy (Całk./IC):   {:.2f} W / {:.2f} W",
                "pd_ch_line": "   • Straty kanałów (CH1/CH2): {:.2f} W / {:.2f} W",
                "sec17": "9. POWIERZCHNIA POLIGONU MASY (GND):",
                "pcb_line": "   • PCB: {}, miedź {}",
                "poly_area": "   • Zalecana powierzchnia:    {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Szac. temp. złącza T_j:   {:.1f} °C (przy T_A=25°C)",
                "plot_eff_title": "{ic}: Sprawność vs Obciążenie (0% - 100%)",
                "plot_iin_title": "{ic}: Prąd wejściowy vs Obciążenie (0% - 100%)",
                "plot_pd_title": "{ic}: Straty mocy vs Obciążenie (0% - 100%)",
                "plot_xlabel": "Obciążenie (%)",
                "plot_eff_ylabel": "Sprawność (%)",
                "plot_iin_ylabel": "I_in (A)",
                "plot_pd_ylabel": "Straty mocy (W)",
                "author_title": "Informacje o autorze",
                "author_body": "VRXFILE-power-IC-calc.py — Kalkulator elementów zewnętrznych układów zasilania IC\nObsługiwane IC (DC-DC): 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nObsługiwane IC (LDO): ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\nAutor: {author}\nE-mail: {emails}\nWersja: {version}",
                "pdf_dialog_title": "Zapisz raport PDF",
                "pdf_report_title": "{ic} Raport obliczeniowy układu zasilania IC",
                "pdf_meta_line": "Autor: {author} | E-mail: {emails} | Wersja: {version} | Data: {date}",
                "pdf_inputs_header": "PARAMETRY WEJŚCIOWE:",
                "pdf_results_header": "WYNIKI OBLICZEŃ:",
                "pdf_plots_title": "{ic} Charakterystyki pracy (Obciążenie 0% - 100%)",
                "pdf_schematic_title": "{ic} Typowy schemat aplikacyjny",
                "pdf_saved_title": "Zapisano raport PDF",
                "pdf_saved_msg": "Raport PDF został pomyślnie zapisany w:\n{}",
                "pdf_error_title": "Błąd eksportu PDF",
                "pdf_error_msg": "Nie udało się wygenerować raportu PDF:\n{}",
                "schematic_win_title": "Typowy schemat aplikacyjny — {ic}",
                "schematic_title": "{ic} — Typowy schemat aplikacyjny",
                "schematic_btn_save": "ZAPISZ OBRAZ (PNG)",
                "schematic_btn_close": "ZAMKNIJ",
                "schematic_dialog_title": "Zapisz obraz schematu",
                "schematic_saved_title": "Zapisano schemat",
                "schematic_saved_msg": "Obraz schematu został pomyślnie zapisany w:\n{}",
                "schematic_error_title": "Błąd eksportu schematu",
                "schematic_error_msg": "Nie udało się wygenerować obrazu schematu:\n{}",
                "sch_topo_async": "Asynchr. Buck (zewn. L1 i D1)",
                "sch_topo_module": "Moduł Synchr. Buck (wbud. L1)",
                "sch_topo_ldo_fixed": "Liniowy LDO (stałe Vout)",
                "sch_topo_ldo_adj": "Liniowy LDO (regul. Vout)",
                "sch_topo_ldo_dual_fixed": "Podwójny LDO (stałe Vout1 i Vout2)",
                "sch_topo_ldo_dual_adj": "Podwójny LDO (regul. Vout1 i Vout2)",
                "sch_topo_iso_fixed": "Izolowany moduł DC-DC (stałe Vout)",
                "sch_topo_iso_trim": "Izolowany moduł DC-DC (TRIM)",
                "sch_topo_push_pull": "Izolowany sterownik Push-Pull (zewn. T1)",
                "sch_gnd_note": "Poligon termiczny GND",
                "sch_int_l": "Wbud. L1",
                "sch_int_ss": "Wbud. SS",
                "sch_fixed_vout": "Stałe Vout",
                "sch_sync_fet": "Synchr. FET",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "IZOLACJA GALWANICZNA",
                "sch_trim_open": "Wolny (Nom.)",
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
            "zh": {
                "window_title": "电源芯片外围计算器 — {ic}",
                "ic_frame": " 电源稳压芯片 (DC-DC / LDO) ",
                "ic_label": "选择芯片:",
                "input_frame": " 输入参数 ",
                "ch2_frame": " 通道 2 输出 (VOUT2) ",
                "pcb_frame": " PCB 线路板参数 ",
                "res_frame": " 外围元件计算结果 ",
                "vin_min": "最小输入电压 Vin_min (V):",
                "vin_nom": "标称输入电压 Vin_nom (V):",
                "vin_max": "最大输入电压 Vin_max (V):",
                "vout": "输出电压 Vout (V):",
                "vout1": "通道1 输出电压 Vout1 (V):",
                "vout2": "通道2 输出电压 Vout2 (V):",
                "iout": "最大输出电流 Iout_max (A):",
                "iout1": "通道1 最大电流 Iout1_max (A):",
                "iout2": "通道2 最大电流 Iout2_max (A):",
                "fsw": "开关频率 fsw (kHz):",
                "tss": "软启动时间 Tss (ms):",
                "layers_label": "PCB 层数:",
                "copper_label": "铜箔厚度:",
                "layers_values": [
                    "1 层", "2 层", "4 层", "6 层",
                    "8 层", "12 层", "14 层", "16 层", "20 层"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "btn_calc": "计算",
                "btn_clear": "清除",
                "btn_exit": "退出",
                "btn_lang": "语言: ZH",
                "btn_author": "作者",
                "btn_pdf": "PDF 报告",
                "btn_schematic": "原理图 (PNG)",
                "btn_specs": "芯片规格",
                "btn_theme": "主题: {name}",
                "btn_theme_light": "主题: 浅色",
                "btn_theme_dark": "主题: 深色",
                "theme_names": {
                    "dark": "深色",
                    "light": "浅色",
                    "gta": "GTA (迈阿密)",
                    "fallout": "辐射 (哔哔小子)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "地铁 2033"
                },
                "specs_win_title": "技术规格参数 — {ic}",
                "specs_col_param": "参数项",
                "specs_col_value": "规格值",
                "specs_btn_close": "关闭",
                "pdf_specs_title": "{ic} — 技术规格参数",
                "specs_labels": {
                    "part_number": "芯片型号",
                    "manufacturer": "制造商",
                    "regulator_type": "稳压器类型",
                    "topology": "拓扑结构",
                    "package": "封装形式",
                    "temp_range": "工作温度范围",
                    "vin_range": "输入电压范围 (Vin)",
                    "vout_range": "输出电压 (Vout)",
                    "iout_max": "最大输出电流 (Iout)",
                    "pout_nom_max": "标称最大输出功率",
                    "fsw": "开关频率 (fsw)",
                    "v_dropout": "典型压差 (Vdo)",
                    "isolation": "电气隔离耐压",
                    "integrated_l": "集成电感 (L1)",
                    "vref": "基准电压 (Vref)",
                    "rds_on": "MOSFET Rds(on)",
                    "quiescent_current": "静态电流 (Iq)",
                    "soft_start": "软启动时间 (Tss)",
                    "min_caps": "最小推荐 Cin / Cout",
                    "r_theta_ja": "基准热阻 (RthetaJA)",
                    "features": "主要特性",
                    "fixed": "固定",
                    "adjustable": "可调",
                    "nominal": "标称",
                    "programmable": "可编程",
                    "internal": "内置",
                    "calculated": "按纹波计算",
                    "ldo_dc": "线性 LDO (直流)",
                    "unit_mohm": "mOhm",
                    "unit_degc": "°C"
                },
                "cleared_msg": "计算结果和曲线已清除。\n点击“计算”重新运行计算。",
                "err_input_title": "输入错误",
                "err_vin_range": "最小输入电压 (Vin_min) 不能大于最大输入电压 (Vin_max)！",
                "warn_title": "警告",
                "warn_buck": "对于降压 (Buck) 变换器，Vout 必须小于 Vin_min！",
                "warn_ldo_dropout": "对于此 LDO，Vin_min 必须不小于 Vout + Vdo ({:.2f} V)！",
                "dielectric": "X7R 或 X5R (陶瓷电容)",
                "sec6": "1. 反馈分压电阻 (FB):",
                "r_ls": "   • 下偏置电阻 (R_LS):      {:.2f} kOhm",
                "r_hs": "   • 上偏置电阻 (R_HS):      {:.2f} kOhm",
                "r_ls1": "   • CH1 下偏置 (R_LS1):     {:.2f} kOhm",
                "r_hs1": "   • CH1 上偏置 (R_HS1):     {:.2f} kOhm",
                "r_ls2": "   • CH2 下偏置 (R_LS2):     {:.2f} kOhm",
                "r_hs2": "   • CH2 上偏置 (R_HS2):     {:.2f} kOhm",
                "fb_fixed": "   • 无需外置 (内部固定 Vout = {:.2f} V)",
                "fb_fixed_ch1": "   • CH1 (OUT1): 内部固定 Vout1 = {:.2f} V",
                "fb_fixed_ch2": "   • CH2 (OUT2): 内部固定 Vout2 = {:.2f} V",
                "cff_note": "   • 前馈电容 (C_FF):        22 pF 并联 R_HS (Vout < 2 V)",
                "trim_up": "   • TRIM UP (TRIM 至 -OUT): {:.2f} kOhm (1%)",
                "trim_down": "   • TRIM DOWN (TRIM 至 +OUT): {:.2f} kOhm (1%)",
                "trim_os_down": "   • OS 下调 (OS 至 VOUT-):  {:.2f} kOhm (0.1%)",
                "trim_open": "   • TRIM 引脚:              悬空 / NC (标称 Vout = {:.2f} V)",
                "trim_snubber": "   • TRIM RC 缓冲 (<=3.5V):  820 Ohm + 220 pF (TRIM 至 -Vout)",
                "pp_ilim": "   • 限流电阻 (R_ILIM):      {:.2f} kOhm (1%, SS/ILIM)",
                "pp_dc": "   • 占空比控制 (R_DC):      {:.2f} kOhm (DC 至 GND)",
                "pp_dc_open": "   • 占空比 (DC 引脚):       悬空 / NC (默认 48%)",
                "sec7": "2. 输出电感 (L1):",
                "l_min": "   • 最小电感量 (Lo):        {:.2f} uH",
                "l_int": "   • 集成屏蔽电感 L1:        {:.1f} uH (模块内置)",
                "l_ldo": "   • 无需外置 (线性 LDO 稳压器)",
                "ldo_vdo": "   • 典型压差 (Vdo):         {:.3f} V (满载 Iout)",
                "l_iso": "   • 隔离级:                 内置隔离变压器",
                "iso_vdc": "   • 电气隔离耐压:           {} {}",
                "xfmr_ext": "   • 外置变压器:             中心抽头推挽变压器 (T1)",
                "xfmr_ratio": "   • 匝数比 (1 : N):         1 : {:.2f}",
                "xfmr_vt": "   • 最小伏秒积 (Vt_min):    >= {:.1f} V*us",
                "i_l": "   • 最大电流 (峰值/有效值): {:.2f} A / {:.2f} A",
                "i_sat": "   • 饱和电流 (Isat):        >= {:.2f} A",
                "sec8": "3. 输入电容 (Cin):",
                "cin_cap": "   • 最小容值:               {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • 最小容值:               {:.2f} uF (低 ESR 陶瓷)",
                "cin_iso": "   • 最小容值:               {:.2f} uF ({})",
                "v_rating": "   • 耐压等级:               >= {} V",
                "diel_type": "   • 介质类型:               {}",
                "sec9": "4. 输出电容 (Cout):",
                "cout_cap": "   • 最小容值:               {:.2f} uF",
                "cout_iso": "   • 最小容值:               {:.2f} uF ({})",
                "y_cap_line": "   • EMI 共模 Y 电容:        {} nF (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • 辅助旁路电容:           {}",
                "cout1_cap": "   • CH1 (Cout1):            {:.2f} uF, >= {} V",
                "cout2_cap": "   • CH2 (Cout2):            {:.2f} uF, >= {} V",
                "sec10": "5. 输出肖特基二极管 (D1):",
                "v_rev": "   • 反向耐压:               >= {:.1f} V",
                "i_diode": "   • 最大电流:               >= {:.2f} A",
                "v_fd": "   • 正向压降 (Vf):          {:.2f} V",
                "pp_diodes": "   • 配置:                   2 颗肖特基 (D1, D2 全波)",
                "sync_rect": "   • 无需外置 (内部同步 LS-FET: {:.0f} mOhm)",
                "ldo_diode": "   • 无需外置 (线性 LDO 稳压器)",
                "iso_rect": "   • 无需外置 (内置隔离整流器)",
                "sec11": "6. 频率设定电阻 (RT/CLK):",
                "r_t": "   • 阻值 (R_T):             {:.2f} kOhm",
                "r_clk": "   • 时钟电阻 (R_CLK):       {:.2f} kOhm",
                "fixed_fsw": "   • 无需外置 (内部固定 fsw = {:.0f} kHz)",
                "ldo_fsw": "   • 无需外置 (线性 LDO — 直流)",
                "sec12": "7. 软启动电容 (SS/TR):",
                "c_ss": "   • 电容值 (C_SS):          {:.2f} nF",
                "int_ss": "   • 无需外置 (内置软启动 ~{:.1f} ms)",
                "sec13": "8. 满载效率与功耗:",
                "eff_line": "   • 转换效率 (Vin={:.1f} V): {:.2f} %",
                "pd_line": "   • 损耗功率 (总计/芯片):   {:.2f} W / {:.2f} W",
                "pd_ch_line": "   • 通道损耗 (CH1 / CH2):   {:.2f} W / {:.2f} W",
                "sec17": "9. 接地散热铜皮面积 (GND):",
                "pcb_line": "   • PCB: {}, 铜厚 {}",
                "poly_area": "   • 推荐散热面积:           {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • 估算结温 T_j:           {:.1f} °C (T_A=25°C)",
                "plot_eff_title": "{ic}: 效率 vs 负载 (0% - 100%)",
                "plot_iin_title": "{ic}: 输入电流 vs 负载 (0% - 100%)",
                "plot_pd_title": "{ic}: 功耗发热 vs 负载 (0% - 100%)",
                "plot_xlabel": "负载 (%)",
                "plot_eff_ylabel": "效率 (%)",
                "plot_iin_ylabel": "I_in (A)",
                "plot_pd_ylabel": "功耗损失 (W)",
                "author_title": "作者信息",
                "author_body": "VRXFILE-power-IC-calc.py — 电源芯片外围元件计算器\n支持的 DC-DC: 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\n支持的 LDO: ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\n作者: {author}\n邮箱: {emails}\n版本: {version}",
                "pdf_dialog_title": "保存 PDF 报告",
                "pdf_report_title": "{ic} 电源芯片外围计算报告",
                "pdf_meta_line": "作者: {author} | 邮箱: {emails} | 版本: {version} | 日期: {date}",
                "pdf_inputs_header": "输入参数:",
                "pdf_results_header": "计算结果:",
                "pdf_plots_title": "{ic} 性能曲线 (0% - 100% 负载)",
                "pdf_schematic_title": "{ic} 典型应用原理图",
                "pdf_saved_title": "PDF 报告已保存",
                "pdf_saved_msg": "PDF 报告已成功保存至:\n{}",
                "pdf_error_title": "PDF 导出错误",
                "pdf_error_msg": "生成 PDF 报告失败:\n{}",
                "schematic_win_title": "典型应用原理图 — {ic}",
                "schematic_title": "{ic} — 典型应用原理图",
                "schematic_btn_save": "保存图片 (PNG)",
                "schematic_btn_close": "关闭",
                "schematic_dialog_title": "保存原理图图片",
                "schematic_saved_title": "原理图已保存",
                "schematic_saved_msg": "原理图图片已成功保存至:\n{}",
                "schematic_error_title": "原理图导出错误",
                "schematic_error_msg": "生成原理图图片失败:\n{}",
                "sch_topo_async": "异步降压 (外置 L1 与 D1)",
                "sch_topo_module": "同步降压模块 (集成 L1)",
                "sch_topo_ldo_fixed": "线性 LDO (固定 Vout)",
                "sch_topo_ldo_adj": "线性 LDO (可调 Vout)",
                "sch_topo_ldo_dual_fixed": "双路线性 LDO (固定 Vout1 & Vout2)",
                "sch_topo_ldo_dual_adj": "双路线性 LDO (可调 Vout1 & Vout2)",
                "sch_topo_iso_fixed": "隔离 DC-DC 模块 (固定 Vout)",
                "sch_topo_iso_trim": "隔离 DC-DC 模块 (TRIM 微调)",
                "sch_topo_push_pull": "隔离推挽驱动器 (外置 T1)",
                "sch_gnd_note": "GND 散热敷铜区",
                "sch_int_l": "内置 L1",
                "sch_int_ss": "内置软启动",
                "sch_fixed_vout": "固定 Vout",
                "sch_sync_fet": "同步 FET",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "电气隔离屏障",
                "sch_trim_open": "悬空 (标称)",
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
            "he": {
                "window_title": "מחשבון רכיבי כוח IC — {ic}",
                "ic_frame": " מייצב מתח (DC-DC / LDO) ",
                "ic_label": "בחר רכיב IC:",
                "input_frame": " פרמטרי כניסה ",
                "ch2_frame": " מוצא ערוץ 2 (VOUT2) ",
                "pcb_frame": " פרמטרי מעגל מודפס (PCB) ",
                "res_frame": " תוצאות החישוב ",
                "vin_min": "מתח כניסה מינ׳ Vin_min (V):",
                "vin_nom": "מתח כניסה נומ׳ Vin_nom (V):",
                "vin_max": "מתח כניסה מקס׳ Vin_max (V):",
                "vout": "מתח מוצא Vout (V):",
                "vout1": "מתח מוצא ערוץ 1 Vout1 (V):",
                "vout2": "מתח מוצא ערוץ 2 Vout2 (V):",
                "iout": "זרם מוצא מקס׳ Iout_max (A):",
                "iout1": "זרם מקס׳ ערוץ 1 Iout1_max (A):",
                "iout2": "זרם מקס׳ ערוץ 2 Iout2_max (A):",
                "fsw": "תדר מיתוג fsw (kHz):",
                "tss": "זמן התנעה רכה Tss (ms):",
                "layers_label": "מספר שכבות:",
                "copper_label": "עובי נחושת:",
                "layers_values": [
                    "שכבה 1", "2 שכבות", "4 שכבות", "6 שכבות",
                    "8 שכבות", "12 שכבות", "14 שכבות", "16 שכבות", "20 שכבות"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "btn_calc": "חשב",
                "btn_clear": "נקה",
                "btn_exit": "יציאה",
                "btn_lang": "שפה: HE",
                "btn_author": "מחבר",
                "btn_pdf": "דוח PDF",
                "btn_schematic": "סכימה (PNG)",
                "btn_specs": "מפרט IC",
                "btn_theme": "עיצוב: {name}",
                "btn_theme_light": "עיצוב: בהיר",
                "btn_theme_dark": "עיצוב: כהה",
                "theme_names": {
                    "dark": "כהה",
                    "light": "בהיר",
                    "gta": "GTA (מיאמי)",
                    "fallout": "Fallout (פיפ-בוי)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "מטרו 2033"
                },
                "specs_win_title": "מפרט טכני — {ic}",
                "specs_col_param": "פרמטר",
                "specs_col_value": "מפרט",
                "specs_btn_close": "סגור",
                "pdf_specs_title": "{ic} — מפרט טכני",
                "specs_labels": {
                    "part_number": "מספר דגם",
                    "manufacturer": "יצרן",
                    "regulator_type": "סוג מייצב",
                    "topology": "טופולוגיה",
                    "package": "מארז",
                    "temp_range": "טמפרטורת עבודה",
                    "vin_range": "טווח מתח כניסה (Vin)",
                    "vout_range": "מתח מוצא (Vout)",
                    "iout_max": "זרם מוצא מקס׳ (Iout)",
                    "pout_nom_max": "הספק מוצא נומינלי מקס׳",
                    "fsw": "תדר מיתוג (fsw)",
                    "v_dropout": "מפל מתח טיפוסי (Vdo)",
                    "isolation": "בידוד גלווני",
                    "integrated_l": "סליל משולב (L1)",
                    "vref": "מתח ייחוס (Vref)",
                    "rds_on": "התנגדות MOSFET Rds(on)",
                    "quiescent_current": "זרם שקט (Iq)",
                    "soft_start": "התנעה רכה (Tss)",
                    "min_caps": "קבלי Cin / Cout מינ׳ מומלצים",
                    "r_theta_ja": "התנגדות תרמית בסיסית (RthetaJA)",
                    "features": "תכונות עיקריות",
                    "fixed": "קבוע",
                    "adjustable": "מתכוונן",
                    "nominal": "נומ׳",
                    "programmable": "ניתן לתכנות",
                    "internal": "פנימי",
                    "calculated": "מחושב לפי אדוות",
                    "ldo_dc": "LDO ליניארי (DC)",
                    "unit_mohm": "mOhm",
                    "unit_degc": "°C"
                },
                "cleared_msg": "התוצאות והגרפים נוקו.\nלחץ על \"חשב\" כדי להריץ את החישוב.",
                "err_input_title": "שגיאת קלט",
                "err_vin_range": "מתח הכניסה המינימלי (Vin_min) אינו יכול להיות גדול מהמקסימלי (Vin_max)!",
                "warn_title": "אזהרה",
                "warn_buck": "עבור ממיר מוריד (Buck), Vout חייב להיות קטן מ-Vin_min!",
                "warn_ldo_dropout": "עבור LDO זה, Vin_min חייב להיות לפחות Vout + Vdo ({:.2f} V)!",
                "dielectric": "X7R או X5R (קרמי)",
                "sec6": "1. נגדי משוב (FB):",
                "r_ls": "   • נגד תחתון (R_LS):         {:.2f} kOhm",
                "r_hs": "   • נגד עליון (R_HS):         {:.2f} kOhm",
                "r_ls1": "   • CH1 תחתון (R_LS1):        {:.2f} kOhm",
                "r_hs1": "   • CH1 עליון (R_HS1):        {:.2f} kOhm",
                "r_ls2": "   • CH2 תחתון (R_LS2):        {:.2f} kOhm",
                "r_hs2": "   • CH2 עליון (R_HS2):        {:.2f} kOhm",
                "fb_fixed": "   • לא נדרש (קבוע פנימי Vout = {:.2f} V)",
                "fb_fixed_ch1": "   • CH1 (OUT1): קבוע פנימי Vout1 = {:.2f} V",
                "fb_fixed_ch2": "   • CH2 (OUT2): קבוע פנימי Vout2 = {:.2f} V",
                "cff_note": "   • קבל קידום פאזה (C_FF):    22 pF במקביל ל-R_HS (Vout < 2 V)",
                "trim_up": "   • TRIM UP (TRIM ל--OUT):    {:.2f} kOhm (1%)",
                "trim_down": "   • TRIM DOWN (TRIM ל-+OUT):  {:.2f} kOhm (1%)",
                "trim_os_down": "   • הורדת OS (OS-VOUT-):      {:.2f} kOhm (0.1%)",
                "trim_open": "   • פין TRIM:                 פתוח / NC (נומ׳ Vout = {:.2f} V)",
                "trim_snubber": "   • סנאבר RC (<=3.5V):        820 Ohm + 220 pF (TRIM ל--Vout)",
                "pp_ilim": "   • הגבלת זרם (R_ILIM):       {:.2f} kOhm (1%, SS/ILIM)",
                "pp_dc": "   • מחזור פעולה (R_DC):       {:.2f} kOhm (DC ל-GND)",
                "pp_dc_open": "   • מחזור פעולה (פין DC):     פתוח / NC (48% קבוע)",
                "sec7": "2. סליל מוצא (L1):",
                "l_min": "   • השראות מינ׳ (Lo):         {:.2f} uH",
                "l_int": "   • סליל משולב L1:            {:.1f} uH (פנימי במודול)",
                "l_ldo": "   • לא נדרש (מייצב LDO ליניארי)",
                "ldo_vdo": "   • מפל מתח טיפוסי (Vdo):     {:.3f} V (בזרם מקס׳)",
                "l_iso": "   • דרגת בידוד:               שנאי בידוד פנימי",
                "iso_vdc": "   • בידוד גלווני:             {} {}",
                "xfmr_ext": "   • שנאי חיצוני:              Push-Pull עם הסעף אמצעי (T1)",
                "xfmr_ratio": "   • יחס ליפופים (1 : N):      1 : {:.2f}",
                "xfmr_vt": "   • מכפלת וולט-זמן (Vt_min):  >= {:.1f} V*us",
                "i_l": "   • זרם מקס׳ (שיא/RMS):       {:.2f} A / {:.2f} A",
                "i_sat": "   • זרם רוויה (Isat):         >= {:.2f} A",
                "sec8": "3. קבל כניסה (Cin):",
                "cin_cap": "   • קיבול מינ׳:               {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • קיבול מינ׳:               {:.2f} uF (קרמי low-ESR)",
                "cin_iso": "   • קיבול מינ׳:               {:.2f} uF ({})",
                "v_rating": "   • מתח עבודה:                >= {} V",
                "diel_type": "   • סוג דיאלקטרי:             {}",
                "sec9": "4. קבל מוצא (Cout):",
                "cout_cap": "   • קיבול מינ׳:               {:.2f} uF",
                "cout_iso": "   • קיבול מינ׳:               {:.2f} uF ({})",
                "y_cap_line": "   • קבל Y ל-EMI:              {} nF (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • קבלי עקיפה עזר:           {}",
                "cout1_cap": "   • CH1 (Cout1):              {:.2f} uF, >= {} V",
                "cout2_cap": "   • CH2 (Cout2):              {:.2f} uF, >= {} V",
                "sec10": "5. דיודת שוטקי במוצא (D1):",
                "v_rev": "   • מתח הפוך:                 >= {:.1f} V",
                "i_diode": "   • זרם מקסימלי:              >= {:.2f} A",
                "v_fd": "   • מתח קדמי (Vf):            {:.2f} V",
                "pp_diodes": "   • תצורה:                    2 x שוטקי (D1, D2 גל מלא)",
                "sync_rect": "   • לא נדרש (LS-FET סינכרוני: {:.0f} mOhm)",
                "ldo_diode": "   • לא נדרש (מייצב LDO ליניארי)",
                "iso_rect": "   • לא נדרש (מיישר מבודד פנימי)",
                "sec11": "6. נגד תדר (RT/CLK):",
                "r_t": "   • התנגדות (R_T):            {:.2f} kOhm",
                "r_clk": "   • נגד שעון (R_CLK):         {:.2f} kOhm",
                "fixed_fsw": "   • לא נדרש (תדר פנימי קבוע fsw = {:.0f} kHz)",
                "ldo_fsw": "   • לא נדרש (LDO ליניארי — פעולת DC)",
                "sec12": "7. קבל התנעה רכה (SS/TR):",
                "c_ss": "   • קיבול (C_SS):             {:.2f} nF",
                "int_ss": "   • לא נדרש (התנעה רכה פנימית ~{:.1f} ms)",
                "sec13": "8. נצילות והספק בעומס מרבי:",
                "eff_line": "   • נצילות (ב-Vin={:.1f} V):  {:.2f} %",
                "pd_line": "   • פיזור הספק (כולל/IC):     {:.2f} W / {:.2f} W",
                "pd_ch_line": "   • הפסד ערוצים (CH1/CH2):    {:.2f} W / {:.2f} W",
                "sec17": "9. שטח משטח הארקה (GND):",
                "pcb_line": "   • PCB: {}, נחושת {}",
                "poly_area": "   • שטח מומלץ:                {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • טמפ׳ צומת משוערת T_j:     {:.1f} °C (ב-T_A=25°C)",
                "plot_eff_title": "{ic}: נצילות מול עומס (0% - 100%)",
                "plot_iin_title": "{ic}: זרם כניסה מול עומס (0% - 100%)",
                "plot_pd_title": "{ic}: הספק מבוזבז מול עומס (0% - 100%)",
                "plot_xlabel": "עומס (%)",
                "plot_eff_ylabel": "נצילות (%)",
                "plot_iin_ylabel": "I_in (A)",
                "plot_pd_ylabel": "הפסד הספק (W)",
                "author_title": "פרטי המחבר",
                "author_body": "VRXFILE-power-IC-calc.py — מחשבון רכיבים חיצוניים למייצבי כוח IC\nרכיבי DC-DC נתמכים: 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nרכיבי LDO נתמכים: ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\nמחבר: {author}\nדוא״ל: {emails}\nגרסה: {version}",
                "pdf_dialog_title": "שמור דוח PDF",
                "pdf_report_title": "{ic} דוח חישוב רכיב כוח IC",
                "pdf_meta_line": "מחבר: {author} | דוא״ל: {emails} | גרסה: {version} | תאריך: {date}",
                "pdf_inputs_header": "פרמטרי כניסה:",
                "pdf_results_header": "תוצאות החישוב:",
                "pdf_plots_title": "{ic} עקומות ביצועים (עומס 0% - 100%)",
                "pdf_schematic_title": "{ic} סכימת יישום טיפוסית",
                "pdf_saved_title": "דוח PDF נשמר",
                "pdf_saved_msg": "דוח ה-PDF נשמר בהצלחה בנתיב:\n{}",
                "pdf_error_title": "שגיאת ייצוא PDF",
                "pdf_error_msg": "נכשלה יצירת דוח ה-PDF:\n{}",
                "schematic_win_title": "סכימת יישום טיפוסית — {ic}",
                "schematic_title": "{ic} — סכימת יישום טיפוסית",
                "schematic_btn_save": "שמור תמונה (PNG)",
                "schematic_btn_close": "סגור",
                "schematic_dialog_title": "שמור תמונת סכימה",
                "schematic_saved_title": "הסכימה נשמרה",
                "schematic_saved_msg": "תמונת הסכימה נשמרה בהצלחה בנתיב:\n{}",
                "schematic_error_title": "שגיאת ייצוא סכימה",
                "schematic_error_msg": "נכשלה יצירת תמונת הסכימה:\n{}",
                "sch_topo_async": "Buck אסינכרוני (L1 ו-D1 חיצוניים)",
                "sch_topo_module": "מודול Buck סינכרוני (L1 משולב)",
                "sch_topo_ldo_fixed": "LDO ליניארי (Vout קבוע)",
                "sch_topo_ldo_adj": "LDO ליניארי (Vout מתכוונן)",
                "sch_topo_ldo_dual_fixed": "LDO כפול (Vout1 ו-Vout2 קבועים)",
                "sch_topo_ldo_dual_adj": "LDO כפול (Vout1 ו-Vout2 מתכווננים)",
                "sch_topo_iso_fixed": "מודול DC-DC מבודד (Vout קבוע)",
                "sch_topo_iso_trim": "מודול DC-DC מבודד (TRIM)",
                "sch_topo_push_pull": "דרייבר Push-Pull מבודד (T1 חיצוני)",
                "sch_gnd_note": "משטח קירור GND",
                "sch_int_l": "L1 פנימי",
                "sch_int_ss": "SS פנימי",
                "sch_fixed_vout": "Vout קבוע",
                "sch_sync_fet": "Sync FET",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "בידוד גלווני",
                "sch_trim_open": "פתוח (נומ׳)",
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
            "ar": {
                "window_title": "حاسبة دوائر الطاقة IC — {ic}",
                "ic_frame": " منظم الطاقة (DC-DC / LDO) ",
                "ic_label": "اختر الدائرة المتكاملة:",
                "input_frame": " معاملات الدخل ",
                "ch2_frame": " خرج القناة 2 (VOUT2) ",
                "pcb_frame": " معاملات لوحة الدوائر (PCB) ",
                "res_frame": " نتائج الحساب ",
                "vin_min": "أدنى جهد دخل Vin_min (V):",
                "vin_nom": "جهد الدخل الاسمي Vin_nom (V):",
                "vin_max": "أقصى جهد دخل Vin_max (V):",
                "vout": "جهد الخرج Vout (V):",
                "vout1": "جهد خرج القناة 1 Vout1 (V):",
                "vout2": "جهد خرج القناة 2 Vout2 (V):",
                "iout": "أقصى تيار خرج Iout_max (A):",
                "iout1": "أقصى تيار للقناة 1 Iout1_max (A):",
                "iout2": "أقصى تيار للقناة 2 Iout2_max (A):",
                "fsw": "تردد التبديل fsw (kHz):",
                "tss": "زمن البدء الناعم Tss (ms):",
                "layers_label": "عدد الطبقات:",
                "copper_label": "سمك النحاس:",
                "layers_values": [
                    "طبقة واحدة", "طبقتان", "4 طبقات", "6 طبقات",
                    "8 طبقات", "12 طبقة", "14 طبقة", "16 طبقة", "20 طبقة"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "btn_calc": "احسب",
                "btn_clear": "مسح",
                "btn_exit": "خروج",
                "btn_lang": "اللغة: AR",
                "btn_author": "المؤلف",
                "btn_pdf": "تقرير PDF",
                "btn_schematic": "المخطط (PNG)",
                "btn_specs": "مواصفات IC",
                "btn_theme": "السمة: {name}",
                "btn_theme_light": "السمة: فاتح",
                "btn_theme_dark": "السمة: داكن",
                "theme_names": {
                    "dark": "داكن",
                    "light": "فاتح",
                    "gta": "GTA (ميامي)",
                    "fallout": "Fallout (بيب-بوي)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "مترو 2033"
                },
                "specs_win_title": "المواصفات الفنية — {ic}",
                "specs_col_param": "المعامل",
                "specs_col_value": "المواصفة",
                "specs_btn_close": "إغلاق",
                "pdf_specs_title": "{ic} — المواصفات الفنية",
                "specs_labels": {
                    "part_number": "رقم الطراز",
                    "manufacturer": "الشركة المصنعة",
                    "regulator_type": "نوع المنظم",
                    "topology": "البنية الطوبولوجية",
                    "package": "الغلاف",
                    "temp_range": "درجة حرارة التشغيل",
                    "vin_range": "نطاق جهد الدخل (Vin)",
                    "vout_range": "جهد الخرج (Vout)",
                    "iout_max": "أقصى تيار خرج (Iout)",
                    "pout_nom_max": "أقصى قدرة خرج اسمية",
                    "fsw": "تردد التبديل (fsw)",
                    "v_dropout": "هبوط الجهد النموذجي (Vdo)",
                    "isolation": "العزل الجلفاني",
                    "integrated_l": "ملف مدمج (L1)",
                    "vref": "جهد المرجع (Vref)",
                    "rds_on": "مقاومة MOSFET Rds(on)",
                    "quiescent_current": "التيار الساكن (Iq)",
                    "soft_start": "البدء الناعم (Tss)",
                    "min_caps": "أدنى مكثفات Cin / Cout موصى بها",
                    "r_theta_ja": "المقاومة الحرارية الأساسية (RthetaJA)",
                    "features": "الميزات الرئيسية",
                    "fixed": "ثابت",
                    "adjustable": "قابل للضبط",
                    "nominal": "اسمي",
                    "programmable": "قابل للبرمجة",
                    "internal": "داخلي",
                    "calculated": "محسوب حسب التموج",
                    "ldo_dc": "منظم خطي LDO (DC)",
                    "unit_mohm": "mOhm",
                    "unit_degc": "°C"
                },
                "cleared_msg": "تم مسح النتائج والرسوم البيانية.\nاضغط على \"احسب\" لإعادة الحساب.",
                "err_input_title": "خطأ في الإدخال",
                "err_vin_range": "لا يمكن أن يكون أدنى جهد دخل (Vin_min) أكبر من أقصى جهد دخل (Vin_max)!",
                "warn_title": "تحذير",
                "warn_buck": "لمحول خفض الجهد (Buck)، يجب أن يكون Vout أقل من Vin_min!",
                "warn_ldo_dropout": "لهذا المنظم LDO، يجب ألا يقل Vin_min عن Vout + Vdo ({:.2f} V)!",
                "dielectric": "X7R أو X5R (سيراميك)",
                "sec6": "1. مقاومات التغذية الراجعة (FB):",
                "r_ls": "   • المقاومة السفلية (R_LS):   {:.2f} kOhm",
                "r_hs": "   • المقاومة العلوية (R_HS):   {:.2f} kOhm",
                "r_ls1": "   • CH1 سفلية (R_LS1):        {:.2f} kOhm",
                "r_hs1": "   • CH1 علوية (R_HS1):        {:.2f} kOhm",
                "r_ls2": "   • CH2 سفلية (R_LS2):        {:.2f} kOhm",
                "r_hs2": "   • CH2 علوية (R_HS2):        {:.2f} kOhm",
                "fb_fixed": "   • غير مطلوب (ثابت داخلياً Vout = {:.2f} V)",
                "fb_fixed_ch1": "   • CH1 (OUT1): ثابت داخلياً Vout1 = {:.2f} V",
                "fb_fixed_ch2": "   • CH2 (OUT2): ثابت داخلياً Vout2 = {:.2f} V",
                "cff_note": "   • مكثف التغذية الأمامية (C_FF): 22 pF مع R_HS (Vout < 2 V)",
                "trim_up": "   • TRIM UP (TRIM إلى -OUT):  {:.2f} kOhm (1%)",
                "trim_down": "   • TRIM DOWN (TRIM إلى +OUT): {:.2f} kOhm (1%)",
                "trim_os_down": "   • خفض OS (OS-VOUT-):        {:.2f} kOhm (0.1%)",
                "trim_open": "   • طرف TRIM:                 مفتوح / NC (اسمي Vout = {:.2f} V)",
                "trim_snubber": "   • مخمد RC لـ TRIM (<=3.5V): 820 Ohm + 220 pF (TRIM إلى -Vout)",
                "pp_ilim": "   • تحديد التيار (R_ILIM):    {:.2f} kOhm (1%, SS/ILIM)",
                "pp_dc": "   • دورة التشغيل (R_DC):      {:.2f} kOhm (DC إلى GND)",
                "pp_dc_open": "   • دورة التشغيل (طرف DC):    مفتوح / NC (48% ثابت)",
                "sec7": "2. ملف الخرج (L1):",
                "l_min": "   • أدنى حث (Lo):             {:.2f} uH",
                "l_int": "   • ملف مدمج محمي L1:         {:.1f} uH (داخل الوحدة)",
                "l_ldo": "   • غير مطلوب (منظم خطي LDO)",
                "ldo_vdo": "   • هبوط الجهد (Vdo):         {:.3f} V (عند أقصى تيار)",
                "l_iso": "   • مرحلة العزل:              محول عزل داخلي",
                "iso_vdc": "   • العزل الجلفاني:           {} {}",
                "xfmr_ext": "   • محول خارجي:               Push-Pull بنقطة وسط (T1)",
                "xfmr_ratio": "   • نسبة اللفات (1 : N):      1 : {:.2f}",
                "xfmr_vt": "   • أدنى فولت-زمن (Vt_min):   >= {:.1f} V*us",
                "i_l": "   • أقصى تيار (ذروة/RMS):     {:.2f} A / {:.2f} A",
                "i_sat": "   • تيار التشبع (Isat):       >= {:.2f} A",
                "sec8": "3. مكثف الدخل (Cin):",
                "cin_cap": "   • أدنى سعة:                 {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • أدنى سعة:                 {:.2f} uF (سيراميك low-ESR)",
                "cin_iso": "   • أدنى سعة:                 {:.2f} uF ({})",
                "v_rating": "   • الجهد الاسمي:             >= {} V",
                "diel_type": "   • نوع العازل:               {}",
                "sec9": "4. مكثف الخرج (Cout):",
                "cout_cap": "   • أدنى سعة:                 {:.2f} uF",
                "cout_iso": "   • أدنى سعة:                 {:.2f} uF ({})",
                "y_cap_line": "   • مكثف Y لـ EMI:            {} nF (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • مكثفات التجاوز المساعدة:  {}",
                "cout1_cap": "   • CH1 (Cout1):              {:.2f} uF, >= {} V",
                "cout2_cap": "   • CH2 (Cout2):              {:.2f} uF, >= {} V",
                "sec10": "5. ديود شوتكي للخرج (D1):",
                "v_rev": "   • الجهد العكسي:             >= {:.1f} V",
                "i_diode": "   • أقصى تيار:                >= {:.2f} A",
                "v_fd": "   • الجهد الأمامي (Vf):       {:.2f} V",
                "pp_diodes": "   • الإعداد:                  2 x شوتكي (D1, D2 موجة كاملة)",
                "sync_rect": "   • غير مطلوب (LS-FET متزامن: {:.0f} mOhm)",
                "ldo_diode": "   • غير مطلوب (منظم خطي LDO)",
                "iso_rect": "   • غير مطلوب (مقوّم معزول داخلي)",
                "sec11": "6. مقاومة التردد (RT/CLK):",
                "r_t": "   • المقاومة (R_T):           {:.2f} kOhm",
                "r_clk": "   • مقاومة الساعة (R_CLK):    {:.2f} kOhm",
                "fixed_fsw": "   • غير مطلوب (تردد داخلي ثابت fsw = {:.0f} kHz)",
                "ldo_fsw": "   • غير مطلوب (LDO خطي — تشغيل DC)",
                "sec12": "7. مكثف البدء الناعم (SS/TR):",
                "c_ss": "   • السعة (C_SS):             {:.2f} nF",
                "int_ss": "   • غير مطلوب (بدء ناعم داخلي ~{:.1f} ms)",
                "sec13": "8. الكفاءة والقدرة عند أقصى حمل:",
                "eff_line": "   • الكفاءة (عند Vin={:.1f} V): {:.2f} %",
                "pd_line": "   • تبديد القدرة (كلي/IC):    {:.2f} W / {:.2f} W",
                "pd_ch_line": "   • فقد القنوات (CH1/CH2):    {:.2f} W / {:.2f} W",
                "sec17": "9. مساحة النحاس الأرضي (GND):",
                "pcb_line": "   • PCB: {}, نحاس {}",
                "poly_area": "   • المساحة الموصى بها:       {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • حرارة الوصلة التقديرية T_j: {:.1f} °C (عند T_A=25°C)",
                "plot_eff_title": "{ic}: الكفاءة مقابل الحمل (0% - 100%)",
                "plot_iin_title": "{ic}: تيار الدخل مقابل الحمل (0% - 100%)",
                "plot_pd_title": "{ic}: تبديد القدرة مقابل الحمل (0% - 100%)",
                "plot_xlabel": "الحمل (%)",
                "plot_eff_ylabel": "الكفاءة (%)",
                "plot_iin_ylabel": "I_in (A)",
                "plot_pd_ylabel": "فقد القدرة (W)",
                "author_title": "معلومات المؤلف",
                "author_body": "VRXFILE-power-IC-calc.py — حاسبة العناصر الخارجية لدوائر الطاقة IC\nدوائر DC-DC المدعومة: 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nدوائر LDO المدعومة: ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\nالمؤلف: {author}\nالبريد الإلكتروني: {emails}\nالإصدار: {version}",
                "pdf_dialog_title": "حفظ تقرير PDF",
                "pdf_report_title": "{ic} تقرير حساب دائرة الطاقة IC",
                "pdf_meta_line": "المؤلف: {author} | البريد: {emails} | الإصدار: {version} | التاريخ: {date}",
                "pdf_inputs_header": "معاملات الدخل:",
                "pdf_results_header": "نتائج الحساب:",
                "pdf_plots_title": "{ic} منحنيات الأداء (حمل 0% - 100%)",
                "pdf_schematic_title": "{ic} مخطط التطبيق النموذجي",
                "pdf_saved_title": "تم حفظ تقرير PDF",
                "pdf_saved_msg": "تم حفظ تقرير PDF بنجاح في:\n{}",
                "pdf_error_title": "خطأ في تصدير PDF",
                "pdf_error_msg": "فشل إنشاء تقرير PDF:\n{}",
                "schematic_win_title": "مخطط التطبيق النموذجي — {ic}",
                "schematic_title": "{ic} — مخطط التطبيق النموذجي",
                "schematic_btn_save": "حفظ الصورة (PNG)",
                "schematic_btn_close": "إغلاق",
                "schematic_dialog_title": "حفظ صورة المخطط",
                "schematic_saved_title": "تم حفظ المخطط",
                "schematic_saved_msg": "تم حفظ صورة المخطط بنجاح في:\n{}",
                "schematic_error_title": "خطأ في تصدير المخطط",
                "schematic_error_msg": "فشل إنشاء صورة المخطط:\n{}",
                "sch_topo_async": "خافض غير متزامن (L1 و D1 خارجيان)",
                "sch_topo_module": "وحدة خافض متزامن (L1 مدمج)",
                "sch_topo_ldo_fixed": "LDO خطي (Vout ثابت)",
                "sch_topo_ldo_adj": "LDO خطي (Vout قابل للضبط)",
                "sch_topo_ldo_dual_fixed": "LDO مزدوج (Vout1 و Vout2 ثابتان)",
                "sch_topo_ldo_dual_adj": "LDO مزدوج (Vout1 و Vout2 قابلان للضبط)",
                "sch_topo_iso_fixed": "وحدة DC-DC معزولة (Vout ثابت)",
                "sch_topo_iso_trim": "وحدة DC-DC معزولة (TRIM)",
                "sch_topo_push_pull": "مشغل Push-Pull معزول (T1 خارجي)",
                "sch_gnd_note": "مساحة تبريد GND",
                "sch_int_l": "L1 داخلي",
                "sch_int_ss": "بدء ناعم داخلي",
                "sch_fixed_vout": "Vout ثابت",
                "sch_sync_fet": "Sync FET",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "عزل جلفاني",
                "sch_trim_open": "مفتوح (اسمي)",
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
            "fa": {
                "window_title": "محاسبه‌گر آی‌سی‌های تغذیه — {ic}",
                "ic_frame": " رگولاتور تغذیه (DC-DC / LDO) ",
                "ic_label": "انتخاب آی‌سی:",
                "input_frame": " پارامترهای ورودی ",
                "ch2_frame": " خروجی کانال 2 (VOUT2) ",
                "pcb_frame": " پارامترهای برد PCB ",
                "res_frame": " نتایج محاسبه ",
                "vin_min": "حداقل ولتاژ ورودی Vin_min (V):",
                "vin_nom": "ولتاژ ورودی نامی Vin_nom (V):",
                "vin_max": "حداکثر ولتاژ ورودی Vin_max (V):",
                "vout": "ولتاژ خروجی Vout (V):",
                "vout1": "ولتاژ خروجی کانال 1 Vout1 (V):",
                "vout2": "ولتاژ خروجی کانال 2 Vout2 (V):",
                "iout": "حداکثر جریان خروجی Iout_max (A):",
                "iout1": "حداکثر جریان کانال 1 Iout1_max (A):",
                "iout2": "حداکثر جریان کانال 2 Iout2_max (A):",
                "fsw": "فرکانس کلیدزنی fsw (kHz):",
                "tss": "زمان راه‌اندازی نرم Tss (ms):",
                "layers_label": "تعداد لایه‌ها:",
                "copper_label": "ضخامت مس:",
                "layers_values": [
                    "1 لایه", "2 لایه", "4 لایه", "6 لایه",
                    "8 لایه", "12 لایه", "14 لایه", "16 لایه", "20 لایه"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "btn_calc": "محاسبه",
                "btn_clear": "پاک کردن",
                "btn_exit": "خروج",
                "btn_lang": "زبان: FA",
                "btn_author": "نویسنده",
                "btn_pdf": "گزارش PDF",
                "btn_schematic": "شماتیک (PNG)",
                "btn_specs": "مشخصات آی‌سی",
                "btn_theme": "پوسته: {name}",
                "btn_theme_light": "پوسته: روشن",
                "btn_theme_dark": "پوسته: تیره",
                "theme_names": {
                    "dark": "تیره",
                    "light": "روشن",
                    "gta": "GTA (میامی)",
                    "fallout": "Fallout (پیپ-بوی)",
                    "umbrella": "Umbrella Corporation",
                    "metro2033": "مترو 2033"
                },
                "specs_win_title": "مشخصات فنی — {ic}",
                "specs_col_param": "پارامتر",
                "specs_col_value": "مشخصه",
                "specs_btn_close": "بستن",
                "pdf_specs_title": "{ic} — مشخصات فنی",
                "specs_labels": {
                    "part_number": "شماره قطعه",
                    "manufacturer": "سازنده",
                    "regulator_type": "نوع رگولاتور",
                    "topology": "توپولوژی",
                    "package": "پکیج",
                    "temp_range": "دمای کاری",
                    "vin_range": "بازه ولتاژ ورودی (Vin)",
                    "vout_range": "ولتاژ خروجی (Vout)",
                    "iout_max": "حداکثر جریان خروجی (Iout)",
                    "pout_nom_max": "حداکثر توان خروجی نامی",
                    "fsw": "فرکانس کلیدزنی (fsw)",
                    "v_dropout": "افت ولتاژ نوعی (Vdo)",
                    "isolation": "ایزولاسیون گالوانیک",
                    "integrated_l": "سلف داخلی (L1)",
                    "vref": "ولتاژ مرجع (Vref)",
                    "rds_on": "مقاومت ماسفت Rds(on)",
                    "quiescent_current": "جریان سکون (Iq)",
                    "soft_start": "راه‌اندازی نرم (Tss)",
                    "min_caps": "حداقل خازن‌های Cin / Cout",
                    "r_theta_ja": "مقاومت حرارتی پایه (RthetaJA)",
                    "features": "ویژگی‌های کلیدی",
                    "fixed": "ثابت",
                    "adjustable": "قابل تنظیم",
                    "nominal": "نامی",
                    "programmable": "قابل برنامه‌ریزی",
                    "internal": "داخلی",
                    "calculated": "محاسبه بر اساس ریپل",
                    "ldo_dc": "LDO خطی (DC)",
                    "unit_mohm": "mOhm",
                    "unit_degc": "°C"
                },
                "cleared_msg": "نتایج و نمودارها پاک شدند.\nبرای اجرای محاسبات، روی \"محاسبه\" کلیک کنید.",
                "err_input_title": "خطای ورودی",
                "err_vin_range": "حداقل ولتاژ ورودی (Vin_min) نمی‌تواند از حداکثر ولتاژ ورودی (Vin_max) بیشتر باشد!",
                "warn_title": "هشدار",
                "warn_buck": "برای مبدل کاهنده (Buck)، ولتاژ Vout باید کمتر از Vin_min باشد!",
                "warn_ldo_dropout": "برای این LDO، مقدار Vin_min باید حداقل برابر Vout + Vdo ({:.2f} V) باشد!",
                "dielectric": "X7R یا X5R (سرامیکی)",
                "sec6": "1. مقاومت‌های فیدبک (FB):",
                "r_ls": "   • مقاومت پایینی (R_LS):     {:.2f} kOhm",
                "r_hs": "   • مقاومت بالایی (R_HS):     {:.2f} kOhm",
                "r_ls1": "   • CH1 پایینی (R_LS1):       {:.2f} kOhm",
                "r_hs1": "   • CH1 بالایی (R_HS1):       {:.2f} kOhm",
                "r_ls2": "   • CH2 پایینی (R_LS2):       {:.2f} kOhm",
                "r_hs2": "   • CH2 بالایی (R_HS2):       {:.2f} kOhm",
                "fb_fixed": "   • نیاز نیست (ثابت داخلی Vout = {:.2f} V)",
                "fb_fixed_ch1": "   • CH1 (OUT1): ثابت داخلی Vout1 = {:.2f} V",
                "fb_fixed_ch2": "   • CH2 (OUT2): ثابت داخلی Vout2 = {:.2f} V",
                "cff_note": "   • خازن پیش‌خور (C_FF):      22 pF موازی با R_HS (Vout < 2 V)",
                "trim_up": "   • TRIM UP (TRIM به -OUT):   {:.2f} kOhm (1%)",
                "trim_down": "   • TRIM DOWN (TRIM به +OUT): {:.2f} kOhm (1%)",
                "trim_os_down": "   • کاهش OS (OS-VOUT-):       {:.2f} kOhm (0.1%)",
                "trim_open": "   • پایه TRIM:                آزاد / NC (نامی Vout = {:.2f} V)",
                "trim_snubber": "   • اسنابر RC (<=3.5V):       820 Ohm + 220 pF (TRIM به -Vout)",
                "pp_ilim": "   • محدودکننده جریان (R_ILIM): {:.2f} kOhm (1%, SS/ILIM)",
                "pp_dc": "   • دیوتی سایکل (R_DC):       {:.2f} kOhm (DC به GND)",
                "pp_dc_open": "   • دیوتی سایکل (پایه DC):    آزاد / NC (48% ثابت)",
                "sec7": "2. سلف خروجی (L1):",
                "l_min": "   • حداقل اندوکتانس (Lo):     {:.2f} uH",
                "l_int": "   • سلف شیلددار داخلی L1:     {:.1f} uH (داخل ماژول)",
                "l_ldo": "   • نیاز نیست (رگولاتور خطی LDO)",
                "ldo_vdo": "   • افت ولتاژ (Vdo):          {:.3f} V (در حداکثر جریان)",
                "l_iso": "   • طبقه ایزولاسیون:          ترانس ایزولاسیون داخلی",
                "iso_vdc": "   • ایزولاسیون گالوانیک:      {} {}",
                "xfmr_ext": "   • ترانسفورماتور خارجی:      Push-Pull با سر وسط (T1)",
                "xfmr_ratio": "   • نسبت دور (1 : N):         1 : {:.2f}",
                "xfmr_vt": "   • حداقل ولت-زمان (Vt_min):  >= {:.1f} V*us",
                "i_l": "   • حداکثر جریان (پیک/RMS):   {:.2f} A / {:.2f} A",
                "i_sat": "   • جریان اشباع (Isat):       >= {:.2f} A",
                "sec8": "3. خازن ورودی (Cin):",
                "cin_cap": "   • حداقل ظرفیت:              {:.2f} uF (I_rms={:.2f} A)",
                "cin_ldo": "   • حداقل ظرفیت:              {:.2f} uF (سرامیکی low-ESR)",
                "cin_iso": "   • حداقل ظرفیت:              {:.2f} uF ({})",
                "v_rating": "   • ولتاژ نامی:               >= {} V",
                "diel_type": "   • نوع دی‌الکتریک:           {}",
                "sec9": "4. خازن خروجی (Cout):",
                "cout_cap": "   • حداقل ظرفیت:              {:.2f} uF",
                "cout_iso": "   • حداقل ظرفیت:              {:.2f} uF ({})",
                "y_cap_line": "   • خازن Y فیلتر EMI:         {} nF (>= {} {}, GI-Go)",
                "aux_bypass_line": "   • خازن‌های بای‌پس کمکی:     {}",
                "cout1_cap": "   • CH1 (Cout1):              {:.2f} uF, >= {} V",
                "cout2_cap": "   • CH2 (Cout2):              {:.2f} uF, >= {} V",
                "sec10": "5. دیود شاتکی خروجی (D1):",
                "v_rev": "   • ولتاژ معکوس:              >= {:.1f} V",
                "i_diode": "   • حداکثر جریان:             >= {:.2f} A",
                "v_fd": "   • ولتاژ مستقیم (Vf):        {:.2f} V",
                "pp_diodes": "   • پیکربندی:                 2 x شاتکی (D1, D2 تمام‌موج)",
                "sync_rect": "   • نیاز نیست (LS-FET سنکرون: {:.0f} mOhm)",
                "ldo_diode": "   • نیاز نیست (رگولاتور خطی LDO)",
                "iso_rect": "   • نیاز نیست (یکسوساز ایزوله داخلی)",
                "sec11": "6. مقاومت فرکانس (RT/CLK):",
                "r_t": "   • مقاومت (R_T):             {:.2f} kOhm",
                "r_clk": "   • مقاومت کلاک (R_CLK):      {:.2f} kOhm",
                "fixed_fsw": "   • نیاز نیست (فرکانس داخلی ثابت fsw = {:.0f} kHz)",
                "ldo_fsw": "   • نیاز نیست (LDO خطی — حالت DC)",
                "sec12": "7. خازن راه‌اندازی نرم (SS/TR):",
                "c_ss": "   • ظرفیت (C_SS):             {:.2f} nF",
                "int_ss": "   • نیاز نیست (راه‌اندازی نرم داخلی ~{:.1f} ms)",
                "sec13": "8. راندمان و توان در حداکثر بار:",
                "eff_line": "   • راندمان (در Vin={:.1f} V): {:.2f} %",
                "pd_line": "   • تلفات توان (کل/آی‌سی):    {:.2f} W / {:.2f} W",
                "pd_ch_line": "   • تلفات کانال‌ها (CH1/CH2): {:.2f} W / {:.2f} W",
                "sec17": "9. مساحت سطح مسی زمین (GND):",
                "pcb_line": "   • PCB: {}, مس {}",
                "poly_area": "   • مساحت پیشنهادی:           {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • دمای پیوند تخمینی T_j:    {:.1f} °C (در T_A=25°C)",
                "plot_eff_title": "{ic}: راندمان بر حسب بار (0% - 100%)",
                "plot_iin_title": "{ic}: جریان ورودی بر حسب بار (0% - 100%)",
                "plot_pd_title": "{ic}: تلفات توان بر حسب بار (0% - 100%)",
                "plot_xlabel": "بار (%)",
                "plot_eff_ylabel": "راندمان (%)",
                "plot_iin_ylabel": "I_in (A)",
                "plot_pd_ylabel": "تلفات توان (W)",
                "author_title": "اطلاعات نویسنده",
                "author_body": "VRXFILE-power-IC-calc.py — محاسبه‌گر قطعات خارجی آی‌سی‌های تغذیه\nآی‌سی‌های DC-DC پشتیبانی‌شده: 51028500-S, LMR14050SDDA, MGDS-10-J-C, MPM3551CGQWE-AEC1, MPM3551GQWE-AEC1, RPL-10-T, RPX-1.5Q, RPX-4.0-R, RSDW08F-03, RSK-2412SRUW/H3/ADJ, SN6507DGQR, TPS54561DPR, TPSM33606S3QRDNRQ1, TPSM5601R5HEXTRDAR, TPSM5601R5HRDAR, VDMC25B05, VDN5V05, VDN5V09, VDR10V05, VDR250V09, VDRI10W05, VDV50-1E12\nآی‌سی‌های LDO پشتیبانی‌شده: ADM7150ACPZ-3.3, ADM7172ACPZ-3.3-R7, BD33HC5VEFJ-ME2, HX1118D-5033RG, LT3030HUFD, MCP1700T-1802E/TT, MCP1700T-3302E/TT, NCV5663DSADJR4G, NCV8187AMLE330TCG, TLE4473GV53AUMA2, TPS70936QDBVRQ1, TPS7A2433DBVR, TPS7B8633QDDAR, XC6206P182MR\n\nنویسنده: {author}\nایمیل: {emails}\nنسخه: {version}",
                "pdf_dialog_title": "ذخیره گزارش PDF",
                "pdf_report_title": "{ic} گزارش محاسبه آی‌سی تغذیه",
                "pdf_meta_line": "نویسنده: {author} | ایمیل: {emails} | نسخه: {version} | تاریخ: {date}",
                "pdf_inputs_header": "پارامترهای ورودی:",
                "pdf_results_header": "نتایج محاسبه:",
                "pdf_plots_title": "{ic} منحنی‌های عملکرد (بار 0% - 100%)",
                "pdf_schematic_title": "{ic} شماتیک کاربردی نمونه",
                "pdf_saved_title": "گزارش PDF ذخیره شد",
                "pdf_saved_msg": "گزارش PDF با موفقیت ذخیره شد در:\n{}",
                "pdf_error_title": "خطا در خروجی PDF",
                "pdf_error_msg": "خطا در تولید گزارش PDF:\n{}",
                "schematic_win_title": "شماتیک کاربردی نمونه — {ic}",
                "schematic_title": "{ic} — شماتیک کاربردی نمونه",
                "schematic_btn_save": "ذخیره تصویر (PNG)",
                "schematic_btn_close": "بستن",
                "schematic_dialog_title": "ذخیره تصویر شماتیک",
                "schematic_saved_title": "شماتیک ذخیره شد",
                "schematic_saved_msg": "تصویر شماتیک با موفقیت ذخیره شد در:\n{}",
                "schematic_error_title": "خطا در خروجی شماتیک",
                "schematic_error_msg": "خطا در تولید تصویر شماتیک:\n{}",
                "sch_topo_async": "باک غیرسنکرون (L1 و D1 خارجی)",
                "sch_topo_module": "ماژول باک سنکرون (L1 داخلی)",
                "sch_topo_ldo_fixed": "LDO خطی (Vout ثابت)",
                "sch_topo_ldo_adj": "LDO خطی (Vout قابل تنظیم)",
                "sch_topo_ldo_dual_fixed": "LDO دوکاناله (Vout1 و Vout2 ثابت)",
                "sch_topo_ldo_dual_adj": "LDO دوکاناله (Vout1 و Vout2 قابل تنظیم)",
                "sch_topo_iso_fixed": "ماژول DC-DC ایزوله (Vout ثابت)",
                "sch_topo_iso_trim": "ماژول DC-DC ایزوله (TRIM)",
                "sch_topo_push_pull": "درایور Push-Pull ایزوله (T1 خارجی)",
                "sch_gnd_note": "سطح حرارتی GND",
                "sch_int_l": "L1 داخلی",
                "sch_int_ss": "SS داخلی",
                "sch_fixed_vout": "Vout ثابت",
                "sch_sync_fet": "Sync FET",
                "sch_ceramic": "X7R/X5R",
                "sch_iso_barrier": "ایزولاسیون گالوانیک",
                "sch_trim_open": "آزاد (نامی)",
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
            }
        }

    def setup_styles(self):
        """Configure ttk combobox and Treeview styles matching the active interface theme."""
        palette = self.get_theme_palette()
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
                        fieldbackground=palette["entry_bg"],
                        background=palette["blue"],
                        foreground=palette["fg"],
                        arrowcolor=palette["accent_fg"],
                        bordercolor=palette["blue"])
        style.map("TCombobox",
                  fieldbackground=[("readonly", palette["entry_bg"])],
                  foreground=[("readonly", palette["fg"])],
                  selectbackground=[("readonly", palette["blue"])],
                  selectforeground=[("readonly", palette["accent_fg"])])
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
                  background=[("selected", palette["blue"])],
                  foreground=[("selected", palette["accent_fg"])])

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

        # Secondary control buttons (Language switch, Author info, PDF report - Lime)
        btn_frame_extra = tk.Frame(left_panel, bg=self.bg_color)
        btn_frame_extra.pack(fill=tk.X, pady=(0, 8))
        self.btn_frame_extra = btn_frame_extra

        self.btn_lang = tk.Button(btn_frame_extra, text=t["btn_lang"], bg=self.blue_color, fg=self.accent_fg,
                                  activebackground=self.blue_active, activeforeground=self.accent_fg,
                                  font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                  command=self.show_language_menu)
        self.btn_lang.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))

        self.btn_author = tk.Button(btn_frame_extra, text=t["btn_author"], bg=self.blue_color, fg=self.accent_fg,
                                    activebackground=self.blue_active, activeforeground=self.accent_fg,
                                    font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                    command=self.show_author_info)
        self.btn_author.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)

        self.btn_pdf = tk.Button(btn_frame_extra, text=t["btn_pdf"], bg="#00FF00", fg="#000000",
                                 activebackground="#32CD32", activeforeground="#000000",
                                 font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                 command=self.export_pdf_report)
        self.btn_pdf.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(4, 0))

        # Schematic (yellow), IC technical specifications, and 6-theme selector menu button
        btn_frame_schematic = tk.Frame(left_panel, bg=self.bg_color)
        btn_frame_schematic.pack(fill=tk.X, pady=(0, 8))
        self.btn_frame_schematic = btn_frame_schematic

        self.btn_schematic = tk.Button(btn_frame_schematic, text=t["btn_schematic"], bg="#FACC15", fg="#000000",
                                       activebackground="#EAB308", activeforeground="#000000",
                                       font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                       command=self.show_schematic_window)
        self.btn_schematic.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))

        self.btn_specs = tk.Button(btn_frame_schematic, text=t["btn_specs"], bg=self.blue_color, fg=self.accent_fg,
                                   activebackground=self.blue_active, activeforeground=self.accent_fg,
                                   font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                   command=self.show_ic_specs_window)
        self.btn_specs.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)

        self.btn_theme = tk.Button(btn_frame_schematic, text=self.get_theme_button_label(),
                                   bg=self.blue_color, fg=self.accent_fg,
                                   activebackground=self.blue_active, activeforeground=self.accent_fg,
                                   font=("Segoe UI", 9, "bold"), bd=0, pady=6, cursor="hand2",
                                   command=self.show_theme_menu)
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

    def set_language(self, new_lang):
        """Switch the interface language to any supported locale while preserving current selections."""
        if new_lang not in self.translations:
            new_lang = "en"
        old_lang = self.lang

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
        self.btn_theme.config(text=self.get_theme_button_label())

        if self.is_cleared:
            self.clear_results()
        else:
            self.calculate()

    def show_language_menu(self):
        """Display a popup menu below the language button allowing selection of any of the eleven UI languages."""
        palette = self.get_theme_palette()
        menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=palette["entry_bg"],
            fg=palette["fg"],
            activebackground=palette["blue"],
            activeforeground=palette["accent_fg"],
            font=("Segoe UI", 9, "bold"),
        )
        for code in self.lang_order:
            prefix = "✓ " if code == self.lang else "   "
            label = f"{prefix}{code.upper()} — {self.lang_native_names[code]}"
            menu.add_command(label=label, command=lambda c=code: self.set_language(c))
        x = self.btn_lang.winfo_rootx()
        y = self.btn_lang.winfo_rooty() + self.btn_lang.winfo_height()
        menu.tk_popup(x, y)

    def toggle_language(self):
        """Cycle the interface language through all eleven supported languages."""
        idx = self.lang_order.index(self.lang) if self.lang in self.lang_order else 0
        next_lang = self.lang_order[(idx + 1) % len(self.lang_order)]
        self.set_language(next_lang)

    def get_theme_button_label(self):
        """Return the localized theme selector button text for the currently active theme."""
        t = self.translations[self.lang]
        theme_label = t["theme_names"].get(self.theme, self.theme)
        return t["btn_theme"].format(name=theme_label)

    def apply_theme(self):
        """Apply the active interface theme palette to all main window containers, inputs, buttons, and ttk styles."""
        palette = self.get_theme_palette()
        self.bg_color = palette["bg"]
        self.fg_color = palette["fg"]
        self.blue_color = palette["blue"]
        self.blue_active = palette["blue_active"]
        self.accent_fg = palette["accent_fg"]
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

        for accent_btn in (self.btn_lang, self.btn_author, self.btn_specs, self.btn_theme):
            accent_btn.configure(
                bg=self.blue_color,
                fg=self.accent_fg,
                activebackground=self.blue_active,
                activeforeground=self.accent_fg,
            )

        self.res_text.configure(bg=self.entry_bg, fg=self.fg_color)
        self.setup_styles()
        self.btn_theme.config(text=self.get_theme_button_label())

    def set_theme(self, theme_name):
        """Activate one of the six supported UI themes by key and refresh all widget styles."""
        self.theme = theme_name if theme_name in self.theme_order else "dark"
        self.apply_theme()

    def show_theme_menu(self):
        """Display a popup menu below the theme button allowing selection of any of the six UI themes."""
        palette = self.get_theme_palette()
        t = self.translations[self.lang]
        menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=palette["entry_bg"],
            fg=palette["fg"],
            activebackground=palette["blue"],
            activeforeground=palette["accent_fg"],
            font=("Segoe UI", 9, "bold"),
        )
        for mode in self.theme_order:
            prefix = "✓ " if mode == self.theme else "   "
            label = f"{prefix}{t['theme_names'][mode]}"
            menu.add_command(label=label, command=lambda m=mode: self.set_theme(m))
        x = self.btn_theme.winfo_rootx()
        y = self.btn_theme.winfo_rooty() + self.btn_theme.winfo_height()
        menu.tk_popup(x, y)

    def toggle_theme(self):
        """Cycle the desktop interface to the next theme in the six-theme rotation."""
        idx = self.theme_order.index(self.theme) if self.theme in self.theme_order else 0
        self.theme = self.theme_order[(idx + 1) % len(self.theme_order)]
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
        """Return static manufacturer, package, temperature, topology, and feature metadata for all 36 ICs."""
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
            "LMR14050SDDA": {
                "manufacturer": "Texas Instruments",
                "package": "HSOIC-8 PowerPAD (DDA, 4.9 x 6.0 mm)",
                "temp_range": "-40°C to +125°C (Tj)",
                "topology_en": "Asynchronous Step-Down Buck (Ext. L1 & D1)",
                "topology_ru": "Асинхронный понижающий DC-DC (внеш. L1 и D1)",
                "features_en": "4-40 V input, 5 A, 40 uA sleep Iq, 90 mOhm HS FET, adj. RT/SYNC (200-2500 kHz) & SS",
                "features_ru": "Вход 4-40 В, 5 А, Iq 40 мкА (сон), ключ 90 мОм, настр. RT/SYNC (200-2500 кГц) и SS"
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
            "NCV5663DSADJR4G": {
                "manufacturer": "onsemi",
                "package": "D2PAK-5 (Case 936A, Thermal Tab)",
                "temp_range": "-40°C to +150°C (Tj, AEC-Q100)",
                "topology_en": "Automotive Ultra-Fast Adjustable Linear LDO (3 A)",
                "topology_ru": "Автомобильный сверхбыстрый регулируемый LDO (3 А)",
                "features_en": "AEC-Q100, 3 A output, Vref=0.9 V, 1-3 us transient settling, 28 uVrms noise, PSRR >65 dB, EN",
                "features_ru": "AEC-Q100, ток 3 А, Vref=0.9 В, отклик 1-3 мкс, шум 28 мкВrms, PSRR >65 дБ, вход EN"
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
            "TPS7A2433DBVR": {
                "manufacturer": "Texas Instruments",
                "package": "SOT-23-5 (DBV, 2.90 x 1.60 mm)",
                "temp_range": "-40°C to +125°C (Tj)",
                "topology_en": "18 V Ultra-Low-Iq Fixed Linear LDO (3.3 V)",
                "topology_ru": "18 В линейный LDO со сверхнизким Iq (фиксир. 3.3 В)",
                "features_en": "2.0 uA ultra-low Iq, 200 mA, 250 mV max dropout, ±1.25% accuracy, active overshoot pulldown, EN",
                "features_ru": "Сверхнизкий Iq 2.0 мкА, 200 мА, падение <=250 мВ, точность ±1.25%, подавление выбросов, EN"
            },
            "TPS7B8633QDDAR": {
                "manufacturer": "Texas Instruments",
                "package": "HSOIC-8 PowerPAD (DDA, 4.90 x 6.00 mm)",
                "temp_range": "-40°C to +150°C (Tj, AEC-Q100 Grade 1)",
                "topology_en": "Automotive 40 V Low-Iq Fixed Linear LDO (3.3 V)",
                "topology_ru": "Автомобильный 40 В LDO с малым Iq (фиксир. 3.3 В)",
                "features_en": "AEC-Q100 Grade 1, 40 V load-dump input, 500 mA, 17 uA Iq, ±0.85% accuracy, EN, PowerPAD",
                "features_ru": "AEC-Q100 Grade 1, вход до 40 В, 500 мА, Iq 17 мкА, точность ±0.85%, EN, PowerPAD"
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

    def build_ic_specs_european(self):
        """Return localized topology and feature summaries for all 36 ICs in German, French, Italian, and Spanish."""
        return {
            "de": {
                "51028500-S": {"topology": "Isoliertes DC-DC-Wandlermodul (OS Trim-Down)", "features": "Strahlungsgehärtet, 200 VDC Isolation, ext. C_SS, Remote Sense, Inhibit"},
                "MGDS-10-J-C": {"topology": "Isoliertes DC-DC-Modul mit Festausgang", "features": "1500 VDC Isolation, EMV-Y-Kondensator, ON/OFF-Eingang, OCP & Kurzschlussschutz"},
                "MPM3551CGQWE-AEC1": {"topology": "Synchrones Buck-Modul (FCCM, integrierte Spule)", "features": "AEC-Q100, erzwungener Dauerbetrieb (geringe Welligkeit), int. 1.0 uH L1, PG"},
                "MPM3551GQWE-AEC1": {"topology": "Synchrones Buck-Modul (AAM, integrierte Spule)", "features": "AEC-Q100, hoher Teillast-Wirkungsgrad (AAM), int. 1.0 uH L1, PG, interner SS"},
                "RPL-10-T": {"topology": "Synchrones Buck-Leistungsmodul (integrierte Spule)", "features": "10 A kompaktes LGA-Modul, int. 1.0 uH Induktivität, OCP, OVP, OTP, PG"},
                "RPX-1.5Q": {"topology": "Synchrones Buck-Modul (integrierte Spule)", "features": "AEC-Q100, int. geschirmte 2.2 uH Spule, C_FF für Vout < 2 V, PG, EN"},
                "RPX-4.0-R": {"topology": "Synchrones Buck-Modul (integrierte Spule)", "features": "4 A Ausgang, int. 2.2 uH Spule, COT-Regelung, PG, UVLO, OCP, OTP"},
                "RSDW08F-03": {"topology": "Isoliertes Bahn-DC-DC-Modul (fest 3.3 V)", "features": "Bahnnorm EN50155, 4:1-Eingang, 1500 VDC Isolation, Remote ON/OFF, OCP/OVP"},
                "RSK-2412SRUW/H3/ADJ": {"topology": "Isoliertes 8:1-Weitbereichs-DC-DC-Modul (TRIM)", "features": "8:1-Weitbereichseingang (4.5-36 V), 3000 VDC Isolation, TRIM 3.3-17 V, CTRL"},
                "SN6507DGQR": {"topology": "Isolierter Push-Pull-Übertragertreiber", "features": "36 V / 0.5 A Push-Pull-Treiber, progr. R_CLK, R_ILIM, C_SS, Tastgrad R_DC"},
                "TPS54561DPR": {"topology": "Asynchroner Abwärtswandler (ext. L1 & D1)", "features": "Eco-Mode Pulsauslassung, progr. fsw (RT/CLK) & Tss (SS/TR), 60 V / 5 A"},
                "TPSM33606S3QRDNRQ1": {"topology": "Automotive Synchron-Buck-Modul (int. L1)", "features": "AEC-Q100, extrem niedriger Iq 1.2 uA, int. 3.3 uH L1, 2.2 MHz, C_VCC=1 uF, PG"},
                "TPSM5601R5HEXTRDAR": {"topology": "Synchrones Buck-Modul (erw. Temp., int. L1)", "features": "-55°C..+125°C erw. Temperaturbereich, 60 V Eingang, int. 15 uH L1, 1 MHz, PG"},
                "TPSM5601R5HRDAR": {"topology": "Synchrones Buck-HotRod-Modul (int. L1)", "features": "60 V / 1.5 A HotRod-Modul, int. geschirmte 10 uH L1, geringe EMV, 1 MHz, PG"},
                "VDMC25B05": {"topology": "Isoliertes DC-DC-Brick-Modul (TRIM einstellbar)", "features": "25 W Ausgang, 2000 VDC Isolation, TRIM 4.0-5.5 V, Remote ON/OFF, OCP/OVP/OTP"},
                "VDN5V05": {"topology": "Isoliertes Festspannungs-DC-DC-Modul (5 V)", "features": "5 W Ausgang, 1500 VDC Isolation, kompaktes SIP-8, ON/OFF, Kurzschlussschutz"},
                "VDN5V09": {"topology": "Isoliertes Festspannungs-DC-DC-Modul (9 V)", "features": "5 W Ausgang, 1500 VDC Isolation, 600 kHz, kompaktes SIP-8, ON/OFF-Steuerung"},
                "VDR10V05": {"topology": "Isoliertes Festspannungs-DC-DC-Modul (5 V)", "features": "10 W Ausgang, 750 VDC Isolation, 10 nF EMV-Y-Kond., Remote ON/OFF, OCP/SCP"},
                "VDR250V09": {"topology": "Hochleistungs-Isoliertes DC-DC-Modul (9 V)", "features": "250 W / 27.7 A Ausgang, 750 VDC Isolation, Kupferflansch für Kühlkörper, 10 nF Y-Kond."},
                "VDRI10W05": {"topology": "Isoliertes 4:1-Weitbereichs-DC-DC-Modul (5 V)", "features": "18-75 V Weitbereichseingang (4:1), 10 W, 1500 VDC Isolation, 3.3 nF Y-Kond., ON/OFF"},
                "VDV50-1E12": {"topology": "Isoliertes Ultra-Weitbereichs-DC-DC-Modul (TRIM)", "features": "9-70 V Eingang, 50 W / 4.16 A, 500 VAC Isolation, TRIM ±5% (11.4-12.6 V), 4.7 nF Y-Kond."},
                "ADM7150ACPZ-3.3": {"topology": "Extrem rauscharmer High-PSRR RF-Linear-LDO", "features": "1.0 uVrms Rauschen, >90 dB PSRR, benötigt C_REG/C_BYP=10 uF und C_REF=1 uF"},
                "ADM7172ACPZ-3.3-R7": {"topology": "Rauscharmer High-PSRR Linear-LDO (einstellb. SS)", "features": "2 A Ausgang, 172 mV Dropout, progr. C_SS Soft-Start, SENSE-Pin, 5 uVrms Rauschen"},
                "BD33HC5VEFJ-ME2": {"topology": "Automotive Festspannungs-Linear-LDO", "features": "AEC-Q100 Automotive, 1.5 A Ausgang, EN-Pin, Überstrom- und Übertemperaturschutz"},
                "HX1118D-5033RG": {"topology": "Dual-Festspannungs-Linear-LDO (5.0 V & 3.3 V)", "features": "Zwei unabhängige 1 A Festausgänge (5.0 V / 3.3 V), Strombegrenzung & Thermoschutz"},
                "LT3030HUFD": {"topology": "Dual einstellbarer rauscharmer Linear-LDO", "features": "Zwei unabhängige Kanäle 750 mA / 250 mA, Vref=1.22 V, getrennte SHDN1/SHDN2"},
                "MCP1700T-1802E/TT": {"topology": "Ultra-Low-Iq Festspannungs-Linear-LDO (1.8 V)", "features": "1.6 uA Ruhestrom, 150 mV Dropout, stabil mit 1 uF Keramik Cin/Cout, 3-Pin"},
                "MCP1700T-3302E/TT": {"topology": "Ultra-Low-Iq Festspannungs-Linear-LDO (3.3 V)", "features": "1.6 uA Ruhestrom, 178 mV Dropout, 250 mA max., stabil mit 1 uF Keramikkond."},
                "NCV8187AMLE330TCG": {"topology": "Automotive Ultra-Low-Dropout Linear-LDO (3.3 V)", "features": "AEC-Q100, 135 mV Dropout @ 1 A, 30 uA Iq, Open-Drain Power Good (PG), EN-Pin"},
                "TLE4473GV53AUMA2": {"topology": "Automotive Dual-Festspannungs-Linear-LDO (3.3 V / 5.0 V)", "features": "42 V Automotive-Eingang, zwei Ausgänge (3.3 V @ 300 mA & 5.0 V @ 180 mA), getrennte EN"},
                "TPS70936QDBVRQ1": {"topology": "Hochspannungs-Ultra-Low-Iq Automotive Linear-LDO", "features": "30 V Eingang, 1.4 uA Iq, Rückstromschutz, EN interner Pull-up (<=6.5 V)"},
                "XC6206P182MR": {"topology": "Stromsparender CMOS Festspannungs-LDO (1.8 V)", "features": "Ultrakompaktes 3-Pin SOT-23, 7 uA Iq, 200 mV Dropout, 250 mA max., Strombegrenzung"},
                "LMR14050SDDA": {"topology": "Asynchroner Abwärtswandler (ext. L1 & D1)", "features": "4-40 V Eingang, 5 A, 40 uA Sleep-Iq, 90 mOhm MOSFET, progr. RT/SYNC (200-2500 kHz) & SS"},
                "NCV5663DSADJR4G": {"topology": "Automotive ultraschneller einstellbarer Linear-LDO (3 A)", "features": "AEC-Q100, 3 A Ausgang, Vref=0.9 V, 1-3 us Einschwingzeit, 28 uVrms Rauschen, PSRR >65 dB, EN"},
                "TPS7A2433DBVR": {"topology": "18 V Ultra-Low-Iq Festspannungs-Linear-LDO (3.3 V)", "features": "2.0 uA Ultra-Low-Iq, 200 mA, 250 mV max. Dropout, ±1.25% Genauigkeit, Überschwing-Pulldown, EN"},
                "TPS7B8633QDDAR": {"topology": "Automotive 40 V Low-Iq Festspannungs-Linear-LDO (3.3 V)", "features": "AEC-Q100 Grade 1, 40 V Load-Dump-Eingang, 500 mA, 17 uA Iq, ±0.85% Genauigkeit, EN, PowerPAD"}
            },
            "fr": {
                "51028500-S": {"topology": "Module convertisseur DC-DC isolé (OS Trim-Down)", "features": "Durci aux radiations, isolation 200 VDC, C_SS ext., télédétection, inhibit"},
                "MGDS-10-J-C": {"topology": "Module DC-DC isolé à sortie fixe", "features": "Isolation 1500 VDC, condensateur Y CEM, commande ON/OFF, protection OCP/CC"},
                "MPM3551CGQWE-AEC1": {"topology": "Module Buck synchrone (FCCM, inductance intégrée)", "features": "AEC-Q100, conduction continue forcée (faible ondulation), L1 1.0 uH int., PG"},
                "MPM3551GQWE-AEC1": {"topology": "Module Buck synchrone (AAM, inductance intégrée)", "features": "AEC-Q100, haut rendement à faible charge (AAM), L1 1.0 uH int., PG, SS interne"},
                "RPL-10-T": {"topology": "Module de puissance Buck synchrone (inductance intégrée)", "features": "Module LGA haute densité 10 A, inductance 1.0 uH int., OCP, OVP, OTP, PG"},
                "RPX-1.5Q": {"topology": "Module Buck synchrone (inductance intégrée)", "features": "AEC-Q100, inductance blindée 2.2 uH int., C_FF pour Vout < 2 V, PG, EN"},
                "RPX-4.0-R": {"topology": "Module Buck synchrone (inductance intégrée)", "features": "Sortie 4 A, inductance 2.2 uH int., contrôle COT, PG, UVLO, OCP, OTP"},
                "RSDW08F-03": {"topology": "Module DC-DC ferroviaire isolé (3.3 V fixe)", "features": "Certifié ferroviaire EN50155, entrée 4:1, isolation 1500 VDC, ON/OFF, OCP/OVP"},
                "RSK-2412SRUW/H3/ADJ": {"topology": "Module DC-DC isolé large entrée 8:1 (TRIM)", "features": "Entrée ultra-large 8:1 (4.5-36 V), isolation 3000 VDC, TRIM 3.3-17 V, CTRL"},
                "SN6507DGQR": {"topology": "Pilote de transformateur Push-Pull isolé", "features": "Pilote Push-Pull 36 V / 0.5 A, R_CLK, R_ILIM, C_SS et rapport cyclique R_DC progr."},
                "TPS54561DPR": {"topology": "Buck abaisseur asynchrone (L1 & D1 externes)", "features": "Mode Eco à saut d'impulsions, fsw (RT/CLK) & Tss (SS/TR) progr., 60 V / 5 A"},
                "TPSM33606S3QRDNRQ1": {"topology": "Module Buck synchrone automobile (L1 intégrée)", "features": "AEC-Q100, Iq ultra-faible 1.2 uA, L1 3.3 uH int., 2.2 MHz, C_VCC=1 uF, PG"},
                "TPSM5601R5HEXTRDAR": {"topology": "Module Buck synchrone (temp. étendue, L1 intégrée)", "features": "Plage étendue -55°C..+125°C, entrée 60 V, L1 15 uH int., 1 MHz, PG"},
                "TPSM5601R5HRDAR": {"topology": "Module Buck synchrone HotRod (L1 intégrée)", "features": "Module HotRod 60 V / 1.5 A, L1 blindée 10 uH int., faible CEM, 1 MHz, PG"},
                "VDMC25B05": {"topology": "Module DC-DC Brick isolé (TRIM réglable)", "features": "Sortie 25 W, isolation 2000 VDC, TRIM 4.0-5.5 V, ON/OFF distant, OCP/OVP/OTP"},
                "VDN5V05": {"topology": "Module DC-DC isolé à sortie fixe (5 V)", "features": "Sortie 5 W, isolation 1500 VDC, SIP-8 compact, commande ON/OFF, protection CC"},
                "VDN5V09": {"topology": "Module DC-DC isolé à sortie fixe (9 V)", "features": "Sortie 5 W, isolation 1500 VDC, 600 kHz, SIP-8 compact, commande ON/OFF"},
                "VDR10V05": {"topology": "Module DC-DC isolé à sortie fixe (5 V)", "features": "Sortie 10 W, isolation 750 VDC, condensateur Y 10 nF, ON/OFF distant, OCP/SCP"},
                "VDR250V09": {"topology": "Module DC-DC isolé haute puissance (9 V)", "features": "Sortie 250 W / 27.7 A, isolation 750 VDC, embase cuivre pour radiateur, cond. Y 10 nF"},
                "VDRI10W05": {"topology": "Module DC-DC isolé large entrée 4:1 (5 V)", "features": "Entrée large 18-75 V (4:1), 10 W, isolation 1500 VDC, cond. Y 3.3 nF, ON/OFF"},
                "VDV50-1E12": {"topology": "Module DC-DC isolé entrée ultra-large (TRIM)", "features": "Entrée 9-70 V, 50 W / 4.16 A, isolation 500 VAC, TRIM ±5% (11.4-12.6 V), cond. Y 4.7 nF"},
                "ADM7150ACPZ-3.3": {"topology": "LDO linéaire RF ultra-faible bruit haut PSRR", "features": "Bruit 1.0 uVrms, PSRR >90 dB, requiert C_REG/C_BYP=10 uF et C_REF=1 uF"},
                "ADM7172ACPZ-3.3-R7": {"topology": "LDO linéaire faible bruit haut PSRR (SS réglable)", "features": "Sortie 2 A, dropout 172 mV, démarrage progressif C_SS progr., broche SENSE, bruit 5 uVrms"},
                "BD33HC5VEFJ-ME2": {"topology": "LDO linéaire automobile à sortie fixe", "features": "Automobile AEC-Q100, sortie 1.5 A, broche EN, protection OCP et thermique (TSD)"},
                "HX1118D-5033RG": {"topology": "Double LDO linéaire à sortie fixe (5.0 V & 3.3 V)", "features": "Deux rails fixes indépendants 1 A (5.0 V / 3.3 V), limitation courant & thermique"},
                "LT3030HUFD": {"topology": "Double LDO linéaire réglable faible bruit", "features": "Deux canaux indépendants 750 mA / 250 mA, Vref=1.22 V, SHDN1/SHDN2 séparés"},
                "MCP1700T-1802E/TT": {"topology": "LDO linéaire fixe ultra-faible Iq (1.8 V)", "features": "Courant de repos 1.6 uA, dropout 150 mV, stable avec céramique 1 uF Cin/Cout, 3 broches"},
                "MCP1700T-3302E/TT": {"topology": "LDO linéaire fixe ultra-faible Iq (3.3 V)", "features": "Courant de repos 1.6 uA, dropout 178 mV, 250 mA max., stable avec céramique 1 uF"},
                "NCV8187AMLE330TCG": {"topology": "LDO linéaire automobile très faible dropout (3.3 V)", "features": "AEC-Q100, dropout 135 mV @ 1 A, Iq 30 uA, Power Good (PG) drain ouvert, broche EN"},
                "TLE4473GV53AUMA2": {"topology": "Double LDO linéaire automobile fixe (3.3 V / 5.0 V)", "features": "Entrée automobile 42 V, double sortie (3.3 V @ 300 mA & 5.0 V @ 180 mA), EN séparés"},
                "TPS70936QDBVRQ1": {"topology": "LDO linéaire automobile haute tension ultra-faible Iq", "features": "Entrée 30 V, Iq 1.4 uA, protection courant inverse, EN pull-up interne (<=6.5 V)"},
                "XC6206P182MR": {"topology": "LDO linéaire CMOS basse consommation fixe (1.8 V)", "features": "SOT-23 3 broches ultra-compact, Iq 7 uA, dropout 200 mV, 250 mA max., limitation courant"},
                "LMR14050SDDA": {"topology": "Buck abaisseur asynchrone (L1 & D1 externes)", "features": "Entrée 4-40 V, 5 A, Iq veille 40 uA, MOSFET 90 mOhm, RT/SYNC (200-2500 kHz) & SS progr."},
                "NCV5663DSADJR4G": {"topology": "LDO linéaire automobile réglable ultra-rapide (3 A)", "features": "AEC-Q100, sortie 3 A, Vref=0.9 V, réponse 1-3 us, bruit 28 uVrms, PSRR >65 dB, broche EN"},
                "TPS7A2433DBVR": {"topology": "LDO linéaire fixe 18 V ultra-faible Iq (3.3 V)", "features": "Iq ultra-faible 2.0 uA, 200 mA, dropout max. 250 mV, précision ±1.25%, anti-dépassement, EN"},
                "TPS7B8633QDDAR": {"topology": "LDO linéaire automobile 40 V faible Iq fixe (3.3 V)", "features": "AEC-Q100 Grade 1, entrée 40 V, 500 mA, Iq 17 uA, précision ±0.85%, broche EN, PowerPAD"}
            },
            "it": {
                "51028500-S": {"topology": "Modulo convertitore DC-DC isolato (OS Trim-Down)", "features": "Resistente alle radiazioni, isolamento 200 VDC, C_SS est., remote sense, inhibit"},
                "MGDS-10-J-C": {"topology": "Modulo DC-DC isolato ad uscita fissa", "features": "Isolamento 1500 VDC, condensatore Y EMI, controllo ON/OFF, protezione OCP e cortocircuito"},
                "MPM3551CGQWE-AEC1": {"topology": "Modulo Buck sincrono (FCCM, induttore integrato)", "features": "AEC-Q100, conduzione continua forzata (basso ripple), L1 1.0 uH int., PG"},
                "MPM3551GQWE-AEC1": {"topology": "Modulo Buck sincrono (AAM, induttore integrato)", "features": "AEC-Q100, alta efficienza a basso carico (AAM), L1 1.0 uH int., PG, SS interno"},
                "RPL-10-T": {"topology": "Modulo di potenza Buck sincrono (induttore integrato)", "features": "Modulo LGA ad alta densità 10 A, induttore 1.0 uH int., OCP, OVP, OTP, PG"},
                "RPX-1.5Q": {"topology": "Modulo Buck sincrono (induttore integrato)", "features": "AEC-Q100, induttore schermato 2.2 uH int., C_FF per Vout < 2 V, PG, EN"},
                "RPX-4.0-R": {"topology": "Modulo Buck sincrono (induttore integrato)", "features": "Uscita 4 A, induttore 2.2 uH int., controllo COT, PG, UVLO, OCP, OTP"},
                "RSDW08F-03": {"topology": "Modulo DC-DC ferroviario isolato (3.3 V fisso)", "features": "Certificato ferroviario EN50155, ingresso 4:1, isolamento 1500 VDC, ON/OFF, OCP/OVP"},
                "RSK-2412SRUW/H3/ADJ": {"topology": "Modulo DC-DC isolato ingresso ampio 8:1 (TRIM)", "features": "Ingresso ultra-ampio 8:1 (4.5-36 V), isolamento 3000 VDC, TRIM 3.3-17 V, CTRL"},
                "SN6507DGQR": {"topology": "Driver trasformatore Push-Pull isolato", "features": "Driver Push-Pull 36 V / 0.5 A, R_CLK, R_ILIM, C_SS e duty-cycle R_DC progr."},
                "TPS54561DPR": {"topology": "Buck step-down asincrono (L1 e D1 esterni)", "features": "Eco-mode a salto impulsi, fsw (RT/CLK) e Tss (SS/TR) progr., 60 V / 5 A"},
                "TPSM33606S3QRDNRQ1": {"topology": "Modulo Buck sincrono automotive (L1 integrato)", "features": "AEC-Q100, Iq ultra-basso 1.2 uA, L1 3.3 uH int., 2.2 MHz, C_VCC=1 uF, PG"},
                "TPSM5601R5HEXTRDAR": {"topology": "Modulo Buck sincrono (temp. estesa, L1 integrato)", "features": "Intervallo esteso -55°C..+125°C, ingresso 60 V, L1 15 uH int., 1 MHz, PG"},
                "TPSM5601R5HRDAR": {"topology": "Modulo Buck sincrono HotRod (L1 integrato)", "features": "Modulo HotRod 60 V / 1.5 A, L1 schermato 10 uH int., basse EMI, 1 MHz, PG"},
                "VDMC25B05": {"topology": "Modulo DC-DC Brick isolato (TRIM regolabile)", "features": "Uscita 25 W, isolamento 2000 VDC, TRIM 4.0-5.5 V, ON/OFF remoto, OCP/OVP/OTP"},
                "VDN5V05": {"topology": "Modulo DC-DC isolato ad uscita fissa (5 V)", "features": "Uscita 5 W, isolamento 1500 VDC, SIP-8 compatto, controllo ON/OFF, protezione CC"},
                "VDN5V09": {"topology": "Modulo DC-DC isolato ad uscita fissa (9 V)", "features": "Uscita 5 W, isolamento 1500 VDC, 600 kHz, SIP-8 compatto, controllo ON/OFF"},
                "VDR10V05": {"topology": "Modulo DC-DC isolato ad uscita fissa (5 V)", "features": "Uscita 10 W, isolamento 750 VDC, cond. Y EMI 10 nF, ON/OFF remoto, OCP/SCP"},
                "VDR250V09": {"topology": "Modulo DC-DC isolato ad alta potenza (9 V)", "features": "Uscita 250 W / 27.7 A, isolamento 750 VDC, flangia in rame per dissipatore, cond. Y 10 nF"},
                "VDRI10W05": {"topology": "Modulo DC-DC isolato ingresso ampio 4:1 (5 V)", "features": "Ingresso ampio 18-75 V (4:1), 10 W, isolamento 1500 VDC, cond. Y 3.3 nF, ON/OFF"},
                "VDV50-1E12": {"topology": "Modulo DC-DC isolato ingresso ultra-ampio (TRIM)", "features": "Ingresso 9-70 V, 50 W / 4.16 A, isolamento 500 VAC, TRIM ±5% (11.4-12.6 V), cond. Y 4.7 nF"},
                "ADM7150ACPZ-3.3": {"topology": "LDO lineare RF bassissimo rumore alto PSRR", "features": "Rumore 1.0 uVrms, PSRR >90 dB, richiede C_REG/C_BYP=10 uF e C_REF=1 uF"},
                "ADM7172ACPZ-3.3-R7": {"topology": "LDO lineare basso rumore alto PSRR (SS regolabile)", "features": "Uscita 2 A, dropout 172 mV, soft-start C_SS progr., pin SENSE, rumore 5 uVrms"},
                "BD33HC5VEFJ-ME2": {"topology": "LDO lineare automotive ad uscita fissa", "features": "Automotive AEC-Q100, uscita 1.5 A, pin EN, protezione OCP e termica (TSD)"},
                "HX1118D-5033RG": {"topology": "Doppio LDO lineare ad uscita fissa (5.0 V e 3.3 V)", "features": "Due rail fissi indipendenti 1 A (5.0 V / 3.3 V), limite corrente e protezione termica"},
                "LT3030HUFD": {"topology": "Doppio LDO lineare regolabile a basso rumore", "features": "Due canali indipendenti 750 mA / 250 mA, Vref=1.22 V, SHDN1/SHDN2 separati"},
                "MCP1700T-1802E/TT": {"topology": "LDO lineare fisso ultra-basso Iq (1.8 V)", "features": "Corrente di riposo 1.6 uA, dropout 150 mV, stabile con ceramici 1 uF Cin/Cout, 3 pin"},
                "MCP1700T-3302E/TT": {"topology": "LDO lineare fisso ultra-basso Iq (3.3 V)", "features": "Corrente di riposo 1.6 uA, dropout 178 mV, 250 mA max., stabile con ceramici 1 uF"},
                "NCV8187AMLE330TCG": {"topology": "LDO lineare automotive ultra-basso dropout (3.3 V)", "features": "AEC-Q100, dropout 135 mV @ 1 A, Iq 30 uA, Power Good (PG) open-drain, pin EN"},
                "TLE4473GV53AUMA2": {"topology": "Doppio LDO lineare automotive fisso (3.3 V / 5.0 V)", "features": "Ingresso automotive 42 V, doppia uscita (3.3 V @ 300 mA e 5.0 V @ 180 mA), EN indipendenti"},
                "TPS70936QDBVRQ1": {"topology": "LDO lineare automotive alta tensione ultra-basso Iq", "features": "Ingresso 30 V, Iq 1.4 uA, protezione corrente inversa, EN pull-up interno (<=6.5 V)"},
                "XC6206P182MR": {"topology": "LDO lineare CMOS basso consumo fisso (1.8 V)", "features": "SOT-23 3 pin ultra-compatto, Iq 7 uA, dropout 200 mV, 250 mA max., limite corrente"},
                "LMR14050SDDA": {"topology": "Buck step-down asincrono (L1 e D1 esterni)", "features": "Ingresso 4-40 V, 5 A, Iq sleep 40 uA, MOSFET 90 mOhm, RT/SYNC (200-2500 kHz) e SS progr."},
                "NCV5663DSADJR4G": {"topology": "LDO lineare automotive regolabile ultraveloce (3 A)", "features": "AEC-Q100, uscita 3 A, Vref=0.9 V, risposta 1-3 us, rumore 28 uVrms, PSRR >65 dB, pin EN"},
                "TPS7A2433DBVR": {"topology": "LDO lineare fisso 18 V ultra-basso Iq (3.3 V)", "features": "Iq ultra-basso 2.0 uA, 200 mA, dropout max. 250 mV, precisione ±1.25%, anti-overshoot, EN"},
                "TPS7B8633QDDAR": {"topology": "LDO lineare automotive 40 V basso Iq fisso (3.3 V)", "features": "AEC-Q100 Grade 1, ingresso 40 V, 500 mA, Iq 17 uA, precisione ±0.85%, pin EN, PowerPAD"}
            },
            "es": {
                "51028500-S": {"topology": "Módulo convertidor DC-DC aislado (OS Trim-Down)", "features": "Resistente a radiación, aislamiento 200 VDC, C_SS ext., sensado remoto, inhibit"},
                "MGDS-10-J-C": {"topology": "Módulo DC-DC aislado de salida fija", "features": "Aislamiento 1500 VDC, condensador Y EMI, control ON/OFF, protección OCP y cortocircuito"},
                "MPM3551CGQWE-AEC1": {"topology": "Módulo Buck síncrono (FCCM, inductor integrado)", "features": "AEC-Q100, conducción continua forzada (bajo rizado), L1 1.0 uH int., PG"},
                "MPM3551GQWE-AEC1": {"topology": "Módulo Buck síncrono (AAM, inductor integrado)", "features": "AEC-Q100, alta eficiencia a baja carga (AAM), L1 1.0 uH int., PG, SS interno"},
                "RPL-10-T": {"topology": "Módulo de potencia Buck síncrono (inductor integrado)", "features": "Módulo LGA de alta densidad 10 A, inductor 1.0 uH int., OCP, OVP, OTP, PG"},
                "RPX-1.5Q": {"topology": "Módulo Buck síncrono (inductor integrado)", "features": "AEC-Q100, inductor apantallado 2.2 uH int., C_FF para Vout < 2 V, PG, EN"},
                "RPX-4.0-R": {"topology": "Módulo Buck síncrono (inductor integrado)", "features": "Salida 4 A, inductor 2.2 uH int., control COT, PG, UVLO, OCP, OTP"},
                "RSDW08F-03": {"topology": "Módulo DC-DC ferroviario aislado (3.3 V fijo)", "features": "Certificado ferroviario EN50155, entrada 4:1, aislamiento 1500 VDC, ON/OFF, OCP/OVP"},
                "RSK-2412SRUW/H3/ADJ": {"topology": "Módulo DC-DC aislado entrada amplia 8:1 (TRIM)", "features": "Entrada ultra-amplia 8:1 (4.5-36 V), aislamiento 3000 VDC, TRIM 3.3-17 V, CTRL"},
                "SN6507DGQR": {"topology": "Controlador de transformador Push-Pull aislado", "features": "Controlador Push-Pull 36 V / 0.5 A, R_CLK, R_ILIM, C_SS y ciclo de trabajo R_DC progr."},
                "TPS54561DPR": {"topology": "Buck reductor asíncrono (L1 y D1 externos)", "features": "Modo Eco con salto de pulsos, fsw (RT/CLK) y Tss (SS/TR) progr., 60 V / 5 A"},
                "TPSM33606S3QRDNRQ1": {"topology": "Módulo Buck síncrono automotriz (L1 integrado)", "features": "AEC-Q100, Iq ultrabajo 1.2 uA, L1 3.3 uH int., 2.2 MHz, C_VCC=1 uF, PG"},
                "TPSM5601R5HEXTRDAR": {"topology": "Módulo Buck síncrono (temp. extendida, L1 integrado)", "features": "Rango extendido -55°C..+125°C, entrada 60 V, L1 15 uH int., 1 MHz, PG"},
                "TPSM5601R5HRDAR": {"topology": "Módulo Buck síncrono HotRod (L1 integrado)", "features": "Módulo HotRod 60 V / 1.5 A, L1 apantallado 10 uH int., bajas EMI, 1 MHz, PG"},
                "VDMC25B05": {"topology": "Módulo DC-DC Brick aislado (TRIM ajustable)", "features": "Salida 25 W, aislamiento 2000 VDC, TRIM 4.0-5.5 V, ON/OFF remoto, OCP/OVP/OTP"},
                "VDN5V05": {"topology": "Módulo DC-DC aislado de salida fija (5 V)", "features": "Salida 5 W, aislamiento 1500 VDC, SIP-8 compacto, control ON/OFF, protección CC"},
                "VDN5V09": {"topology": "Módulo DC-DC aislado de salida fija (9 V)", "features": "Salida 5 W, aislamiento 1500 VDC, 600 kHz, SIP-8 compacto, control ON/OFF"},
                "VDR10V05": {"topology": "Módulo DC-DC aislado de salida fija (5 V)", "features": "Salida 10 W, aislamiento 750 VDC, cond. Y EMI 10 nF, ON/OFF remoto, OCP/SCP"},
                "VDR250V09": {"topology": "Módulo DC-DC aislado de alta potencia (9 V)", "features": "Salida 250 W / 27.7 A, aislamiento 750 VDC, brida de cobre para disipador, cond. Y 10 nF"},
                "VDRI10W05": {"topology": "Módulo DC-DC aislado entrada amplia 4:1 (5 V)", "features": "Entrada amplia 18-75 V (4:1), 10 W, aislamiento 1500 VDC, cond. Y 3.3 nF, ON/OFF"},
                "VDV50-1E12": {"topology": "Módulo DC-DC aislado entrada ultra-amplia (TRIM)", "features": "Entrada 9-70 V, 50 W / 4.16 A, aislamiento 500 VAC, TRIM ±5% (11.4-12.6 V), cond. Y 4.7 nF"},
                "ADM7150ACPZ-3.3": {"topology": "LDO lineal RF ruido ultrabajo alto PSRR", "features": "Ruido 1.0 uVrms, PSRR >90 dB, requiere C_REG/C_BYP=10 uF y C_REF=1 uF"},
                "ADM7172ACPZ-3.3-R7": {"topology": "LDO lineal bajo ruido alto PSRR (SS ajustable)", "features": "Salida 2 A, caída 172 mV, arranque suave C_SS progr., pin SENSE, ruido 5 uVrms"},
                "BD33HC5VEFJ-ME2": {"topology": "LDO lineal automotriz de salida fija", "features": "Automotriz AEC-Q100, salida 1.5 A, pin EN, protección OCP y térmica (TSD)"},
                "HX1118D-5033RG": {"topology": "LDO lineal doble de salida fija (5.0 V y 3.3 V)", "features": "Dos canales fijos independientes 1 A (5.0 V / 3.3 V), límite de corriente y térmico"},
                "LT3030HUFD": {"topology": "LDO lineal doble ajustable de bajo ruido", "features": "Dos canales independientes 750 mA / 250 mA, Vref=1.22 V, SHDN1/SHDN2 separados"},
                "MCP1700T-1802E/TT": {"topology": "LDO lineal fijo de Iq ultrabajo (1.8 V)", "features": "Corriente de reposo 1.6 uA, caída 150 mV, estable con cerámicos 1 uF Cin/Cout, 3 pines"},
                "MCP1700T-3302E/TT": {"topology": "LDO lineal fijo de Iq ultrabajo (3.3 V)", "features": "Corriente de reposo 1.6 uA, caída 178 mV, 250 mA máx., estable con cerámicos 1 uF"},
                "NCV8187AMLE330TCG": {"topology": "LDO lineal automotriz de caída ultrabaja (3.3 V)", "features": "AEC-Q100, caída 135 mV @ 1 A, Iq 30 uA, Power Good (PG) drenaje abierto, pin EN"},
                "TLE4473GV53AUMA2": {"topology": "LDO lineal automotriz doble fijo (3.3 V / 5.0 V)", "features": "Entrada automotriz 42 V, doble salida (3.3 V @ 300 mA y 5.0 V @ 180 mA), EN separados"},
                "TPS70936QDBVRQ1": {"topology": "LDO lineal automotriz alta tensión Iq ultrabajo", "features": "Entrada 30 V, Iq 1.4 uA, protección corriente inversa, EN pull-up interno (<=6.5 V)"},
                "XC6206P182MR": {"topology": "LDO lineal CMOS bajo consumo fijo (1.8 V)", "features": "SOT-23 3 pines ultracompacto, Iq 7 uA, caída 200 mV, 250 mA máx., límite de corriente"},
                "LMR14050SDDA": {"topology": "Buck reductor asíncrono (L1 y D1 externos)", "features": "Entrada 4-40 V, 5 A, Iq reposo 40 uA, MOSFET 90 mOhm, RT/SYNC (200-2500 kHz) y SS progr."},
                "NCV5663DSADJR4G": {"topology": "LDO lineal automotriz ajustable ultrarrápido (3 A)", "features": "AEC-Q100, salida 3 A, Vref=0.9 V, respuesta 1-3 us, ruido 28 uVrms, PSRR >65 dB, pin EN"},
                "TPS7A2433DBVR": {"topology": "LDO lineal fijo 18 V de Iq ultrabajo (3.3 V)", "features": "Iq ultrabajo 2.0 uA, 200 mA, caída máx. 250 mV, precisión ±1.25%, pulldown activo, EN"},
                "TPS7B8633QDDAR": {"topology": "LDO lineal automotriz 40 V bajo Iq fijo (3.3 V)", "features": "AEC-Q100 Grade 1, entrada 40 V, 500 mA, Iq 17 uA, precisión ±0.85%, pin EN, PowerPAD"}
            }
        }

    def build_ic_specs_global(self):
        """Return localized topology and key features metadata for all 36 ICs in pl, zh, he, ar, and fa."""
        return {
            "pl": {
                "51028500-S": {"topology": "Izolowany moduł DC-DC (regulacja OS w dół)", "features": "Odporność na promieniowanie, izolacja 200 VDC, zewn. C_SS, remote sense, inhibit"},
                "MGDS-10-J-C": {"topology": "Izolowany moduł DC-DC o stałym wyjściu", "features": "Izolacja 1500 VDC, obsługa kondensatora Y EMI, sterowanie ON/OFF, OCP i ochrona zwarciowa"},
                "MPM3551CGQWE-AEC1": {"topology": "Synchroniczny moduł Buck (FCCM, wbudowany dławik)", "features": "AEC-Q100, wymuszony tryb ciągły FCCM (niskie tętnienia), wbudowany dławik 1.0 uH, PG"},
                "MPM3551GQWE-AEC1": {"topology": "Synchroniczny moduł Buck (AAM, wbudowany dławik)", "features": "AEC-Q100, wysoka sprawność przy małym obciążeniu (AAM), wbudowany dławik 1.0 uH, PG, wewn. SS"},
                "RPL-10-T": {"topology": "Synchroniczny moduł mocy Buck (wbudowany dławik)", "features": "Moduł LGA wysokiej gęstości 10 A, wbudowany dławik 1.0 uH, OCP, OVP, OTP, PG"},
                "RPX-1.5Q": {"topology": "Synchroniczny moduł Buck (wbudowany dławik)", "features": "AEC-Q100, wbudowany ekranowany dławik 2.2 uH, C_FF dla Vout < 2 V, PG, EN"},
                "RPX-4.0-R": {"topology": "Synchroniczny moduł Buck (wbudowany dławik)", "features": "Prąd wyjściowy 4 A, wbudowany dławik 2.2 uH, sterowanie COT, PG, UVLO, OCP, OTP"},
                "RSDW08F-03": {"topology": "Izolowany kolejowy moduł DC-DC (stałe 3.3 V)", "features": "Certyfikacja kolejowa EN50155, wejście 4:1, izolacja 1500 VDC, zdalne ON/OFF, OCP/OVP"},
                "RSK-2412SRUW/H3/ADJ": {"topology": "Izolowany moduł DC-DC 8:1 o szerokim wejściu (TRIM)", "features": "Ultraszerokie wejście 8:1 (4.5-36 V), izolacja 3000 VDC, TRIM 3.3-17 V, wejście CTRL"},
                "SN6507DGQR": {"topology": "Izolowany sterownik transformatora Push-Pull", "features": "Sterownik push-pull 36 V / 0.5 A, programowalne R_CLK, R_ILIM, C_SS oraz wypełnienie R_DC"},
                "TPS54561DPR": {"topology": "Asynchroniczna przetwornica Buck (zewn. L1 i D1)", "features": "Tryb Eco-mode, programowalne fsw (RT/CLK) i Tss (SS/TR), 60 V / 5 A"},
                "TPSM33606S3QRDNRQ1": {"topology": "Motoryzacyjny synchroniczny moduł Buck (wbud. L1)", "features": "AEC-Q100, ultraniski prąd spoczynkowy 1.2 uA, wbudowany dławik 3.3 uH, 2.2 MHz, C_VCC=1 uF, PG"},
                "TPSM5601R5HEXTRDAR": {"topology": "Synchroniczny moduł Buck (rozszerz. temp., wbud. L1)", "features": "Rozszerzony zakres -55..+125°C, wejście 60 V, wbudowany dławik 15 uH, 1 MHz, PG"},
                "TPSM5601R5HRDAR": {"topology": "Synchroniczny moduł Buck HotRod (wbud. L1)", "features": "Moduł HotRod 60 V / 1.5 A, wbudowany ekranowany dławik 10 uH, niskie EMI, 1 MHz, PG"},
                "VDMC25B05": {"topology": "Izolowany moduł DC-DC 1/32 Brick (regulacja TRIM)", "features": "Moc 25 W, izolacja 2000 VDC, regulacja TRIM 4.0-5.5 V, zdalne ON/OFF, OCP/OVP/OTP"},
                "VDN5V05": {"topology": "Izolowany moduł DC-DC o stałym wyjściu (5 V)", "features": "Moc 5 W, izolacja 1500 VDC, kompaktowa obudowa SIP-8, sterowanie ON/OFF, ochrona zwarciowa"},
                "VDN5V09": {"topology": "Izolowany moduł DC-DC o stałym wyjściu (9 V)", "features": "Moc 5 W, izolacja 1500 VDC, 600 kHz, kompaktowa obudowa SIP-8, sterowanie ON/OFF"},
                "VDR10V05": {"topology": "Izolowany moduł DC-DC o stałym wyjściu (5 V)", "features": "Moc 10 W, izolacja 750 VDC, kondensator Y EMI 10 nF, zdalne ON/OFF, OCP/SCP"},
                "VDR250V09": {"topology": "Izolowany moduł DC-DC dużej mocy (9 V)", "features": "Moc 250 W / 27.7 A, izolacja 750 VDC, miedziany kołnierz pod radiator, kondensator Y 10 nF"},
                "VDRI10W05": {"topology": "Izolowany moduł DC-DC 4:1 o szerokim wejściu (5 V)", "features": "Szerokie wejście 18-75 V (4:1), 10 W, izolacja 1500 VDC, kondensator Y 3.3 nF, ON/OFF"},
                "VDV50-1E12": {"topology": "Izolowany moduł DC-DC o ultraszerokim wejściu (TRIM)", "features": "Wejście 9-70 V, 50 W / 4.16 A, izolacja 500 VAC, TRIM ±5% (11.4-12.6 V), kondensator Y 4.7 nF"},
                "ADM7150ACPZ-3.3": {"topology": "Ultraniskoszumowy liniowy LDO RF o wysokim PSRR", "features": "Szum wyjściowy 1.0 uVrms, PSRR >90 dB, wymaga C_REG/C_BYP=10 uF oraz C_REF=1 uF"},
                "ADM7172ACPZ-3.3-R7": {"topology": "Niskoszumowy liniowy LDO o wysokim PSRR (regul. SS)", "features": "Prąd 2 A, spadek napięcia 172 mV, programowalny miękki start C_SS, pin SENSE, szum 5 uVrms"},
                "BD33HC5VEFJ-ME2": {"topology": "Motoryzacyjny liniowy LDO o stałym wyjściu", "features": "Klasa motoryzacyjna AEC-Q100, prąd 1.5 A, wejście EN, ochrona nadprądowa OCP i termiczna TSD"},
                "HX1118D-5033RG": {"topology": "Podwójny liniowy LDO o stałym wyjściu (5.0 V i 3.3 V)", "features": "Dwa niezależne kanały 1 A (5.0 V / 3.3 V), ograniczenie prądu i ochrona termiczna"},
                "LT3030HUFD": {"topology": "Podwójny regulowany niskoszumowy liniowy LDO", "features": "Dwa niezależne kanały 750 mA / 250 mA, Vref=1.22 V, osobne wejścia SHDN1/SHDN2"},
                "MCP1700T-1802E/TT": {"topology": "Liniowy LDO o ultraniskim Iq (stałe 1.8 V)", "features": "Prąd spoczynkowy 1.6 uA, spadek 150 mV, stabilny z ceramiką 1 uF Cin/Cout, 3 piny"},
                "MCP1700T-3302E/TT": {"topology": "Liniowy LDO o ultraniskim Iq (stałe 3.3 V)", "features": "Prąd spoczynkowy 1.6 uA, spadek 178 mV, maks. 250 mA, stabilny z ceramiką 1 uF"},
                "NCV8187AMLE330TCG": {"topology": "Motoryzacyjny liniowy LDO o ultraniskim spadku (3.3 V)", "features": "AEC-Q100, spadek 135 mV przy 1 A, Iq 30 uA, wyjście Power Good (PG) open-drain, pin EN"},
                "TLE4473GV53AUMA2": {"topology": "Motoryzacyjny podwójny LDO (stałe 3.3 V / 5.0 V)", "features": "Wejście motoryzacyjne 42 V, dwa kanały (3.3 V @ 300 mA i 5.0 V @ 180 mA), osobne EN"},
                "TPS70936QDBVRQ1": {"topology": "Wysokonapięciowy motoryzacyjny LDO o ultraniskim Iq", "features": "Wejście do 30 V, Iq 1.4 uA, ochrona przed prądem wstecznym, EN z wewn. podciągnięciem (<=6.5 V)"},
                "XC6206P182MR": {"topology": "Energooszczędny liniowy LDO CMOS (stałe 1.8 V)", "features": "Ultrakompaktowy 3-pinowy SOT-23, Iq 7 uA, spadek 200 mV, maks. 250 mA, ogranicznik prądu"},
                "LMR14050SDDA": {"topology": "Asynchroniczna przetwornica Buck (zewn. L1 i D1)", "features": "Wejście 4-40 V, 5 A, Iq uśpienia 40 uA, MOSFET 90 mOhm, progr. RT/SYNC (200-2500 kHz) i SS"},
                "NCV5663DSADJR4G": {"topology": "Motoryzacyjny ultraszybki regulowany LDO (3 A)", "features": "AEC-Q100, prąd 3 A, Vref=0.9 V, czas reakcji 1-3 us, szum 28 uVrms, PSRR >65 dB, pin EN"},
                "TPS7A2433DBVR": {"topology": "Liniowy LDO 18 V o ultraniskim Iq (stałe 3.3 V)", "features": "Ultraniski Iq 2.0 uA, 200 mA, spadek maks. 250 mV, dokładność ±1.25%, tłumienie przepięć, EN"},
                "TPS7B8633QDDAR": {"topology": "Motoryzacyjny LDO 40 V o niskim Iq (stałe 3.3 V)", "features": "AEC-Q100 Grade 1, wejście 40 V, 500 mA, Iq 17 uA, dokładność ±0.85%, pin EN, PowerPAD"}
            },
            "zh": {
                "51028500-S": {"topology": "宇航级隔离 DC-DC 模块 (OS 下调)", "features": "抗辐射加固，200 VDC 隔离，外置 C_SS，远端采样，禁止控制 (Inhibit)"},
                "MGDS-10-J-C": {"topology": "隔离定压输出 DC-DC 模块", "features": "1500 VDC 隔离，支持 EMI Y 电容，ON/OFF 控制，过流与短路保护"},
                "MPM3551CGQWE-AEC1": {"topology": "同步降压电源模块 (FCCM，集成电感)", "features": "AEC-Q100 车规认证，强制连续导通模式 (低纹波)，集成 1.0 uH 电感，PG 输出"},
                "MPM3551GQWE-AEC1": {"topology": "同步降压电源模块 (AAM，集成电感)", "features": "AEC-Q100 车规认证，高轻载效率 (AAM)，集成 1.0 uH 电感，PG，内置软启动"},
                "RPL-10-T": {"topology": "高密度同步降压模块 (集成电感)", "features": "10 A 高功率密度 LGA 模块，集成 1.0 uH 电感，OCP/OVP/OTP 保护，PG"},
                "RPX-1.5Q": {"topology": "同步降压模块 (集成电感)", "features": "AEC-Q100 认证，集成 2.2 uH 屏蔽电感，Vout < 2 V 时配 C_FF，PG，EN"},
                "RPX-4.0-R": {"topology": "同步降压模块 (集成电感)", "features": "4 A 输出，集成 2.2 uH 电感，恒定导通时间 (COT) 控制，PG/UVLO/OCP/OTP"},
                "RSDW08F-03": {"topology": "铁路专用隔离 DC-DC 模块 (固定 3.3 V)", "features": "EN50155 铁路认证，4:1 宽输入，1500 VDC 隔离，远程 ON/OFF，OCP/OVP 保护"},
                "RSK-2412SRUW/H3/ADJ": {"topology": "8:1 超宽输入隔离 DC-DC 模块 (TRIM 微调)", "features": "8:1 超宽输入 (4.5-36 V)，3000 VDC 隔离，TRIM 3.3-17 V，远程 CTRL 控制"},
                "SN6507DGQR": {"topology": "隔离推挽变压器驱动器", "features": "36 V / 0.5 A 推挽驱动，可编程 R_CLK、R_ILIM、C_SS 及占空比 R_DC"},
                "TPS54561DPR": {"topology": "异步降压变换器 (外置 L1 与 D1)", "features": "Eco-mode 跳脉冲节能，可编程开关频率 (RT/CLK) 与软启动 (SS/TR)，60 V / 5 A"},
                "TPSM33606S3QRDNRQ1": {"topology": "车规同步降压模块 (集成 L1)", "features": "AEC-Q100，超低 1.2 uA 静态电流，集成 3.3 uH 电感，2.2 MHz，C_VCC=1 uF，PG"},
                "TPSM5601R5HEXTRDAR": {"topology": "宽温同步降压模块 (集成 L1)", "features": "-55°C..+125°C 宽温工作，60 V 输入，集成 15 uH 电感，1 MHz，PG"},
                "TPSM5601R5HRDAR": {"topology": "HotRod 同步降压模块 (集成 L1)", "features": "60 V / 1.5 A HotRod 封装，集成 10 uH 屏蔽电感，低 EMI，1 MHz，PG"},
                "VDMC25B05": {"topology": "1/32 砖隔离 DC-DC 模块 (TRIM 可调)", "features": "25 W 输出，2000 VDC 隔离，TRIM 4.0-5.5 V，远程 ON/OFF，OCP/OVP/OTP"},
                "VDN5V05": {"topology": "定压隔离 DC-DC 模块 (5 V)", "features": "5 W 输出，1500 VDC 隔离，紧凑 SIP-8 封装，ON/OFF 控制，短路保护"},
                "VDN5V09": {"topology": "定压隔离 DC-DC 模块 (9 V)", "features": "5 W 输出，1500 VDC 隔离，600 kHz，紧凑 SIP-8 封装，ON/OFF 控制"},
                "VDR10V05": {"topology": "定压隔离 DC-DC 模块 (5 V)", "features": "10 W 输出，750 VDC 隔离，10 nF EMI Y 电容，远程 ON/OFF，OCP/SCP"},
                "VDR250V09": {"topology": "大功率隔离 DC-DC 模块 (9 V)", "features": "250 W / 27.7 A 输出，750 VDC 隔离，铜法兰散热基板，10 nF Y 电容"},
                "VDRI10W05": {"topology": "4:1 宽输入隔离 DC-DC 模块 (5 V)", "features": "18-75 V 宽输入 (4:1)，10 W，1500 VDC 隔离，3.3 nF Y 电容，ON/OFF"},
                "VDV50-1E12": {"topology": "超宽输入隔离 DC-DC 模块 (TRIM 微调)", "features": "9-70 V 输入，50 W / 4.16 A，500 VAC 隔离，TRIM ±5% (11.4-12.6 V)，4.7 nF Y 电容"},
                "ADM7150ACPZ-3.3": {"topology": "超低噪声高 PSRR 射频线性 LDO", "features": "1.0 uVrms 超低输出噪声，PSRR >90 dB，需配 C_REG/C_BYP=10 uF 及 C_REF=1 uF"},
                "ADM7172ACPZ-3.3-R7": {"topology": "高 PSRR 低噪声线性 LDO (可调软启动)", "features": "2 A 输出，172 mV 低压差，可编程 C_SS 软启动，SENSE 引脚，5 uVrms 噪声"},
                "BD33HC5VEFJ-ME2": {"topology": "车规固定输出线性 LDO", "features": "AEC-Q100 车规级，1.5 A 输出，EN 使能引脚，过流保护 (OCP) 与过温关断 (TSD)"},
                "HX1118D-5033RG": {"topology": "双路固定输出线性 LDO (5.0 V 与 3.3 V)", "features": "两路独立 1 A 固定输出 (5.0 V / 3.3 V)，内置限流与过热保护"},
                "LT3030HUFD": {"topology": "双路可调低噪声线性 LDO", "features": "双路独立 750 mA / 250 mA 通道，Vref=1.22 V，独立 SHDN1/SHDN2 关断引脚"},
                "MCP1700T-1802E/TT": {"topology": "超低静态电流固定线性 LDO (1.8 V)", "features": "1.6 uA 超低静态电流，150 mV 压差，仅需 1 uF 陶瓷电容稳定，3 引脚封装"},
                "MCP1700T-3302E/TT": {"topology": "超低静态电流固定线性 LDO (3.3 V)", "features": "1.6 uA 超低静态电流，178 mV 压差，最大 250 mA，1 uF 陶瓷电容即可稳定"},
                "NCV8187AMLE330TCG": {"topology": "车规超低压差线性 LDO (3.3 V)", "features": "AEC-Q100，1 A 下压差仅 135 mV，30 uA 静态电流，开漏 Power Good (PG)，EN 引脚"},
                "TLE4473GV53AUMA2": {"topology": "车规双路固定输出线性 LDO (3.3 V / 5.0 V)", "features": "42 V 汽车级耐压输入，双路输出 (3.3 V @ 300 mA & 5.0 V @ 180 mA)，独立 EN"},
                "TPS70936QDBVRQ1": {"topology": "高压超低静态电流车规线性 LDO", "features": "30 V 耐压输入，1.4 uA 静态电流，防倒灌保护，EN 内部上拉 (<=6.5 V)"},
                "XC6206P182MR": {"topology": "低功耗 CMOS 固定线性 LDO (1.8 V)", "features": "超小 3 引脚 SOT-23，7 uA 静态电流，200 mV 压差，最大 250 mA，内置限流保护"},
                "LMR14050SDDA": {"topology": "异步降压变换器 (外置 L1 与 D1)", "features": "4-40 V 宽输入，5 A，40 uA 休眠 Iq，90 mOhm 上管，可调 RT/SYNC (200-2500 kHz) 与 SS"},
                "NCV5663DSADJR4G": {"topology": "车规级超快响应可调线性 LDO (3 A)", "features": "AEC-Q100，3 A 输出，Vref=0.9 V，1-3 us 瞬态响应，28 uVrms 噪声，PSRR >65 dB，EN 使能"},
                "TPS7A2433DBVR": {"topology": "18 V 超低静态电流固定线性 LDO (3.3 V)", "features": "2.0 uA 超低 Iq，200 mA，最大压差 250 mV，±1.25% 精度，主动过冲下拉保护，EN 使能"},
                "TPS7B8633QDDAR": {"topology": "车规 40 V 低静态电流固定线性 LDO (3.3 V)", "features": "AEC-Q100 Grade 1，40 V 抛负载耐压，500 mA，17 uA Iq，±0.85% 精度，EN，PowerPAD 散热焊盘"}
            },
            "he": {
                "51028500-S": {"topology": "מודול ממיר DC-DC מבודד (כוונון OS מטה)", "features": "עמיד לקרינה, בידוד 200 VDC, קבל C_SS חיצוני, Remote Sense, כניסת Inhibit"},
                "MGDS-10-J-C": {"topology": "מודול DC-DC מבודד במוצא קבוע", "features": "בידוד 1500 VDC, תמיכה בקבל Y נגד EMI, בקרת ON/OFF, הגנת זרם יתר וקצר"},
                "MPM3551CGQWE-AEC1": {"topology": "מודול Buck סינכרוני (FCCM, סליל משולב)", "features": "תקן רכב AEC-Q100, מצב הולכה רציף כפוי (אדווה נמוכה), סליל משולב 1.0 uH, יציאת PG"},
                "MPM3551GQWE-AEC1": {"topology": "מודול Buck סינכרוני (AAM, סליל משולב)", "features": "AEC-Q100, נצילות גבוהה בעומס קל (AAM), סליל משולב 1.0 uH, יציאת PG, התנעה רכה פנימית"},
                "RPL-10-T": {"topology": "מודול כוח Buck סינכרוני (סליל משולב)", "features": "מודול LGA בצפיפות גבוהה 10 A, סליל משולב 1.0 uH, הגנות OCP/OVP/OTP, יציאת PG"},
                "RPX-1.5Q": {"topology": "מודול Buck סינכרוני (סליל משולב)", "features": "AEC-Q100, סליל מסוכך משולב 2.2 uH, קבל C_FF עבור Vout < 2 V, פיני PG ו-EN"},
                "RPX-4.0-R": {"topology": "מודול Buck סינכרוני (סליל משולב)", "features": "זרם מוצא 4 A, סליל משולב 2.2 uH, בקרת COT, יציאת PG והגנות UVLO/OCP/OTP"},
                "RSDW08F-03": {"topology": "מודול DC-DC מבודד לרכבות (3.3 V קבוע)", "features": "תקן רכבות EN50155, טווח כניסה 4:1, בידוד 1500 VDC, ON/OFF מרחוק, הגנות OCP/OVP"},
                "RSK-2412SRUW/H3/ADJ": {"topology": "מודול DC-DC מבודד 8:1 בכניסה רחבה (TRIM)", "features": "כניסה רחבה במיוחד 8:1 (4.5-36 V), בידוד 3000 VDC, כוונון TRIM 3.3-17 V, בקרת CTRL"},
                "SN6507DGQR": {"topology": "דרייבר שנאי Push-Pull מבודד", "features": "דרייבר 36 V / 0.5 A, נגדי R_CLK, R_ILIM, R_DC וקבל C_SS הניתנים לתכנות"},
                "TPS54561DPR": {"topology": "ממיר Buck מוריד אסינכרוני (L1 ו-D1 חיצוניים)", "features": "מצב Eco-mode לחיסכון בעומס קל, תדר fsw וזמן Tss ניתנים לתכנות, 60 V / 5 A"},
                "TPSM33606S3QRDNRQ1": {"topology": "מודול Buck סינכרוני לרכב (L1 משולב)", "features": "AEC-Q100, זרם שקט אולטרה-נמוך 1.2 uA, סליל 3.3 uH פנימי, 2.2 MHz, C_VCC=1 uF, PG"},
                "TPSM5601R5HEXTRDAR": {"topology": "מודול Buck סינכרוני (טמפ׳ מורחבת, L1 משולב)", "features": "טווח טמפ׳ מורחב -55..+125°C, כניסה עד 60 V, סליל 15 uH משולב, 1 MHz, PG"},
                "TPSM5601R5HRDAR": {"topology": "מודול Buck סינכרוני HotRod (L1 משולב)", "features": "מודול HotRod 60 V / 1.5 A, סליל מסוכך 10 uH משולב, פליטת EMI נמוכה, 1 MHz, PG"},
                "VDMC25B05": {"topology": "מודול DC-DC מבודד 1/32 Brick (כוונון TRIM)", "features": "הספק 25 W, בידוד 2000 VDC, כוונון TRIM 4.0-5.5 V, ON/OFF מרחוק, OCP/OVP/OTP"},
                "VDN5V05": {"topology": "מודול DC-DC מבודד במוצא קבוע (5 V)", "features": "הספק 5 W, בידוד 1500 VDC, מארז SIP-8 קומפקטי, בקרת ON/OFF והגנת קצר"},
                "VDN5V09": {"topology": "מודול DC-DC מבודד במוצא קבוע (9 V)", "features": "הספק 5 W, בידוד 1500 VDC, תדר 600 kHz, מארז SIP-8 קומפקטי, בקרת ON/OFF"},
                "VDR10V05": {"topology": "מודול DC-DC מבודד במוצא קבוע (5 V)", "features": "הספק 10 W, בידוד 750 VDC, קבל Y 10 nF ל-EMI, ON/OFF מרחוק, הגנות OCP/SCP"},
                "VDR250V09": {"topology": "מודול DC-DC מבודד בהספק גבוה (9 V)", "features": "הספק 250 W / 27.7 A, בידוד 750 VDC, אוגן נחושת לצלע קירור, קבל Y 10 nF"},
                "VDRI10W05": {"topology": "מודול DC-DC מבודד 4:1 בכניסה רחבה (5 V)", "features": "כניסה רחבה 18-75 V (4:1), הספק 10 W, בידוד 1500 VDC, קבל Y 3.3 nF, ON/OFF"},
                "VDV50-1E12": {"topology": "מודול DC-DC מבודד בכניסה אולטרה-רחבה (TRIM)", "features": "כניסה 9-70 V, 50 W / 4.16 A, בידוד 500 VAC, כוונון TRIM ±5% (11.4-12.6 V), קבל Y 4.7 nF"},
                "ADM7150ACPZ-3.3": {"topology": "מייצב LDO ליניארי RF ברעש אולטרה-נמוך ו-PSRR גבוה", "features": "רעש מוצא 1.0 uVrms, PSRR מעל 90 dB, דורש קבלי C_REG/C_BYP=10 uF ו-C_REF=1 uF"},
                "ADM7172ACPZ-3.3-R7": {"topology": "מייצב LDO ליניארי דל-רעש (התנעה רכה מתכווננת)", "features": "זרם 2 A, מפל מתח 172 mV, התנעה רכה מתוכנתת C_SS, פין SENSE, רעש 5 uVrms"},
                "BD33HC5VEFJ-ME2": {"topology": "מייצב LDO ליניארי לרכב (מוצא קבוע)", "features": "תקן רכב AEC-Q100, זרם 1.5 A, פין EN, הגנת זרם יתר (OCP) וכיבוי תרמי (TSD)"},
                "HX1118D-5033RG": {"topology": "מייצב LDO ליניארי כפול במוצא קבוע (5.0 V ו-3.3 V)", "features": "שני ערוצים עצמאיים של 1 A (5.0 V / 3.3 V), הגבלת זרם והגנה תרמית"},
                "LT3030HUFD": {"topology": "מייצב LDO ליניארי כפול מתכוונן ודל-רעש", "features": "שני ערוצים עצמאיים 750 mA / 250 mA, מתח ייחוס Vref=1.22 V, פיני SHDN1/SHDN2 נפרדים"},
                "MCP1700T-1802E/TT": {"topology": "מייצב LDO ליניארי קבוע בזרם שקט אולטרה-נמוך (1.8 V)", "features": "זרם שקט 1.6 uA, מפל מתח 150 mV, יציב עם קבלי קרמיקה 1 uF, מארז 3 פינים"},
                "MCP1700T-3302E/TT": {"topology": "מייצב LDO ליניארי קבוע בזרם שקט אולטרה-נמוך (3.3 V)", "features": "זרם שקט 1.6 uA, מפל מתח 178 mV, עד 250 mA, יציב עם קבלי קרמיקה 1 uF"},
                "NCV8187AMLE330TCG": {"topology": "מייצב LDO ליניארי לרכב במפל מתח אולטרה-נמוך (3.3 V)", "features": "AEC-Q100, מפל 135 mV ב-1 A, זרם שקט 30 uA, יציאת Power Good (PG) open-drain, פין EN"},
                "TLE4473GV53AUMA2": {"topology": "מייצב LDO כפול לרכב במוצא קבוע (3.3 V / 5.0 V)", "features": "כניסה עד 42 V לרכב, שני מוצאים (3.3 V ב-300 mA ו-5.0 V ב-180 mA), כניסות EN נפרדות"},
                "TPS70936QDBVRQ1": {"topology": "מייצב LDO לרכב במתח גבוה וזרם שקט אולטרה-נמוך", "features": "כניסה עד 30 V, זרם שקט 1.4 uA, הגנה מזרם הפוך, פין EN עם משיכה פנימית (<=6.5 V)"},
                "XC6206P182MR": {"topology": "מייצב LDO ליניארי CMOS דל-הספק (1.8 V קבוע)", "features": "מארז SOT-23 קומפקטי בעל 3 פינים, זרם שקט 7 uA, מפל 200 mV, עד 250 mA, הגבלת זרם"},
                "LMR14050SDDA": {"topology": "ממיר Buck מוריד אסינכרוני (L1 ו-D1 חיצוניים)", "features": "כניסה 4-40 V, 5 A, זרם שקט 40 uA במצב שינה, MOSFET 90 mOhm, RT/SYNC (200-2500 kHz) ו-SS"},
                "NCV5663DSADJR4G": {"topology": "מייצב LDO ליניארי מתכוונן אולטרה-מהיר לרכב (3 A)", "features": "AEC-Q100, זרם 3 A, Vref=0.9 V, התייצבות 1-3 us, רעש 28 uVrms, PSRR מעל 65 dB, פין EN"},
                "TPS7A2433DBVR": {"topology": "מייצב LDO קבוע 18 V בזרם שקט אולטרה-נמוך (3.3 V)", "features": "זרם שקט 2.0 uA, 200 mA, מפל מקס׳ 250 mV, דיוק ±1.25%, הגנת Overshoot אקטיבית, פין EN"},
                "TPS7B8633QDDAR": {"topology": "מייצב LDO קבוע 40 V לרכב בזרם שקט נמוך (3.3 V)", "features": "AEC-Q100 Grade 1, כניסה עד 40 V, 500 mA, זרם שקט 17 uA, דיוק ±0.85%, EN, PowerPAD"}
            },
            "ar": {
                "51028500-S": {"topology": "وحدة محول DC-DC معزولة (ضبط OS لأسفل)", "features": "مقاوم للإشعاع، عزل 200 VDC، مكثف C_SS خارجي، استشعار عن بُعد، مدخل Inhibit"},
                "MGDS-10-J-C": {"topology": "وحدة DC-DC معزولة بجهد خرج ثابت", "features": "عزل 1500 VDC، دعم مكثف Y للتداخل EMI، تحكم ON/OFF، حماية من زيادة التيار والقصر"},
                "MPM3551CGQWE-AEC1": {"topology": "وحدة خافض متزامن (FCCM، ملف مدمج)", "features": "AEC-Q100 للسيارات، وضع التوصيل المستمر القسري (تموج منخفض)، ملف مدمج 1.0 uH، مخرج PG"},
                "MPM3551GQWE-AEC1": {"topology": "وحدة خافض متزامن (AAM، ملف مدمج)", "features": "AEC-Q100، كفاءة عالية عند الأحمال الخفيفة (AAM)، ملف مدمج 1.0 uH، PG، بدء ناعم داخلي"},
                "RPL-10-T": {"topology": "وحدة قدرة خافضة متزامنة (ملف مدمج)", "features": "وحدة LGA عالية الكثافة 10 A، ملف مدمج 1.0 uH، حمايات OCP و OVP و OTP، مخرج PG"},
                "RPX-1.5Q": {"topology": "وحدة خافض متزامن (ملف مدمج)", "features": "AEC-Q100، ملف محمي مدمج 2.2 uH، مكثف C_FF عند Vout < 2 V، أطراف PG و EN"},
                "RPX-4.0-R": {"topology": "وحدة خافض متزامن (ملف مدمج)", "features": "تيار خرج 4 A، ملف مدمج 2.2 uH، تحكم COT، مخرج PG وحمايات UVLO/OCP/OTP"},
                "RSDW08F-03": {"topology": "وحدة DC-DC معزولة للسكك الحديدية (3.3 V ثابت)", "features": "معتمد للسكك الحديدية EN50155، دخل 4:1، عزل 1500 VDC، تشغيل عن بُعد ON/OFF، OCP/OVP"},
                "RSK-2412SRUW/H3/ADJ": {"topology": "وحدة DC-DC معزولة بنطاق دخل واسع 8:1 (TRIM)", "features": "نطاق دخل فائق الاتساع 8:1 (4.5-36 V)، عزل 3000 VDC، ضبط TRIM 3.3-17 V، مدخل CTRL"},
                "SN6507DGQR": {"topology": "مشغل محول Push-Pull معزول", "features": "مشغل 36 V / 0.5 A، مقاومات R_CLK و R_ILIM و R_DC ومكثف C_SS قابلة للبرمجة"},
                "TPS54561DPR": {"topology": "محول خافض غير متزامن (L1 و D1 خارجيان)", "features": "وضع Eco-mode الموفر للطاقة، تردد fsw وزمن Tss قابلان للبرمجة، 60 V / 5 A"},
                "TPSM33606S3QRDNRQ1": {"topology": "وحدة خافض متزامن للسيارات (L1 مدمج)", "features": "AEC-Q100، تيار ساكن فائق الانخفاض 1.2 uA، ملف مدمج 3.3 uH، 2.2 MHz، C_VCC=1 uF، PG"},
                "TPSM5601R5HEXTRDAR": {"topology": "وحدة خافض متزامن (حرارة ممتدة، L1 مدمج)", "features": "نطاق حرارة ممتد -55..+125°C، دخل 60 V، ملف مدمج 15 uH، 1 MHz، مخرج PG"},
                "TPSM5601R5HRDAR": {"topology": "وحدة خافض متزامن HotRod (L1 مدمج)", "features": "وحدة HotRod بقدرة 60 V / 1.5 A، ملف محمي مدمج 10 uH، EMI منخفض، 1 MHz، PG"},
                "VDMC25B05": {"topology": "وحدة DC-DC معزولة 1/32 Brick (ضبط TRIM)", "features": "قدرة 25 W، عزل 2000 VDC، ضبط TRIM 4.0-5.5 V، تحكم ON/OFF، حمايات OCP/OVP/OTP"},
                "VDN5V05": {"topology": "وحدة DC-DC معزولة بخرج ثابت (5 V)", "features": "قدرة 5 W، عزل 1500 VDC، غلاف SIP-8 مدمج، تحكم ON/OFF، حماية ضد القصر"},
                "VDN5V09": {"topology": "وحدة DC-DC معزولة بخرج ثابت (9 V)", "features": "قدرة 5 W، عزل 1500 VDC، تردد 600 kHz، غلاف SIP-8 مدمج، تحكم ON/OFF"},
                "VDR10V05": {"topology": "وحدة DC-DC معزولة بخرج ثابت (5 V)", "features": "قدرة 10 W، عزل 750 VDC، مكثف Y بقدرة 10 nF لـ EMI، تحكم ON/OFF، OCP/SCP"},
                "VDR250V09": {"topology": "وحدة DC-DC معزولة عالية القدرة (9 V)", "features": "قدرة 250 W / 27.7 A، عزل 750 VDC، قاعدة نحاسية للمشتت الحراري، مكثف Y 10 nF"},
                "VDRI10W05": {"topology": "وحدة DC-DC معزولة بنطاق دخل 4:1 (5 V)", "features": "دخل واسع 18-75 V (4:1)، قدرة 10 W، عزل 1500 VDC، مكثف Y 3.3 nF، تحكم ON/OFF"},
                "VDV50-1E12": {"topology": "وحدة DC-DC معزولة بنطاق دخل فائق الاتساع (TRIM)", "features": "دخل 9-70 V، 50 W / 4.16 A، عزل 500 VAC، ضبط TRIM ±5% (11.4-12.6 V)، مكثف Y 4.7 nF"},
                "ADM7150ACPZ-3.3": {"topology": "منظم خطي RF LDO فائق انخفاض الضوضاء وعالي PSRR", "features": "ضوضاء خرج 1.0 uVrms، نسبة PSRR >90 dB، يتطلب C_REG/C_BYP=10 uF و C_REF=1 uF"},
                "ADM7172ACPZ-3.3-R7": {"topology": "منظم خطي LDO منخفض الضوضاء (بدء ناعم قابل للضبط)", "features": "تيار 2 A، هبوط جهد 172 mV، بدء ناعم مبرمج عبر C_SS، طرف SENSE، ضوضاء 5 uVrms"},
                "BD33HC5VEFJ-ME2": {"topology": "منظم خطي LDO للسيارات بخرج ثابت", "features": "فئة السيارات AEC-Q100، تيار 1.5 A، طرف EN، حماية من زيادة التيار OCP والحرارة TSD"},
                "HX1118D-5033RG": {"topology": "منظم خطي LDO مزدوج بخرج ثابت (5.0 V و 3.3 V)", "features": "قناتان مستقلتان بقدرة 1 A (5.0 V / 3.3 V)، تحديد للتيار وحماية حرارية"},
                "LT3030HUFD": {"topology": "منظم خطي LDO مزدوج قابل للضبط منخفض الضوضاء", "features": "قناتان مستقلتان 750 mA / 250 mA، جهد مرجعي Vref=1.22 V، إيقاف مستقل SHDN1/SHDN2"},
                "MCP1700T-1802E/TT": {"topology": "منظم خطي LDO ثابت بتيار ساكن فائق الانخفاض (1.8 V)", "features": "تيار ساكن 1.6 uA، هبوط جهد 150 mV، مستقر مع مكثفات سيراميك 1 uF، 3 أطراف"},
                "MCP1700T-3302E/TT": {"topology": "منظم خطي LDO ثابت بتيار ساكن فائق الانخفاض (3.3 V)", "features": "تيار ساكن 1.6 uA، هبوط جهد 178 mV، حتى 250 mA، مستقر مع مكثفات سيراميك 1 uF"},
                "NCV8187AMLE330TCG": {"topology": "منظم خطي LDO للسيارات بهبوط جهد فائق الانخفاض (3.3 V)", "features": "AEC-Q100، هبوط 135 mV عند 1 A، تيار ساكن 30 uA، مخرج Power Good (PG)، طرف EN"},
                "TLE4473GV53AUMA2": {"topology": "منظم LDO مزدوج للسيارات بخرج ثابت (3.3 V / 5.0 V)", "features": "دخل حتى 42 V للسيارات، مخرجان (3.3 V @ 300 mA و 5.0 V @ 180 mA)، أطراف EN مستقلة"},
                "TPS70936QDBVRQ1": {"topology": "منظم خطي LDO للسيارات عالي الجهد فائق انخفاض التيار الساكن", "features": "دخل حتى 30 V، تيار ساكن 1.4 uA، حماية ضد التيار العكسي، طرف EN بسحب داخلي (<=6.5 V)"},
                "XC6206P182MR": {"topology": "منظم خطي LDO بتقنية CMOS منخفض الاستهلاك (1.8 V ثابت)", "features": "غلاف SOT-23 مدمج بـ 3 أطراف، تيار ساكن 7 uA، هبوط 200 mV، حتى 250 mA، محدد تيار"},
                "LMR14050SDDA": {"topology": "محول خافض غير متزامن (L1 و D1 خارجيان)", "features": "دخل 4-40 V، تيار 5 A، تيار سكون 40 uA، ترانزستور 90 mOhm، تردد RT/SYNC وبدء ناعم SS مبرمجان"},
                "NCV5663DSADJR4G": {"topology": "منظم خطي LDO للسيارات قابل للضبط فائق السرعة (3 A)", "features": "AEC-Q100، خرج 3 A، Vref=0.9 V، استجابة 1-3 us، ضوضاء 28 uVrms، PSRR >65 dB، طرف EN"},
                "TPS7A2433DBVR": {"topology": "منظم خطي LDO ثابت 18 V بتيار ساكن فائق الانخفاض (3.3 V)", "features": "تيار ساكن 2.0 uA، 200 mA، هبوط أقصى 250 mV، دقة ±1.25%، خفض نشط لتجاوز الجهد، طرف EN"},
                "TPS7B8633QDDAR": {"topology": "منظم خطي LDO للسيارات 40 V بتيار ساكن منخفض (3.3 V)", "features": "AEC-Q100 Grade 1، دخل حتى 40 V، 500 mA، تيار ساكن 17 uA، دقة ±0.85%، طرف EN، PowerPAD"}
            },
            "fa": {
                "51028500-S": {"topology": "ماژول مبدل DC-DC ایزوله (تنظیم کاهشی OS)", "features": "مقاوم در برابر تابش، ایزولاسیون 200 VDC، خازن C_SS خارجی، Remote Sense، پایه Inhibit"},
                "MGDS-10-J-C": {"topology": "ماژول DC-DC ایزوله با خروجی ثابت", "features": "ایزولاسیون 1500 VDC، پشتیبانی از خازن Y فیلتر EMI، کنترل ON/OFF، حفاظت OCP و اتصال کوتاه"},
                "MPM3551CGQWE-AEC1": {"topology": "ماژول باک سنکرون (FCCM، سلف داخلی)", "features": "AEC-Q100 خودرویی، حالت هدایت پیوسته اجباری (ریپل کم)، سلف داخلی 1.0 uH، خروجی PG"},
                "MPM3551GQWE-AEC1": {"topology": "ماژول باک سنکرون (AAM، سلف داخلی)", "features": "AEC-Q100، راندمان بالا در بار سبک (AAM)، سلف داخلی 1.0 uH، PG، راه‌اندازی نرم داخلی"},
                "RPL-10-T": {"topology": "ماژول توان باک سنکرون (سلف داخلی)", "features": "ماژول LGA با چگالی بالا 10 A، سلف داخلی 1.0 uH، حفاظت‌های OCP/OVP/OTP، خروجی PG"},
                "RPX-1.5Q": {"topology": "ماژول باک سنکرون (سلف داخلی)", "features": "AEC-Q100، سلف شیلددار داخلی 2.2 uH، خازن C_FF برای Vout < 2 V، پایه‌های PG و EN"},
                "RPX-4.0-R": {"topology": "ماژول باک سنکرون (سلف داخلی)", "features": "جریان خروجی 4 A، سلف داخلی 2.2 uH، کنترل COT، خروجی PG و حفاظت‌های UVLO/OCP/OTP"},
                "RSDW08F-03": {"topology": "ماژول DC-DC ایزوله ریلی (3.3 V ثابت)", "features": "استاندارد ریلی EN50155، ورودی 4:1، ایزولاسیون 1500 VDC، کنترل ON/OFF از راه دور، OCP/OVP"},
                "RSK-2412SRUW/H3/ADJ": {"topology": "ماژول DC-DC ایزوله با ورودی گسترده 8:1 (TRIM)", "features": "ورودی فوق گسترده 8:1 (4.5-36 V)، ایزولاسیون 3000 VDC، تنظیم TRIM 3.3-17 V، کنترل CTRL"},
                "SN6507DGQR": {"topology": "درایور ترانسفورماتور Push-Pull ایزوله", "features": "درایور 36 V / 0.5 A، مقاومت‌های R_CLK، R_ILIM، R_DC و خازن C_SS قابل برنامه‌ریزی"},
                "TPS54561DPR": {"topology": "مبدل کاهنده باک غیرسنکرون (L1 و D1 خارجی)", "features": "حالت Eco-mode کم‌مصرف، فرکانس fsw و زمان Tss قابل برنامه‌ریزی، 60 V / 5 A"},
                "TPSM33606S3QRDNRQ1": {"topology": "ماژول باک سنکرون خودرویی (L1 داخلی)", "features": "AEC-Q100، جریان سکون فوق‌العاده کم 1.2 uA، سلف داخلی 3.3 uH، 2.2 MHz، C_VCC=1 uF، PG"},
                "TPSM5601R5HEXTRDAR": {"topology": "ماژول باک سنکرون (دمای گسترده، L1 داخلی)", "features": "بازه دمایی گسترده -55..+125°C، ورودی 60 V، سلف داخلی 15 uH، 1 MHz، خروجی PG"},
                "TPSM5601R5HRDAR": {"topology": "ماژول باک سنکرون HotRod (L1 داخلی)", "features": "ماژول HotRod 60 V / 1.5 A، سلف شیلددار داخلی 10 uH، EMI پایین، 1 MHz، PG"},
                "VDMC25B05": {"topology": "ماژول DC-DC ایزوله 1/32 Brick (تنظیم TRIM)", "features": "توان 25 W، ایزولاسیون 2000 VDC، تنظیم TRIM 4.0-5.5 V، کنترل ON/OFF، OCP/OVP/OTP"},
                "VDN5V05": {"topology": "ماژول DC-DC ایزوله با خروجی ثابت (5 V)", "features": "توان 5 W، ایزولاسیون 1500 VDC، پکیج فشرده SIP-8، کنترل ON/OFF، حفاظت اتصال کوتاه"},
                "VDN5V09": {"topology": "ماژول DC-DC ایزوله با خروجی ثابت (9 V)", "features": "توان 5 W، ایزولاسیون 1500 VDC، فرکانس 600 kHz، پکیج فشرده SIP-8، کنترل ON/OFF"},
                "VDR10V05": {"topology": "ماژول DC-DC ایزوله با خروجی ثابت (5 V)", "features": "توان 10 W، ایزولاسیون 750 VDC، خازن Y 10 nF برای EMI، کنترل ON/OFF، OCP/SCP"},
                "VDR250V09": {"topology": "ماژول DC-DC ایزوله پرتوان (9 V)", "features": "توان 250 W / 27.7 A، ایزولاسیون 750 VDC، فلنج مسی جهت اتصال به هیت‌سینک، خازن Y 10 nF"},
                "VDRI10W05": {"topology": "ماژول DC-DC ایزوله با ورودی گسترده 4:1 (5 V)", "features": "ورودی گسترده 18-75 V (4:1)، توان 10 W، ایزولاسیون 1500 VDC، خازن Y 3.3 nF، ON/OFF"},
                "VDV50-1E12": {"topology": "ماژول DC-DC ایزوله با ورودی فوق گسترده (TRIM)", "features": "ورودی 9-70 V، توان 50 W / 4.16 A، ایزولاسیون 500 VAC، تنظیم TRIM ±5% (11.4-12.6 V)، خازن Y 4.7 nF"},
                "ADM7150ACPZ-3.3": {"topology": "رگولاتور خطی RF LDO فوق کم‌نویز با PSRR بالا", "features": "نویز خروجی 1.0 uVrms، نسبت PSRR >90 dB، نیازمند C_REG/C_BYP=10 uF و C_REF=1 uF"},
                "ADM7172ACPZ-3.3-R7": {"topology": "رگولاتور خطی LDO کم‌نویز (راه‌اندازی نرم قابل تنظیم)", "features": "جریان 2 A، افت ولتاژ 172 mV، راه‌اندازی نرم با C_SS، پایه SENSE، نویز 5 uVrms"},
                "BD33HC5VEFJ-ME2": {"topology": "رگولاتور خطی LDO خودرویی با خروجی ثابت", "features": "گرید خودرویی AEC-Q100، جریان 1.5 A، پایه EN، حفاظت اضافه‌جریان OCP و حرارتی TSD"},
                "HX1118D-5033RG": {"topology": "رگولاتور خطی LDO دوکاناله ثابت (5.0 V و 3.3 V)", "features": "دو ریل مستقل 1 A (5.0 V / 3.3 V)، محدودکننده جریان و حفاظت حرارتی"},
                "LT3030HUFD": {"topology": "رگولاتور خطی LDO دوکاناله قابل تنظیم کم‌نویز", "features": "دو کانال مستقل 750 mA / 250 mA، ولتاژ مرجع Vref=1.22 V، پایه‌های SHDN1/SHDN2 مجزا"},
                "MCP1700T-1802E/TT": {"topology": "رگولاتور خطی LDO ثابت با جریان سکون فوق‌العاده کم (1.8 V)", "features": "جریان سکون 1.6 uA، افت ولتاژ 150 mV، پایدار با خازن سرامیکی 1 uF، پکیج 3 پایه"},
                "MCP1700T-3302E/TT": {"topology": "رگولاتور خطی LDO ثابت با جریان سکون فوق‌العاده کم (3.3 V)", "features": "جریان سکون 1.6 uA، افت ولتاژ 178 mV، حداکثر 250 mA، پایدار با خازن سرامیکی 1 uF"},
                "NCV8187AMLE330TCG": {"topology": "رگولاتور خطی LDO خودرویی با افت ولتاژ فوق‌العاده کم (3.3 V)", "features": "AEC-Q100، افت 135 mV در 1 A، جریان سکون 30 uA، خروجی Power Good (PG)، پایه EN"},
                "TLE4473GV53AUMA2": {"topology": "رگولاتور خطی LDO دوکاناله خودرویی ثابت (3.3 V / 5.0 V)", "features": "ورودی تا 42 V خودرویی، دو خروجی (3.3 V @ 300 mA و 5.0 V @ 180 mA)، پایه‌های EN مستقل"},
                "TPS70936QDBVRQ1": {"topology": "رگولاتور خطی LDO خودرویی ولتاژ بالا با جریان سکون فوق‌العاده کم", "features": "ورودی تا 30 V، جریان سکون 1.4 uA، حفاظت در برابر جریان معکوس، پایه EN با پول‌آپ داخلی (<=6.5 V)"},
                "XC6206P182MR": {"topology": "رگولاتور خطی LDO کم‌مصرف CMOS (1.8 V ثابت)", "features": "پکیج بسیار کوچک 3 پایه SOT-23، جریان سکون 7 uA، افت 200 mV، حداکثر 250 mA، محدودکننده جریان"},
                "LMR14050SDDA": {"topology": "مبدل کاهنده باک غیرسنکرون (L1 و D1 خارجی)", "features": "ورودی 4-40 V، 5 A، جریان سکون 40 uA در خواب، ماسفت 90 mOhm، RT/SYNC و SS قابل تنظیم"},
                "NCV5663DSADJR4G": {"topology": "رگولاتور خطی LDO خودرویی قابل تنظیم فوق‌سریع (3 A)", "features": "AEC-Q100، جریان 3 A، Vref=0.9 V، پاسخ 1-3 us، نویز 28 uVrms، PSRR >65 dB، پایه EN"},
                "TPS7A2433DBVR": {"topology": "رگولاتور خطی LDO ثابت 18 V با جریان سکون فوق‌العاده کم (3.3 V)", "features": "جریان سکون 2.0 uA، 200 mA، حداکثر افت 250 mV، دقت ±1.25%، کاهش فعال اضافه‌جهش، پایه EN"},
                "TPS7B8633QDDAR": {"topology": "رگولاتور خطی LDO خودرویی 40 V کم‌مصرف (3.3 V ثابت)", "features": "AEC-Q100 Grade 1، ورودی تا 40 V، 500 mA، جریان سکون 17 uA، دقت ±0.85%، پایه EN، PowerPAD"}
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

        if active_lang == "ru":
            topo_txt = meta["topology_ru"]
            feat_txt = meta["features_ru"]
        elif active_lang in self.ic_specs_european and ic_name in self.ic_specs_european[active_lang]:
            topo_txt = self.ic_specs_european[active_lang][ic_name]["topology"]
            feat_txt = self.ic_specs_european[active_lang][ic_name]["features"]
        elif active_lang in self.ic_specs_global and ic_name in self.ic_specs_global[active_lang]:
            topo_txt = self.ic_specs_global[active_lang][ic_name]["topology"]
            feat_txt = self.ic_specs_global[active_lang][ic_name]["features"]
        else:
            topo_txt = meta["topology_en"]
            feat_txt = meta["features_en"]

        rows = [
            (sp["part_number"], f"{ic_name} ({cfg['regulator_type']})"),
            (sp["manufacturer"], meta["manufacturer"]),
            (sp["regulator_type"], cfg["regulator_type"]),
            (sp["topology"], topo_txt),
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
        rows.append((sp["features"], feat_txt))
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
            fg=palette["accent_fg"],
            activebackground=palette["blue_active"],
            activeforeground=palette["accent_fg"],
            font=("Segoe UI", 9, "bold"),
            bd=0,
            padx=18,
            pady=6,
            cursor="hand2",
            command=win.destroy
        )
        btn_close.pack(side=tk.RIGHT)
        win.bind("<Escape>", lambda _e: win.destroy())

    def draw_pdf_page_header(self, fig, title_text, pdf_pal, subtitle_text=None, page_label=None, theme_badge=None):
        """Draw a themed header banner, accent bar, title, optional subtitle, theme badge, and page footer on a PDF figure."""
        band_h = 0.085 if subtitle_text else 0.062
        ax_hdr = fig.add_axes([0.0, 1.0 - band_h, 1.0, band_h], zorder=1)
        ax_hdr.set_xlim(0, 1)
        ax_hdr.set_ylim(0, 1)
        ax_hdr.axis("off")
        ax_hdr.add_patch(patches.Rectangle((0, 0.06), 1.0, 0.94, facecolor=pdf_pal["header_bg"], edgecolor="none"))
        ax_hdr.add_patch(patches.Rectangle((0, 0.0), 1.0, 0.06, facecolor=pdf_pal["accent_bar"], edgecolor="none"))
        if subtitle_text:
            ax_hdr.text(0.055, 0.62, title_text, fontsize=12.5, fontweight="bold",
                        color=pdf_pal["header_title"], family=pdf_pal["font_sans"], va="center")
            ax_hdr.text(0.055, 0.26, subtitle_text, fontsize=7.5,
                        color=pdf_pal["header_meta"], family=pdf_pal["font_mono"], va="center")
        else:
            ax_hdr.text(0.055, 0.54, title_text, fontsize=12.5, fontweight="bold",
                        color=pdf_pal["header_title"], family=pdf_pal["font_sans"], va="center")
        if theme_badge:
            ax_hdr.text(
                0.945,
                0.62 if subtitle_text else 0.54,
                theme_badge,
                fontsize=8.2,
                fontweight="bold",
                color=pdf_pal["section_heading"],
                family=pdf_pal["font_mono"],
                ha="right",
                va="center",
                bbox=dict(
                    boxstyle="square,pad=0.35",
                    facecolor=pdf_pal["card_bg"],
                    edgecolor=pdf_pal["strong_border"],
                    linewidth=1.0,
                ),
            )
        if page_label:
            fig.text(0.945, 0.02, page_label, fontsize=8, color=pdf_pal["text_muted"],
                     family=pdf_pal["font_mono"], ha="right", va="bottom")

    def draw_ic_specs_page(self, fig, ic_name, ic_label_full, t, pdf_pal=None):
        """Render the IC technical specifications table onto an A4 Matplotlib figure using the active theme."""
        pal = self.get_pdf_theme_palette() if pdf_pal is None else pdf_pal
        rows = self.build_ic_specs_rows(ic_name, self.lang)
        self.draw_pdf_page_header(fig, t["pdf_specs_title"].format(ic=ic_label_full), pal, page_label="2 / 4")

        ax_tbl = fig.add_axes([0.055, 0.055, 0.89, 0.86])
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
            cell.set_edgecolor(pal["divider"])
            cell.set_linewidth(0.8)
            if r_idx == 0:
                cell.set_facecolor(pal["table_head_bg"])
                cell.get_text().set_color(pal["table_head_fg"])
                cell.get_text().set_fontweight("bold")
                cell.get_text().set_family(pal["font_sans"])
                cell.set_height(0.042)
            else:
                cell.set_facecolor(pal["card_bg"] if r_idx % 2 == 1 else pal["card_alt_bg"])
                cell.get_text().set_color(pal["text_primary"] if c_idx == 1 else pal["text_secondary"])
                cell.get_text().set_family(pal["font_mono"] if c_idx == 1 else pal["font_sans"])
                if c_idx == 0:
                    cell.get_text().set_fontweight("bold")
                n_lines = max(cell_text[r_idx - 1][0].count("\n"), cell_text[r_idx - 1][1].count("\n")) + 1
                cell.set_height(0.038 if n_lines == 1 else 0.038 + 0.018 * (n_lines - 1))

    def export_pdf_report(self):
        """Generate and save a 4-page themed PDF engineering report with results, IC technical specs, plots, and schematic."""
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
            pdf_pal = self.get_pdf_theme_palette()
            theme_label = t["theme_names"].get(self.theme, self.theme)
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

            meta_line = t["pdf_meta_line"].format(
                author=self.author_name,
                emails=self.author_emails,
                version=self.app_version,
                date=timestamp
            )

            with PdfPages(file_path) as pdf:
                # Page 1: Summary, Input Parameters, and All Calculation Results
                fig_page1 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor=pdf_pal["page_bg"])
                self.draw_pdf_page_header(
                    fig_page1,
                    t["pdf_report_title"].format(ic=ic_name),
                    pdf_pal,
                    subtitle_text=meta_line,
                    page_label="1 / 4",
                    theme_badge=theme_label,
                )

                cur_y = 0.892
                fig_page1.text(0.055, cur_y, t["pdf_inputs_header"], fontsize=10, fontweight="bold",
                               color=pdf_pal["section_heading"], family=pdf_pal["font_sans"], va="top")
                cur_y -= 0.022
                fig_page1.text(0.055, cur_y, "\n".join(input_summary), fontsize=8.3,
                               color=pdf_pal["text_primary"], family=pdf_pal["font_mono"], va="top",
                               linespacing=1.32)
                cur_y -= 0.017 * len(input_summary) + 0.024

                fig_page1.text(0.055, cur_y, t["pdf_results_header"], fontsize=10, fontweight="bold",
                               color=pdf_pal["section_heading"], family=pdf_pal["font_sans"], va="top")
                cur_y -= 0.022
                for line in self.last_output_lines:
                    if not line.strip():
                        cur_y -= 0.008
                        continue
                    is_hdr = not line.startswith(" ")
                    fig_page1.text(
                        0.055,
                        cur_y,
                        line,
                        fontsize=8.6 if is_hdr else 8.1,
                        fontweight="bold" if is_hdr else "normal",
                        color=pdf_pal["section_heading"] if is_hdr else pdf_pal["text_primary"],
                        family=pdf_pal["font_sans"] if is_hdr else pdf_pal["font_mono"],
                        va="top",
                    )
                    cur_y -= 0.0165 if is_hdr else 0.0145
                pdf.savefig(fig_page1, facecolor=fig_page1.get_facecolor())

                # Page 2: IC Technical Specifications Table
                fig_page_specs = Figure(figsize=(8.27, 11.69), dpi=150, facecolor=pdf_pal["page_bg"])
                self.draw_ic_specs_page(fig_page_specs, ic_name, ic_label_full, t, pdf_pal)
                pdf.savefig(fig_page_specs, facecolor=fig_page_specs.get_facecolor())

                # Page 3: All 3 Converter Performance Plots
                fig_page2 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor=pdf_pal["page_bg"])
                self.draw_pdf_page_header(
                    fig_page2,
                    t["pdf_plots_title"].format(ic=ic_name),
                    pdf_pal,
                    page_label="3 / 4",
                )

                plot_specs = [
                    (311, eff_arr, "#16A34A", t["plot_eff_title"].format(ic=ic_name), t["plot_eff_ylabel"], (0, 100)),
                    (312, iin_arr, "#0055FF", t["plot_iin_title"].format(ic=ic_name), t["plot_iin_ylabel"], None),
                    (313, pd_arr, "#DC2626", t["plot_pd_title"].format(ic=ic_name), t["plot_pd_ylabel"], None),
                ]
                for sub_idx, arr, line_clr, title_str, y_lbl, ylim in plot_specs:
                    ax = fig_page2.add_subplot(sub_idx, facecolor="#FFFFFF")
                    ax.plot(load_pct, arr, color=line_clr, linewidth=2.0)
                    ax.set_title(title_str, fontsize=10, fontweight="bold",
                                 color=pdf_pal["text_primary"], family=pdf_pal["font_sans"])
                    ax.set_xlabel(t["plot_xlabel"], fontsize=9,
                                  color=pdf_pal["text_secondary"], family=pdf_pal["font_sans"])
                    ax.set_ylabel(y_lbl, fontsize=9,
                                  color=pdf_pal["text_secondary"], family=pdf_pal["font_sans"])
                    ax.set_xlim(0, 100)
                    if ylim is not None:
                        ax.set_ylim(*ylim)
                    ax.tick_params(colors=pdf_pal["text_secondary"])
                    for spine in ax.spines.values():
                        spine.set_edgecolor(pdf_pal["strong_border"])
                        spine.set_linewidth(1.4)
                    ax.grid(True, linestyle="--", alpha=0.6, color="#AAAAAA")

                fig_page2.tight_layout(rect=[0.04, 0.04, 0.96, 0.92], pad=2.0)
                pdf.savefig(fig_page2, facecolor=fig_page2.get_facecolor())

                # Page 4: Typical Application Schematic with Calculated Component Values
                if self.last_schematic_data is not None:
                    fig_page3 = Figure(figsize=(11.69, 8.27), dpi=150, facecolor=pdf_pal["page_bg"])
                    self.draw_pdf_page_header(
                        fig_page3,
                        t["pdf_schematic_title"].format(ic=ic_name),
                        pdf_pal,
                        page_label="4 / 4",
                    )
                    ax_sch = fig_page3.add_axes([0.03, 0.05, 0.94, 0.86])
                    self.draw_schematic_on_axes(ax_sch, self.last_schematic_data, t)
                    ax_sch.add_patch(
                        patches.Rectangle(
                            (4, 4), 1592, 952, fill=False,
                            edgecolor=pdf_pal["strong_border"], linewidth=2.5
                        )
                    )
                    pdf.savefig(fig_page3, facecolor=fig_page3.get_facecolor())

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
                   [("VIN", y_rail), ("EN", y_en), ("RT/SYNC" if ic_name == "LMR14050SDDA" else "RT/CLK", y_rt), ("SS" if ic_name == "LMR14050SDDA" else "SS/TR", y_ss)],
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

        btn_save = tk.Button(btn_bar, text=t["schematic_btn_save"], bg=palette["blue"], fg=palette["accent_fg"],
                             activebackground=palette["blue_active"], activeforeground=palette["accent_fg"],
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
            rt_kohm = 32537.0 * (fsw_khz ** -1.045) if ic_cfg.get("rt_mode") == "lmr14050" else 101756.0 / (fsw_khz ** 1.008)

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
        layer_factors = (1.35, 1.0, 0.72, 0.60, 0.54, 0.48, 0.46, 0.44, 0.41)
        copper_factors = (1.30, 1.0, 0.78, 0.65)
        layers_val = self.layers_var.get()
        copper_val = self.copper_var.get()

        layer_idx = t["layers_values"].index(layers_val) if layers_val in t["layers_values"] else -1
        if layer_idx < 0:
            for tr in self.translations.values():
                if layers_val in tr["layers_values"]:
                    layer_idx = tr["layers_values"].index(layers_val)
                    break
        layers_factor = layer_factors[layer_idx] if 0 <= layer_idx < len(layer_factors) else 1.0

        copper_idx = t["copper_values"].index(copper_val) if copper_val in t["copper_values"] else -1
        if copper_idx < 0:
            for tr in self.translations.values():
                if copper_val in tr["copper_values"]:
                    copper_idx = tr["copper_values"].index(copper_val)
                    break
        copper_factor = copper_factors[copper_idx] if 0 <= copper_idx < len(copper_factors) else 0.78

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
        self.ax_iin.plot(load_pct, iin_arr, color="#0055FF", linewidth=2.2)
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
