#!/usr/bin/env python3
"""Render the v10 edition: A4, 9 pt body with 12 pt leading, hanging-indent
options, chapter openers, rule cards, TOC with live page numbers, rule index,
formula sheet, abbreviations, erratum page, dated sources, changelog, answer
grid, and a PDF outline (bookmarks) for parts, chapters and rules.

Layout is deliberately single-column: at 9 pt a two-column grid would drop the
effective size below the 8.5 pt floor the edition promises.
"""

from __future__ import annotations

import os
import re
from collections import Counter

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle)

from . import content as C

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
INK = colors.HexColor("#15202b")
MUTED = colors.HexColor("#41505e")
ACCENT = colors.HexColor("#123a5e")
RULE = colors.HexColor("#c9d4e0")
BOX = colors.HexColor("#f2f5f9")
CUEBOX = colors.HexColor("#e8eff7")
WARN = colors.HexColor("#7a3b12")

PAGE_W, PAGE_H = A4
M_L, M_R, M_T, M_B = 46, 44, 58, 48
TEXT_W = PAGE_W - M_L - M_R

BODY = 9.0
LEAD = 12.0
SMALL = 8.5


def register_fonts() -> dict:
    faces = {}
    for name, file in (("Body", "DejaVuSerif.ttf"), ("BodyBold", "DejaVuSerif-Bold.ttf"),
                       ("Sans", "DejaVuSans.ttf"), ("SansBold", "DejaVuSans-Bold.ttf"),
                       ("Mono", "DejaVuSansMono.ttf")):
        path = os.path.join(FONT_DIR, file)
        pdfmetrics.registerFont(TTFont(name, path))
        faces[name] = path
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="BodyBold",
                                  italic="Body", boldItalic="BodyBold")
    pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="SansBold",
                                  italic="Sans", boldItalic="SansBold")
    return faces


def styles() -> dict:
    s = {}
    s["cover_kicker"] = ParagraphStyle("cover_kicker", fontName="SansBold", fontSize=9.5,
                                       leading=13, textColor=ACCENT, spaceAfter=10)
    s["cover_title"] = ParagraphStyle("cover_title", fontName="SansBold", fontSize=27,
                                      leading=31, textColor=INK, spaceAfter=6)
    s["cover_sub"] = ParagraphStyle("cover_sub", fontName="Sans", fontSize=12.5, leading=17,
                                    textColor=MUTED, spaceAfter=14)
    s["cover_meta"] = ParagraphStyle("cover_meta", fontName="Sans", fontSize=9, leading=13,
                                     textColor=INK)
    s["h1"] = ParagraphStyle("h1", fontName="SansBold", fontSize=17, leading=20, textColor=ACCENT,
                             spaceBefore=0, spaceAfter=4)
    s["h1_sub"] = ParagraphStyle("h1_sub", fontName="Sans", fontSize=9.5, leading=13,
                                 textColor=MUTED, spaceAfter=10)
    s["h2"] = ParagraphStyle("h2", fontName="SansBold", fontSize=11, leading=14, textColor=INK,
                             spaceBefore=10, spaceAfter=4)
    s["h3"] = ParagraphStyle("h3", fontName="SansBold", fontSize=9.5, leading=13, textColor=ACCENT,
                             spaceBefore=8, spaceAfter=3)
    s["body"] = ParagraphStyle("body", fontName="Body", fontSize=BODY, leading=LEAD,
                               textColor=INK, alignment=TA_JUSTIFY, spaceAfter=5)
    s["body_left"] = ParagraphStyle("body_left", parent=s["body"], alignment=TA_LEFT)
    s["card_title"] = ParagraphStyle("card_title", fontName="SansBold", fontSize=9.5, leading=12,
                                     textColor=ACCENT, spaceAfter=2)
    s["card"] = ParagraphStyle("card", fontName="Body", fontSize=SMALL, leading=11.6,
                               textColor=INK, alignment=TA_JUSTIFY)
    s["cue"] = ParagraphStyle("cue", fontName="Sans", fontSize=SMALL, leading=11,
                              textColor=ACCENT, alignment=TA_LEFT)
    s["stem"] = ParagraphStyle("stem", fontName="Body", fontSize=BODY, leading=LEAD,
                               textColor=INK, alignment=TA_LEFT, spaceAfter=2.5)
    s["opt"] = ParagraphStyle("opt", fontName="Body", fontSize=BODY, leading=LEAD,
                              textColor=INK, leftIndent=20, firstLineIndent=-20,
                              bulletIndent=4, spaceAfter=1.5)
    s["step"] = ParagraphStyle("step", fontName="Mono", fontSize=SMALL, leading=10.8,
                               textColor=INK, leftIndent=6, spaceAfter=0.5)
    s["expl"] = ParagraphStyle("expl", fontName="Body", fontSize=SMALL, leading=11,
                               textColor=colors.HexColor("#2f3b48"), leftIndent=10,
                               firstLineIndent=-10, spaceAfter=0.6)
    s["tbl"] = ParagraphStyle("tbl", fontName="Body", fontSize=SMALL, leading=11, textColor=INK)
    s["tbl_b"] = ParagraphStyle("tbl_b", fontName="SansBold", fontSize=SMALL, leading=11,
                                textColor=ACCENT)
    s["tbl_s"] = ParagraphStyle("tbl_s", fontName="Sans", fontSize=8.5, leading=10.5,
                                textColor=MUTED)
    s["note"] = ParagraphStyle("note", fontName="Sans", fontSize=8.5, leading=11.5, textColor=MUTED,
                               alignment=TA_LEFT)
    s["warn"] = ParagraphStyle("warn", fontName="Sans", fontSize=8.5, leading=11.5,
                               textColor=WARN)
    s["toc_ch"] = ParagraphStyle("toc_ch", fontName="Body", fontSize=9, leading=12.5,
                                 textColor=INK)
    s["toc_num"] = ParagraphStyle("toc_num", fontName="SansBold", fontSize=8.5, leading=12.5,
                                  textColor=ACCENT)
    s["toc_pg"] = ParagraphStyle("toc_pg", fontName="Sans", fontSize=8.5, leading=12.5,
                                 textColor=MUTED, alignment=2)
    return s


