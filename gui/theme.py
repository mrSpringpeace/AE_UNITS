"""Vzhled aplikace: barvy motivu, pisma a prebarveni widgetu.

Barvy jsou prevzate z programu BEAMER (Apache 2.0), stejne je pouzivaji
OpenAPL, JOINTBUTION a SECTIONER. CustomTkinter umi jen dvojici svetly/tmavy
rezim, motivy jsou tu tri, proto barvy nastavuje primo paint(): projde okno
a kazdemu widgetu da barvy podle typu a role (viz set_role).
"""

import sys
from tkinter import font as tkfont
from tkinter import ttk

import customtkinter as ctk

# shell = horni lista, s0 = pracovni plocha, s1 = hlavicky a panely, s2 = vstupni pole
GREY = {
    "shell": "#c6cad0", "s0": "#e9ebee", "s1": "#d4d7dc", "s2": "#f8f9fa",
    "odd": "#e2e5e9", "border": "#bfc4cb", "border_strong": "#a4abb4",
    "text": "#181d23", "text2": "#3d4650", "muted": "#48525c",
    "accent": "#1b5da6", "accent_bg": "#cddff1", "accent_fg": "#0f4680",
    "on_accent": "#ffffff", "ok_fg": "#14532f", "warn_fg": "#74390a",
    "danger_fg": "#8f1a13", "danger_bg": "#f0d4d0", "danger_border": "#c98e86",
    "attn_fg": "#6e3a00", "attn_bg": "#f2dfc2",
}
LIGHT = {
    "shell": "#e6e9ed", "s0": "#ffffff", "s1": "#f1f3f5", "s2": "#ffffff",
    "odd": "#f8f9fa", "border": "#d2d7dd", "border_strong": "#b4bcc5",
    "text": "#181d23", "text2": "#414b56", "muted": "#59636e",
    "accent": "#1b5da6", "accent_bg": "#dceafa", "accent_fg": "#0f4680",
    "on_accent": "#ffffff", "ok_fg": "#1a683b", "warn_fg": "#8f430c",
    "danger_fg": "#a8241b", "danger_bg": "#fbe3e0", "danger_border": "#d39a92",
    "attn_fg": "#7d4300", "attn_bg": "#fdecd2",
}
DARK = {
    "shell": "#111316", "s0": "#1d2126", "s1": "#171a1e", "s2": "#282d34",
    "odd": "#21262b", "border": "#343a43", "border_strong": "#4a525d",
    "text": "#e2e6eb", "text2": "#b4bcc6", "muted": "#949eaa",
    "accent": "#6aaae8", "accent_bg": "#1c3652", "accent_fg": "#b9d8f7",
    "on_accent": "#0c1a28", "ok_fg": "#7fcf9a", "warn_fg": "#e8b07f",
    "danger_fg": "#f0998c", "danger_bg": "#442420", "danger_border": "#8a5a53",
    "attn_fg": "#edb768", "attn_bg": "#3e301a",
}
_TOKENS = {"grey": GREY, "light": LIGHT, "dark": DARK}
_current = "grey"

# Windows maji Segoe UI a Consolas vzdy; jinde bezne nahrady
_WIN = sys.platform == "win32"
_UI_FAMILY = "Segoe UI" if _WIN else "DejaVu Sans"
_MONO_FAMILY = "Consolas" if _WIN else "DejaVu Sans Mono"


# --- pisma ------------------------------------------------------------------
def _font(family: str, size: int, weight: str | None):
    return (family, size, weight) if weight else (family, size)


def ui_font(size: int = 13, weight: str | None = None):
    """Pismo popisku. CTk widgety beru velikost v px, cisty Tk v bodech."""
    return _font(_UI_FAMILY, size, weight)


def mono_font(size: int = 18, weight: str | None = None):
    """Pismo cisel ve vstupnich polich."""
    return _font(_MONO_FAMILY, size, weight)


# --- motiv ------------------------------------------------------------------
def setup():
    """Vychozi tvary a pismo CTk widgetu; volat pred vytvorenim okna."""
    ctk.set_default_color_theme("blue")
    t = ctk.ThemeManager.theme
    t["CTkFont"]["family"] = _UI_FAMILY
    t["CTkFont"]["size"] = 13
    for name in ("CTkFrame", "CTkButton", "CTkEntry", "CTkOptionMenu",
                 "CTkSegmentedButton"):
        t[name]["corner_radius"] = 4
    t["CTkButton"]["border_width"] = 1
    t["CTkEntry"]["border_width"] = 1
    t["CTkSegmentedButton"]["border_width"] = 1


def set_theme(name: str):
    """Zvoli motiv ('system' = svetly/tmavy podle Windows) a rezim titulku okna."""
    global _current
    if name == "system":
        ctk.set_appearance_mode("system")
        name = "dark" if ctk.get_appearance_mode() == "Dark" else "light"
    _current = name if name in _TOKENS else "grey"
    ctk.set_appearance_mode("dark" if _current == "dark" else "light")


def palette() -> dict:
    return _TOKENS[_current]


# --- widgety ------------------------------------------------------------------
def set_role(widget, role: str):
    """Oznaci widget pro paint(); vraci ho, aby slo volani retezit.

    Tlacitko: primary, danger. Ramec: shell, panel.
    Popisek:  hint, notice, error. Pole: result.
    """
    widget.ae_role = role
    return widget


def _button(p, role):
    if role == "primary":
        return dict(fg_color=p["accent"], hover_color=p["accent_fg"],
                    border_color=p["accent"], text_color=p["on_accent"])
    if role == "danger":
        return dict(fg_color=p["s2"], hover_color=p["danger_bg"],
                    border_color=p["danger_border"], text_color=p["danger_fg"])
    return dict(fg_color=p["s2"], hover_color=p["accent_bg"],
                border_color=p["border_strong"], text_color=p["text"])


