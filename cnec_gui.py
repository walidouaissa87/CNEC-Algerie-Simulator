import json
import sys
import tkinter as tk
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


APP_TITLE = "Outil de Calcul des points CNEC"


COLORS = {
    "bg": "#e2e8f0",
    "bg_2": "#cbd5e1",
    "panel": "#f1f5f9",
    "line": "#94a3b8",
    "text": "#0f172a",
    "muted": "#475569",
    "teal": "#1e6091",
    "teal_dark": "#184e77",
    "blue": "#1a56db",
    "green": "#166534",
    "amber": "#b45309",
    "red": "#b91c1c",
    "soft_teal": "#d1e8f5",
    "soft_blue": "#dbeafe",
    "soft_green": "#dcfce7",
    "soft_amber": "#fef3c7",
}

GRADE_THEMES = {
    "mra": {"dark": "#0f4c81", "light": "#e0f2fe"},
    "dr": {"dark": "#0f766e", "light": "#ccfbf1"},
}

SECTION_THEMES = {
    "A": {"accent": COLORS["blue"], "soft": COLORS["soft_blue"]},
    "B": {"accent": COLORS["green"], "soft": COLORS["soft_green"]},
    "C": {"accent": COLORS["amber"], "soft": COLORS["soft_amber"]},
}


RUBRIC_COLORS = {
    # Section A - Production Scientifique
    "internationalA": "#dbeafe",   # Blue
    "internationalB": "#e0f2fe",   # Sky
    "nationalPub": "#dcfce7",      # Green
    "proceedingsEditor": "#f1f5f9", # Slate
    "hIndex": "#fef3c7",           # Amber
    "scientificBooks": "#fae8ff",  # Fuchsia
    "intlConfProceedings": "#f0f9ff", # Light Blue
    "derwentPatent": "#ffedd5",    # Orange
    "inapiPatent": "#fff7ed",      # Shell
    
    # Section B - Effort National
    "cscProject": "#dcfce7",       # Green
    "pnrProject": "#dcfce7",       # Green
    "intlProject": "#ccfbf1",      # Teal
    "nationalExpertise": "#fef3c7", # Amber
    "localExpertise": "#fffbeb",   # Amber Light
    "database": "#f1f5f9",         # Slate
    "software": "#f1f5f9",         # Slate
    "technology": "#fef3c7",       # Amber
    "responsibility": "#e0e7ff",   # Indigo
    
    # Section C - Formation
    "doctorateSupervision": "#ffedd5", # Orange
    "magisterSupervision": "#fff7ed",  # Shell
    "masterSupervision": "#fef9c3",    # Yellow
    "graduationTeaching": "#f0f9ff",   # Light Blue
    "postgradTeaching": "#f0f9ff",     # Light Blue
    "scientificEvents": "#f5f3ff",     # Violet
    "localSeminars": "#faf5ff",        # Purple
    "journalCommittee": "#f1f5f9",     # Slate
    "eventCommittee": "#f1f5f9",       # Slate
    
    "default": "#f8fafc"           # Ghost White
}


def enable_high_dpi():
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            import ctypes

            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


@dataclass
class Grade:
    key: str
    label: str
    min_a: float
    min_total: float


@dataclass
class Rubric:
    key: str
    title: str
    description: str
    kind: str
    points: float = 0
    cap: float | None = None
    positions: list[str] = field(default_factory=list)
    weights: list[float] = field(default_factory=list)

    def unit_points(self, position_index=0):
        if self.kind == "position":
            return self.weights[position_index]
        return self.points


GRADES = {
    "mra": Grade("mra", "Maître de Recherche A", 20, 25),
    "dr": Grade("dr", "Directeur de Recherche", 25, 35),
}