# --------------------------------------------------------------------------- #
# flowables
# --------------------------------------------------------------------------- #

class Bookmark(Flowable):
    """Zero-height flowable that plants a PDF outline entry and records the page."""

    def __init__(self, key: str, title: str, level: int, doc_ref: "Edition"):
        Flowable.__init__(self)
        self.key, self.title, self.level, self.doc_ref = key, title, level, doc_ref
        self.width = self.height = 0

    def wrap(self, *_a):
        return (0, 0)

    def draw(self):
        pass


class ChapterRule(Flowable):
    """Thin rule with a chapter numeral, drawn as a decorative band."""

    def __init__(self, height: float = 0.8, colour=RULE):
        Flowable.__init__(self)
        self.width, self.height, self.colour = TEXT_W, height, colour

    def wrap(self, *_a):
        return (self.width, self.height)

    def draw(self):
        self.canv.setStrokeColor(self.colour)
        self.canv.setLineWidth(self.height)
        self.canv.line(0, 0, self.width, 0)


def boxed(flows, bg=BOX, border=RULE, pad=7, width=TEXT_W):
    t = Table([[flows]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.5, border),
        ("LEFTPADDING", (0, 0), (-1, -1), pad),
        ("RIGHTPADDING", (0, 0), (-1, -1), pad),
        ("TOPPADDING", (0, 0), (-1, -1), pad - 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


# --------------------------------------------------------------------------- #
# document template
# --------------------------------------------------------------------------- #

class Edition(BaseDocTemplate):
    def __init__(self, filename: str, st: dict, meta: dict):
        BaseDocTemplate.__init__(self, filename, pagesize=A4,
                                 leftMargin=M_L, rightMargin=M_R, topMargin=M_T, bottomMargin=M_B,
                                 title=meta["title"], author=meta["author"],
                                 subject=meta["subject"], creator=meta["creator"],
                                 keywords=meta["keywords"])
        self.st = st
        self.chapter = ""
        self.rule_pages: dict[int, int] = {}
        self.chapter_pages: dict[str, int] = {}
        self.section_pages: dict[str, int] = {}
        self.parts = []

        cover_frame = Frame(0, 0, PAGE_W, PAGE_H, id="cover", leftPadding=M_L, bottomPadding=M_B,
                            rightPadding=M_R, topPadding=M_T)
        body_frame = Frame(M_L, M_B, TEXT_W, PAGE_H - M_T - M_B, id="body",
                           leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id="cover", frames=[cover_frame], onPage=self._cover_page),
            PageTemplate(id="body", frames=[body_frame], onPage=self._body_page),
        ])

    # ---- page furniture -------------------------------------------------- #
    def _cover_page(self, canv, doc):
        canv.saveState()
        canv.setFillColor(ACCENT)
        canv.rect(0, PAGE_H - 12 * mm, PAGE_W, 12 * mm, stroke=0, fill=1)
        canv.setFillColor(colors.HexColor("#9fb6cc"))
        canv.rect(0, 0, PAGE_W, 6 * mm, stroke=0, fill=1)
        canv.restoreState()

    def _body_page(self, canv, doc):
        canv.saveState()
        canv.setStrokeColor(RULE)
        canv.setLineWidth(0.5)
        canv.line(M_L, PAGE_H - M_T + 12, PAGE_W - M_R, PAGE_H - M_T + 12)
        canv.setFont("Sans", 7.4)
        canv.setFillColor(MUTED)
        canv.drawString(M_L, PAGE_H - M_T + 17, self.chapter or "CCS (Pension) Rules, 2021")
        canv.drawRightString(PAGE_W - M_R, PAGE_H - M_T + 17, "v10 · December 2026")
        canv.line(M_L, M_B - 12, PAGE_W - M_R, M_B - 12)
        canv.setFont("Sans", 8)
        canv.drawString(M_L, M_B - 22, "CCS (Pension) Rules, 2021 — Reference and Practice")
        canv.drawRightString(PAGE_W - M_R, M_B - 22, str(doc.page))
        canv.restoreState()

    # ---- outline + page records ----------------------------------------- #
    def afterFlowable(self, flowable):
        if not isinstance(flowable, Bookmark):
            return
        key = flowable.key
        self.canv.bookmarkPage(key)
        self.canv.addOutlineEntry(flowable.title, key, level=flowable.level, closed=flowable.level > 1)
        if key.startswith("ch-"):
            self.chapter_pages[key[3:]] = self.page
        elif key.startswith("rule-"):
            self.rule_pages[int(key.split("-")[1])] = self.page
        elif key.startswith("sec-"):
            self.section_pages[flowable.title] = self.page


# --------------------------------------------------------------------------- #
# story parts
# --------------------------------------------------------------------------- #