def _label(p, role):
    if role == "notice":
        return dict(text_color=p["attn_fg"], fg_color=p["attn_bg"])
    if role == "error":
        return dict(text_color=p["danger_fg"], fg_color="transparent")
    return dict(text_color=p["muted"] if role == "hint" else p["text"],
                fg_color="transparent")


def _entry(p, role):
    return dict(fg_color=p["s0"] if role == "result" else p["s2"],
                border_color=p["border_strong"], text_color=p["text"])


def _segmented(p):
    return dict(fg_color=p["border"], unselected_color=p["s2"],
                unselected_hover_color=p["s1"], selected_color=p["accent_bg"],
                selected_hover_color=p["accent_bg"])


def _paint_one(w):
    p, role = palette(), getattr(w, "ae_role", None)
    if isinstance(w, (ctk.CTk, ctk.CTkToplevel)):
        w.configure(fg_color=p["s0"])
    elif isinstance(w, ctk.CTkTabview):
        w.configure(fg_color=p["s0"], border_color=p["border"], border_width=1,
                    text_color=p["text"], text_color_disabled=p["muted"],
                    **{f"segmented_button_{k}": v for k, v in _segmented(p).items()})
    elif isinstance(w, ctk.CTkSegmentedButton):
        w.configure(text_color=p["text"], text_color_disabled=p["muted"],
                    **_segmented(p))
    elif isinstance(w, ctk.CTkOptionMenu):
        w.configure(fg_color=p["s2"], button_color=p["s2"],
                    button_hover_color=p["accent_bg"], text_color=p["text"],
                    text_color_disabled=p["muted"], dropdown_fg_color=p["s2"],
                    dropdown_hover_color=p["accent_bg"],
                    dropdown_text_color=p["text"])
    elif isinstance(w, ctk.CTkButton):
        w.configure(**_button(p, role))
    elif isinstance(w, ctk.CTkEntry):
        w.configure(placeholder_text_color=p["muted"], **_entry(p, role))
    elif isinstance(w, ctk.CTkLabel):
        w.configure(**_label(p, role))
    elif isinstance(w, ctk.CTkScrollbar):
        w.configure(button_color=p["border_strong"], button_hover_color=p["muted"])
    elif isinstance(w, ctk.CTkFrame) and role:
        w.configure(fg_color=p["shell" if role == "shell" else "s1"],
                    border_color=p["border"], border_width=1)


def paint(widget):
    """Prebarvi widget a vse v nem podle aktualniho motivu (rodic pred detmi)."""
    _paint_one(widget)
    # slozene widgety si vnitrek barvi samy
    if isinstance(widget, (ctk.CTkSegmentedButton, ctk.CTkOptionMenu, ctk.CTkButton,
                           ctk.CTkEntry, ctk.CTkLabel, ctk.CTkScrollbar)):
        return
    for child in widget.winfo_children():
        paint(child)


def say(label, text: str, role: str = "hint"):
    """Vypise text do popisku a da mu barvu role (hint, notice, error)."""
    set_role(label, role)
    label.configure(text=text, **_label(palette(), role))


def mark_invalid(entry, invalid: bool):
    """Cervene pole pro vstup, ktery nejde pouzit."""
    p = palette()
    style = _entry(p, getattr(entry, "ae_role", None))
    if invalid:
        style.update(fg_color=p["danger_bg"], border_color=p["danger_fg"])
    entry.configure(**style)


# --- ttk tabulky ----------------------------------------------------------------
def apply_treeview_style(root):
    """Nastavi/aktualizuje styl tabulek a seznamu kategorii."""
    p = palette()
    row = tkfont.Font(root, font=ui_font(10)).metrics("linespace")
    style = ttk.Style(root)
    style.theme_use("clam")
    for name, pad, bg in (("AE.Treeview", 8, p["s0"]), ("AE.Nav.Treeview", 5, p["s0"])):
        style.configure(name, background=bg, fieldbackground=bg, foreground=p["text"],
                        bordercolor=p["border"], lightcolor=bg, darkcolor=bg,
                        borderwidth=1, rowheight=row + pad, font=ui_font(10))
        style.map(name, background=[("selected", p["accent_bg"])],
                  foreground=[("selected", p["accent_fg"])])
    style.configure("AE.Treeview.Heading", background=p["s1"], foreground=p["text2"],
                    bordercolor=p["border"], lightcolor=p["s1"], darkcolor=p["s1"],
                    relief="flat", padding=(4, 4), font=ui_font(10))
    style.map("AE.Treeview.Heading", background=[("active", p["s1"])])
    style.configure("AE.Nav.Treeview", indent=14)


def add_scrollbar(tree):
    """Svisly posuvnik pres pravy okraj tabulky; schova se, kdyz se vse vejde."""
    bar = ctk.CTkScrollbar(tree.master, command=tree.yview, width=14)

    def update(first, last):
        bar.set(first, last)
        if float(first) <= 0.0 and float(last) >= 1.0:
            bar.place_forget()
        else:
            # pod hlavickou; CTk nedovoli zadat vysku v pixelech
            bar.place(in_=tree, relx=1.0, x=-2, rely=0.07, relheight=0.92,
                      anchor="ne")

    tree.configure(yscrollcommand=update)


def zebra(tree):
    """Aktualizuje zebrovani radku Treeview podle aktualniho motivu."""
    p = palette()
    tree.tag_configure("even", background=p["s0"])
    tree.tag_configure("odd", background=p["odd"])
