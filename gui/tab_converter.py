"""Tab prevodniku jednotek."""

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from core.units import CATEGORIES, GROUPS, ConversionError, convert, search_key
from core.formatting import fmt
from core import i18n
from gui import theme
from gui.inputs import ambiguity_note, read_entry


class ConverterTab(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.category = CATEGORIES[0]
        self._row_ids = []
        self._visible = list(CATEGORIES)
        self._flash_job = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- leva cast: hledani + kategorie ve skupinach --------------------
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsw", padx=(0, 12))
        left.grid_rowconfigure(1, weight=1)

        self.search_entry = ctk.CTkEntry(left)
        self.search_entry.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        self.search_entry.bind("<KeyRelease>", lambda e: self._on_search())

        self.cat_tree = ttk.Treeview(left, show="tree", style="AE.Nav.Treeview",
                                     selectmode="browse")
        self.cat_tree.column("#0", width=250, stretch=True)
        self.cat_tree.grid(row=1, column=0, sticky="nsew")
        scroll = ctk.CTkScrollbar(left, command=self.cat_tree.yview, width=14)
        scroll.grid(row=1, column=1, sticky="ns")
        self.cat_tree.configure(yscrollcommand=scroll.set)
        self.cat_tree.bind("<<TreeviewSelect>>", self._on_category_click)

        # --- prava cast -----------------------------------------------
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(3, weight=1)

        conv = theme.set_role(ctk.CTkFrame(right), "panel")
        conv.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        conv.grid_columnconfigure(0, weight=2)
        conv.grid_columnconfigure(4, weight=2)

        self.entry = ctk.CTkEntry(conv, font=theme.mono_font(20), justify="right")
        self.entry.grid(row=0, column=0, sticky="ew", padx=(12, 6), pady=12)
        self.entry.insert(0, "1")
        self.entry.bind("<KeyRelease>", lambda e: self.recalc())

        self.from_menu = ctk.CTkOptionMenu(conv, width=130, command=lambda _: self.recalc())
        self.from_menu.grid(row=0, column=1, padx=6, pady=12)

        self.swap_btn = ctk.CTkButton(conv, text="⇄", width=44, font=theme.ui_font(18),
                                      command=self.swap)
        self.swap_btn.grid(row=0, column=2, padx=6, pady=12)

        self.result_var = tk.StringVar()
        self.result_entry = theme.set_role(ctk.CTkEntry(
            conv, font=theme.mono_font(20, "bold"), justify="right",
            textvariable=self.result_var, state="readonly"), "result")
        self.result_entry.grid(row=0, column=4, sticky="ew", padx=6, pady=12)

        self.to_menu = ctk.CTkOptionMenu(conv, width=130, command=lambda _: self.recalc())
        self.to_menu.grid(row=0, column=5, padx=(6, 12), pady=12)

        self.copy_btn = theme.set_role(
            ctk.CTkButton(conv, width=88, command=self.copy_result), "primary")
        self.copy_btn.grid(row=0, column=6, padx=(0, 12), pady=12)

        self.desc_label = theme.set_role(ctk.CTkLabel(right, text="", anchor="w"), "hint")
        self.desc_label.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 4))

        # upozorneni a chyby; radek je videt, jen kdyz je co rict
        self.message = ctk.CTkLabel(right, text="", anchor="w")
        self.message.grid(row=2, column=0, sticky="ew", padx=4, pady=(0, 6))
        self.message.grid_remove()

        self.table = ttk.Treeview(
            right, columns=("sym", "val", "name"), show="headings",
            style="AE.Treeview", selectmode="browse")
        self.table.column("sym",  width=150, stretch=False, anchor="w")
        self.table.column("val",  width=220, stretch=False, anchor="e")
        self.table.column("name", width=320, stretch=True,  anchor="w")
        self.table.grid(row=3, column=0, sticky="nsew")
        self.table.bind("<<TreeviewSelect>>", self._on_row_click)
        theme.add_scrollbar(self.table)
        self.table.bind("<Double-1>", self._copy_row)

        self.select_category(self.category)
        self.apply_theme()
        self.refresh_lang()

    # ------------------------------------------------------------------
    def refresh_lang(self):
        self.copy_btn.configure(text=i18n.t("btn_copy"))
        self.search_entry.configure(placeholder_text=i18n.t("search_unit_ph"))
        self.table.heading("sym",  text=i18n.t("col_unit"),  anchor="w")
        self.table.heading("val",  text=i18n.t("col_value"), anchor="e")
        self.table.heading("name", text=i18n.t("col_desc"),  anchor="w")
        self._filter()      # nazvy v novem jazyce; zvolene jednotky zustavaji
        for iid, u in zip(self._row_ids, self.category.units):
            self.table.set(iid, "name", i18n.uname(u))
        self.recalc()

    def apply_theme(self):
        theme.zebra(self.table)
        p = theme.palette()
        self.cat_tree.tag_configure("group", font=theme.ui_font(10, "bold"),
                                    foreground=p["text"])
        self.recalc()

    # --- seznam kategorii ------------------------------------------------
    def _fill_cat_tree(self):
        self.cat_tree.delete(*self.cat_tree.get_children())
        for g, (cs, en, cats) in enumerate(GROUPS):
            shown = [c for c in cats if c in self._visible]
            if not shown:
                continue
            gid = self.cat_tree.insert("", "end", iid=f"g{g}", open=True, tags=("group",),
                                       text=en if i18n.get_lang() == "en" else cs)
            for c in shown:
                self.cat_tree.insert(gid, "end", iid=self._cat_iid(c), text=i18n.cname(c))
        self._mark_category()

    @staticmethod
    def _cat_iid(cat) -> str:
        return f"c{CATEGORIES.index(cat)}"

    def _mark_category(self):
        iid = self._cat_iid(self.category)
        if self.cat_tree.exists(iid):
            self.cat_tree.selection_set(iid)
            self.cat_tree.see(iid)

    @staticmethod
    def _cat_matches(cat, needle: str) -> bool:
        return any(needle in search_key(text) for text in
                   [i18n.cname(cat)]
                   + [t for u in cat.units for t in (u.symbol, i18n.uname(u))])

    @staticmethod
    def _exact_unit(cat, typed: str):
        """Symbol presne podle zapisu (mJ/MJ), jinak bez ohledu na velikost."""
        symbols = [u.symbol for u in cat.units]
        if typed in symbols:
            return typed
        needle = search_key(typed)
        return next((s for s in symbols if search_key(s) == needle), None)

    def _on_search(self):
        typed = self.search_entry.get().strip()
        if self._filter():
            self.from_menu.set(self._exact_unit(self.category, typed))
            self.recalc()

    def _filter(self) -> bool:
        """Vyfiltruje seznam; True, kdyz hledany text je symbol jednotky."""
        typed = self.search_entry.get().strip()
        needle = search_key(typed)
        self._visible = [c for c in CATEGORIES
                         if not needle or self._cat_matches(c, needle)]
        exact = [c for c in self._visible if needle and self._exact_unit(c, typed)]
        # presna shoda symbolu ma prednost pred pouhym vyskytem v nazvu
        candidates = exact or self._visible
        if candidates and self.category not in candidates:
            self.select_category(candidates[0])
        self._fill_cat_tree()
        return bool(exact)

    def _on_category_click(self, _event):
        sel = self.cat_tree.selection()
        if not sel:
            return
        if sel[0].startswith("g"):      # nadpis skupiny neni kategorie
            self._mark_category()
            return
        cat = CATEGORIES[int(sel[0][1:])]
        if cat is not self.category:
            self.select_category(cat)

    # --- vypocet ----------------------------------------------------------
    def select_category(self, cat):
        self.category = cat
        symbols = [u.symbol for u in cat.units]
        self.from_menu.configure(values=symbols)
        self.to_menu.configure(values=symbols)
        self.from_menu.set(symbols[0])
        self.to_menu.set(symbols[1])
        self.table.delete(*self.table.get_children())
        self._row_ids = []
        for i, u in enumerate(cat.units):
            tag = "odd" if i % 2 else "even"
            iid = self.table.insert("", "end",
                                    values=(u.symbol, "", i18n.uname(u)),
                                    tags=(tag,))
            self._row_ids.append(iid)
        self.recalc()

    def swap(self):
        a, b = self.from_menu.get(), self.to_menu.get()
        self.from_menu.set(b)
        self.to_menu.set(a)
        self.recalc()

    def _convert_text(self, value: float, to_sym: str) -> str:
        try:
            return fmt(convert(self.category, value, self.from_menu.get(), to_sym))
        except ConversionError:
            return "—"

    def recalc(self):
        val = read_entry(self.entry)
        f_sym, t_sym = self.from_menu.get(), self.to_menu.get()
        error = ""
        if val is None:
            if self.entry.get().strip() not in ("", "-", "+"):
                error = i18n.t("num_invalid")
        else:
            try:
                convert(self.category, val, f_sym, t_sym)
            except ConversionError as e:
                error = i18n.err(e)
                if e.key == "conv_err_below_zero":
                    val = None
                    theme.mark_invalid(self.entry, True)

        self._update_desc()
        if error:
            self._show_message(error, "error")
        else:
            self._show_message(ambiguity_note(self.entry), "notice")
        self.result_var.set("—" if val is None else self._convert_text(val, t_sym))
        for iid, u in zip(self._row_ids, self.category.units):
            self.table.set(iid, "val",
                           "" if val is None else self._convert_text(val, u.symbol))
            if u.symbol == t_sym and self.table.selection() != (iid,):
                self.table.selection_set(iid)

    # --- hlasky a kopirovani ------------------------------------------------
    def _show_message(self, text: str, role: str):
        if text:
            theme.say(self.message, f"  {text}", role)
            self.message.grid()
        else:
            self.message.grid_remove()

    def _on_row_click(self, _event):
        """Vybrany radek je cilova jednotka."""
        sel = self.table.selection()
        if sel:
            sym = self.category.units[self._row_ids.index(sel[0])].symbol
            if sym != self.to_menu.get():
                self.to_menu.set(sym)
                self.recalc()

    def copy_result(self):
        self._copy(self.result_var.get(), self.to_menu.get())

    def _copy_row(self, event):
        iid = self.table.identify_row(event.y)
        if iid:
            self._copy(self.table.set(iid, "val"), self.table.set(iid, "sym"))

    def _copy(self, val: str, sym: str):
        if val and val != "—":
            self.clipboard_clear()
            self.clipboard_append(val)
            self.desc_label.configure(text=f"{i18n.t('copied')} {val} {sym}")
            if self._flash_job:
                self.after_cancel(self._flash_job)
            self._flash_job = self.after(1800, self._update_desc)

    def _update_desc(self):
        if self._flash_job:
            self.after_cancel(self._flash_job)
            self._flash_job = None
        cat = self.category
        f_sym, t_sym = self.from_menu.get(), self.to_menu.get()
        self.desc_label.configure(
            text=f"{f_sym} = {i18n.uname(cat.unit(f_sym))}     →     "
                 f"{t_sym} = {i18n.uname(cat.unit(t_sym))}")