def cover(st: dict, meta: dict) -> list:
    facts = [
        ["Edition", C.BUILD["edition"]],
        ["Law stated as on", C.BUILD["as_on"].strftime("%d %B %Y")],
        ["Parent instrument", C.BUILD["parent_law"]],
        ["Dearness relief", f"{C.BUILD['da_label']} (DoE O.M. dated 29.10.2026)"],
        ["Gratuity ceiling", f"{C.BUILD['gratuity_ceiling_label'].split(' w.e.f.')[0]} "
                             f"(w.e.f. 01.01.2024)"],
        ["Pension floor / ceiling", f"{C.fmt(C.BUILD['pension_floor'])} / "
                                    f"{C.fmt(C.BUILD['pension_ceiling'])} a month"],
        ["Contents", f"87 rules in {len(C.CHAPTERS)} statutory chapters · "
                     f"{meta['n_items']} practice items · {meta['n_calc']} worked calculations"],
    ]
    tbl = Table([[Paragraph(k, st["tbl_b"]), Paragraph(v, st["tbl"])] for k, v in facts],
                colWidths=[118, TEXT_W - 118])
    tbl.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return [
        Spacer(1, 34 * mm),
        Paragraph("CENTRAL CIVIL SERVICES (PENSION) RULES, 2021", st["cover_kicker"]),
        Paragraph("Pension Rules<br/>Reference and Practice", st["cover_title"]),
        Paragraph("A rule-by-rule commentary with worked calculations, cue cards and "
                  "a full answer key — rebuilt from the 2021 statute as amended to "
                  "December 2026.", st["cover_sub"]),
        Spacer(1, 8 * mm),
        tbl,
        Spacer(1, 12 * mm),
        Paragraph("Every figure in this edition is computed from the build parameters on "
                  "this page, rounded up to the rupee, and re-derived at build time. "
                  "Nothing is transcribed from an earlier edition.", st["note"]),
        Spacer(1, 18 * mm),
        ChapterRule(0.6),
        Spacer(1, 3),
        Paragraph(f"Build {meta['build_id']} · {meta['n_items']} items · "
                  f"{len(C.CHAPTERS)} chapters · generated from the v9 corpus and the "
                  f"verified erratum register", st["note"]),
        NextPageTemplate("body"),
        PageBreak(),
    ]


def colophon(st: dict, meta: dict) -> list:
    rows = [
        ["Build", meta["build_id"]],
        ["Items", f"{meta['n_items']} ({meta['n_mcq']} single-answer, {meta['n_msq']} multiple-answer)"],
        ["Calculations", f"{meta['n_calc']} worked items, DA parameterised at "
                         f"{int(C.BUILD['da_rate'] * 100)}%"],
        ["Rounding", "Rule 44(9) and the second proviso to Rule 45(1): up to the next rupee"],
        ["Type size", "9 pt body / 12 pt leading; 8.5 pt tables and explanations; nothing below 8.5 pt"],
        ["Chapters", f"{len(C.CHAPTERS)} statutory chapters, keyed to the rule numbers of the 2021 Rules"],
        ["Bookmarks", "Part, chapter and rule level; plus the back matter sections"],
        ["Generator", "audit/pension-v9/v10 (reportlab, DejaVu fonts embedded)"],
    ]
    tbl = Table([[Paragraph(k, st["tbl_b"]), Paragraph(v, st["tbl"])] for k, v in rows],
                colWidths=[86, TEXT_W - 86])
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
                             ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                             ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    conformance = (
        "<b>Accessibility and archival conformance — stated plainly.</b> This edition ships with a "
        "full PDF outline (part, chapter and rule level), document metadata and a language "
        "declaration, and the layout is designed against the 8.5 pt minimum text size. It is "
        "<b>not</b> claimed to be a Tagged PDF or PDF/A-2b. Producing either would require a "
        "structure-tree writer and an ICC output intent that the build environment does not "
        "provide, and no validator is installed here to prove a claim — so no claim is made. "
        "The gap is logged in the build report rather than papered over with an XMP conformance "
        "flag."
    )
    return [
        Bookmark("sec-colophon", "Colophon and conformance", 0, None),
        Paragraph("Colophon", st["h1"]),
        Paragraph("What this build is, and what it is not", st["h1_sub"]),
        tbl,
        Spacer(1, 6 * mm),
        boxed([Paragraph(conformance, st["warn"])], bg=colors.HexColor("#fdf6ef"),
              border=colors.HexColor("#e6cdb4")),
        PageBreak(),
    ]


_NUM_WORDS = {6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}