SECTIONS = {
    "A": {
        "title": "A. Production scientifique",
        "description": "Sélectionner le type de publication ou brevet, la position du candidat, puis ajouter le nombre.",
        "rubrics": [
            Rubric("internationalA", "Publication internationale rang A", "IF > 0.5.", "position", cap=None, positions=["1er auteur", "2e auteur", "3e auteur", "Autre co-auteur"], weights=[10, 9, 8, 6]),
            Rubric("internationalB", "Publication internationale rang B", "IF ≤ 0.5.", "position", cap=None, positions=["1er auteur", "2e auteur", "3e auteur", "Autre co-auteur"], weights=[6, 5, 4, 3]),
            Rubric("hIndex", "Indice de Hirsch h", "Bonification égale à l'indice h.", "simple", points=1),
            Rubric("proceedingsEditor", "Ouvrage collectif / proceedings", "Articles ou actes coordonnés.", "position", cap=9, positions=["1er auteur", "2e auteur", "3e auteur", "Autre co-auteur"], weights=[3, 2, 1, 1]),
            Rubric("scientificBooks", "Ouvrage scientifique", "Ouvrage scientifique de notoriété internationale.", "position", cap=None, positions=["1er auteur", "2e auteur", "3e auteur", "Autre co-auteur"], weights=[10, 9, 4, 1]),
            Rubric("nationalPub", "Publication nationale", "Revue nationale avec comité de lecture.", "position", cap=9, positions=["1er auteur", "2e auteur", "3e auteur", "Autre co-auteur"], weights=[3, 2, 1, 1]),
            Rubric("intlConfProceedings", "Communication internationale avec actes", "Manifestation internationale avec actes.", "position", cap=6, positions=["1er auteur", "2e auteur", "3e auteur", "Autre co-auteur"], weights=[3, 2, 1, 1]),
            Rubric("intlConfNoProceedings", "Communication internationale sans actes", "Manifestation internationale sans actes.", "position", cap=3, positions=["1er auteur", "2e auteur", "3e auteur", "Autre co-auteur"], weights=[1, 1, 1, 1]),
            Rubric("nationalConfProceedings", "Communication nationale avec actes", "Manifestation nationale avec actes.", "position", cap=3, positions=["1er auteur", "2e auteur", "3e auteur", "Autre co-auteur"], weights=[1, 1, 1, 1]),
            Rubric("nationalConfNoProceedings", "Communication nationale sans actes", "Manifestation nationale sans actes.", "position", cap=1, positions=["1er auteur", "2e auteur", "3e auteur", "Autre co-auteur"], weights=[0.5, 0.5, 0.5, 0.5]),
            Rubric("derwentPatent", "Brevet international Derwent", "Brevet répertorié Derwent World Patent Index.", "position", cap=None, positions=["1er inventeur", "2e inventeur", "3e inventeur", "Autre co-inventeur"], weights=[15, 14, 13, 8]),
            Rubric("inapiPatent", "Brevet national INAPI", "Brevet délivré par l'INAPI.", "position", cap=None, positions=["1er inventeur", "2e inventeur", "3e inventeur", "Autre co-inventeur"], weights=[6, 5, 4, 3]),
        ],
    },
    "B": {
        "title": "B. Effort national de recherche",
        "description": "Ajouter les projets, expertises, réalisations et responsabilités.",
        "rubrics": [
            Rubric("cscProject", "Projet validé par le conseil scientifique", "Projet certifié par le CSC.", "position", cap=6, positions=["Responsable", "Membre"], weights=[2, 1]),
            Rubric("pnrProject", "Projet National de Recherche PNR", "Projet PNR.", "position", cap=4, positions=["Responsable", "Membre"], weights=[2, 1]),
            Rubric("intlProject", "Projet de coopération internationale", "Projet international.", "simple", points=2, cap=4),
            Rubric("nationalExpertise", "Etude / expertise nationale", "Expertise d'envergure nationale.", "position", cap=8, positions=["Principal", "2e contributeur", "3e contributeur", "Autre"], weights=[4, 3, 2, 2]),
            Rubric("localExpertise", "Etude / expertise ponctuelle", "Expertise ponctuelle.", "position", cap=2, positions=["Principal", "2e contributeur", "3e contributeur", "Autre"], weights=[2, 1, 1, 1]),
            Rubric("database", "Base de données", "Elaboration d'une base de données.", "position", cap=2, positions=["Principal", "2e contributeur", "3e contributeur", "Autre"], weights=[2, 1, 1, 1]),
            Rubric("software", "Logiciel commercialisé", "Logiciel valorisé ou commercialisé.", "position", cap=2, positions=["Principal", "2e contributeur", "3e contributeur", "Autre"], weights=[2, 1, 1, 1]),
            Rubric("technology", "Réalisation technologique", "Technologie, cartographie, apport réglementaire, enquête nationale.", "direct", points=6, cap=12),
            Rubric("responsibility", "Responsabilité scientifique / administrative", "Direction, conseil scientifique, chef d'équipe ou société savante.", "simple", points=1, cap=2),
        ],
    },
    "C": {
        "title": "C. Formation par la recherche",
        "description": "Ajouter les encadrements, enseignements et activités de formation scientifique.",
        "rubrics": [
            Rubric("masterSupervision", "Encadrement de Master", "Master mené à terme.", "simple", points=0.5, cap=2),
            Rubric("magisterSupervision", "Encadrement de Magistère", "Magistère mené à terme.", "simple", points=1, cap=6),
            Rubric("doctorateSupervision", "Encadrement de Doctorat", "Thèse de doctorat menée à terme.", "simple", points=2),
            Rubric("graduationTeaching", "Enseignement graduation", "Enseignement en graduation.", "simple", points=0.5, cap=2),
            Rubric("postgradTeaching", "Enseignement post-graduation", "Enseignement en post-graduation.", "simple", points=1, cap=3),
            Rubric("scientificEvents", "Organisation manifestation scientifique", "Congrès, conférence, symposium ou colloque.", "direct", points=2, cap=4),
            Rubric("localSeminars", "Organisation séminaire local", "Séminaire, journée d'étude ou cycle de formation.", "direct", points=1, cap=2),
            Rubric("journalCommittee", "Comité de lecture de revue", "Revue internationale ou nationale.", "simple", points=1, cap=2),
            Rubric("eventCommittee", "Comité de lecture manifestation", "Manifestation scientifique avec actes.", "simple", points=0.5, cap=2),
        ],
    },
}


