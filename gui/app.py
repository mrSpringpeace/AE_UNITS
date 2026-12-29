"""AE_UNITS - hlavni okno aplikace."""

from tkinter import messagebox

import customtkinter as ctk

from core import formatting, i18n, paths
from core import settings as cfg
from gui import theme, export
from gui.tab_converter import ConverterTab
from gui.tab_solvers import SolversTab
from gui.tab_isa import IsaTab
from gui.tab_airspeed import AirspeedTab
from gui.tab_materials import MaterialsTab

APP_TITLE = "AE_UNITS"
VERSION = "0.43"


class App(ctk.CTk):
    def __init__(self):
        theme.setup()
        super().__init__()

        self._s = cfg.load()
        i18n.set_lang(self._s.get("lang", "cs"))
        theme.set_theme(self._s["theme"])
        formatting.set_format(mode=self._s["fmt_mode"],
                              digits=self._s["fmt_digits"])

        self.title(f"{APP_TITLE}  v{VERSION}")
        self._set_icon()
        self.geometry("1240x720")
        self.minsize(1000, 580)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        theme.apply_treeview_style(self)

        # --- toolbar -----------------------------------------------------
        bar = theme.set_role(ctk.CTkFrame(self), "shell")
        bar.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 0))
        bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(bar, text="AE_UNITS",
                     font=theme.ui_font(16, "bold")).grid(
            row=0, column=0, sticky="w", padx=12)

        self.btn_copy_table = ctk.CTkButton(
            bar, width=130, command=self._copy_table)
        self.btn_copy_table.grid(row=0, column=1, padx=4, pady=8)
        self.btn_csv = ctk.CTkButton(
            bar, width=100, command=self._export_csv)
        self.btn_csv.grid(row=0, column=2, padx=(4, 12), pady=8)

        self.fmt_label = ctk.CTkLabel(bar)
        self.fmt_label.grid(row=0, column=3, padx=(12, 4))
        self.fmt_menu = ctk.CTkOptionMenu(
            bar, width=190, command=self._on_format_change)
        self.fmt_menu.grid(row=0, column=4, padx=4, pady=8)

        self.digits_label = ctk.CTkLabel(bar)
        self.digits_label.grid(row=0, column=5, padx=(12, 4))
        self.digits_menu = ctk.CTkOptionMenu(
            bar, width=64, values=[str(i) for i in range(1, 13)],
            command=self._on_format_change)
        self.digits_menu.set(str(self._s["fmt_digits"]))
        self.digits_menu.grid(row=0, column=6, padx=4, pady=8)

        self.theme_label = ctk.CTkLabel(bar)
        self.theme_label.grid(row=0, column=7, padx=(12, 4))
        self.theme_menu = ctk.CTkOptionMenu(
            bar, width=130, command=self._on_theme_change)
        self.theme_menu.grid(row=0, column=8, padx=4, pady=8)

        self.lang_switch = ctk.CTkSegmentedButton(
            bar, values=["EN", "CS"], command=self._on_lang_change, width=90)
        self.lang_switch.set(self._s.get("lang", "cs").upper())
        self.lang_switch.grid(row=0, column=9, padx=(8, 12), pady=8)

        # --- taby --------------------------------------------------------
        self.tabs = ctk.CTkTabview(self, anchor="nw")
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self._tab_names = ["tab_converter", "tab_solvers", "tab_isa",
                           "tab_airspeed", "tab_materials"]
        # vlastni mapa klic -> aktualni titulek (bez private CTK API)
        self._tab_title = {}
        for key in self._tab_names:
            title = self._title(key)
            self._tab_title[key] = title
            t = self.tabs.add(title)
            t.grid_columnconfigure(0, weight=1)
            t.grid_rowconfigure(0, weight=1)

        self.tab_converter = ConverterTab(self.tabs.tab(self._tab_title["tab_converter"]))
        self.tab_converter.grid(row=0, column=0, sticky="nsew")
        self.tab_solvers = SolversTab(self.tabs.tab(self._tab_title["tab_solvers"]))
        self.tab_solvers.grid(row=0, column=0, sticky="nsew")
        self.tab_isa = IsaTab(self.tabs.tab(self._tab_title["tab_isa"]))
        self.tab_isa.grid(row=0, column=0, sticky="nsew")
        self.tab_airspeed = AirspeedTab(self.tabs.tab(self._tab_title["tab_airspeed"]))
        self.tab_airspeed.grid(row=0, column=0, sticky="nsew")
        self.tab_materials = MaterialsTab(self.tabs.tab(self._tab_title["tab_materials"]))
        self.tab_materials.grid(row=0, column=0, sticky="nsew")

        self._theme_aware  = [self.tab_converter, self.tab_solvers,
                               self.tab_isa, self.tab_airspeed, self.tab_materials]
        self._recalcable   = [self.tab_converter, self.tab_isa, self.tab_airspeed]
        self._lang_aware   = [self.tab_converter, self.tab_solvers,
                               self.tab_isa, self.tab_airspeed, self.tab_materials]

        self._tab_objs = {
            "tab_converter": self.tab_converter,
            "tab_solvers":   self.tab_solvers,
            "tab_isa":       self.tab_isa,
            "tab_airspeed":  self.tab_airspeed,
            "tab_materials": self.tab_materials,
        }

        self._refresh_toolbar_labels()
        self._repaint()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    def _refresh_toolbar_labels(self):
        self.fmt_label.configure(text=i18n.t("fmt_label"))
        self.digits_label.configure(text=i18n.t("digits_label"))
        self.btn_copy_table.configure(text=i18n.t("btn_copy_table"))
        self.btn_csv.configure(text=i18n.t("btn_export_csv"))
        self.theme_label.configure(text=i18n.t("theme_label"))
        self.theme_menu.configure(values=[i18n.t(f"theme_{k}") for k in cfg.THEMES])
        self.theme_menu.set(i18n.t(f"theme_{self._s['theme']}"))
        labels = [i18n.t(f"fmt_{k}") for k in formatting.MODES]
        self.fmt_menu.configure(values=labels)
        self.fmt_menu.set(i18n.t(f"fmt_{self._s['fmt_mode']}"))

    @staticmethod
    def _title(key: str) -> str:
        return f"  {i18n.t(key)}  "      # mezery = odsazeni v tlacitku karty

    def _current_tab_key(self) -> str:
        current = self.tabs.get()
        for key, title in self._tab_title.items():
            if title == current:
                return key
        return self._tab_names[0]

    def _copy_table(self):
        tab = self._tab_objs[self._current_tab_key()]
        export.copy_to_clipboard(self, tab.table)
        self.btn_copy_table.configure(text="✓")
        self.after(1200, lambda: self.btn_copy_table.configure(
            text=i18n.t("btn_copy_table")))

    def _export_csv(self):
        key = self._current_tab_key()
        tab = self._tab_objs[key]
        default = f"ae_units_{key.removeprefix('tab_')}.csv"
        try:
            path = export.save_csv(tab.table, i18n.t("export_csv_title"), default)
        except OSError as e:
            messagebox.showerror("AE_UNITS", str(e))
            return
        if path:
            messagebox.showinfo("AE_UNITS", i18n.t("exported_msg", path=path))

    def _save_settings(self):
        try:
            cfg.save(self._s)
        except OSError as e:
            messagebox.showerror(
                "AE_UNITS", i18n.t("settings_save_error", err=e))

    def _on_format_change(self, _value=None):
        label = self.fmt_menu.get()
        key = next((k for k in formatting.MODES if i18n.t(f"fmt_{k}") == label), "auto")
        digits = int(self.digits_menu.get())
        formatting.set_format(mode=key, digits=digits)
        self._s["fmt_mode"]   = key
        self._s["fmt_digits"] = digits
        self._save_settings()
        for tab in self._recalcable:
            tab.recalc()

    def _repaint(self):
        theme.apply_treeview_style(self)
        theme.paint(self)
        for tab in self._theme_aware:
            tab.apply_theme()

    def _on_theme_change(self, value):
        name = next((k for k in cfg.THEMES if i18n.t(f"theme_{k}") == value), "grey")
        theme.set_theme(name)
        self._s["theme"] = name
        self._save_settings()
        self._repaint()

    def _on_lang_change(self, value):
        lang = value.lower()
        i18n.set_lang(lang)
        self._s["lang"] = lang
        self._save_settings()
        for key in self._tab_names:
            old = self._tab_title[key]
            new = self._title(key)
            if old != new:
                try:
                    self.tabs.rename(old, new)
                except Exception:
                    pass
                self._tab_title[key] = new
        self._refresh_toolbar_labels()
        theme.apply_treeview_style(self)
        for tab in self._lang_aware:
            tab.refresh_lang()
        for tab in self._recalcable:
            tab.recalc()

    def _set_icon(self):
        ico = paths.resource_dir() / "icon.ico"
        if ico.exists():
            try:
                self.iconbitmap(str(ico))
            except Exception:
                pass

    def _on_close(self):
        self._save_settings()
        self.destroy()


def run():
    App().mainloop()
