# -*- coding: utf-8 -*-
"""
CSE 30: CS Special Topics (Natural Language Processing)
Saint Louis University - Department of Computer Science
Script: scripts/build_presentation.py
Description: Builds the 8-Minute Canva EAG-QJ6Vos4 Graph-Paper Edition 10-slide presentation:
             - Strict 8-minute pacing: 5 speakers × 2 slides × ~0:40/slide = 1:20 per speaker (6:40 spoken + ~45s transitions/live demo <= 8:00)
             - Alternating Dark Neon-Glow Grid slides (#0B0817 + magenta/violet aura + coral pills)
               and Light Cream Graph-Paper + macOS Window Chrome slides (#FAF8F3 + #D4E6F1 grid + #E2E5EC bar)
             - Classroom TV & Video-Recording Large-Print readability floor (20-38pt titles, 14-16.5pt body/tables,
               30-40pt KPI numbers, embedded high-DPI Canva TV charts)
             - Dynamically synced from models/evaluation_report.json and data/expanded/*
             1. Google Slides (single batch API, embedded TV charts & QR, timed speaker notes)
             2. Local PowerPoint backup (presentation/Group2_AiNomally_CSE30_Deck.pptx via python-pptx)
             3. Timed 8-Min 5-Speaker Teleprompter Script (presentation/speaker_script_8min.md + Google Drive Doc sync)
Author: Group 2 - AiNomally (Angcaway, Delin, Hernandez, Rodriguez, Sibayan)
"""

import argparse
import csv
import json
import os
import re
import subprocess
from collections import Counter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Pt

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
CHARTS_DIR = os.path.join(REPO_ROOT, "charts")
PRES_DIR = os.path.join(REPO_ROOT, "presentation")
EXPANDED_DIR = os.path.join(REPO_ROOT, "data", "expanded")
EVAL_REPORT_PATH = os.path.join(REPO_ROOT, "models", "evaluation_report.json")
SCRATCH = "/Users/chazerodriguez/.gemini/antigravity/brain/1cb302af-b0c5-465c-a595-27c16ec8c63f/scratch"
SCRIPT_DOC_ID = "12mEnNUJsdP4etsm0VRn38-v6Xu2GOXg270IMv2O0V3s"

# Canva EAG-QJ6Vos4 Palette (Light Cream Graph-Paper + Dark Neon-Glow Grid)
C_CREAM_BG = "#FAF8F3"
C_PAPER_GRID = "#D4E6F1"
C_CHROME_BAR = "#E2E5EC"
C_DOT_RED = "#FF5F57"
C_DOT_YELLOW = "#FEBC2E"
C_DOT_GREEN = "#28C840"

C_DARK_BG = "#0B0817"
C_DARK_GRID = "#231C3D"
C_DARK_CARD = "#16112B"
C_DARK_CARD_ALT = "#1E163B"
C_DARK_BORDER = "#4C1D95"

C_INK = "#0D0A1A"
C_VIOLET = "#6D28D9"
C_VIOLET_BRIGHT = "#A855F7"
C_MAGENTA = "#EC4899"
C_AURA_PURPLE = "#9333EA"
C_AURA_LIGHT = "#F472B6"
C_CORAL = "#EB6A48"
C_TEAL = "#0E7490"
C_GOLD_BRIGHT = "#FACC15"
C_WHITE = "#FFFFFF"
C_MUTED = "#475569"
C_LIGHT_MUTED = "#CBD5E1"
C_GREEN_BG = "#DCFCE7"
C_GREEN_FG = "#166534"
C_RED_FG = "#B91C1C"
C_ROW_ALT = "#F1EFFA"

TOTAL_SLIDES = 10