class CnecApp(tk.Tk):
    def __init__(self):
        enable_high_dpi()
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1360x860")
        self.minsize(1120, 720)
        self.configure(bg=COLORS["bg"])
        self.tk.call("tk", "scaling", max(1.1, self.winfo_fpixels("1i") / 72))

        self.grade_var = tk.StringVar(value="mra")
        self.min_a = tk.StringVar(value="20")
        self.min_total = tk.StringVar(value="25")
        self.apply_caps = tk.BooleanVar(value=True)

        self.entries: dict[str, list[dict]] = {key: [] for key in SECTIONS}
        self.forms = {}
        self.trees = {}

        self._style()
        self._build_ui()
        self.set_grade(self.grade_var.get())
        self.update()

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), background=COLORS["bg_2"], foreground=COLORS["text"])
        style.configure("Panel.TFrame", background=COLORS["panel"])
        style.configure("Header.TFrame", background=COLORS["bg"])
        style.configure("Title.TLabel", background=COLORS["panel"], foreground=COLORS["teal_dark"], font=("Segoe UI", 15, "bold"))
        style.configure("Muted.TLabel", background=COLORS["panel"], foreground=COLORS["muted"], font=("Segoe UI", 9))
        style.configure("Hero.TLabel", background=COLORS["bg"], foreground=COLORS["teal_dark"], font=("Segoe UI", 24, "bold"))
        style.configure("Kicker.TLabel", background=COLORS["bg"], foreground=COLORS["muted"], font=("Segoe UI", 11, "bold"))
        style.configure("Primary.TButton", background=COLORS["teal"], foreground="#ffffff", padding=8, font=("Segoe UI", 10, "bold"))
        style.configure("Ghost.TButton", background=COLORS["panel"], foreground=COLORS["teal_dark"], padding=8, font=("Segoe UI", 10, "bold"))
        style.configure("TEntry", fieldbackground=COLORS["panel"], foreground=COLORS["text"], bordercolor=COLORS["line"], padding=4)
        style.configure("TCombobox", fieldbackground=COLORS["panel"], foreground=COLORS["text"], bordercolor=COLORS["line"], padding=4)
        style.configure("Treeview", rowheight=70, font=("Segoe UI", 10), background=COLORS["panel"], fieldbackground=COLORS["panel"], foreground=COLORS["text"])
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#e3edf3", foreground=COLORS["text"])
        style.configure("TNotebook", background=COLORS["bg_2"], borderwidth=0)
        style.configure("TNotebook.Tab", padding=(18, 9), font=("Segoe UI", 10, "bold"), background="#e5eef4", foreground=COLORS["text"])
        style.map("Primary.TButton", background=[("active", COLORS["teal_dark"])])
        style.map("TNotebook.Tab", background=[("selected", "#ffffff")], foreground=[("selected", COLORS["teal_dark"])])

    def _build_ui(self):
        self.header = tk.Frame(self, bg=COLORS["bg"])
        self.header.pack(fill="x")
        title_box = tk.Frame(self.header, bg=COLORS["bg"])
        title_box.pack(side="left", fill="x", expand=True, padx=14, pady=10)
        self.header_title = tk.Label(title_box, text=APP_TITLE, bg=COLORS["bg"], fg=COLORS["teal_dark"], font=("Segoe UI", 24, "bold"))
        self.header_title.pack(anchor="w")
        self.header_kicker_row = tk.Frame(title_box, bg=COLORS["bg"])
        self.header_kicker_row.pack(anchor="w")
        
        self.header_kicker = tk.Label(self.header_kicker_row, text="Saisie simplifiée CNEC", bg=COLORS["bg"], fg=COLORS["muted"], font=("Segoe UI", 11, "bold"))
        self.header_kicker.pack(side="left")
        
        info_text = "  •  Interface conforme à l'Arrêté n° 349 du 24/12/2009 (CNEC)  •  Outil d'aide au calcul (Non officiel)"
        self.header_info = tk.Label(self.header_kicker_row, text=info_text, bg=COLORS["bg"], fg=COLORS["muted"], font=("Segoe UI", 8))
        self.header_info.pack(side="left", padx=(10, 0), pady=(3, 0))
        actions = tk.Frame(self.header, bg=COLORS["bg"])
        actions.pack(side="right", padx=14, pady=10)
        self.header_btn = tk.Button(actions, text="Quitter", bg=COLORS["red"], fg="#ffffff", font=("Segoe UI", 10, "bold"), relief="flat", padx=15, pady=6, cursor="hand2", command=self.destroy)
        self.header_btn.pack(side="left", padx=4)

        self.footer = tk.Frame(self, bg=COLORS["teal_dark"], height=125)
        self.footer.pack(fill="x", side="bottom")
        self.footer.pack_propagate(False)
        
        self.footer_copyright = tk.Label(self.footer, text=" © Réalisé par : Dr. Aissa Meflah", bg=COLORS["teal_dark"], fg="#e0f2fe", font=("Segoe UI", 10, "bold"))
        self.footer_copyright.pack(side="left", padx=15, pady=10)
        
        self.footer_email = tk.Label(self.footer, text="meflah_aissa@yahoo.fr", bg=COLORS["teal_dark"], fg="#e0f2fe", font=("Segoe UI", 10, "bold"))
        self.footer_email.pack(side="right", padx=15, pady=10)
        
        self.footer_mid = tk.Frame(self.footer, bg=COLORS["teal_dark"])
        self.footer_mid.place(relx=0.5, rely=0.5, anchor="center")

        btn1 = tk.Button(self.footer_mid, text="Exporter JSON", bg=COLORS["amber"], fg="#ffffff", font=("Segoe UI", 10, "bold"), relief="flat", padx=15, pady=6, cursor="hand2", command=self.export_json)
        btn1.pack(side="left", padx=8)

        btn2 = tk.Button(self.footer_mid, text="Générer Rapport PDF", bg=COLORS["green"], fg="#ffffff", font=("Segoe UI", 10, "bold"), relief="flat", padx=15, pady=6, cursor="hand2", command=self.generate_pdf)
        btn2.pack(side="left", padx=8)

        btn3 = tk.Button(self.footer_mid, text="Réinitialiser", bg=COLORS["red"], fg="#ffffff", font=("Segoe UI", 10, "bold"), relief="flat", padx=15, pady=6, cursor="hand2", command=self.reset_all)
        btn3.pack(side="left", padx=8)

        body = ttk.Frame(self, style="Panel.TFrame", padding=8)
        body.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        main_area = tk.Frame(body, bg=COLORS["panel"])
        main_area.pack(fill="both", expand=True)
        
        self.top_bar = tk.Frame(main_area, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"])
        self.top_bar.pack(fill="x", side="top", pady=(0, 15))
        
        self._build_top(self.top_bar)
        
        sections_area = tk.Frame(main_area, bg=COLORS["panel"])
        sections_area.pack(fill="both", expand=True)
        self._build_sections(sections_area)

    def _build_top(self, parent):
        grade_box = tk.Frame(parent, bg=COLORS["panel"], padx=10, pady=10)
        grade_box.pack(side="left", fill="y")
        
        tk.Label(grade_box, text="Grade postulé :", bg=COLORS["panel"], fg=COLORS["text"], font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 15))
        
        self.grade_buttons = {}
        for key, grade in GRADES.items():
            btn = tk.Label(grade_box, text=grade.label, font=("Segoe UI", 11, "bold"), padx=25, pady=8, cursor="hand2")
            btn.pack(side="left", padx=5)
            btn.bind("<Button-1>", lambda e, k=key: self.set_grade(k))
            self.grade_buttons[key] = btn

        self.result_panel = tk.Frame(parent, bg=GRADE_THEMES["mra"]["dark"], padx=20, pady=10)
        self.result_panel.pack(side="right", fill="y", padx=10, pady=10)
        
        self.decision_label = tk.Label(self.result_panel, text="En attente", bg=GRADE_THEMES["mra"]["dark"], fg="#ffffff", font=("Segoe UI", 13, "bold"))
        self.decision_label.pack(side="left", padx=(0, 15))
        
        self.score_label = tk.Label(self.result_panel, text="", bg=GRADE_THEMES["mra"]["dark"], fg="#ffffff", font=("Segoe UI", 11, "bold"))
        self.score_label.pack(side="left", padx=(0, 15))
        
        self.reason_label = tk.Label(self.result_panel, text="", bg=GRADE_THEMES["mra"]["dark"], fg="#e8f4f5", font=("Segoe UI", 9))
        self.reason_label.pack(side="left")
        
        # New large total box
        self.total_box = tk.Label(self.result_panel, text="0", bg="#fbbf24", fg="#000000", font=("Segoe UI", 20, "bold"), width=4, relief="flat")
        self.total_box.pack(side="right", padx=(15, 0))
        
        self.grade_label = tk.Label(self.result_panel)

    def set_grade(self, key):
        self.grade_var.set(key)
        if hasattr(self, 'grade_buttons'):
            for k, btn in self.grade_buttons.items():
                theme = GRADE_THEMES[k]
                if k == key:
                    btn.configure(bg=theme["dark"], fg="#ffffff", relief="solid", bd=2)
                else:
                    btn.configure(bg=COLORS["bg_2"], fg=COLORS["muted"], relief="flat", bd=0)
        
        if hasattr(self, 'header'):
            theme = GRADE_THEMES[key]
            # Header
            self.header.configure(bg=theme["dark"])
            self.header_title.configure(bg=theme["dark"], fg="#ffffff")
            self.header_kicker.configure(bg=theme["dark"], fg="#e0f2fe")
            self.header_info.configure(bg=theme["dark"], fg="#e0f2fe")
            self.header_kicker_row.configure(bg=theme["dark"])
            self.header_btn.configure(bg=COLORS["red"], fg="#ffffff")
            for child in self.header.winfo_children():
                if isinstance(child, tk.Frame):
                    child.configure(bg=theme["dark"])
                    for subchild in child.winfo_children():
                        if isinstance(subchild, tk.Frame):
                            subchild.configure(bg=theme["dark"])
            
            # Footer
            if hasattr(self, 'footer'):
                self.footer.configure(bg=theme["dark"])
                self.footer_copyright.configure(bg=theme["dark"])
                self.footer_email.configure(bg=theme["dark"])
                self.footer_mid.configure(bg=theme["dark"])
        
        self.on_grade_change()

    def _build_sections(self, parent):
        self.sections_container = tk.PanedWindow(parent, orient="horizontal", bg=COLORS["line"], sashwidth=4, sashrelief="flat")
        self.sections_container.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.section_score_labels = {}
        self.frames = {}

        for section_key, section in SECTIONS.items():
            theme = SECTION_THEMES[section_key]
            
            # Column Frame
            col_frame = tk.Frame(self.sections_container, bg=theme["soft"], bd=0)
            self.sections_container.add(col_frame, stretch="always")
            self.frames[section_key] = col_frame
            
            # Column Header
            header = tk.Frame(col_frame, bg=theme["accent"], padx=10, pady=10)
            header.pack(fill="x")
            
            tk.Label(header, text=section["title"], bg=theme["accent"], fg="#ffffff", font=("Segoe UI", 11, "bold")).pack(side="left")
            
            score_lbl = tk.Label(header, text="0 pts", bg=theme["accent"], fg="#ffffff", font=("Segoe UI", 11, "bold"))
            score_lbl.pack(side="right")
            self.section_score_labels[section_key] = score_lbl
            
            # Content Area
            content = tk.Frame(col_frame, bg=theme["soft"], padx=10, pady=10)
            content.pack(fill="both", expand=True)
            
            # Form
            form_box = self._build_add_form(content, section_key)
            form_box.pack(fill="x", pady=(0, 10))
            
            # Treeview
            tree_frame = tk.Frame(content, bg=theme["soft"])
            tree_frame.pack(fill="both", expand=True)
            self._build_tree(tree_frame, section_key)

    def _build_add_form(self, parent, section_key):
        theme = SECTION_THEMES[section_key]
        form = tk.Frame(parent, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"], padx=10, pady=8)
        rubrics = SECTIONS[section_key]["rubrics"]
        form_vars = {
            "rubric": tk.StringVar(value=rubrics[0].title),
            "position": tk.StringVar(),
            "quantity": tk.StringVar(value="1"),
            "unit": tk.StringVar(value="0"),
        }
        self.forms[section_key] = form_vars

        # Row 0: Type
        tk.Label(form, text="Type :", bg=COLORS["panel"], fg=COLORS["text"], font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w")
        type_box = ttk.Combobox(form, values=[r.title for r in rubrics], textvariable=form_vars["rubric"], state="readonly", height=15)
        type_box.grid(row=0, column=1, sticky="ew", pady=2)
        type_box.bind("<<ComboboxSelected>>", lambda _event, key=section_key: self.refresh_form(key))

        # Row 1: Position
        tk.Label(form, text="Rôle :", bg=COLORS["panel"], fg=COLORS["text"], font=("Segoe UI", 9, "bold")).grid(row=1, column=0, sticky="w")
        position_box = ttk.Combobox(form, textvariable=form_vars["position"], state="readonly")
        position_box.grid(row=1, column=1, sticky="ew", pady=2)
        position_box.bind("<<ComboboxSelected>>", lambda _event, key=section_key: self.refresh_unit(key))
        form_vars["position_box"] = position_box

        # Row 2: Qty & Points
        inputs_frame = tk.Frame(form, bg=COLORS["panel"])
        inputs_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=5)
        
        tk.Label(inputs_frame, text="Nb:", bg=COLORS["panel"], fg=COLORS["text"], font=("Segoe UI", 8, "bold")).pack(side="left")
        self._entry(inputs_frame, form_vars["quantity"], width=5).pack(side="left", padx=2)
        
        tk.Label(inputs_frame, text="Pts:", bg=COLORS["panel"], fg=COLORS["text"], font=("Segoe UI", 8, "bold")).pack(side="left", padx=(5, 0))
        unit_entry = self._entry(inputs_frame, form_vars["unit"], width=5)
        unit_entry.pack(side="left", padx=2)
        form_vars["unit_entry"] = unit_entry

        # Row 3: Buttons
        btn_frame = tk.Frame(form, bg=COLORS["panel"])
        btn_frame.grid(row=3, column=0, columnspan=2, sticky="ew")
        
        tk.Button(btn_frame, text="+ Ajouter", bg=COLORS["green"], fg="#ffffff", font=("Segoe UI", 9, "bold"), relief="flat", padx=5, pady=3, cursor="hand2", command=lambda key=section_key: self.add_entry(key)).pack(side="left", fill="x", expand=True, padx=2)
        tk.Button(btn_frame, text="Suppr.", bg=COLORS["red"], fg="#ffffff", font=("Segoe UI", 9, "bold"), relief="flat", padx=5, pady=3, cursor="hand2", command=lambda key=section_key: self.delete_selected(key)).pack(side="left", fill="x", expand=True, padx=2)

        form.columnconfigure(1, weight=1)
        self.refresh_form(section_key)
        return form

    def _build_tree(self, parent, section_key):
        parent.rowconfigure(1, weight=1)
        parent.columnconfigure(0, weight=1)
        
        columns = ("type", "position", "quantity", "unit", "raw", "cap")
        tk.Label(
            parent,
            text="Eléments ajoutés :",
            bg=SECTION_THEMES[section_key]["soft"],
            fg=SECTION_THEMES[section_key]["accent"],
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 2))
        
        table_box = tk.Frame(parent, bg=SECTION_THEMES[section_key]["soft"])
        table_box.grid(row=1, column=0, sticky="nsew")
        table_box.rowconfigure(0, weight=1)
        table_box.columnconfigure(0, weight=1)
        
        columns = ("type", "position", "quantity", "unit", "raw", "cap")
        if section_key in ("B", "C"):
            columns = ("type", "quantity", "unit", "raw", "cap")
            
        tree = ttk.Treeview(table_box, columns=columns, show="headings")
        headings = {
            "type": "Type",
            "position": "Position",
            "quantity": "Nbr",
            "unit": "Pts",
            "raw": "Total",
            "cap": "Plaf.",
        }
        # Reverting to balanced stretching for all columns
        widths = {"type": 380, "position": 100, "quantity": 40, "unit": 40, "raw": 50, "cap": 50}
        if section_key in ("B", "C"):
            widths = {"type": 800, "quantity": 40, "unit": 40, "raw": 45, "cap": 45}
            
        for col in columns:
            tree.heading(col, text=headings[col])
            # Enable stretch for all columns to distribute space proportionally
            tree.column(col, width=widths.get(col, 50), minwidth=widths.get(col, 50), stretch=True)
            
        yscroll = ttk.Scrollbar(table_box, orient="vertical", command=tree.yview)
        xscroll = ttk.Scrollbar(table_box, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        
        tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        
        for r_key, color in RUBRIC_COLORS.items():
            tree.tag_configure(r_key, background=color)
            
        self.trees[section_key] = tree

    def _entry(self, parent, variable, width=None):
        entry = ttk.Entry(parent, textvariable=variable, width=width)
        entry.bind("<KeyRelease>", lambda _event: self.recalculate(), add="+")
        entry.bind("<FocusOut>", lambda _event: self.recalculate(), add="+")
        return entry

    def current_rubric(self, section_key):
        title = self.forms[section_key]["rubric"].get()
        for rubric in SECTIONS[section_key]["rubrics"]:
            if rubric.title == title:
                return rubric
        return SECTIONS[section_key]["rubrics"][0]

    def refresh_form(self, section_key):
        rubric = self.current_rubric(section_key)
        form = self.forms[section_key]
        position_box = form["position_box"]
        if rubric.kind == "position":
            position_box.configure(values=rubric.positions, state="readonly")
            form["position"].set(rubric.positions[0])
            form["unit_entry"].configure(state="readonly")
        elif rubric.kind == "simple":
            position_box.configure(values=["Automatique"], state="readonly")
            form["position"].set("Automatique")
            form["unit_entry"].configure(state="readonly")
        else:
            position_box.configure(values=["Points saisis"], state="readonly")
            form["position"].set("Points saisis")
            form["unit_entry"].configure(state="normal")
        self.refresh_unit(section_key)

    def refresh_unit(self, section_key):
        rubric = self.current_rubric(section_key)
        form = self.forms[section_key]
        if rubric.kind == "position":
            idx = rubric.positions.index(form["position"].get()) if form["position"].get() in rubric.positions else 0
            form["unit"].set(self.format_score(rubric.unit_points(idx)).replace(",", "."))
        else:
            form["unit"].set(self.format_score(rubric.points).replace(",", "."))

    def add_entry(self, section_key):
        rubric = self.current_rubric(section_key)
        form = self.forms[section_key]
        quantity = self.value(form["quantity"])
        unit = self.value(form["unit"])
        if quantity <= 0:
            messagebox.showwarning(APP_TITLE, "Veuillez saisir un nombre supérieur à zéro.")
            return
        if unit < 0:
            messagebox.showwarning(APP_TITLE, "Les points ne peuvent pas être négatifs.")
            return
        entry = {
            "rubric_key": rubric.key,
            "type": rubric.title,
            "position": form["position"].get(),
            "quantity": quantity,
            "unit": unit,
            "raw": quantity * unit,
            "cap": rubric.cap,
        }
        self.entries[section_key].append(entry)
        form["quantity"].set("1")
        self.render_tree(section_key)
        self.trees[section_key].see(str(len(self.entries[section_key]) - 1))
        self.recalculate()

    def delete_selected(self, section_key):
        tree = self.trees[section_key]
        selected = tree.selection()
        if not selected:
            return
        indexes = sorted([int(item) for item in selected], reverse=True)
        for index in indexes:
            if 0 <= index < len(self.entries[section_key]):
                self.entries[section_key].pop(index)
        self.render_tree(section_key)
        self.recalculate()

    def render_tree(self, section_key):
        tree = self.trees[section_key]
        tree.delete(*tree.get_children())
        tree_cols = tree["columns"]
        for index, entry in enumerate(self.entries[section_key]):
            cap = "Ouvert" if entry["cap"] is None else self.format_score(entry["cap"])
            
            vals = []
            mapping = {
                "type": entry["type"],
                "position": entry["position"],
                "quantity": self.format_score(entry["quantity"]),
                "unit": self.format_score(entry["unit"]),
                "raw": self.format_score(entry["raw"]),
                "cap": cap
            }
            for col in tree_cols:
                vals.append(mapping.get(col, ""))

            tree.insert(
                "",
                "end",
                iid=str(index),
                values=tuple(vals),
                tags=(entry["rubric_key"] if entry["rubric_key"] in RUBRIC_COLORS else "default",)
            )

    def section_score(self, section_key):
        totals_by_rubric = {}
        caps = {}
        for entry in self.entries[section_key]:
            key = entry["rubric_key"]
            totals_by_rubric[key] = totals_by_rubric.get(key, 0) + entry["raw"]
            caps[key] = entry["cap"]
        total = 0
        for key, raw in totals_by_rubric.items():
            cap = caps.get(key)
            if self.apply_caps.get() and cap is not None:
                total += min(raw, cap)
            else:
                total += raw
        return total

    def recalculate(self):
        scores = {key: self.section_score(key) for key in SECTIONS}
        total = sum(scores.values())
        for key, score in scores.items():
            if hasattr(self, 'section_score_labels'):
                self.section_score_labels[key].configure(text=f"{self.format_score(score)} pts")
                
        if hasattr(self, 'total_box'):
            self.total_box.configure(text=self.format_score(total))

        grade = GRADES[self.grade_var.get()]
        theme = GRADE_THEMES[self.grade_var.get()]
        missing = []
        min_a = self.value(self.min_a)
        min_total = self.value(self.min_total)
        if scores["A"] < min_a:
            missing.append(f"rubrique A < {self.format_score(min_a)} pts")
        if total < min_total:
            missing.append(f"total < {self.format_score(min_total)} pts")

        color = COLORS["red"] if missing else COLORS["green"]
        self.result_panel.configure(bg=color)
        for label in (self.grade_label, self.decision_label, self.reason_label, self.score_label):
            label.configure(bg=color)
        self.grade_label.configure(text=grade.label)
        self.decision_label.configure(text="Refusé" if missing else "Admis")
        self.reason_label.configure(text="Conditions non satisfaites : " + ", ".join(missing) if missing else "Le dossier satisfait les critères et seuils.")
        self.score_label.configure(text=f"A : {self.format_score(scores['A'])} pts | Total : {self.format_score(total)} pts")

    def on_grade_change(self):
        grade = GRADES[self.grade_var.get()]
        self.min_a.set(self.format_score(grade.min_a).replace(",", "."))
        self.min_total.set(self.format_score(grade.min_total).replace(",", "."))
        self.recalculate()

    def value(self, variable):
        try:
            return float(str(variable.get()).strip().replace(",", "."))
        except ValueError:
            return 0.0

    def reset_all(self):
        if not messagebox.askyesno(APP_TITLE, "Réinitialiser toutes les données ajoutées ?"):
            return
        for key in self.entries:
            self.entries[key].clear()
            self.render_tree(key)
        self.apply_caps.set(True)
        self.set_grade("mra")

    def collect_payload(self):
        scores = {key: self.section_score(key) for key in SECTIONS}
        return {
            "application": APP_TITLE,
            "exported_at": datetime.now().isoformat(timespec="seconds"),
            "grade": GRADES[self.grade_var.get()].label,
            "eligibility": {
                "caps_applied": self.apply_caps.get(),
            },
            "thresholds": {"rubrique_a": self.value(self.min_a), "total": self.value(self.min_total)},
            "scores": {**scores, "total": sum(scores.values())},
            "entries": self.entries,
        }

    def export_json(self):
        target = filedialog.asksaveasfilename(
            title="Exporter le dossier",
            defaultextension=".json",
            initialfile=f"cnec_{self.grade_var.get()}_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
            filetypes=[("Fichier JSON", "*.json")],
        )
        if not target:
            return
        Path(target).write_text(json.dumps(self.collect_payload(), ensure_ascii=False, indent=2), encoding="utf-8")
        messagebox.showinfo(APP_TITLE, "Le dossier a été exporté avec succès.")

    @staticmethod
    def format_score(value):
        if abs(value - round(value)) < 0.00001:
            return str(int(round(value)))
        return f"{value:.2f}".rstrip("0").rstrip(".").replace(".", ",")

    def generate_pdf(self):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
        except ImportError:
            messagebox.showerror(APP_TITLE, "La bibliothèque 'reportlab' n'est pas installée.")
            return

        target = filedialog.asksaveasfilename(
            title="Enregistrer le rapport PDF",
            defaultextension=".pdf",
            initialfile=f"Rapport_CNEC_{self.grade_var.get()}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
            filetypes=[("Fichier PDF", "*.pdf")],
        )
        if not target:
            return

        try:
            doc = SimpleDocTemplate(target, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
            elements = []
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=16, textColor=colors.HexColor(COLORS['teal_dark']), alignment=1, spaceAfter=20)
            h2_style = ParagraphStyle('H2Style', parent=styles['Heading2'], fontSize=14, textColor=colors.HexColor(COLORS['teal']), spaceBefore=15, spaceAfter=10)
            
            elements.append(Paragraph("Rapport d'évaluation CNEC", title_style))
            
            elements.append(Paragraph("Grade postulé", h2_style))
            c_info = [
                ["Grade :", GRADES[self.grade_var.get()].label]
            ]
            t = Table(c_info, colWidths=[80, 150, 80, 150])
            t.setStyle(TableStyle([
                ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
                ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
                ('FONTNAME', (2,0), (2,-1), 'Helvetica-Bold'),
                ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor(COLORS['text'])),
                ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ]))
            elements.append(t)
            elements.append(Spacer(1, 15))

            elements.append(Paragraph("Résultats Globaux", h2_style))
            scores = {key: self.section_score(key) for key in SECTIONS}
            total = sum(scores.values())
            res_data = [
                ["Section", "Score Obtenu"],
                ["A. Production scientifique", f"{self.format_score(scores['A'])} pts"],
                ["B. Effort national de recherche", f"{self.format_score(scores['B'])} pts"],
                ["C. Formation par la recherche", f"{self.format_score(scores['C'])} pts"],
                ["TOTAL", f"{self.format_score(total)} pts"]
            ]
            t2 = Table(res_data, colWidths=[300, 100])
            t2.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (1,0), colors.HexColor(COLORS['teal_dark'])),
                ('TEXTCOLOR', (0,0), (1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('ALIGN', (1,0), (1,-1), 'RIGHT'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,-1), 8),
                ('BACKGROUND', (0,-1), (1,-1), colors.HexColor(COLORS['bg_2'])),
                ('GRID', (0,0), (-1,-1), 1, colors.HexColor(COLORS['line'])),
            ]))
            elements.append(t2)
            elements.append(Spacer(1, 15))

            # Décision Finale section
            elements.append(Paragraph("Décision Finale", h2_style))
            
            missing = []
            min_a = self.value(self.min_a)
            min_total = self.value(self.min_total)
            if scores["A"] < min_a:
                missing.append(f"Rubrique A ({self.format_score(scores['A'])}) < seuil ({self.format_score(min_a)})")
            if total < min_total:
                missing.append(f"Total général ({self.format_score(total)}) < seuil ({self.format_score(min_total)})")
                
            decision_text = "REFUSÉ" if missing else "ADMIS"
            reason_text = "Motif(s) du refus : " + ", ".join(missing) if missing else "Le dossier satisfait tous les critères et seuils réglementaires."
            decision_color = colors.HexColor(COLORS["red"]) if missing else colors.HexColor(COLORS["green"])
            
            d_data = [
                [Paragraph(f"<b>RÉSULTAT : {decision_text}</b>", ParagraphStyle('DecStyle', parent=styles['Normal'], textColor=decision_color, fontSize=12, alignment=1))],
                [Paragraph(reason_text, ParagraphStyle('ReasonStyle', parent=styles['Normal'], fontSize=10, alignment=1))]
            ]
            t_dec = Table(d_data, colWidths=[440])
            t_dec.setStyle(TableStyle([
                ('BOX', (0,0), (-1,-1), 2, decision_color),
                ('TOPPADDING', (0,0), (-1,-1), 10),
                ('BOTTOMPADDING', (0,0), (-1,-1), 10),
                ('BACKGROUND', (0,0), (-1,-1), colors.whitesmoke),
            ]))
            elements.append(t_dec)
            elements.append(Spacer(1, 15))

            for section_key, section in SECTIONS.items():
                entries = self.entries[section_key]
                if not entries: continue
                elements.append(Paragraph(section["title"], h2_style))
                
                # Dynamic columns based on section (same as GUI)
                has_pos = (section_key == "A")
                if has_pos:
                    data = [["Type", "Pos.", "Nb", "Pts/u", "Total", "Plaf."]]
                    col_widths = [200, 100, 40, 50, 50, 60]
                else:
                    data = [["Type", "Nb", "Pts/u", "Total", "Plaf."]]
                    col_widths = [300, 40, 50, 50, 60]

                for entry in entries:
                    row = [entry["type"]]
                    if has_pos:
                        row.append(entry["position"])
                    row.extend([
                        self.format_score(entry["quantity"]),
                        self.format_score(entry["unit"]),
                        self.format_score(entry["raw"]),
                        "Ouvert" if entry["cap"] is None else self.format_score(entry["cap"])
                    ])
                    data.append(row)
                    
                t3 = Table(data, colWidths=col_widths)
                t3.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor(COLORS['teal'])),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                    ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor(COLORS['line'])),
                ]))
                elements.append(t3)
                elements.append(Spacer(1, 10))

            # Add professional footer
            elements.append(Spacer(1, 30))
            
            # Horizontal line
            line = Table([[""]], colWidths=[A4[0]-60], rowHeights=[1])
            line.setStyle(TableStyle([('LINEABOVE', (0,0), (-1,-1), 1, colors.HexColor(COLORS['line']))]))
            elements.append(line)
            elements.append(Spacer(1, 10))
            
            footer_style = ParagraphStyle('FooterStyle', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=1)
            elements.append(Paragraph("Réalisé par : Dr. Aissa Meflah  |  Email : meflah_aissa@yahoo.fr", footer_style))
            elements.append(Spacer(1, 5))
            elements.append(Paragraph("Interface conforme à l'Arrêté n° 349 du 24/12/2009 fixant l'organisation et le fonctionnement de la CNEC.", footer_style))
            elements.append(Paragraph("Cet outil est un simulateur d'aide au calcul et ne constitue pas une décision officielle.", footer_style))

            doc.build(elements)
            messagebox.showinfo(APP_TITLE, "Le rapport PDF a été généré avec succès.")
        except Exception as e:
            messagebox.showerror(APP_TITLE, f"Erreur lors de la génération du PDF :\n{e}")

if __name__ == "__main__":
    app = CnecApp()
    app.mainloop()
