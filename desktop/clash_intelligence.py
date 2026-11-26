#!/usr/bin/env python3
"""Clash Intelligence — application Windows (Tkinter) au style Clash Royale.

Identité : The Golden Beast. v2.1.12
Partage le même cœur métier que le CLI, la web app et l'APK Android.
"""

from __future__ import annotations

import base64
import json
import queue
import sys
import threading
import webbrowser
from dataclasses import replace
from pathlib import Path
from typing import Any

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, font

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def icons_dir() -> Path:
    """Dossier des icônes officielles (aussi disponible dans l'EXE PyInstaller)."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", str(ROOT))) / "assets" / "cards"
    return ROOT / "mobile" / "www" / "assets" / "cards"


def social_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", str(ROOT))) / "assets" / "social"
    return ROOT / "mobile" / "www" / "assets" / "social"

from src.analysis import analyze_battles, analyze_deck
from src.api.client import ClashRoyaleClient
from src.api.exceptions import ClashRoyaleError
from src.api.mock_client import ClashRoyaleMockClient
from src.builder import DeckGenerator, KB
from src.config import settings
from src.models.french_names import FRENCH_NAMES
from src.models.schemas import PlayerProfile, parse_battlelog, parse_catalog

try:
    import requests
except ImportError:
    requests = None

# ---------------------------------------------------------------- thème
BG = "#eaf6ff"
BG2 = "#d6edff"
PANEL = "#ffffff"
PANEL2 = "#f2f9ff"
GOLD = "#d99a09"
GOLD2 = "#9c6600"
PURPLE = "#4f6ef7"
GREEN = "#12924a"
RED = "#e23b4e"
PINK = "#e83e8c"
TEXT = "#102a43"
MUTED = "#5c7a99"
LINE = "#e0b44a"
VERSION = "2.1.12"


def script_font() -> str:
    try:
        families = set(tk.font.families())
        for candidate in ("Great Vibes", "Brush Script MT", "Segoe Script", "Algerian", "Old English Text MT"):
            if candidate in families:
                return candidate
    except Exception:
        pass
    return "Georgia"


class ScrollFrame(tk.Frame):
    """Frame avec défilement vertical et molette."""

    def __init__(self, parent: tk.Widget, **kwargs: Any) -> None:
        super().__init__(parent, bg=BG, **kwargs)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.bar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=BG)
        self.inner.bind("<Configure>", lambda _: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.bar.pack(side="right", fill="y")
        self.canvas.bind_all("<MouseWheel>", self._wheel)

    def _wheel(self, event: tk.Event) -> None:
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("The Golden Beast — Clash Royale API")
        self.geometry("1120x760")
        self.minsize(940, 640)
        self.configure(bg=BG)
        self.script = script_font()
        self.pages: dict[str, tk.Frame] = {}
        self.q: queue.Queue = queue.Queue()
        self.mode = tk.StringVar(value="demo")
        self.server_url = tk.StringVar(value="http://127.0.0.1:5001")
        self.token = tk.StringVar(value=settings.api_token if settings.has_token else "")
        self.nick = tk.StringVar(value="")
        self.messages: list[dict] = []
        self.last_id = 0
        self.icon_images: dict[str, tk.PhotoImage] = {}
        self.pick_mode = tk.StringVar(value="lock")
        self.pick_filter = tk.StringVar(value="all")
        self.pick_type = tk.StringVar(value="all")
        self.locked: set[str] = set()
        self.excluded: set[str] = set()
        self._build_style()
        self._build_shell()
        self._build_pages()
        self.show("home")
        self.after(120, self._drain)

    # ----------------------------------------------------------- style
    def _build_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TEntry", fieldbackground=PANEL2, foreground=TEXT, insertcolor=TEXT,
                        bordercolor=LINE, padding=6)
        style.configure("TCombobox", fieldbackground=PANEL2, background=PANEL2, foreground=TEXT, padding=5)
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT,
                        rowheight=26, borderwidth=0)
        style.configure("Treeview.Heading", background=PANEL2, foreground=GOLD, font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", PURPLE)])

    def _build_shell(self) -> None:
        header = tk.Frame(self, bg="#ffffff", height=76)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        tk.Label(header, text="♛", font=("Segoe UI Symbol", 30), fg=GOLD, bg="#ffffff").pack(side="left", padx=(18, 6))
        box = tk.Frame(header, bg="#ffffff")
        box.pack(side="left")
        tk.Label(box, text="The Golden Beast", font=(self.script, 24), fg=GOLD2, bg="#ffffff").pack(anchor="w")
        tk.Label(box, text="C L A S H   R O Y A L E   A P I", font=("Segoe UI", 8, "bold"),
                 fg=MUTED, bg="#ffffff").pack(anchor="w")
        right = tk.Frame(header, bg="#ffffff")
        right.pack(side="right", padx=18)
        self.net_label = tk.Label(right, text="● En ligne", font=("Segoe UI", 10, "bold"), fg=GREEN, bg="#ffffff")
        self.net_label.pack(side="left", padx=10)
        tk.Label(right, text=f"v{VERSION}", font=("Segoe UI", 10, "bold"), fg=GOLD,
                 bg=PANEL2, relief="ridge", padx=8, pady=3).pack(side="left")

        nav = tk.Frame(self, bg="#ffffff", height=52)
        nav.pack(fill="x", side="top")
        nav.pack_propagate(False)
        self.nav_buttons: dict[str, tk.Label] = {}
        for key, label in (("home", "🏠  Accueil"), ("analyze", "🔍  Analyse"), ("decks", "🧠  Decks"),
                           ("online", "👥  En ligne"), ("about", "⭐  À propos")):
            lbl = tk.Label(nav, text=label, font=("Segoe UI", 11, "bold"), fg=MUTED, bg="#ffffff",
                           padx=20, pady=12, cursor="hand2")
            lbl.pack(side="left")
            lbl.bind("<Button-1>", lambda _e, k=key: self.show(k))
            self.nav_buttons[key] = lbl

        self.status = tk.Label(self, text="Prêt.", font=("Segoe UI", 9), fg=MUTED, bg=BG, anchor="w")
        self.status.pack(fill="x", side="bottom")

        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True)

        self.banner_slot = tk.Frame(self, bg=BG)
        self.banner_slot.pack(fill="x", side="top", before=self.container)
        self.maint_label = tk.Label(self.banner_slot, text="", font=("Segoe UI", 10, "bold"),
                                    fg=GOLD2, bg="#fff3cd", anchor="w", padx=14, pady=6)

    def _build_pages(self) -> None:
        self.pages["home"] = self._page_home()
        self.pages["analyze"] = self._page_analyze()
        self.pages["decks"] = self._page_decks()
        self.pages["online"] = self._page_online()
        self.pages["about"] = self._page_about()
        for page in self.pages.values():
            page.place(in_=self.container, x=0, y=0, relwidth=1, relheight=1)

    def show(self, name: str) -> None:
        page = self.pages.get(name)
        if not page:
            return
        page.lift()
        for key, lbl in self.nav_buttons.items():
            lbl.configure(fg=GOLD2 if key == name else MUTED, bg=PANEL2 if key == name else "#ffffff")
        if name == "online":
            self._poll()

    def set_status(self, text: str) -> None:
        self.status.configure(text=text)

    # ------------------------------------------------------------ outils
    def panel(self, parent: tk.Widget, title: str = "") -> tk.Frame:
        f = tk.Frame(parent, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
        if title:
            tk.Label(f, text=title, font=("Segoe UI", 10, "bold"), fg=GOLD, bg=PANEL).pack(anchor="w", pady=(10, 4), padx=14)
        return f

    def button(self, parent: tk.Widget, text: str, command, primary: bool = True) -> tk.Button:
        return tk.Button(parent, text=text, command=command, font=("Segoe UI", 10, "bold"),
                         bg=GOLD if primary else PANEL2, fg="#2b1a00" if primary else GOLD2,
                         activebackground=GOLD2, activeforeground="#2b1a00",
                         relief="flat", cursor="hand2", padx=14, pady=8,
                         highlightbackground=LINE if not primary else GOLD)

    def _page_home(self) -> tk.Frame:
        page = tk.Frame(self.container, bg=BG)
        sf = ScrollFrame(page)
        sf.pack(fill="both", expand=True)
        p = sf.inner

        hero = tk.Canvas(p, width=1040, height=210, bg=BG2, highlightthickness=0)
        hero.pack(fill="x", padx=24, pady=20)
        self._gradient(hero, 1040, 210, "#cfe6ff", "#ffffff")
        hero.create_text(40, 34, text="TABLEAU DE BORD", font=("Segoe UI", 9, "bold"), fill=GOLD, anchor="w")
        hero.create_text(40, 78, text="Bienvenue, Commander", font=("Segoe UI", 27, "bold"), fill=TEXT, anchor="w")
        hero.create_text(40, 112, text="Votre analyseur de compte et générateur de decks,\npropulsé par un moteur de règles intelligent.",
                         font=("Segoe UI", 11), fill=MUTED, anchor="nw")
        hero.create_text(1000, 60, text="♛", font=("Segoe UI Symbol", 120), fill="#f0d488", anchor="ne")
        hero.create_window(42, 165, anchor="w", window=self.button(hero, "Analyser mon compte", lambda: self.show("analyze")))
        hero.create_window(240, 165, anchor="w", window=self.button(hero, "Générer un deck", lambda: self.show("decks"), False))

        stats = tk.Frame(p, bg=BG)
        stats.pack(fill="x", padx=24)
        self.stat_values: dict[str, tk.Label] = {}
        for i, (key, icon, label) in enumerate((("trophies", "🏆", "Trophées"), ("winrate", "⚔️", "Winrate"), ("cards", "🃏", "Cartes"))):
            card = tk.Frame(stats, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
            card.grid(row=0, column=i, sticky="ew", padx=(0, 12) if i < 2 else 0)
            stats.columnconfigure(i, weight=1)
            tk.Label(card, text=icon, font=("Segoe UI", 22), bg=PANEL).pack(pady=(14, 0))
            val = tk.Label(card, text="—", font=("Segoe UI", 22, "bold"), fg=GOLD2, bg=PANEL)
            val.pack()
            tk.Label(card, text=label, font=("Segoe UI", 9), fg=MUTED, bg=PANEL).pack(pady=(0, 14))
            self.stat_values[key] = val

        meta = self.panel(p, "🔥  META DU MOMENT")
        meta.pack(fill="x", padx=24, pady=18)
        self.meta_box = tk.Frame(meta, bg=PANEL)
        self.meta_box.pack(fill="x", padx=10, pady=8)
        self.refresh_home()
        return page

    def _gradient(self, canvas: tk.Canvas, w: int, h: int, c1: str, c2: str) -> None:
        def rgb(c):
            return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        a, b = rgb(c1), rgb(c2)
        for i in range(h):
            t = i / max(1, h - 1)
            color = "#%02x%02x%02x" % tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))
            canvas.create_line(0, i, w, i, fill=color)

    def refresh_home(self) -> None:
        profile = PlayerProfile.from_dict(__import__("src.api.sample_data", fromlist=["x"]).player())
        report = analyze_battles(parse_battlelog(__import__("src.api.sample_data", fromlist=["x"]).battlelog()))
        self.stat_values["trophies"].configure(text=f"{profile.trophies:,}".replace(",", " "))
        self.stat_values["winrate"].configure(text=f"{report.winrate:.0f}%")
        self.stat_values["cards"].configure(text=str(len(profile.cards)))
        for child in list(self.meta_box.winfo_children()):
            child.destroy()
        for i, m in enumerate(report.problematic_matchups[:3], 1):
            row = tk.Frame(self.meta_box, bg=PANEL2)
            row.pack(fill="x", pady=3, padx=4)
            tk.Label(row, text=str(i), font=("Segoe UI", 10, "bold"), fg="#2b1a00", bg=GOLD,
                     width=3).pack(side="left", padx=8, pady=6)
            tk.Label(row, text=f"{m['name']}  —  {m['losses']} défaite(s)  ·  réponses : {', '.join(m['counterSuggestions'])}",
                     font=("Segoe UI", 10), fg=TEXT, bg=PANEL2).pack(side="left", pady=6)

    # ----------------------------------------------------------- analyse
    def _page_analyze(self) -> tk.Frame:
        page = tk.Frame(self.container, bg=BG)
        head = tk.Frame(page, bg=BG)
        head.pack(fill="x", padx=24, pady=(18, 6))
        tk.Label(head, text="Audit du compte", font=("Segoe UI", 22, "bold"), fg=GOLD2, bg=BG).pack(anchor="w")
        tk.Label(head, text="Analyse structurée de votre deck et de vos combats.", font=("Segoe UI", 10), fg=MUTED, bg=BG).pack(anchor="w")

        form = self.panel(page)
        form.pack(fill="x", padx=24)
        row = tk.Frame(form, bg=PANEL)
        row.pack(fill="x", padx=14, pady=12)
        tk.Label(row, text="Tag joueur", font=("Segoe UI", 10, "bold"), fg=MUTED, bg=PANEL).pack(side="left")
        self.tag_entry = ttk.Entry(row, width=24)
        self.tag_entry.insert(0, "#QGRJ0CY")
        self.tag_entry.pack(side="left", padx=10)
        ttk.Radiobutton(row, text="Mode démo", variable=self.mode, value="demo").pack(side="left", padx=8)
        ttk.Radiobutton(row, text="En ligne", variable=self.mode, value="live").pack(side="left", padx=8)
        self.button(row, "Analyser", self.run_analysis).pack(side="left", padx=12)

        self.analysis_scroll = ScrollFrame(page)
        self.analysis_scroll.pack(fill="both", expand=True, padx=24, pady=14)
        return page

    def run_analysis(self) -> None:
        tag = "".join(ch for ch in self.tag_entry.get().strip().upper() if not ch.isspace())
        if not tag.startswith("#"):
            tag = "#" + tag
        self.tag_entry.delete(0, "end")
        self.tag_entry.insert(0, tag)
        mode = self.mode.get()
        self.set_status("Analyse en cours…")
        threading.Thread(target=self._analysis_worker, args=(tag, mode), daemon=True).start()

    def _analysis_worker(self, tag: str, mode: str) -> None:
        try:
            if mode == "live":
                cfg = replace(settings, api_token=self.token.get() or settings.api_token)
                if not cfg.api_token:
                    raise ClashRoyaleError("Token API manquant — renseignez-le dans l'onglet À propos.")
                with ClashRoyaleClient(cfg) as client:
                    raw_player = client.get_player(tag)
                    raw_cards = client.get_cards()
                    raw_battles = client.get_battlelog(tag)
            else:
                from src.api import sample_data
                raw_player, raw_cards, raw_battles = sample_data.player(), sample_data.catalog(), sample_data.battlelog()
            profile = PlayerProfile.from_dict(raw_player)
            catalog = parse_catalog(raw_cards)
            kb = KB.with_catalog(catalog)
            deck = analyze_deck(profile.current_deck, profile, kb=kb)
            parsed_battles = parse_battlelog(raw_battles)
            battles = analyze_battles(parsed_battles, kb=kb)
            self.q.put(("analysis", (profile, deck, battles, parsed_battles)))
        except Exception as exc:
            self.q.put(("error", str(exc)))

    def _render_analysis(self, data: tuple) -> None:
        profile, deck, battles, raw_battles = data
        p = self.analysis_scroll.inner
        for child in list(p.winfo_children()):
            child.destroy()

        top = self.panel(p)
        top.pack(fill="x", pady=(0, 10))
        gauge = tk.Canvas(top, width=150, height=150, bg=PANEL, highlightthickness=0)
        gauge.pack(side="left", padx=16, pady=12)
        self._gauge(gauge, deck.score)
        info = tk.Frame(top, bg=PANEL)
        info.pack(side="left", fill="x", expand=True, pady=14)
        tk.Label(info, text=f"{profile.name}  ·  {profile.tag}", font=("Segoe UI", 18, "bold"), fg=TEXT, bg=PANEL).pack(anchor="w")
        tk.Label(info, text=f"{profile.arena}  ·  {profile.trophies:,} trophées  ·  Roi niveau {profile.king_tower_level}",
                 font=("Segoe UI", 11), fg=MUTED, bg=PANEL).pack(anchor="w", pady=4)
        tk.Label(info, text=f"Coût moyen : {deck.avg_elixir:.2f} élixir  ·  Synergies : {len(deck.synergy_pairs)}  ·  Grade {deck.grade}",
                 font=("Segoe UI", 11, "bold"), fg=GOLD2, bg=PANEL).pack(anchor="w", pady=4)
        tk.Label(info, text=f"Attaque / Défense : {deck.attack} / {deck.defense} ({deck.balance})  ·  {deck.cycle}",
                 font=("Segoe UI", 10), fg=MUTED, bg=PANEL).pack(anchor="w", pady=2)

        for title, items, color in (("FORCES", deck.strengths, GREEN), ("FAIBLESSES", deck.weaknesses, RED),
                                    ("RECOMMANDATIONS IA", deck.recommendations, GOLD)):
            box = self.panel(p, title)
            box.pack(fill="x", pady=5)
            for text in items[:6]:
                tk.Label(box, text="•  " + text, font=("Segoe UI", 10), fg=color, bg=PANEL,
                         wraplength=980, justify="left").pack(anchor="w", padx=14, pady=2)

        box = self.panel(p, "HISTORIQUE DES COMBATS")
        box.pack(fill="x", pady=5)
        tk.Label(box, text=f"{battles.total} matchs  ·  {battles.wins} V / {battles.losses} D  ·  Winrate {battles.winrate:.1f}%  ·  Couronnes {battles.avg_crowns_for:.2f}/{battles.avg_crowns_against:.2f}",
                 font=("Segoe UI", 11, "bold"), fg=TEXT, bg=PANEL).pack(anchor="w", padx=14, pady=6)
        for text in battles.recommendations[:4]:
            tk.Label(box, text="•  " + text, font=("Segoe UI", 10), fg=GOLD2, bg=PANEL,
                     wraplength=980, justify="left").pack(anchor="w", padx=14, pady=2)

        history = self.panel(p, "DERNIERS COMBATS")
        history.pack(fill="x", pady=5)
        for battle in raw_battles[:25]:
            result = {"win": "Victoire", "loss": "Défaite"}.get(battle.result, "Nul")
            color = GREEN if battle.result == "win" else RED if battle.result == "loss" else MUTED
            tk.Label(history, text=f"{result}   {battle.crowns} - {battle.opponent_crowns}   "
                     f"({battle.mode})", font=("Segoe UI", 10), fg=color, bg=PANEL).pack(anchor="w", padx=14, pady=1)
        if not raw_battles:
            tk.Label(history, text="Aucun combat disponible.", font=("Segoe UI", 10), fg=MUTED, bg=PANEL).pack(anchor="w", padx=14, pady=4)
        self.set_status("Analyse terminée.")

    def _gauge(self, canvas: tk.Canvas, score: int) -> None:
        canvas.create_arc(15, 15, 135, 135, start=0, extent=360, style="arc", width=12, outline="#dbe8f5")
        canvas.create_arc(15, 15, 135, 135, start=90, extent=-360 * score / 100, style="arc", width=12, outline=GOLD)
        canvas.create_text(75, 66, text=str(score), font=("Segoe UI", 30, "bold"), fill=GOLD2)
        canvas.create_text(75, 100, text="/ 100", font=("Segoe UI", 10), fill=MUTED)

    # ------------------------------------------------------------- decks
    def _page_decks(self) -> tk.Frame:
        page = tk.Frame(self.container, bg=BG)
        head = tk.Frame(page, bg=BG)
        head.pack(fill="x", padx=24, pady=(18, 6))
        tk.Label(head, text="Générateur intelligent", font=("Segoe UI", 22, "bold"), fg=GOLD2, bg=BG).pack(anchor="w")
        tk.Label(head, text="Des decks adaptés à votre collection et à la méta.", font=("Segoe UI", 10), fg=MUTED, bg=BG).pack(anchor="w")
        form = self.panel(page)
        form.pack(fill="x", padx=24)
        row = tk.Frame(form, bg=PANEL)
        row.pack(fill="x", padx=14, pady=12)
        tk.Label(row, text="Verrouiller", font=("Segoe UI", 9, "bold"), fg=MUTED, bg=PANEL).pack(side="left")
        self.lock_entry = ttk.Entry(row, width=18)
        self.lock_entry.pack(side="left", padx=6)
        tk.Label(row, text="Exclure", font=("Segoe UI", 9, "bold"), fg=MUTED, bg=PANEL).pack(side="left", padx=(12, 0))
        self.exclude_entry = ttk.Entry(row, width=16)
        self.exclude_entry.pack(side="left", padx=6)
        tk.Label(row, text="Stratégie", font=("Segoe UI", 9, "bold"), fg=MUTED, bg=PANEL).pack(side="left", padx=(12, 0))
        self.strategy = ttk.Combobox(row, width=16, values=["", "cycle", "beatdown", "control", "siege", "bridge_spam", "miner_chip"])
        self.strategy.current(0)
        self.strategy.pack(side="left", padx=6)
        self.button(row, "Générer 3 decks", self.run_decks).pack(side="left", padx=12)

        picker_wrap = tk.Frame(form, bg=PANEL)
        picker_wrap.pack(fill="x", padx=14, pady=(4, 12))
        tk.Label(picker_wrap, text="SÉLECTION DES CARTES (icônes officielles)",
                 font=("Segoe UI", 10, "bold"), fg=GOLD2, bg=PANEL).pack(anchor="w")
        modes = tk.Frame(picker_wrap, bg=PANEL)
        modes.pack(anchor="w", pady=4)
        tk.Radiobutton(modes, text="Verrouiller", variable=self.pick_mode, value="lock",
                       font=("Segoe UI", 9), fg=TEXT, bg=PANEL, selectcolor="#ffffff",
                       activebackground=PANEL).pack(side="left")
        tk.Radiobutton(modes, text="Exclure", variable=self.pick_mode, value="exclude",
                       font=("Segoe UI", 9), fg=TEXT, bg=PANEL, selectcolor="#ffffff",
                       activebackground=PANEL).pack(side="left", padx=12)
        tk.Label(modes, text="Afficher :", font=("Segoe UI", 9), fg=MUTED, bg=PANEL).pack(side="left", padx=(18, 4))
        for label, value in (("Toutes", "all"), ("Évolutions", "evo"), ("Héros", "hero")):
            tk.Radiobutton(modes, text=label, variable=self.pick_filter, value=value,
                           command=self._render_picker, font=("Segoe UI", 9), fg=TEXT, bg=PANEL,
                           selectcolor="#ffffff", activebackground=PANEL).pack(side="left", padx=4)
        tk.Label(modes, text="Type :", font=("Segoe UI", 9), fg=MUTED, bg=PANEL).pack(side="left", padx=(18, 4))
        for label, value in (("Toutes", "all"), ("Troupes", "troop"), ("Sorts", "spell"), ("Bâtiments", "building")):
            tk.Radiobutton(modes, text=label, variable=self.pick_type, value=value,
                           command=self._render_picker, font=("Segoe UI", 9), fg=TEXT, bg=PANEL,
                           selectcolor="#ffffff", activebackground=PANEL).pack(side="left", padx=3)
        tk.Label(modes, text="Trier :", font=("Segoe UI", 9), fg=MUTED, bg=PANEL).pack(side="left", padx=(18, 4))
        self.sort_combo = ttk.Combobox(
            modes, width=20, state="readonly",
            values=("Nom (A-Z)", "Élixir croissant", "Élixir décroissant", "Niveau (plus haut)", "Rareté"),
        )
        self.sort_combo.current(0)
        self.sort_combo.bind("<<ComboboxSelected>>", lambda _e: self._render_picker())
        self.sort_combo.pack(side="left", padx=4)
        self.picker_scroll = ScrollFrame(picker_wrap, height=210)
        self.picker_scroll.pack(fill="x")
        self._render_picker()

        self.decks_scroll = ScrollFrame(page)
        self.decks_scroll.pack(fill="both", expand=True, padx=24, pady=14)
        return page

    # -------------------------------------------------- sélecteur d'icônes
    def _icon(self, path: Path, ident: str) -> tk.PhotoImage | None:
        if ident not in self.icon_images:
            try:
                original = tk.PhotoImage(file=str(path))
                self.icon_images[ident + "_orig"] = original
                self.icon_images[ident] = original.subsample(5, 5)
            except Exception:
                return None
        return self.icon_images.get(ident)

    def _render_picker(self) -> None:
        parent = self.picker_scroll.inner
        for child in list(parent.winfo_children()):
            child.destroy()
        directory = icons_dir()
        if not directory.exists():
            return
        from src.api import sample_data
        from src.models.schemas import PlayerProfile, parse_catalog

        profile = PlayerProfile.from_dict(sample_data.player())
        levels = {c.key: c.level for c in profile.cards}
        catalog = parse_catalog(sample_data.catalog())

        def meta_for(base: str) -> dict:
            return {
                "elixir": KB.elixir(base),
                "level": levels.get(base, 0),
                "rarity": catalog.get(base, {}).get("rarity", ""),
                "type": "spell" if KB.is_spell(base) else "building" if KB.is_building(base) else "troop",
                "label": FRENCH_NAMES.get(base) or base.replace("_", " ").title(),
            }

        entries: list[tuple[str, str, str, Path, dict]] = []
        for path in directory.glob("*.png"):
            stem = path.stem
            if stem.endswith("_evo"):
                base, kind = stem[:-4], "EVO"
            elif stem.endswith("_hero"):
                base, kind = stem[:-5], "HERO"
            else:
                base, kind = stem, ""
            token = base if not kind else f"{base}_{kind.lower()}"
            filtre = self.pick_filter.get()
            if filtre == "evo" and kind != "EVO":
                continue
            if filtre == "hero" and kind != "HERO":
                continue
            meta = meta_for(base)
            if self.pick_type.get() != "all" and meta["type"] != self.pick_type.get():
                continue
            entries.append((base, token, kind, path, meta))

        rarity_order = {"common": 0, "rare": 1, "epic": 2, "legendary": 3, "champion": 4}
        sort_index = self.sort_combo.current()
        if sort_index == 1:
            entries.sort(key=lambda e: (e[4]["elixir"], e[4]["label"]))
        elif sort_index == 2:
            entries.sort(key=lambda e: (-e[4]["elixir"], e[4]["label"]))
        elif sort_index == 3:
            entries.sort(key=lambda e: (-e[4]["level"], e[4]["label"]))
        elif sort_index == 4:
            entries.sort(key=lambda e: (rarity_order.get(e[4]["rarity"], 9), e[4]["label"]))
        else:
            entries.sort(key=lambda e: e[4]["label"])
        for i, (_base, token, kind, path, meta) in enumerate(entries):
            image = self._icon(path, token)
            bg = GOLD if token in self.locked else RED if token in self.excluded else "#ffffff"
            tk.Button(
                parent, image=image,
                text=f"{meta['label'][:16]}\n{meta['elixir']} el · n{meta['level']}",
                compound="top", font=("Segoe UI", 7), bg=bg,
                fg="#2b1a00" if bg != "#ffffff" else TEXT,
                relief="flat", cursor="hand2", wraplength=70,
                command=lambda t=token: self._toggle_pick(t),
            ).grid(row=i // 8, column=i % 8, padx=3, pady=3)

    def _toggle_pick(self, token: str) -> None:
        if self.pick_mode.get() == "lock":
            self.excluded.discard(token)
            if token in self.locked:
                self.locked.discard(token)
            else:
                self.locked.add(token)
        else:
            self.locked.discard(token)
            if token in self.excluded:
                self.excluded.discard(token)
            else:
                self.excluded.add(token)
        self.lock_entry.delete(0, "end")
        self.lock_entry.insert(0, ", ".join(sorted(self.locked)))
        self.exclude_entry.delete(0, "end")
        self.exclude_entry.insert(0, ", ".join(sorted(self.excluded)))
        self._render_picker()

    def run_decks(self) -> None:
        self.set_status("Génération des decks…")
        threading.Thread(target=self._decks_worker, daemon=True).start()

    def _decks_worker(self) -> None:
        try:
            from src.api import sample_data
            profile = PlayerProfile.from_dict(sample_data.player())
            catalog = parse_catalog(sample_data.catalog())
            generator = DeckGenerator(profile.cards, catalog, kb=KB.with_catalog(catalog))
            decks = generator.generate(
                locked=sorted(self.locked | {x.strip() for x in self.lock_entry.get().split(",") if x.strip()}),
                excluded=sorted(self.excluded | {x.strip() for x in self.exclude_entry.get().split(",") if x.strip()}),
                strategy=self.strategy.get() or None,
                count=3,
            )
            self.q.put(("decks", decks))
        except Exception as exc:
            self.q.put(("error", str(exc)))

    def _render_decks(self, decks: list) -> None:
        p = self.decks_scroll.inner
        for child in list(p.winfo_children()):
            child.destroy()
        for i, deck in enumerate(decks, 1):
            card = self.panel(p)
            card.pack(fill="x", pady=8)
            head = tk.Frame(card, bg=PANEL)
            head.pack(fill="x", padx=14, pady=(10, 4))
            tk.Label(head, text=f"#{i}  {deck.name}", font=("Segoe UI", 15, "bold"), fg=GOLD2, bg=PANEL).pack(side="left")
            tk.Label(head, text=f"{deck.score}/100  ·  {deck.avg_elixir:.2f} élixir",
                     font=("Segoe UI", 11, "bold"), fg=GREEN, bg=PANEL).pack(side="right")
            grid = tk.Frame(card, bg=PANEL)
            grid.pack(fill="x", padx=14, pady=8)
            for j, c in enumerate(sorted(deck.cards, key=lambda c: KB.elixir(c.key))):
                tile = tk.Frame(grid, bg="#dceaff", highlightbackground=LINE, highlightthickness=1)
                tile.grid(row=j // 4, column=j % 4, sticky="ew", padx=3, pady=3)
                grid.columnconfigure(j % 4, weight=1)
                variant = "_hero" if f"{c.key}_hero" in self.locked else (
                    "_evo" if (c.is_evolved or f"{c.key}_evo" in self.locked) else ""
                )
                image = self._icon(icons_dir() / f"{c.key}{variant}.png", c.key + variant)
                if image:
                    tk.Label(tile, image=image, bg="#dceaff").pack()
                tk.Label(tile, text=c.name, font=("Segoe UI", 9, "bold"), fg=TEXT, bg="#dceaff",
                         wraplength=110).pack(pady=(8, 2))
                tk.Label(tile, text=f"{KB.elixir(c.key)} el · niv {c.level}" + ("  [évo]" if c.is_evolved else ""),
                         font=("Segoe UI", 8), fg=GOLD, bg="#dceaff").pack(pady=(0, 8))
            tk.Label(card, text="PLAN DE JEU", font=("Segoe UI", 9, "bold"), fg=GOLD, bg=PANEL).pack(anchor="w", padx=14)
            tk.Label(card, text=deck.plan, font=("Segoe UI", 10), fg=TEXT, bg=PANEL,
                     wraplength=1000, justify="left").pack(anchor="w", padx=14, pady=4)
            for label, items, color in (("SYNERGIES", deck.synergies, GREEN), ("FAIBLESSES", deck.weaknesses, RED)):
                tk.Label(card, text=label, font=("Segoe UI", 9, "bold"), fg=GOLD, bg=PANEL).pack(anchor="w", padx=14, pady=(6, 0))
                for item in items[:4]:
                    tk.Label(card, text="•  " + item, font=("Segoe UI", 9), fg=color, bg=PANEL,
                             wraplength=1000, justify="left").pack(anchor="w", padx=20)
        self.set_status(f"{len(decks)} decks générés.")

    # ----------------------------------------------------------- online
    def _page_online(self) -> tk.Frame:
        page = tk.Frame(self.container, bg=BG)
        head = tk.Frame(page, bg=BG)
        head.pack(fill="x", padx=24, pady=(18, 6))
        tk.Label(head, text="Communauté", font=("Segoe UI", 22, "bold"), fg=GOLD2, bg=BG).pack(anchor="w")
        tk.Label(head, text="Membres connectés et messagerie en direct.", font=("Segoe UI", 10), fg=MUTED, bg=BG).pack(anchor="w")
        form = self.panel(page)
        form.pack(fill="x", padx=24)
        row = tk.Frame(form, bg=PANEL)
        row.pack(fill="x", padx=14, pady=12)
        tk.Label(row, text="Pseudo", font=("Segoe UI", 10, "bold"), fg=MUTED, bg=PANEL).pack(side="left")
        ttk.Entry(row, textvariable=self.nick, width=20).pack(side="left", padx=8)
        self.button(row, "Se connecter", self._poll).pack(side="left")

        body = tk.Frame(page, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=14)
        left = self.panel(body, "MEMBRES CONNECTÉS")
        left.pack(side="left", fill="y", padx=(0, 12))
        self.members_tree = ttk.Treeview(left, columns=("nick", "etat"), show="headings", height=14)
        self.members_tree.heading("nick", text="Pseudo")
        self.members_tree.heading("etat", text="État")
        self.members_tree.column("nick", width=160)
        self.members_tree.column("etat", width=90)
        self.members_tree.pack(padx=10, pady=10)

        self.admin_frame = tk.Frame(left, bg=PANEL2, highlightbackground=LINE, highlightthickness=1)
        tk.Label(self.admin_frame, text="🛡️ ADMINISTRATION", font=("Segoe UI", 10, "bold"),
                 fg=GOLD2, bg=PANEL2).pack(anchor="w", padx=10, pady=(8, 2))
        self.maint_var = tk.BooleanVar()
        tk.Checkbutton(self.admin_frame, text="Mode maintenance", variable=self.maint_var,
                       font=("Segoe UI", 9), fg=TEXT, bg=PANEL2, selectcolor="#ffffff",
                       activebackground=PANEL2).pack(anchor="w", padx=10)
        self.maint_msg = ttk.Entry(self.admin_frame, width=30)
        self.maint_msg.insert(0, "YOUSSEF THE BLACK BEAST est en maintenance")
        self.maint_msg.pack(padx=10, pady=4)
        tk.Button(self.admin_frame, text="Appliquer la maintenance", command=self._apply_maintenance,
                  font=("Segoe UI", 9, "bold"), bg=GOLD, fg="#2b1a00", relief="flat").pack(padx=10, pady=4)
        ops = tk.Frame(self.admin_frame, bg=PANEL2)
        ops.pack(padx=10, pady=(2, 8))
        for label, action in (("Mute 1h", "mute"), ("Unmute", "unmute"), ("Ban", "ban"),
                              ("Unban", "unban"), ("Promouvoir", "promote"), ("Rétrograder", "demote")):
            tk.Button(ops, text=label, command=lambda a=action: self._admin_action(a),
                      font=("Segoe UI", 8), bg="#ffffff", fg=TEXT, relief="flat").pack(side="left", padx=2, pady=2)

        right = self.panel(body, "MESSAGERIE")
        right.pack(side="left", fill="both", expand=True)
        self.chat = tk.Text(right, bg="#f2f9ff", fg=TEXT, font=("Segoe UI", 10), wrap="word", height=16)
        self.chat.pack(fill="both", expand=True, padx=10, pady=8)
        self.chat.tag_config("mine", foreground=GOLD2)
        self.chat.tag_config("other", foreground=TEXT)
        compose = tk.Frame(right, bg=PANEL)
        compose.pack(fill="x", padx=10, pady=8)
        self.chat_entry = ttk.Entry(compose)
        self.chat_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.chat_entry.bind("<Return>", lambda _: self._send_text())
        self.button(compose, "➤", self._send_text).pack(side="left", padx=4)
        self.button(compose, "📎 Joindre", self._send_file, False).pack(side="left", padx=4)
        return page

    def _api(self, path: str, payload: dict | None = None) -> Any:
        if requests is None:
            raise RuntimeError("Le module requests est requis pour la messagerie.")
        base = self.server_url.get().rstrip("/")
        if payload is None:
            return requests.get(base + path, timeout=6).json()
        return requests.post(base + path, json=payload, timeout=10).json()

    def _poll(self) -> None:
        if not self.nick.get().strip():
            self.set_status("Entrez un pseudo pour vous connecter.")
            return
        def worker():
            try:
                data = self._api(f"/api/online/state?nick={self.nick.get()}&after={self.last_id}")
                self.q.put(("online", data))
            except Exception:
                self.net_label.configure(text="● Hors ligne", fg=RED)
        threading.Thread(target=worker, daemon=True).start()
        self.after(3000, self._poll) if self.pages["online"].winfo_ismapped() else None

    def _send_text(self) -> None:
        text = self.chat_entry.get().strip()
        if not text or not self.nick.get().strip():
            return
        self.chat_entry.delete(0, "end")
        threading.Thread(target=lambda: self._post({"type": "text", "text": text}), daemon=True).start()

    def _send_file(self) -> None:
        if not self.nick.get().strip():
            messagebox.showinfo("Connexion", "Entrez d'abord un pseudo.")
            return
        path = filedialog.askopenfilename(filetypes=[("Images et vidéos", "*.png *.jpg *.jpeg *.gif *.webp *.mp4 *.webm")])
        if not path:
            return
        data = Path(path).read_bytes()
        if len(data) > 12 * 1024 * 1024:
            messagebox.showerror("Fichier trop grand", "12 Mo maximum.")
            return
        kind = "video" if Path(path).suffix.lower() in {".mp4", ".webm"} else "image"
        threading.Thread(target=lambda: self._post({
            "type": kind, "data": base64.b64encode(data).decode(),
            "mime": "video/mp4" if kind == "video" else "image/png", "name": Path(path).name
        }), daemon=True).start()

    def _post(self, payload: dict) -> None:
        try:
            self._api("/api/online/message", dict(payload, nick=self.nick.get()))
            self.q.put(("sent", {}))
        except Exception as exc:
            self.q.put(("error", str(exc)))

    def _render_online(self, data: dict) -> None:
        self.net_label.configure(text="● En ligne", fg=GREEN)
        threading.Thread(target=self._fetch_maintenance, daemon=True).start()
        if data.get("you", {}).get("admin"):
            self.admin_frame.pack(fill="x", padx=10, pady=(0, 10))
        else:
            self.admin_frame.pack_forget()
        for row in self.members_tree.get_children():
            self.members_tree.delete(row)
        for m in data.get("members", []):
            def fmt(seconds: int) -> str:
                seconds = max(0, int(seconds or 0))
                if seconds < 60:
                    return f"{seconds}s"
                minutes = seconds // 60
                if minutes < 60:
                    return f"{minutes} min"
                return f"{minutes // 60} h {minutes % 60:02d} min"

            state = (f"● En ligne depuis {fmt(m.get('online_seconds', 0))} ({m.get('connected_at', '?')})"
                     if m["online"] else
                     f"○ Absent depuis {fmt(m.get('away_seconds', 0))} (vu à {m.get('connected_at', '?')})")
            if m.get("admin"):
                state += " · ADMIN"
            if m.get("muted"):
                state += " · MUTE"
            self.members_tree.insert("", "end", values=(m["nick"], state))
        for msg in data.get("messages", []):
            if msg["id"] <= self.last_id:
                continue
            self.last_id = msg["id"]
            tag = "mine" if msg["nick"] == self.nick.get() else "other"
            if msg["type"] == "text":
                self.chat.insert("end", f"{msg['nick']} : {msg['text']}\n", tag)
            else:
                self.chat.insert("end", f"{msg['nick']} a envoyé un fichier ({msg['type']})\n", tag)
        self.chat.see("end")

    # ------------------------------------------------------ administration
    def _fetch_maintenance(self) -> None:
        try:
            self.q.put(("maint", self._api("/api/maintenance")))
        except Exception:
            pass

    def _apply_maintenance(self) -> None:
        threading.Thread(target=lambda: self._admin_post("/api/maintenance", {
            "maintenance": self.maint_var.get(),
            "message": self.maint_msg.get().strip() or "YOUSSEF THE BLACK BEAST est en maintenance"
        }), daemon=True).start()

    def _admin_action(self, action: str) -> None:
        selected = self.members_tree.selection()
        if not selected:
            messagebox.showinfo("Administration", "Sélectionnez un membre dans la liste.")
            return
        target = self.members_tree.item(selected[0], "values")[0]
        threading.Thread(target=lambda: self._admin_post(f"/api/online/admin/{action}", {"target": target}),
                         daemon=True).start()

    def _admin_post(self, path: str, payload: dict) -> None:
        try:
            data = self._api(path, dict(payload, admin=self.nick.get()))
            self.q.put(("error" if data.get("error") else "sent",
                        data.get("error") or "Action administrateur effectuée."))
        except Exception as exc:
            self.q.put(("error", str(exc)))

    # ------------------------------------------------------------- about
    def _page_about(self) -> tk.Frame:
        page = tk.Frame(self.container, bg=BG)
        sf = ScrollFrame(page)
        sf.pack(fill="both", expand=True)
        p = sf.inner
        hero = tk.Frame(p, bg=BG)
        hero.pack(pady=(24, 8))
        tk.Label(hero, text="♛", font=("Segoe UI Symbol", 46), fg=GOLD, bg=BG).pack()
        tk.Label(hero, text="The Golden Beast", font=(self.script, 36), fg=GOLD2, bg=BG).pack()
        tk.Label(hero, text="Créateur · Développeur · Stratège Clash Royale", font=("Segoe UI", 11), fg=MUTED, bg=BG).pack()
        card = self.panel(p, "L'APPLICATION")
        card.pack(fill="x", padx=60, pady=8)
        for text in (
            "Clash Intelligence analyse votre profil, vos niveaux de cartes, vos évolutions et votre historique de combats.",
            "Le moteur combine des règles de synergie éprouvées et les données officielles de l'API Clash Royale.",
        ):
            tk.Label(card, text=text, font=("Segoe UI", 11), fg=TEXT, bg=PANEL, wraplength=820, justify="left").pack(anchor="w", padx=16, pady=3)
        biblio = self.panel(p, "BIBLIOGRAPHIE & SOURCES")
        biblio.pack(fill="x", padx=60, pady=8)
        for text in (
            "Supercell — Clash Royale API officielle, documentation développeur.",
            "Supercell — Catalogue des cartes, évolutions et coûts en élixir.",
            "Moteur de règles propriétaire — rôles, archétypes et synergies.",
            "Analyse de méta — observations communautaires et battlelogs.",
        ):
            tk.Label(biblio, text="•  " + text, font=("Segoe UI", 10), fg=MUTED, bg=PANEL, anchor="w").pack(fill="x", padx=18, pady=2)
        social = self.panel(p, "CONTACT")
        social.pack(fill="x", padx=60, pady=8)
        for name, text, url, color in (
            ("whatsapp", "WhatsApp   +961 71 291 856", "https://wa.me/96171291856", GREEN),
            ("tiktok", "TikTok   @youuseftuto14", "https://www.tiktok.com/@youuseftuto14", PINK),
            ("youtube", "YouTube   @yousefnetcom", "https://www.youtube.com/@yousefnetcom", RED),
        ):
            ident = "social_" + name
            if ident not in self.icon_images:
                try:
                    original = tk.PhotoImage(file=str(social_dir() / f"{name}.png"))
                    self.icon_images[ident + "_orig"] = original
                    self.icon_images[ident] = original if name != "youtube" else original.subsample(2, 2)
                except Exception:
                    self.icon_images[ident] = None
            tk.Button(social, text=text, image=self.icon_images[ident], compound="left",
                      command=lambda u=url: webbrowser.open(u), font=("Segoe UI", 11, "bold"),
                      fg=color, bg="#f2f9ff", relief="flat", cursor="hand2", anchor="w",
                      padx=14, pady=8).pack(fill="x", padx=14, pady=4)
        cfg = self.panel(p, "PARAMÈTRES")
        cfg.pack(fill="x", padx=60, pady=8)
        r1 = tk.Frame(cfg, bg=PANEL)
        r1.pack(fill="x", padx=14, pady=6)
        tk.Label(r1, text="Serveur communauté", font=("Segoe UI", 10), fg=MUTED, bg=PANEL, width=20, anchor="w").pack(side="left")
        ttk.Entry(r1, textvariable=self.server_url, width=42).pack(side="left")
        r2 = tk.Frame(cfg, bg=PANEL)
        r2.pack(fill="x", padx=14, pady=6)
        tk.Label(r2, text="Token API", font=("Segoe UI", 10), fg=MUTED, bg=PANEL, width=20, anchor="w").pack(side="left")
        ttk.Entry(r2, textvariable=self.token, width=42, show="•").pack(side="left")
        tk.Label(cfg, text=f"Version {VERSION}  ·  © 2026 The Golden Beast", font=("Segoe UI", 9), fg=MUTED, bg=PANEL).pack(pady=10)
        return page

    # ------------------------------------------------------------- queue
    def _drain(self) -> None:
        try:
            while True:
                kind, payload = self.q.get_nowait()
                if kind == "analysis":
                    self._render_analysis(payload)
                elif kind == "decks":
                    self._render_decks(payload)
                elif kind == "online":
                    self._render_online(payload)
                elif kind == "sent":
                    self.set_status("Message envoyé.")
                elif kind == "maint":
                    if payload.get("maintenance"):
                        self.maint_label.configure(
                            text="🛠️  " + payload.get("message", "YOUSSEF THE BLACK BEAST est en maintenance") + "  —  le chat reste ouvert."
                        )
                        self.maint_label.pack(fill="x")
                    else:
                        self.maint_label.pack_forget()
                elif kind == "error":
                    messagebox.showerror("Erreur", payload)
                    self.set_status(payload)
        except queue.Empty:
            pass
        self.after(150, self._drain)


if __name__ == "__main__":
    App().mainloop()