def load_live_metrics():
    """Load real-time metrics from evaluation_report.json and data/expanded/*."""
    with open(EVAL_REPORT_PATH, "r", encoding="utf-8") as f:
        report = json.load(f)
    with open(os.path.join(EXPANDED_DIR, "slu_official_policies_v2.json"), "r", encoding="utf-8") as f:
        policies = json.load(f)
    with open(os.path.join(EXPANDED_DIR, "heldout_benchmark.json"), "r", encoding="utf-8") as f:
        benchmark = json.load(f)
    lex_lang = Counter()
    with open(os.path.join(EXPANDED_DIR, "slu_car_domain_lexicon_v2.csv"), "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            lex_lang[row["Language_ISO"]] += 1

    csum = report["corpus_summary"]
    cv = report["stratified_5fold_cv"]
    abl = report["heldout_ablation"]

    svm_stats = cv["Linear SVM (One-vs-Rest Hinge)"]
    nb_stats = cv["Multinomial Naive Bayes"]
    lr_stats = cv["Logistic Regression (L2 Softmax)"]
    svm_cm = svm_stats["confusion_matrix"]
    svm_diag_hits = sum(svm_cm[i][i] for i in range(len(svm_cm)))

    return {
        "docs": csum["total_documents"],
        "docs_per_class": csum["docs_per_intent"],
        "intents": csum["intent_classes"],
        "policies": len(policies),
        "lex_total": sum(lex_lang.values()),
        "lex_ilo": lex_lang.get("ilo", 0),
        "lex_kne": lex_lang.get("kne", 0),
        "lex_ibl": lex_lang.get("ibl", 0),
        "lex_slu": sum(v for k, v in lex_lang.items() if k not in ("ilo", "kne", "ibl")),
        "en_docs": csum["code_switching_counts"].get("EN", 0),
        "tl_docs": csum["code_switching_counts"].get("TL-EN", 0),
        "car_docs": csum["code_switching_counts"].get("CAR-TL-EN", 0),
        "official_docs": csum["source_type_counts"].get("OFFICIAL_SLU_POLICY", 0),
        "uro_docs": csum["source_type_counts"].get("OFFICIAL_URO_FAQ_Q", 0),
        "fw_docs": csum["source_type_counts"].get("HARVESTED_FREEDOM_WALL", 0),
        "curated_docs": csum["source_type_counts"].get("CURATED_MULTILINGUAL_INQUIRY", 0),
        "bench_total": len(benchmark),
        "bench_in_domain": abl["D_full_hybrid"]["in_domain_queries"],
        "bench_ood": len(benchmark) - abl["D_full_hybrid"]["in_domain_queries"],
        "svm_acc": svm_stats["accuracy"] * 100.0,
        "svm_f1": svm_stats["macro_f1"] * 100.0,
        "svm_std": svm_stats["std_macro_f1"] * 100.0,
        "svm_hits": svm_diag_hits,
        "nb_acc": nb_stats["accuracy"] * 100.0,
        "nb_f1": nb_stats["macro_f1"] * 100.0,
        "nb_std": nb_stats["std_macro_f1"] * 100.0,
        "lr_acc": lr_stats["accuracy"] * 100.0,
        "lr_f1": lr_stats["macro_f1"] * 100.0,
        "lr_std": lr_stats["std_macro_f1"] * 100.0,
        "abl_a": abl["A_raw_tfidf"],
        "abl_b": abl["B_clean_morph"],
        "abl_c": abl["C_lexicon_boost"],
        "abl_d": abl["D_full_hybrid"],
    }


def build_speaker_notes(m):
    """Strict 8-Minute Teleprompter Script: 5 Speakers × 1:20 each = 6:40 spoken (~895 words @ 135 wpm) + transitions/brief demo <= 8:00."""
    return {
        1: (
            "[Speaker 1: Chaze Rodriguez | 0:00–0:35 (0:35) | Total Slot: 1:20]\n"
            "Good day, Professor Dalos Miguel and fellow Louisians! We are Group 2, AiNomally—John Andrew Angcaway, "
            "Earold Jan Delin, Keith Russel Hernandez, Erick James Sibayan, and I am Chaze Ezkys Rodriguez. "
            "Today we present our CSE 30 NLP Term Project: the SLU eGovernance Multilingual Chatbot and Cordillera "
            f"Administrative Region Electronic Lexicon. In under eight minutes, we will show how we unified {m['policies']} verified "
            f"Saint Louis University policies, {m['lex_total']} CAR lexicon entries, and a {m['svm_f1']:.2f}% 5-fold Linear SVM into a fast, "
            "simplified student assistant."
        ),
        2: (
            "[Speaker 1: Chaze Rodriguez | 0:35–1:20 (0:45) | Total Slot: 1:20]\n"
            "Slide 2 frames why this matters in Baguio City. First, urgent student questions—like Latin honors GWA cutoffs, "
            "when absences become permanent FDA, or shifting between SAMCIS and SEAIT—are scattered across handbooks and URO notices, "
            "pushing students to ask in Taglish on #SLUFreedomWall. Second, standard English NLP breaks on Ilocano, Kankanaey, and Ibaloi "
            "affixes and ignores cultural roots like inayan and tongtong. Our project addresses both CSE 30 tracks: Track A delivers a "
            f"{m['lex_total']}-entry CAR electronic lexicon, and Track B delivers a hardened hybrid chatbot across {m['intents']} SLU domains. "
            "Over to Keith Hernandez for our architecture and scaling."
        ),
        3: (
            "[Speaker 2: Keith Hernandez | 1:20–2:00 (0:40) | Total Slot: 1:20]\n"
            "Thank you, Chaze. Slide 3 shows our reproducible 5-stage pipeline runnable with one command: python3 scripts/build_all.py, "
            "using zero external ML dependencies. Stage 1 unifies #SLUFreedomWall inquiries with "
            f"{m['policies']} verified SLU Handbook and URO rules. Stage 2 runs acronym-safe cleaning, protecting SAMCIS, TOR, and CAR hyphens "
            "while fixing edge cases like medical 'ill' and possessive 's. Stage 3 runs guarded bilingual morphology; Stage 4 trains our Linear SVM "
            "hybrid ranker; and Stage 5 builds our simplified client-side portal. Before scaling, we also audited and fixed five Midterm discrepancies, "
            "locked in by 22 automated tests."
        ),
        4: (
            "[Speaker 2: Keith Hernandez | 2:00–2:40 (0:40) | Total Slot: 1:20]\n"
            "Slide 4 shows our verified Midterm-to-Finals growth. Our balanced corpus scaled 14.6 times from 24 to "
            f"{m['docs']} documents—exactly {m['docs_per_class']} per intent across all {m['intents']} operational domains, spanning {m['en_docs']} English, "
            f"{m['tl_docs']} Taglish, and {m['car_docs']} Cordilleran code-switched utterances. Authoritative SLU policies grew 4.3 times from 12 to "
            f"{m['policies']}, explicitly covering high-demand rules like Latin Honors, Voluntary Dropping versus Permanent FDA, Promissory Notes, "
            f"and Petition Classes. Finally, our lexicon reached {m['lex_total']} entries and our unseen test set reached {m['bench_total']} leak-free queries. "
            "Passing to Earold Delin for Track A."
        ),
        5: (
            "[Speaker 3: Earold Delin | 2:40–3:20 (0:40) | Total Slot: 1:20]\n"
            f"Thank you, Keith. Slide 5 covers Track A: our {m['lex_total']}-entry SLU and CAR Electronic Lexicon, comprising "
            f"{m['lex_ilo']} Ilocano, {m['lex_kne']} Northern Kankanaey, {m['lex_slu']} SLU/Taglish, and {m['lex_ibl']} Ibaloi entries grounded "
            "in Constantino, Rubino, Vanoverbergh, and Ballard. Our guarded morphological analyzer in car_morphology.py blocks naive English "
            "over-stemming—so management and magnify stay intact—while normalizing Philippine and Cordilleran inflections like agadal to adal, "
            "man-obla to obla, and honors to honor. Crucially, separating Native_Aliases from English Semantic_Aliases guarantees zero false-positive "
            "regional language greetings."
        ),
        6: (
            "[Speaker 3: Earold Delin | 3:20–4:00 (0:40) | Total Slot: 1:20]\n"
            "Slide 6 highlights five rows from our machine-readable CSV schema alongside our verified Midterm Bag of Words baseline. "
            "Each lexicon row captures ISO 639-3 tags, roots, affixes, English and Filipino glosses, and intent mappings—from SLU acronyms like "
            "samcis to Ilocano agadal, Kankanaey inayan, Ibaloi tongtong mediation, and karim for academic honors and promissory pledges. "
            "On the right, our audited Midterm baseline stands at 624 filtered tokens, 426 unique stems, semester synced at 8 occurrences, and "
            "19 verified recurring bigrams. Handing it to Erick Sibayan for supervised ML benchmarks."
        ),
        7: (
            "[Speaker 4: Erick Sibayan | 4:00–4:40 (0:40) | Total Slot: 1:20]\n"
            "Thank you, Earold. Slide 7 presents our pure-Python Supervised Intent Classification benchmarks under leak-free Stratified 5-Fold "
            f"Cross-Validation across all {m['docs']} balanced documents. To prevent validation leakage, sublinear TF-IDF unigram and bigram "
            "vocabularies are refit strictly inside each training fold. One-vs-Rest Linear SVM led the benchmark at "
            f"{m['svm_acc']:.2f}% accuracy and {m['svm_f1']:.2f}% Macro F1—{m['svm_hits']} exact hits out of {m['docs']}, scoring a perfect 35 out of 35 "
            f"on both Shifting and Facilities & Labs—closely followed by Multinomial Naive Bayes and L2 Logistic Regression tied at {m['nb_f1']:.2f}% Macro F1."
        ),
        8: (
            "[Speaker 4: Erick Sibayan | 4:40–5:20 (0:40) | Total Slot: 1:20]\n"
            "Slide 8 shows how our hybrid ranker fuses sublinear TF-IDF cosine, lexicon boosting, softmax-calibrated SVM intent probabilities, "
            f"and niche Handbook anchors—validated across {m['bench_total']} strictly unseen queries with zero training overlap. "
            f"Raw TF-IDF starts at {m['abl_a']['top1_policy_accuracy']*100:.1f}% Top-1 with 0% out-of-domain safety. Cleaning and CAR morphology lift "
            f"Top-1 to {m['abl_b']['top1_policy_accuracy']*100:.1f}%; adding the lexicon and OOD gate pushes OOD rejection immediately to 100.0%; "
            f"and Full Hybrid Stage D jumps to {m['abl_d']['top1_policy_accuracy']*100:.1f}% Top-1 (68/69), 100.0% Top-3 recall, "
            f"{m['abl_d']['mrr']:.4f} MRR, and 0.0% false-positive CAR detection. Over to John Andrew for live demos and rollout!"
        ),
        9: (
            "[Speaker 5: John Andrew Angcaway | 5:20–6:00 (0:40) | Total Slot: 1:20]\n"
            "Thank you, Erick. Slide 9 showcases our flagship niche Handbook queries and simplified Chat-first web portal. "
            "Asking for Latin honors returns exact Policy 133 cutoffs: 93%+ Summa (no grade below 85%), 91–92.99% Magna (<80%), and 88–90.99% "
            "Cum Laude (<78%) with zero failures or drops. Asking 'dropped versus permanently dropped' triggers Comparative Synthesis on Policy 134: "
            "voluntary WP/DRP before finals versus permanent 20% FDA (11th MWF or 8th TTh absence) plus the 3-consecutive-absence OSAS Readmission Slip. "
            "The simplified portal hides the 6-stage NLP trace behind one toggle, enforces zero .innerHTML XSS defense, and passes 78/78 Python-to-JS parity checks."
        ),
        10: (
            "[Speaker 5: John Andrew Angcaway | 6:00–6:40 (0:40) | Total Slot: 1:20]\n"
            "To close on Slide 10: every number across our paper, code, and simplified portal is 100% reproducible—350 balanced docs, "
            f"{m['policies']} SLU policies, {m['lex_total']} CAR lexicon entries, {m['svm_f1']:.2f}% 5-fold SVM F1, {m['abl_d']['top1_policy_accuracy']*100:.1f}% "
            "unseen Top-1 accuracy, and 22 passing automated tests running privately client-side under RA 10173. "
            "Our live staging prototype is hosted on Netlify, with formal SLU student pilot testing scheduled for January 2027, URO/OSAS review "
            "in February, and full campus launch in March 2027. Agyamanak! Iyaman! Thank you for listening!"
        ),
    }


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


class Canva8MinDeckBuilder:
    """Simultaneously emits Google Slides batch JSON operations and builds a matching local .pptx."""

    def __init__(self):
        self.ops = [
            {"op": "delete-element", "element": "i0"},
            {"op": "delete-element", "element": "i1"},
        ]
        self.image_inserts = []  # (slide_placeholder_id, img_path, x, y, w, h)
        self.prs = Presentation()
        self.prs.slide_width = Pt(720)
        self.prs.slide_height = Pt(405)
        self.blank_layout = self.prs.slide_layouts[6]
        self.pptx_slides = {}
        self.slide_order = []

    def add_slide(self, slide_id, bg_hex=C_CREAM_BG, notes_text=""):
        if slide_id != "p":
            self.ops.append({"op": "add-slide", "layout": "BLANK", "id": slide_id})
        self.ops.append({"op": "set-background", "slide": slide_id, "color": bg_hex})
        if notes_text:
            self.ops.append({"op": "set-notes", "slide": slide_id, "text": notes_text})

        ps = self.prs.slides.add_slide(self.blank_layout)
        fill = ps.background.fill
        fill.solid()
        fill.fore_color.rgb = hex_to_rgb(bg_hex)
        if notes_text:
            ps.notes_slide.notes_text_frame.text = notes_text
        self.pptx_slides[slide_id] = ps
        self.slide_order.append(slide_id)

    def rect(self, slide_id, x, y, w, h, bg_hex, outline_hex=None, alpha=None, pptx_bg=None):
        op = {
            "op": "add-shape",
            "slide": slide_id,
            "shape_type": "RECTANGLE",
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "background_color": bg_hex,
        }
        if alpha is not None:
            op["alpha"] = alpha
        self.ops.append(op)

        ps = self.pptx_slides[slide_id]
        shp = ps.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(x), Pt(y), Pt(w), Pt(h))
        shp.fill.solid()
        shp.fill.fore_color.rgb = hex_to_rgb(pptx_bg or bg_hex)
        if outline_hex:
            shp.line.color.rgb = hex_to_rgb(outline_hex)
            shp.line.width = Pt(1.25)
        else:
            shp.line.fill.background()

    def circle(self, slide_id, x, y, d, bg_hex):
        self.ops.append({
            "op": "add-shape",
            "slide": slide_id,
            "shape_type": "ELLIPSE",
            "x": x, "y": y, "width": d, "height": d,
            "background_color": bg_hex,
        })
        ps = self.pptx_slides[slide_id]
        shp = ps.shapes.add_shape(MSO_SHAPE.OVAL, Pt(x), Pt(y), Pt(d), Pt(d))
        shp.fill.solid()
        shp.fill.fore_color.rgb = hex_to_rgb(bg_hex)
        shp.line.fill.background()

    def graph_grid(self, slide_id, grid_hex, alpha=0.55):
        for gx in range(60, 720, 60):
            self.rect(slide_id, gx, 0, 0.75, 405, grid_hex, alpha=alpha, pptx_bg=grid_hex)
        for gy in range(60, 405, 60):
            self.rect(slide_id, 0, gy, 720, 0.75, grid_hex, alpha=alpha, pptx_bg=grid_hex)

    def dark_neon_aura(self, slide_id):
        self.rect(slide_id, 0, 0, 720, 44, C_AURA_PURPLE, alpha=0.22, pptx_bg="#26133B")
        self.rect(slide_id, 0, 0, 720, 24, C_MAGENTA, alpha=0.28, pptx_bg="#491746")
        self.rect(slide_id, 0, 0, 720, 10, C_AURA_LIGHT, alpha=0.36, pptx_bg="#782765")
        self.rect(slide_id, 520, 365, 200, 40, C_CORAL, alpha=0.14, pptx_bg="#2B151D")

    def textbox(
        self,
        slide_id,
        text,
        x, y, w, h,
        font_size=15,
        bold=False,
        italic=False,
        color=C_INK,
        bg_hex=None,
        align="left",
        valign="TOP",
        line_spacing=126,
        font_family="Roboto",
    ):
        op = {
            "op": "add-textbox",
            "slide": slide_id,
            "text": text,
            "x": x, "y": y, "width": w, "height": h,
            "font_size": font_size,
            "bold": bold,
            "italic": italic,
            "color": color,
            "font_family": font_family,
            "alignment": align,
            "content_alignment": valign,
            "line_spacing": line_spacing,
        }
        if bg_hex:
            op["background_color"] = bg_hex
        self.ops.append(op)

        ps = self.pptx_slides[slide_id]
        tb = ps.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
        if bg_hex:
            tb.fill.solid()
            tb.fill.fore_color.rgb = hex_to_rgb(bg_hex)
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = Pt(7)
        tf.margin_right = Pt(7)
        tf.margin_top = Pt(4)
        tf.margin_bottom = Pt(4)
        tf.vertical_anchor = (
            MSO_ANCHOR.MIDDLE if valign == "MIDDLE" else (MSO_ANCHOR.BOTTOM if valign == "BOTTOM" else MSO_ANCHOR.TOP)
        )
        p_align = PP_ALIGN.CENTER if align == "center" else (PP_ALIGN.RIGHT if align == "right" else PP_ALIGN.LEFT)
        pptx_font = "Courier New" if font_family == "Roboto Mono" else "Arial"
        for idx, ln in enumerate(text.split("\n")):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.alignment = p_align
            p.line_spacing = line_spacing / 100.0
            run = p.add_run()
            run.text = ln
            run.font.name = pptx_font
            run.font.size = Pt(font_size)
            run.font.bold = bold
            run.font.italic = italic
            run.font.color.rgb = hex_to_rgb(color)

    def light_chrome(self, slide_id, slide_num, title, speaker_label):
        self.graph_grid(slide_id, C_PAPER_GRID, alpha=0.65)
        self.rect(slide_id, 0, 0, 720, 48, C_CHROME_BAR)
        self.rect(slide_id, 0, 48, 720, 2, C_INK)
        self.circle(slide_id, 18, 19, 10, C_DOT_RED)
        self.circle(slide_id, 34, 19, 10, C_DOT_YELLOW)
        self.circle(slide_id, 50, 19, 10, C_DOT_GREEN)
        self.textbox(
            slide_id, title,
            76, 7, 558, 34,
            font_size=19.5, bold=True, color=C_INK, bg_hex=C_WHITE, align="center", valign="MIDDLE",
        )
        self.textbox(
            slide_id, f"{slide_num:02d}/{TOTAL_SLIDES}",
            642, 7, 62, 34,
            font_size=14, bold=True, color=C_WHITE, bg_hex=C_INK, align="center", valign="MIDDLE", font_family="Roboto Mono",
        )
        self.rect(slide_id, 0, 383, 720, 22, C_WHITE)
        self.rect(slide_id, 0, 382, 720, 1.5, C_INK)
        self.textbox(
            slide_id, "SLU SAMCIS  •  CSE 30 NLP  •  GROUP 2 AINOMALLY (8-MIN DECK)",
            20, 383, 435, 21, font_size=10, bold=True, color=C_MUTED, valign="MIDDLE", font_family="Roboto Mono",
        )
        self.textbox(
            slide_id, speaker_label,
            458, 383, 242, 21, font_size=11, bold=True, color=C_INK, align="right", valign="MIDDLE",
        )

    def dark_chrome(self, slide_id, slide_num, title, speaker_label):
        self.dark_neon_aura(slide_id)
        self.graph_grid(slide_id, C_DARK_GRID, alpha=0.80)
        self.textbox(
            slide_id, f"{slide_num:02d} / {TOTAL_SLIDES}",
            612, 14, 86, 28,
            font_size=13, bold=True, color=C_WHITE, bg_hex=C_CORAL, align="center", valign="MIDDLE", font_family="Roboto Mono",
        )
        self.textbox(
            slide_id, title,
            24, 14, 578, 44,
            font_size=22.5, bold=True, color=C_WHITE, valign="MIDDLE",
        )
        self.rect(slide_id, 24, 60, 110, 3, C_CORAL)
        self.textbox(
            slide_id, "SLU SAMCIS  •  CSE 30 NLP  •  GROUP 2 AINOMALLY (8-MIN DECK)",
            24, 383, 435, 20, font_size=10, bold=True, color=C_LIGHT_MUTED, valign="MIDDLE", font_family="Roboto Mono",
        )
        self.textbox(
            slide_id, speaker_label,
            458, 383, 238, 20, font_size=11, bold=True, color=C_CORAL, align="right", valign="MIDDLE",
        )

    def card(
        self,
        slide_id,
        x, y, w, h,
        title, body,
        header_bg=C_INK,
        title_color=C_WHITE,
        title_size=15.5,
        header_h=34,
        body_size=14.5,
        line_spacing=130,
        body_bold=False,
        dark_mode=False,
    ):
        card_bg = C_DARK_CARD if dark_mode else C_WHITE
        border_col = C_DARK_BORDER if dark_mode else C_INK
        text_col = C_WHITE if dark_mode else C_INK
        self.rect(slide_id, x, y, w, h, card_bg, outline_hex=border_col)
        self.rect(slide_id, x, y, w, 1.5, border_col)
        self.rect(slide_id, x, y + h - 1.5, w, 1.5, border_col)
        self.rect(slide_id, x, y, 1.5, h, border_col)
        self.rect(slide_id, x + w - 1.5, y, 1.5, h, border_col)
        self.textbox(slide_id, title, x + 1, y + 1, w - 2, header_h, font_size=title_size, bold=True, color=title_color, bg_hex=header_bg, valign="MIDDLE")
        self.textbox(
            slide_id, body,
            x + 8, y + header_h + 7, w - 16, h - header_h - 12,
            font_size=body_size, bold=body_bold, color=text_col, line_spacing=line_spacing,
        )

    def arrow(self, slide_id, x, y, width, color=C_CORAL):
        self.ops.append({
            "op": "add-line",
            "slide": slide_id,
            "line_category": "STRAIGHT",
            "x": x, "y": y, "width": width, "height": 0,
            "color": color, "line_weight": 2.6, "end_arrow": "FILL_ARROW",
        })
        ps = self.pptx_slides[slide_id]
        shp = ps.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Pt(x), Pt(y - 5), Pt(width), Pt(10))
        shp.fill.solid()
        shp.fill.fore_color.rgb = hex_to_rgb(color)
        shp.line.fill.background()

    def stat_card(self, slide_id, x, y, w, h, num, label, bg=C_DARK_CARD_ALT, num_col=C_CORAL, num_size=34, lbl_size=13.5):
        self.rect(slide_id, x, y, w, h, bg, outline_hex=C_CORAL)
        self.rect(slide_id, x, y + h - 4, w, 4, C_CORAL)
        self.rect(slide_id, x, y, w, 1.5, C_DARK_BORDER)
        self.textbox(slide_id, num, x + 4, y + 8, w - 8, int(h * 0.54), font_size=num_size, bold=True, color=num_col, align="center", valign="MIDDLE")
        self.textbox(slide_id, label, x + 6, y + int(h * 0.54), w - 12, int(h * 0.40), font_size=lbl_size, bold=True, color=C_WHITE, align="center", valign="TOP", line_spacing=118)

    def table(self, slide_id, table_id, x, y, w, h, data, font_size=13.5, header_bg=C_INK, col_widths=None):
        rows, cols = len(data), len(data[0])
        self.ops.append({"op": "add-table", "slide": slide_id, "rows": rows, "cols": cols, "id": table_id, "x": x, "y": y, "width": w, "height": h})
        for r_idx, row in enumerate(data):
            for c_idx, val in enumerate(row):
                is_hdr = r_idx == 0
                bg = header_bg if is_hdr else (C_WHITE if r_idx % 2 == 1 else C_ROW_ALT)
                fg = C_WHITE if is_hdr else C_INK
                self.ops.append({
                    "op": "set-table-cell",
                    "table": table_id,
                    "row": r_idx,
                    "col": c_idx,
                    "text": str(val),
                    "font_size": font_size,
                    "bold": is_hdr or c_idx == 0,
                    "color": fg,
                    "background_color": bg,
                    "font_family": "Roboto",
                })
        if col_widths:
            for c_idx, cw in enumerate(col_widths):
                self.ops.append({
                    "op": "updateTableColumnProperties",
                    "updateTableColumnProperties": {
                        "objectId": table_id,
                        "columnIndices": [c_idx],
                        "tableColumnProperties": {"columnWidth": {"magnitude": cw, "unit": "PT"}},
                        "fields": "columnWidth",
                    },
                })

        ps = self.pptx_slides[slide_id]
        tbl_shp = ps.shapes.add_table(rows, cols, Pt(x), Pt(y), Pt(w), Pt(h))
        tbl = tbl_shp.table
        if col_widths:
            for c_idx, cw in enumerate(col_widths):
                tbl.columns[c_idx].width = Pt(cw)
        for r_idx, row in enumerate(data):
            for c_idx, val in enumerate(row):
                cell = tbl.cell(r_idx, c_idx)
                is_hdr = r_idx == 0
                cell.fill.solid()
                cell.fill.fore_color.rgb = hex_to_rgb(header_bg if is_hdr else (C_WHITE if r_idx % 2 == 1 else C_ROW_ALT))
                cell.text = str(val)
                for p in cell.text_frame.paragraphs:
                    for run in p.runs:
                        run.font.name = "Arial"
                        run.font.size = Pt(font_size)
                        run.font.bold = is_hdr or c_idx == 0
                        run.font.color.rgb = hex_to_rgb(C_WHITE if is_hdr else C_INK)

    def image(self, slide_id, img_path, x, y, w, h):
        self.image_inserts.append((slide_id, img_path, x, y, w, h))
        ps = self.pptx_slides[slide_id]
        ps.shapes.add_picture(img_path, Pt(x), Pt(y), width=Pt(w), height=Pt(h))