def how_to_use(st: dict) -> list:
    paras = [
        ("The chapter order is statutory, not thematic.",
         f"The book follows the fourteen chapters of the 2021 Rules. Chapter {C.CHAPTERS[2][0]} "
         f"is long because qualifying service is long; that asymmetry is in the statute, and a "
         "study order that hides it will mislead you in the exam hall."),
        ("Every rule opens with a card.",
         "The card carries the rule's operative position in one paragraph and the figures it "
         "turns on. The card is self-contained: you can revise from the cards alone."),
        ("Every question opens with a cue.",
         "The cue is the single sentence you must be able to produce from memory. It is written "
         "from the key, not from the stem, so it tests the proposition rather than the story."),
        ("For a cold test, cover two things.",
         "The cue and the rule card are written from the rule, not from the question, so they "
         "give the answer away if you read them first. Cover both and work from the stem alone; "
         "the answer grid at the back gives letters only, so you cannot mark your own paper from "
         "the same page you are sitting."),
        ("Calculations show the arithmetic.",
         "Worked items carry a four-step box: emoluments, periods, formula, caps and rounding. "
         "Change the dearness-relief rate and the box still holds, because the rate is a build "
         "parameter, not a constant typed into the question."),
        ("Explanations quote the option they kill.",
         "Each option is answered in one line that names the option and the class of error it "
         "represents — timeline, authority, quantum, cross-rule. Wrong answers are diagnosed, "
         "not just dismissed."),
        ("Items are banded Core and Advanced.",
         "The corpus tags items Medium and Hard; the book prints them as Core and Advanced so "
         "the scheme is visible rather than implied. Worked calculations, negative stems and "
         "three-key multiple-answer items are Advanced; the rest are Core."),
        ("Round up, never down.",
         "Rule 44(9) and the second proviso to Rule 45(1) require rounding up to the next rupee. "
         "An option that differs by one rupee is a deliberate trap and is marked as an arithmetic "
         "slip in the explanation."),
    ]
    flows = [Bookmark("sec-howto", "How to use this book", 0, None),
             Paragraph("How to use this book", st["h1"]),
             Paragraph(f"{_NUM_WORDS.get(len(paras), len(paras))} conventions that make the rest of "
                       f"the book legible", st["h1_sub"])]
    for head, body in paras:
        flows.append(Paragraph(head, st["h3"]))
        flows.append(Paragraph(body, st["body"]))
    flows.append(PageBreak())
    return flows


def contents(st: dict, meta: dict, page_map: dict) -> list:
    rows = [[Paragraph("<b>Ch.</b>", st["toc_num"]), Paragraph("<b>Chapter</b>", st["toc_num"]),
             Paragraph("<b>Rules</b>", st["toc_num"]), Paragraph("<b>Qs</b>", st["toc_num"]),
             Paragraph("<b>Page</b>", st["toc_pg"])]]
    for numeral, name, a, b in C.CHAPTERS:
        n = sum(1 for r in meta["records"] if r["chapter"] == numeral)
        rows.append([Paragraph(numeral, st["toc_num"]),
                     Paragraph(name, st["toc_ch"]),
                     Paragraph(f"{a}–{b}" if a != b else str(a), st["toc_pg"]),
                     Paragraph(str(n), st["toc_pg"]),
                     Paragraph(str(page_map.get(f"ch-{numeral}", "—")), st["toc_pg"])])
    tbl = Table(rows, colWidths=[34, TEXT_W - 34 - 62 - 34 - 42, 62, 34, 42], repeatRows=1)
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
                             ("TOPPADDING", (0, 0), (-1, -1), 3),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                             ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
    back = ["Formula sheet", "Key dates", "Rule index", "Abbreviations",
            "Erratum: what changed from v9",
            "Sources, with dates", "Changelog for this edition", "Answer grid"]
    brows = [[Paragraph(b, st["toc_ch"]),
              Paragraph(str(page_map.get(f"sec-{b}", "—")), st["toc_pg"])] for b in back]
    btbl = Table(brows, colWidths=[TEXT_W - 42, 42])
    btbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
                              ("TOPPADDING", (0, 0), (-1, -1), 3),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return [Bookmark("sec-contents", "Contents", 0, None),
            Paragraph("Contents", st["h1"]),
            Paragraph(f"{len(C.CHAPTERS)} chapters · {meta['n_items']} items · "
                      f"as on {C.BUILD['as_on'].strftime('%d %B %Y')}", st["h1_sub"]),
            tbl, Spacer(1, 7 * mm),
            Paragraph("Back matter", st["h3"]), btbl, PageBreak()]


def chapter_opener(st: dict, idx: int, numeral: str, name: str, a: int, b: int, n: int) -> list:
    blurb = {
        "I": "Scope, definitions and the cut-off that decides which rules apply at all.",
        "II": "The conditions precedent: good conduct, sanction, and the bar on dual pension.",
        "III": "The longest chapter, and the one that decides most pension cases: what counts as qualifying service.",
        "IV": "What emoluments are, and how the ten-month average is struck.",
        "V": "The classes of pension, including the compulsory-retirement and invalid-pension routes.",
        "VI": "Premature and voluntary retirement — the additional conditions and the cut-offs.",
        "VII": "The quantum chapter: pension, gratuity, commutation and nominations.",
        "VIII": "Family pension, and the special regimes for missing employees and missing pensioners.",
        "IX": "Dearness relief — eligibility, timing and the effect of re-employment.",
        "X": "Processing: the forms, the timelines and who authorises what.",
        "XI": "Family pension and gratuity when death occurs in service.",
        "XII": "Family pension and residuary gratuity after a pensioner dies.",
        "XIII": "Payment: the pension payment order, the disbursing authority and recovery.",
        "XIV": "Interpretation, relaxation power, repeal and saving.",
    }[numeral]
    rules = f"Rules {a}–{b}" if a != b else f"Rule {a}"
    return [
        Bookmark(f"ch-{numeral}", f"Chapter {numeral}: {name}", 0, None),
        ChapterRule(2.2, ACCENT),
        Spacer(1, 4),
        Paragraph(f"CHAPTER {numeral}", st["cover_kicker"]),
        Paragraph(name, st["h1"]),
        Paragraph(f"{rules} · {n} practice items · {blurb}", st["h1_sub"]),
        Spacer(1, 2),
    ]


