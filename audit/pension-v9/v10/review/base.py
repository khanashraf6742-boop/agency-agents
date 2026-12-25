"""Shared plumbing for the review swarm."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field, asdict

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "out")


@dataclass
class Finding:
    reviewer: str
    severity: str            # critical | high | medium | low
    title: str
    evidence: str
    count: int = 0
    fix: str = ""
    sample: list = field(default_factory=list)

    def as_dict(self) -> dict:
        return asdict(self)


class Context:
    """Everything a reviewer can look at, loaded once."""

    def __init__(self, items_path: str | None = None, pdf_path: str | None = None,
                 sample_pages: int = 0):
        import pymupdf

        self.items_path = items_path or os.path.join(OUT, "pension-v10.items.json")
        self.pdf_path = pdf_path or os.path.join(OUT, "pension-v10.pdf")
        data = json.load(open(self.items_path, encoding="utf-8"))
        self.items: list[dict] = data["items"]
        self.stats: dict = data.get("stats", {})
        self.build: dict = data.get("build", {})
        self.doc = pymupdf.open(self.pdf_path)
        self.pages = [p.get_text() for p in self.doc]
        self.text = "\n".join(self.pages)
        self.toc = self.doc.get_toc()
        self._cache = {}

    # -- convenience ------------------------------------------------------ #
    @property
    def page_count(self) -> int:
        return self.doc.page_count

    def chapter_of_page(self, pno: int) -> str:
        """Chapter whose opener most recently precedes this page (1-based pno)."""
        best = ""
        for level, title, page in self.toc:
            if level == 1 and title.startswith("Chapter ") and page <= pno:
                best = title
        return best

    def spans(self, pno: int):
        page = self.doc[pno - 1]
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    if span["text"].strip():
                        yield span

    def body_text(self) -> str:
        """Text with the running head and folio stripped out."""
        out = []
        for pno, page in enumerate(self.doc, start=1):
            lines = page.get_text().splitlines()
            keep = [ln for ln in lines
                    if ln.strip() and not ln.startswith("CCS (Pension) Rules, 2021") is False]
            out.append("\n".join(keep))
        return "\n".join(out)


def write_report(findings: list[Finding], path: str) -> None:
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    findings = sorted(findings, key=lambda f: (order[f.severity], f.reviewer))
    with open(path, "w", encoding="utf-8") as fh:
        json.dump([f.as_dict() for f in findings], fh, indent=1, ensure_ascii=False)