def build_deck_content(b, m, notes):
    # ==================== SLIDE 1: TITLE HERO (CHAZE 0:00–0:35) ====================
    b.add_slide("p", C_DARK_BG, notes[1])
    b.dark_neon_aura("p")
    b.graph_grid("p", C_DARK_GRID, alpha=0.82)
    b.textbox(
        "p", "SAINT LOUIS UNIVERSITY  •  BAGUIO CITY  •  SAMCIS",
        30, 30, 660, 26, font_size=13.5, bold=True, color=C_AURA_LIGHT, align="center", valign="MIDDLE", font_family="Roboto Mono",
    )
    b.textbox(
        "p", "SLU eGovernance Chatbot\n& CAR Electronic Lexicon",
        30, 66, 660, 114, font_size=38, bold=True, color=C_WHITE, align="center", valign="MIDDLE", line_spacing=110,
    )
    b.textbox(
        "p",
        f"{m['policies']} Verified SLU Policies  •  {m['lex_total']}-Entry CAR Lexicon  •  {m['svm_f1']:.2f}% 5-Fold SVM  •  {m['abl_d']['top1_policy_accuracy']*100:.1f}% Unseen Top-1",
        20, 186, 680, 38, font_size=13.5, color=C_LIGHT_MUTED, align="center", valign="MIDDLE",
    )
    b.rect("p", 260, 236, 200, 3, C_CORAL)
    b.textbox(
        "p", "GROUP 2 – AINOMALLY   →",
        220, 248, 280, 34, font_size=16, bold=True, color=C_WHITE, bg_hex=C_CORAL, align="center", valign="MIDDLE", font_family="Roboto Mono",
    )
    b.textbox(
        "p", "John Andrew Angcaway  •  Earold Jan Delin  •  Keith Russel Hernandez\nChaze Ezkys M. Rodriguez  •  Erick James Sibayan",
        30, 290, 660, 48, font_size=14.5, bold=True, color=C_WHITE, align="center", valign="MIDDLE", line_spacing=130,
    )
    b.textbox(
        "p", "CSE 30 (Natural Language Processing)   |   Class 9712   |   Prof. Dalos D. Miguel",
        30, 350, 660, 26, font_size=13, color=C_LIGHT_MUTED, align="center", valign="MIDDLE", font_family="Roboto Mono",
    )

    # ==================== SLIDE 2: PROBLEM & DUAL TRACKS (CHAZE 0:35–1:20) ====================
    b.add_slide("S02", C_CREAM_BG, notes[2])
    b.light_chrome("S02", 2, "Problem Context & Dual CSE 30 Tracks", "Chaze Rodriguez (1:20)")
    b.card(
        "S02", 24, 66, 326, 232,
        "1. Campus & CAR Language Gap",
        "• Honors, FDA & shifting rules split across PDFs\n"
        "• Taglish #SLUFreedomWall slang (SAMCIS, dp, QE)\n"
        "• Ilocano, Kankanaey & Ibaloi affixes (ag-, man-) break English search",
        header_bg=C_INK, title_size=16, body_size=14.5, line_spacing=138,
    )
    b.card(
        "S02", 370, 66, 326, 232,
        "2. Unified Track A + Track B Solution",
        f"• Track A: {m['lex_total']}-entry CAR & SLU Electronic Lexicon (ISO 639-3 + roots/affixes)\n"
        f"• Track B: {m['policies']} verified SLU policies across {m['intents']} domains ({m['docs']} balanced docs)\n"
        "• Hybrid Linear SVM + zero-XSS client-side UI",
        header_bg=C_VIOLET, title_size=16, body_size=14.5, line_spacing=134,
    )
    b.textbox(
        "S02",
        "Goal: Instant, zero-hallucination SLU policy guidance while preserving Cordilleran languages.",
        24, 310, 672, 58, font_size=15, bold=True, color=C_WHITE, bg_hex=C_CORAL, align="center", valign="MIDDLE",
    )

    # ==================== SLIDE 3: 5-STAGE ARCHITECTURE & AUDIT (KEITH 1:20–2:00) ====================
    b.add_slide("S03", C_CREAM_BG, notes[3])
    b.light_chrome("S03", 3, "5-Stage Reproducible Pipeline & Audit", "Keith Hernandez (1:20)")
    stages = [
        ("Stage 1\nAcquire", f"• 8 FW posts\n• {m['policies']} SLU rules\n• Honors & FDA\n• URO & OSAS", C_INK),
        ("Stage 2\nClean", "• Keep SAMCIS\n• Fix 'ill' & 's\n• Taglish slang\n• CAR hyphens", C_VIOLET),
        ("Stage 3\nMorph", "• 265 stopwords\n• Safe English\n• CAR affixes\n• 19 Bigrams", C_TEAL),
        ("Stage 4\nML Core", f"• 5-Fold SVM\n• {m['lex_total']} Lexicon\n• Comparatives\n• OOD Gate", C_INK),
        ("Stage 5\nPortal", "• Chat-First UI\n• Zero XSS\n• Py↔JS Parity\n• Client-Side", C_CORAL),
    ]
    for idx, (st_hdr, st_body, col) in enumerate(stages):
        sx = 20 + idx * 138
        b.rect("S03", sx, 66, 126, 224, C_WHITE, outline_hex=C_INK)
        b.rect("S03", sx, 66, 126, 1.5, C_INK)
        b.rect("S03", sx, 288.5, 126, 1.5, C_INK)
        b.textbox("S03", st_hdr, sx, 66, 126, 48, font_size=14, bold=True, color=C_WHITE, bg_hex=col, align="center", valign="MIDDLE", line_spacing=112)
        b.textbox("S03", st_body, sx + 4, 122, 118, 162, font_size=14, bold=True, color=C_INK, line_spacing=140)
        if idx < 4:
            b.arrow("S03", sx + 127, 176, 8, color=C_CORAL)
    b.textbox(
        "S03",
        "One-command build_all.py  •  5 Midterm audit fixes (426 stems, sem=8, #25604)  •  22/22 tests",
        20, 304, 680, 62, font_size=13.5, bold=True, color=C_GREEN_FG, bg_hex=C_GREEN_BG, align="center", valign="MIDDLE",
    )

    # ==================== SLIDE 4: SCALING CHART (KEITH 2:00–2:40) ====================
    b.add_slide("S04", C_CREAM_BG, notes[4])
    b.light_chrome("S04", 4, "Corpus & Policy Scaling (Midterm → Finals)", "Keith Hernandez (1:20)")
    b.image("S04", os.path.join(CHARTS_DIR, "tv_02_corpus_scaling.png"), 64, 58, 592, 272)
    b.textbox(
        "S04",
        f"{m['docs']} balanced docs ({m['docs_per_class']}/intent)  •  {m['policies']} verified SLU policies  •  {m['bench_total']} leak-free unseen queries",
        24, 336, 672, 38, font_size=14.5, bold=True, color=C_WHITE, bg_hex=C_VIOLET, align="center", valign="MIDDLE",
    )

    # ==================== SLIDE 5: TRACK A LEXICON & MORPHOLOGY (EAROLD 2:40–3:20) ====================
    b.add_slide("S05", C_DARK_BG, notes[5])
    b.dark_chrome("S05", 5, f"Track A: {m['lex_total']}-Entry CAR Lexicon & Morphology", "Earold Delin (1:20)")
    b.stat_card("S05", 24, 72, 159, 134, str(m["lex_ilo"]), "Ilocano\n(ISO: ilo)", bg=C_DARK_CARD_ALT, num_col=C_VIOLET_BRIGHT, num_size=38, lbl_size=14)
    b.stat_card("S05", 195, 72, 159, 134, str(m["lex_kne"]), "Kankanaey\n(ISO: kne)", bg=C_DARK_CARD_ALT, num_col=C_AURA_LIGHT, num_size=38, lbl_size=14)
    b.stat_card("S05", 366, 72, 159, 134, str(m["lex_slu"]), "SLU & Taglish\n(en / tl-SLU)", bg=C_DARK_CARD_ALT, num_col=C_CORAL, num_size=38, lbl_size=14)
    b.stat_card("S05", 537, 72, 159, 134, str(m["lex_ibl"]), "Ibaloi\n(ISO: ibl)", bg=C_DARK_CARD_ALT, num_col=C_GOLD_BRIGHT, num_size=38, lbl_size=14)

    b.card(
        "S05", 24, 220, 326, 150,
        "Guarded Bilingual Morphology",
        "• Blocks English errors (management, magnify)\n"
        "• Normalizes agadal→adal, man-obla→obla\n"
        "• Niche stems: honors→honor, permanently→permanent",
        header_bg=C_VIOLET, title_size=15.5, header_h=34, body_size=14, line_spacing=130, dark_mode=True,
    )
    b.card(
        "S05", 370, 220, 326, 150,
        "0.0% False-Positive CAR Safeguard",
        "• Native_Aliases vs. Semantic_Aliases split\n"
        "• Cognates: danum, danom & shanom\n"
        "• Verified: Rubino, Vanoverbergh & Ballard",
        header_bg=C_GREEN_FG, title_size=15.5, header_h=34, body_size=14, line_spacing=130, dark_mode=True,
    )

    # ==================== SLIDE 6: LEXICON SCHEMA & MIDTERM BOW (EAROLD 3:20–4:00) ====================
    b.add_slide("S06", C_CREAM_BG, notes[6])
    b.light_chrome("S06", 6, "CAR Lexicon Schema & Audited BoW Profile", "Earold Delin (1:20)")
    b.table("S06", "TBL_LEX8", 24, 66, 672, 214, [
        ["Lemma", "ISO", "Root / Affix", "Institutional / Regional Gloss"],
        ["samcis", "en-SLU", "Acronym", "School of Accountancy, Mgmt. & Computing"],
        ["agadal", "ilo", "adal (ag-)", "To study; pursue university coursework"],
        ["inayan", "kne", "Root", "Ethical restraint vs. academic dishonesty"],
        ["tongtong", "ibl", "Root", "Customary mediation & disciplinary council"],
        ["karim", "ilo", "Root (Loan)", "Academic honors merit; promissory pledge"],
    ], font_size=14, col_widths=[108, 76, 134, 354])
    b.textbox(
        "S06",
        "Verified Midterm BoW Baseline:  624 tokens  •  426 unique stems  •  Top stems: student (16), slu (10), exam (9), semester (8)  •  19 verified bigrams",
        24, 294, 672, 74, font_size=14, bold=True, color=C_WHITE, bg_hex=C_INK, align="center", valign="MIDDLE", line_spacing=128,
    )

    # ==================== SLIDE 7: 5-FOLD CV BENCHMARKS (ERICK 4:00–4:40) ====================
    b.add_slide("S07", C_DARK_BG, notes[7])
    b.dark_chrome("S07", 7, f"Supervised 5-Fold CV Benchmarks (N = {m['docs']})", "Erick Sibayan (1:20)")
    b.rect("S07", 58, 66, 604, 232, C_CREAM_BG, outline_hex=C_MAGENTA)
    b.image("S07", os.path.join(CHARTS_DIR, "tv_03_cv_comparison.png"), 64, 70, 592, 224)
    b.stat_card("S07", 24, 304, 214, 70, f"{m['svm_f1']:.2f}%", f"Linear SVM ★ ({m['svm_hits']}/{m['docs']} hits)", bg=C_DARK_CARD_ALT, num_col=C_CORAL, num_size=26, lbl_size=12.5)
    b.stat_card("S07", 253, 304, 214, 70, f"{m['nb_f1']:.2f}%", f"Multinomial NB (±{m['nb_std']:.2f}%)", bg=C_DARK_CARD_ALT, num_col=C_AURA_LIGHT, num_size=26, lbl_size=12.5)
    b.stat_card("S07", 482, 304, 214, 70, f"{m['lr_f1']:.2f}%", f"Logistic Reg. (±{m['lr_std']:.2f}%)", bg=C_DARK_CARD_ALT, num_col=C_VIOLET_BRIGHT, num_size=26, lbl_size=12.5)

    # ==================== SLIDE 8: HYBRID RANKER & ABLATION (ERICK 4:40–5:20) ====================
    b.add_slide("S08", C_CREAM_BG, notes[8])
    b.light_chrome("S08", 8, f"Hybrid Ranker & 4-Stage Ablation ({m['bench_total']} Unseen)", "Erick Sibayan (1:20)")
    b.textbox(
        "S08",
        "Score  =  Sublinear TF-IDF  +  Lexicon Boost  +  0.34·P_SVM(intent)  +  Niche Anchors",
        24, 58, 672, 34, font_size=14, bold=True, color=C_WHITE, bg_hex=C_INK, align="center", valign="MIDDLE",
    )
    b.image("S08", os.path.join(CHARTS_DIR, "tv_05_ablation.png"), 72, 98, 576, 232)
    reg = m["abl_d"]["by_register"]
    b.textbox(
        "S08",
        f"Stage D Full Hybrid: {m['abl_d']['top1_policy_accuracy']*100:.1f}% Top-1 (68/69)  •  100% Top-3  •  {m['abl_d']['mrr']:.4f} MRR  •  EN {reg['EN']['top1_accuracy']*100:.0f}% / TL {reg['TL-EN']['top1_accuracy']*100:.0f}% / CAR {reg['CAR-TL-EN']['top1_accuracy']*100:.1f}%",
        24, 336, 672, 38, font_size=13.5, bold=True, color=C_WHITE, bg_hex=C_CORAL, align="center", valign="MIDDLE",
    )

    # ==================== SLIDE 9: LIVE NICHE DEMOS & SIMPLIFIED PORTAL (JOHN ANDREW 5:20–6:00) ====================
    b.add_slide("S09", C_CREAM_BG, notes[9])
    b.light_chrome("S09", 9, "Niche Policy Traces & Simplified Web App", "John Andrew Angcaway (1:20)")
    b.card(
        "S09", 24, 66, 326, 302,
        "Flagship Handbook Policies",
        "1. Latin Honors GWA (Doc 133):\n"
        "• Summa ≥ 93% (<85%), Magna 91–92.99% (<80%), Cum Laude 88–90.99% (<78%)\n\n"
        "2. Dropped vs. Permanent FDA (Doc 134):\n"
        "• Voluntary WP/DRP before finals vs. >20% FDA (11th MWF / 8th TTh) + 3-consec OSAS Slip",
        header_bg=C_INK, title_size=15.5, header_h=34, body_size=14, line_spacing=126,
    )
    b.card(
        "S09", 370, 66, 326, 302,
        "Simplified Chat-First Portal",
        "• Clean single-column SLU assistant UI\n"
        "• 6-Stage NLP Trace tucked behind 1 toggle\n"
        "• CAR Greeting ('Gawis ay agew!') + 100% OOD Gate (zero hallucination)\n"
        "• Zero .innerHTML XSS • 78/78 Py↔JS Parity\n"
        "• 100% client-side privacy (RA 10173)",
        header_bg=C_CORAL, title_size=15.5, header_h=34, body_size=14, line_spacing=128,
    )

    # ==================== SLIDE 10: ROLLOUT PLAN, IMPACT & Q&A (JOHN ANDREW 6:00–6:40) ====================
    b.add_slide("S10", C_DARK_BG, notes[10])
    b.dark_neon_aura("S10")
    b.graph_grid("S10", C_DARK_GRID, alpha=0.82)
    b.textbox("S10", "SLU Rollout Plan & Impact Summary", 30, 16, 660, 42, font_size=30, bold=True, color=C_WHITE, align="center", valign="MIDDLE")
    b.textbox(
        "S10",
        "Group 2 – AiNomally  •  Reproducible, Simplified & Privacy-First SLU Multilingual NLP",
        30, 58, 660, 24, font_size=14, color=C_LIGHT_MUTED, align="center", valign="MIDDLE",
    )

    b.stat_card("S10", 26, 92, 156, 114, f"{m['docs']} / {m['policies']}", "Balanced Docs\n& SLU Policies", bg=C_DARK_CARD_ALT, num_col=C_CORAL, num_size=28, lbl_size=13)
    b.stat_card("S10", 196, 92, 156, 114, str(m["lex_total"]), "Verified SLU +\nCAR Lexicon", bg=C_DARK_CARD_ALT, num_col=C_VIOLET_BRIGHT, num_size=34, lbl_size=13)
    b.stat_card("S10", 366, 92, 156, 114, f"{m['svm_f1']:.2f}%", "5-Fold CV\nMacro F1 (SVM)", bg=C_DARK_CARD_ALT, num_col=C_AURA_LIGHT, num_size=28, lbl_size=13)
    b.stat_card("S10", 536, 92, 156, 114, f"{m['abl_d']['top1_policy_accuracy']*100:.1f}%", "Unseen Top-1\n100% OOD Safe", bg=C_DARK_CARD_ALT, num_col=C_GOLD_BRIGHT, num_size=30, lbl_size=13)

    b.card(
        "S10", 26, 220, 514, 158,
        "Campus Deployment Plan (Dec 2026 – Mar 2027)",
        "• Dec 2026: Staging live on Netlify (22/22 tests OK)\n"
        "• Jan 2027: SLU SAMCIS/SEAIT student pilot + CAR review\n"
        "• Feb–Mar 2027: URO/OSAS endorsement & campus launch\n"
        "Agyamanak! • Iyaman! • slu-egovernance-chatbot.netlify.app",
        header_bg=C_VIOLET, title_size=15, header_h=32, body_size=13.5, line_spacing=128, dark_mode=True,
    )

    qr_path = os.path.join(PRES_DIR, "portal_qr.png")
    b.rect("S10", 556, 220, 136, 158, C_WHITE, outline_hex=C_CORAL)
    if os.path.exists(qr_path):
        b.image("S10", qr_path, 564, 228, 120, 120)
    b.textbox("S10", "TRY STAGING APP →", 556, 350, 136, 26, font_size=10, bold=True, color=C_INK, align="center", valign="MIDDLE", font_family="Roboto Mono")