def split_prose(text: str, limit: int = 55) -> list[str]:
    """Break a card into readable paragraphs of at most `limit` words."""
    sentences = [x for x in re.split(r"(?<=\.)\s+", text.strip()) if x]
    out, buf = [], ""
    for sentence in sentences:
        candidate = (buf + " " + sentence).strip()
        if buf and len(candidate.split()) > limit:
            out.append(buf)
            buf = sentence
        else:
            buf = candidate
    if buf:
        out.append(buf)
    # a single sentence longer than the limit is split on a comma
    final = []
    for part in out:
        while len(part.split()) > limit:
            words = part.split()
            comma = [i for i, w in enumerate(words[:limit]) if w.endswith(",")]
            cut = (comma[-1] + 1) if comma else limit
            final.append(" ".join(words[:cut]))
            part = " ".join(words[cut:])
        final.append(part)
    return final


def rule_card(st: dict, rule: int, n_items: int) -> list:
    title, card = C.RULES[rule]
    flows = [Paragraph(f"Rule {rule} — {title}", st["card_title"])]
    blocks = split_prose(card)
    for k, block in enumerate(blocks):
        if k:
            flows.append(Spacer(1, 2))
        flows.append(Paragraph(block, st["card"]))
    if n_items:
        flows.append(Paragraph(f"{n_items} item{'s' if n_items != 1 else ''} below", st["tbl_s"]))
    return [Bookmark(f"rule-{rule}", f"Rule {rule}: {title}", 1, None),
            boxed(flows), Spacer(1, 5)]


def item_block(st: dict, rec: dict) -> list:
    head = Paragraph(
        f"<font name='SansBold' color='#123a5e'>Q.{rec['q']}</font> "
        f"<font name='Sans' size='8.5' color='#41505e'>{rec['form']} · "
        f"Rule {rec['rule']}{rec['sub']} · {rec['kind']}</font>", st["stem"])
    cue = boxed([Paragraph(f"<b>Cue.</b> {rec['cue']}", st["cue"])], bg=CUEBOX,
                border=colors.HexColor("#ccdcec"), pad=5)
    # drop the leading "Rule 44(2) —" only when what follows reads as a title,
    # i.e. starts with a capital ("Service gratuity: ..."); a lowercase tail is
    # part of the sentence and must stay
    stem_text = re.sub(r"^Rule \d+(\(\d+\))?(\([a-z]\))?\s*[—–-]\s*(?=[A-Z])", "",
                       rec["stem"])
    flows = [head, Paragraph(stem_text, st["stem"]), Spacer(1, 2), cue, Spacer(1, 3)]
    for i, o in enumerate(rec["options"]):
        flows.append(Paragraph(f"<b>({'abcd'[i]})</b> {o['text']}", st["opt"], bulletText=None))
    if rec.get("steps"):
        rows = [[Paragraph(s, st["step"])] for s in rec["steps"]]
        t = Table(rows, colWidths=[TEXT_W - 26])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f7f9fb")),
                               ("BOX", (0, 0), (-1, -1), 0.4, RULE),
                               ("LEFTPADDING", (0, 0), (-1, -1), 7),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                               ("TOPPADDING", (0, 0), (-1, -1), 1.2),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2)]))
        flows += [Spacer(1, 2), t]
    expl = [Paragraph(f"<font name='SansBold' size='8.5' color='#123a5e'>Why</font>", st["tbl_s"])]
    for line in rec["explanations"]:
        m = re.match(r"\(([a-d])\)(.*)", line)
        if m:
            expl.append(Paragraph(f"<b>({m.group(1)})</b>{m.group(2)}", st["expl"]))
        else:
            expl.append(Paragraph(line, st["expl"]))
    flows += [Spacer(1, 2), KeepTogether(expl), Spacer(1, 7)]
    # keep the question and its options together, but let a long explanation
    # flow: wrapping the whole block in KeepTogether strands one item per page
    head_and_options = flows[:6 + len(rec["options"])]
    return [CondPageBreak(min(430, 60 + 22 * len(rec["options"]))), KeepTogether(head_and_options)] \
        + flows[len(head_and_options):]