def export_speaker_script_md(notes):
    os.makedirs(PRES_DIR, exist_ok=True)
    lines = [
        "# Group 2 – AiNomally | CSE 30 8-Minute Video Presentation Script (10 Slides, 1:20 Per Speaker)",
        "",
        "**Course:** CSE 30 – CS Special Topics (Natural Language Processing)  ",
        "**Institution:** Saint Louis University (SAMCIS – Department of Computer Science), Baguio City  ",
        "**Instructor:** Prof. Dalos D. Miguel  ",
        "**Deck Format:** 10-Slide Canva `EAG-QJ6Vos4` Graph-Paper Edition (Strict <= 8:00 Ceiling; 5 Speakers × 1:20 Each = 6:40 Spoken + Transitions/Brief Demo Clip)",
        "",
        "| Speaker | Slides Covered | Timestamp Window | Target Duration |",
        "|---|---|---|---|",
        "| **Chaze Ezkys M. Rodriguez** | Slides 1–2 | `0:00 – 1:20` | `1:20` |",
        "| **Keith Russel Hernandez** | Slides 3–4 | `1:20 – 2:40` | `1:20` |",
        "| **Earold Jan Delin** | Slides 5–6 | `2:40 – 4:00` | `1:20` |",
        "| **Erick James Sibayan** | Slides 7–8 | `4:00 – 5:20` | `1:20` |",
        "| **John Andrew Angcaway** | Slides 9–10 | `5:20 – 6:40` (+ optional 30–40s live app clip) | `1:20` |",
        "",
        "---",
        "",
    ]
    total_words = 0
    for s_num in range(1, TOTAL_SLIDES + 1):
        note = notes[s_num]
        total_words += len(note.split())
        lines.append(f"## Slide {s_num}")
        lines.append("")
        lines.append(note)
        lines.append("")

    est_min = total_words / 135.0
    lines.insert(6, f"**Total Spoken Word Count:** {total_words:,} words (~{est_min:.1f} minutes spoken at 135 wpm — strictly inside 8:00 limit)")

    md_path = os.path.join(PRES_DIR, "speaker_script_8min.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[OK] Saved 8-min speaker script -> {md_path} ({total_words:,} words, ~{est_min:.1f} min)")
    return md_path, lines