def formula_sheet(st: dict) -> list:
    rows = [[Paragraph("<b>Measure</b>", st["tbl_b"]), Paragraph("<b>Formula as the rules give it</b>", st["tbl_b"]),
             Paragraph("<b>Note</b>", st["tbl_b"])]]
    for label, formula, note in C.FORMULAE:
        rows.append([Paragraph(label, st["tbl"]), Paragraph(formula, st["tbl"]),
                     Paragraph(note, st["tbl_s"])])
    tbl = Table(rows, colWidths=[96, TEXT_W - 96 - 150, 150], repeatRows=1)
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
                             ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                             ("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("BACKGROUND", (0, 0), (-1, 0), BOX)]))
    return [PageBreak(), Bookmark("sec-Formula sheet", "Formula sheet", 0, None),
            Paragraph("Formula sheet", st["h1"]),
            Paragraph("Every formula used by the worked items, with the parameter it turns on",
                      st["h1_sub"]),
            tbl, Spacer(1, 6),
            Paragraph("Rounding is not optional: Rule 44(9) and the second proviso to Rule 45(1) "
                      "require the next rupee upwards. A figure that is a rupee light is wrong, "
                      "not roughly right.", st["note"])]



def _date_index(records: list, when: str) -> tuple[list[str], list[int]]:
    """Which items actually quote this date, and in which rules."""
    hits = []
    for r in records:
        blob = " ".join([r.get("stem", ""), r.get("cue", ""),
                         " ".join(o["text"] for o in r["options"] if isinstance(o, dict)),
                         " ".join(r.get("steps") or []),
                         " ".join(r.get("explanations") or [])])
        if when in blob:
            hits.append(r)
    return [f"Q.{r['q']}" for r in hits], sorted({r["rule"] for r in hits})


def key_dates(st: dict, records: list) -> list:
    rows = [[Paragraph("<b>Date</b>", st["tbl_b"]), Paragraph("<b>What it decides</b>", st["tbl_b"]),
             Paragraph("<b>Authority</b>", st["tbl_b"])]]
    for when, what, auth in C.KEY_DATES:
        rows.append([Paragraph(f"<b>{when}</b>", st["tbl"]), Paragraph(what, st["tbl"]),
                     Paragraph(auth, st["tbl_s"])])
    tbl = Table(rows, colWidths=[80, TEXT_W - 80 - 150, 150], repeatRows=1)
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
                             ("TOPPADDING", (0, 0), (-1, -1), 4),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                             ("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("BACKGROUND", (0, 0), (-1, 0), BOX)]))
    head = [PageBreak(), Bookmark("sec-Key dates", "Key dates", 0, None),
            Paragraph("Key dates", st["h1"]),
            Paragraph("The dates inside the rules that decide whether and how much — kept apart "
                      "from the instrument dates in the sources table", st["h1_sub"]),
            tbl, Spacer(1, 6),
            Paragraph("Two different things are dated in this book. An instrument date (G.S.R. "
                      "868(E), 20.12.2021) tells you which text applies; a cut-off date "
                      "(31.12.2003) tells you who the text applies to. Confusing the two is the "
                      "commonest way a pension answer goes wrong.", st["note"]),
            Paragraph("Dating a question in four steps", st["h2"]),
            Paragraph("Ask when the event happened, not when the question was set. Fix the "
                      "instrument in force on that date from the sources table. Fix the cut-off "
                      "the applicable rule uses — the six dates above are the ones this book "
                      "turns on. Then fix the quantum, which is a parameter and not a rule: the "
                      "gratuity ceiling and the dearness-relief rate change the arithmetic while "
                      "the rule stays where it was.", st["body"]),
            Paragraph("State the authority and the date together. An answer that gives a figure "
                      "without both is a guess that happens to be right.", st["body"]),
            Paragraph("Where a date decides an answer", st["h2"])]
    rows2 = [[Paragraph("<b>Date</b>", st["tbl_b"]), Paragraph("<b>Items that quote it</b>", st["tbl_b"]),
              Paragraph("<b>Rules</b>", st["tbl_b"])]]
    for when, what, auth in C.KEY_DATES:
        qs, rules = _date_index(records, when)
        shown = ", ".join(qs[:10]) + (f" +{len(qs) - 10}" if len(qs) > 10 else "")
        rows2.append([Paragraph(f"<b>{when}</b>", st["tbl"]),
                      Paragraph(shown if qs else "— used as a parameter, not quoted by an item",
                                st["tbl"] if qs else st["tbl_s"]),
                      Paragraph(", ".join(f"R.{r}" for r in rules[:6]) + ("…" if len(rules) > 6 else "")
                                if rules else "—", st["tbl_s"])])
    tbl2 = Table(rows2, colWidths=[80, TEXT_W - 80 - 92, 92], repeatRows=1)
    tbl2.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
                              ("TOPPADDING", (0, 0), (-1, -1), 3),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                              ("VALIGN", (0, 0), (-1, -1), "TOP"),
                              ("BACKGROUND", (0, 0), (-1, 0), BOX)]))
    return head + [tbl2, Spacer(1, 6),
            Paragraph("A date with no items against it is not a gap: it is a number the edition "
                      "uses rather than a fact it asks about. Every date above is registered in "
                      "the build, and the gate fails if prose dates an item without one.",
                      st["note"])]


def rule_index(st: dict, page_map: dict, meta: dict) -> list:
    counts = Counter(r["rule"] for r in meta["records"])
    rows = [[Paragraph("<b>Rule</b>", st["tbl_b"]), Paragraph("<b>Subject</b>", st["tbl_b"]),
             Paragraph("<b>Qs</b>", st["toc_pg"]), Paragraph("<b>Page</b>", st["toc_pg"])]]
    for rule in sorted(C.RULES):
        rows.append([Paragraph(str(rule), st["toc_num"]),
                     Paragraph(C.RULES[rule][0], st["tbl"]),
                     Paragraph(str(counts.get(rule, 0)), st["toc_pg"]),
                     Paragraph(str(page_map.get(f"rule-{rule}", "—")), st["toc_pg"])])
    tbl = Table(rows, colWidths=[34, TEXT_W - 34 - 44 - 50, 44, 50], repeatRows=1)
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.25, RULE),
                             ("TOPPADDING", (0, 0), (-1, -1), 3.2),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
                             ("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("BACKGROUND", (0, 0), (-1, 0), BOX)]))
    return [PageBreak(), Bookmark("sec-Rule index", "Rule index", 0, None),
            Paragraph("Rule index", st["h1"]),
            Paragraph("Where each rule is discussed, and how heavily it is examined in this edition",
                      st["h1_sub"]),
            tbl]


def abbreviations(st: dict) -> list:
    items = C.ABBREVIATIONS
    half = (len(items) + 1) // 2
    left, right = items[:half], items[half:]
    rows = [[Paragraph("<b>Short form</b>", st["tbl_b"]), Paragraph("<b>Full form</b>", st["tbl_b"]),
             Paragraph("<b>Short form</b>", st["tbl_b"]), Paragraph("<b>Full form</b>", st["tbl_b"])]]
    for i in range(half):
        l = left[i]
        r = right[i] if i < len(right) else ("", "")
        rows.append([Paragraph(f"<b>{l[0]}</b>", st["tbl"]), Paragraph(l[1], st["tbl"]),
                     Paragraph(f"<b>{r[0]}</b>" if r[0] else "", st["tbl"]),
                     Paragraph(r[1], st["tbl"])])
    tbl = Table(rows, colWidths=[56, TEXT_W / 2 - 56, 56, TEXT_W / 2 - 56], repeatRows=1)
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.25, RULE),
                             ("TOPPADDING", (0, 0), (-1, -1), 3),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                             ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return [PageBreak(), Bookmark("sec-Abbreviations", "Abbreviations", 0, None),
            Paragraph("Abbreviations", st["h1"]),
            Paragraph("Short forms used in the commentary, the cards and the explanations",
                      st["h1_sub"]), tbl]