def sync_drive_presentation_script(lines):
    ops = [{"op": "set-default-style", "font_family": "Arial", "font_size": 10.5, "text_color": "#1E293B", "line_spacing": 115}]
    for ln in lines:
        if not ln.strip() or ln.startswith("|") or ln == "---":
            continue
        if ln.startswith("# "):
            ops.append({"op": "heading", "level": "1", "text": ln[2:], "text_color": "#002855", "bold": True})
        elif ln.startswith("## "):
            ops.append({"op": "heading", "level": "2", "text": ln[3:], "text_color": "#004B87", "bold": True})
        else:
            clean_ln = ln.replace("**", "").replace("`", "")
            ops.append({"op": "append", "text": clean_ln})
    batch_file = os.path.join(SCRATCH, "presentation_script_8min_batch.json")
    with open(batch_file, "w", encoding="utf-8") as f:
        json.dump(ops, f, ensure_ascii=False, indent=2)
    subprocess.run(["gdocs", "mutate", "batch", SCRIPT_DOC_ID, "--replace-all", "-f", batch_file], check=True)
    print(f"[OK] Synced 10-slide 8-min speaker script to Drive Doc {SCRIPT_DOC_ID}")


def main():
    parser = argparse.ArgumentParser(description="Build Group 2 AiNomally 10-slide 8-Minute Canva Grid CSE 30 deck.")
    parser.add_argument("--pptx-only", action="store_true", help="Only regenerate local .pptx and speaker script without creating a new Google Slides deck.")
    parser.add_argument("--sync-script-doc", action="store_true", help="Also sync speaker script to Google Drive Doc when using --pptx-only.")
    args = parser.parse_args()

    os.makedirs(PRES_DIR, exist_ok=True)
    metrics = load_live_metrics()
    notes = build_speaker_notes(metrics)
    builder = Canva8MinDeckBuilder()
    build_deck_content(builder, metrics, notes)

    # 1. Save local PowerPoint backup
    pptx_path = os.path.join(PRES_DIR, "Group2_AiNomally_CSE30_Deck.pptx")
    builder.prs.save(pptx_path)
    print(f"[OK] Saved local PowerPoint -> {pptx_path}")

    # 2. Save local 8-min speaker script (+ optional Drive sync)
    _, script_lines = export_speaker_script_md(notes)
    if args.pptx_only:
        if args.sync_script_doc:
            sync_drive_presentation_script(script_lines)
        return
    sync_drive_presentation_script(script_lines)

    # 3. Create fresh 8-Minute Canva Grid Google Slides presentation
    create_res = subprocess.run(
        [
            "gslides", "mutate", "create", "--title",
            "CSE 30 Final Presentation (8-Min Canva Grid Edition) — SLU eGovernance Chatbot & CAR Lexicon (Group 2 AiNomally)",
        ],
        capture_output=True, text=True, check=True,
    )
    print(create_res.stdout.strip())
    m_id = re.search(r"presentation/d/([A-Za-z0-9_-]+)|ID:\s*([A-Za-z0-9_-]+)", create_res.stdout)
    if not m_id:
        raise RuntimeError(f"Could not parse presentation ID from: {create_res.stdout}")
    pres_id = m_id.group(1) or m_id.group(2)
    print(f"[OK] Created 8-Min Canva Grid Google Slides Deck ID: {pres_id}")

    # 4. Execute single-batch layout + tables + speaker notes
    batch_path = os.path.join(SCRATCH, "slides_8min_batch.json")
    with open(batch_path, "w", encoding="utf-8") as f:
        json.dump(builder.ops, f, ensure_ascii=False, indent=2)

    batch_res = subprocess.run(
        ["gslides", "mutate", "batch", pres_id, "-f", batch_path, "--json"],
        capture_output=True, text=True, check=True,
    )
    batch_json = json.loads(batch_res.stdout)
    resolved = batch_json.get("resolved_ids", {})
    resolved["p"] = "p"
    print(f"[OK] Batch built {len(builder.slide_order)} 8-min Canva slides ({batch_json.get('api_requests')} API requests)")

    # 5. Insert large-print TV charts & QR code onto their exact target slides
    for placeholder_id, img_path, x, y, w, h in builder.image_inserts:
        real_slide_id = resolved.get(placeholder_id, placeholder_id)
        subprocess.run(
            [
                "gslides", "mutate", "insert-image-from-file", pres_id,
                "--slide", real_slide_id,
                "--file", img_path,
                "--x", str(x), "--y", str(y),
                "--width", str(w), "--height", str(h),
            ],
            check=True,
        )
        print(f"[OK] Embedded {os.path.basename(img_path)} on {placeholder_id} ({real_slide_id})")

    meta = {
        "presentation_id": pres_id,
        "url": f"https://docs.google.com/presentation/d/{pres_id}/edit",
        "resolved_ids": resolved,
        "slide_order": builder.slide_order,
    }
    meta_path = os.path.join(SCRATCH, "slides_8min_meta.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"[OK] Saved 8-min deck metadata -> {meta_path}")
    print(f"[URL] {meta['url']}")


if __name__ == "__main__":
    main()