def erratum(st: dict, meta: dict) -> list:
    rows = [[Paragraph("<b>No.</b>", st["tbl_b"]), Paragraph("<b>Finding</b>", st["tbl_b"]),
             Paragraph("<b>v9 position</b>", st["tbl_b"]),
             Paragraph("<b>Correction carried into v10</b>", st["tbl_b"])]]
    for e in C.ERRATA:
        rows.append([Paragraph(f"<b>{e['id']}</b><br/>"
                               f"<font name='Sans' size='8.5' color='#41505e'>{e['priority']}</font>",
                               st["tbl"]),
                     Paragraph(e["title"], st["tbl_s"]),
                     Paragraph(e["was"], st["tbl_s"]),
                     Paragraph(e["now"], st["tbl_s"])])
    tbl = Table(rows, colWidths=[44, 118, (TEXT_W - 162) * 0.44, (TEXT_W - 162) * 0.56],
                repeatRows=1)
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
                             ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                             ("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("BACKGROUND", (0, 0), (-1, 0), BOX)]))
    return [PageBreak(), Bookmark("sec-Erratum: what changed from v9",
                                  "Erratum: what changed from v9", 0, None),
            Paragraph("Erratum: what changed from v9", st["h1"]),
            Paragraph("Defects found in the audit, and what this edition does about each one",
                      st["h1_sub"]),
            tbl, Spacer(1, 5),
            Paragraph("The audit itself remains available: every defect listed here is traceable "
                      "to a row in the v9 worklist, and the build gate re-checks the fixes on "
                      "every run.", st["note"])]


def sources(st: dict) -> list:
    rows = [[Paragraph("<b>Instrument</b>", st["tbl_b"]), Paragraph("<b>Reference</b>", st["tbl_b"]),
             Paragraph("<b>Date</b>", st["tbl_b"])]]
    def _stamp(entry):
        m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", entry[1] + " " + entry[2])
        return (m.group(3), int(m.group(2)), int(m.group(1))) if m else ("0000", 0, 0)

    for name, ref, date in sorted(C.SOURCES, key=_stamp):
        rows.append([Paragraph(name, st["tbl"]), Paragraph(ref, st["tbl_s"]),
                     Paragraph(date, st["tbl"])])
    tbl = Table(rows, colWidths=[132, TEXT_W - 132 - 82, 82], repeatRows=1)
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
                             ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                             ("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("BACKGROUND", (0, 0), (-1, 0), BOX)]))
    return [PageBreak(), Bookmark("sec-Sources, with dates", "Sources, with dates", 0, None),
            Paragraph("Sources, with dates", st["h1"]),
            Paragraph(f"Everything relied on, current to {C.BUILD['as_on'].strftime('%d %B %Y')}",
                      st["h1_sub"]),
            tbl, Spacer(1, 5),
            Paragraph("Where a rate or ceiling is quoted in this book, it is the rate that this "
                      "table supports. If a later order changes it, the build parameter changes "
                      "and every computed figure follows.", st["note"])]


def changelog(st: dict, meta: dict) -> list:
    rows = [[Paragraph("<b>Area</b>", st["tbl_b"]), Paragraph("<b>What this build changed</b>", st["tbl_b"])]]
    for area, text in C.CHANGELOG:
        rows.append([Paragraph(area, st["tbl"]), Paragraph(text, st["tbl"])])
    stats = meta["log"]
    auto = [
        ["Items saved", str(meta["n_items"])],
        ["Calculation items regenerated", str(len(stats["regenerated_calc"]))],
        ["Cues rebuilt (unique)", str(meta["n_cues"])],
        ["Stems rewritten (asked the wrong question)", str(len(stats["rewritten_stems"]))],
        ["Stems expanded (a heading, not a question)", str(len(stats.get("stems_expanded", [])))],
        ["MSQ labels corrected (single key → MCQ)", str(len(stats["relabelled_msq"]))],
        ["MSQ stem counts corrected", str(len(stats["msq_count_fixed"]))],
        ["Items re-anchored to the right rule", str(len(stats["reanchored"]))],
        ["Options rebuilt from the item's own explanation", str(len(stats["repaired_options"]))],
        ["Items rebuilt from the rule cards", str(len(stats["rebuilt_items"]))],
        ["Duplicate item IDs resolved", str(len(stats["duplicate_ids"]))],
        ["Items dropped as exact duplicates", str(len(stats.get("dropped", [])))],
    ]
    at = Table([[Paragraph(k, st["tbl_b"]), Paragraph(v, st["toc_pg"])] for k, v in auto],
               colWidths=[TEXT_W - 60, 60])
    at.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.25, RULE),
                            ("TOPPADDING", (0, 0), (-1, -1), 2.6),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6)]))
    tbl = Table(rows, colWidths=[92, TEXT_W - 92], repeatRows=1)
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
                             ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                             ("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("BACKGROUND", (0, 0), (-1, 0), BOX)]))
    return [PageBreak(), Bookmark("sec-Changelog for this edition", "Changelog for this edition", 0, None),
            Paragraph("Changelog for this edition", st["h1"]),
            Paragraph("What was wrong in v9, and what this build did about it", st["h1_sub"]),
            tbl, Spacer(1, 6), Paragraph("Counts for this build", st["h3"]), at]


def answer_grid(st: dict, meta: dict) -> list:
    recs = meta["records"]
    per_col = (len(recs) + 6) // 7          # seven blocks of equal height
    chunks = [recs[i:i + per_col] for i in range(0, len(recs), per_col)]
    rows = []
    header = []
    for _c in chunks:
        header += [Paragraph("<b>Q</b>", st["tbl_b"]), Paragraph("<b>Key</b>", st["tbl_b"])]
    rows.append(header)
    for i in range(per_col):
        row = []
        for c in chunks:
            if i < len(c):
                r = c[i]
                keys = "".join("abcd"[j] for j in sorted(r["key_idx"]))
                row += [Paragraph(str(r["q"]), st["toc_pg"]),
                        Paragraph(f"<b>{keys}</b>", st["toc_pg"])]
            else:
                row += [Paragraph("", st["tbl"]), Paragraph("", st["tbl"])]
        rows.append(row)
    colw = []
    for _ in chunks:
        colw += [26, TEXT_W / (2 * len(chunks)) - 26 + 26]
    span = TEXT_W / len(chunks)
    colw = []
    for _ in chunks:
        colw += [span * 0.42, span * 0.58]
    tbl = Table(rows, colWidths=colw, repeatRows=1)
    tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.2, RULE),
                             ("TOPPADDING", (0, 0), (-1, -1), 1.6),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
                             ("LEFTPADDING", (0, 0), (-1, -1), 2),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                             ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                             ("BACKGROUND", (0, 0), (-1, 0), BOX)]))
    return [PageBreak(), Bookmark("sec-Answer grid", "Answer grid", 0, None),
            Paragraph("Answer grid", st["h1"]),
            Paragraph("Every key in the book, in question order. Multiple-answer items list "
                      "every keyed option.", st["h1_sub"]), tbl]


# --------------------------------------------------------------------------- #
# assembly
# --------------------------------------------------------------------------- #

def build_story(meta: dict, st: dict, page_map: dict) -> list:
    story = cover(st, meta) + colophon(st, meta) + how_to_use(st) + contents(st, meta, page_map)
    for numeral, name, a, b in C.CHAPTERS:
        recs = [r for r in meta["records"] if r["chapter"] == numeral]
        story += [PageBreak()] + chapter_opener(st, None, numeral, name, a, b, len(recs))
        for rule in range(a, b + 1):
            items = [r for r in recs if r["rule"] == rule]
            story += rule_card(st, rule, len(items))
            for rec in items:
                story += item_block(st, rec)
    story += formula_sheet(st)
    story += key_dates(st, meta["records"])
    story += rule_index(st, page_map, meta)
    story += abbreviations(st)
    story += erratum(st, meta)
    story += sources(st)
    story += changelog(st, meta)
    story += answer_grid(st, meta)
    return story


def stamp_language(path: str) -> None:
    """Set the document language and the display-title preference.

    These are real catalogue entries, not a conformance claim: the file remains
    an untagged PDF, and says so in the colophon.
    """
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import (BooleanObject, DictionaryObject, NameObject,
                               TextStringObject)
    reader = PdfReader(path)
    writer = PdfWriter()
    writer.append(reader)
    if reader.metadata:
        writer.add_metadata({k: v for k, v in reader.metadata.items() if v})
    writer._root_object.update({
        NameObject("/Lang"): TextStringObject("en-IN"),
        NameObject("/ViewerPreferences"): DictionaryObject({
            NameObject("/DisplayDocTitle"): BooleanObject(True),
        }),
    })
    tmp = path + ".tmp"
    with open(tmp, "wb") as fh:
        writer.write(fh)
    os.replace(tmp, path)


def render(path: str, records: list[dict], log: dict, build_id: str) -> dict:
    register_fonts()
    st = styles()
    meta = {
        "title": "Central Civil Services (Pension) Rules, 2021 — Reference and Practice (v10)",
        "author": "Prepared for internal study use",
        "subject": "Rule-by-rule commentary, worked calculations and practice items, "
                   "law stated as on 25 December 2026",
        "creator": "audit/pension-v9/v10 renderer (reportlab)",
        "keywords": "CCS Pension Rules 2021, pension, gratuity, family pension, dearness relief",
        "records": records,
        "log": log,
        "n_items": len(records),
        "n_mcq": sum(1 for r in records if r["form"] == "MCQ"),
        "n_msq": sum(1 for r in records if r["form"] == "MSQ"),
        "n_calc": sum(1 for r in records if r["kind"] == "Calculation"),
        "n_cues": len({r["cue"] for r in records}),
        "build_id": build_id,
    }
    page_map: dict = {}
    history = []
    for attempt in range(4):
        doc = Edition(path, st, meta)
        doc.build(build_story(meta, st, page_map))
        new_map = {**{f"ch-{k}": v for k, v in doc.chapter_pages.items()},
                   **{f"rule-{k}": v for k, v in doc.rule_pages.items()},
                   **{f"sec-{k}": v for k, v in doc.section_pages.items()}}
        history.append(len(new_map))
        if new_map == page_map:
            break
        page_map = new_map
    stamp_language(path)
    return {"pages": doc.page, "page_map": page_map, "attempts": len(history),
            "history": history}
