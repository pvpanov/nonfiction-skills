#!/usr/bin/env python3
"""Optional deterministic structural views and anti-ghostwriting linters for structure-nonfiction.

Provides purely mechanical operations (paragraph seams, progressive no-lookahead cold-read slices,
clean spoken-walkthrough cues, outline dependency/bound accounting, review quote authentication,
and post-rewrite model-string leak checks). Never scores prose style, readability, or hedges.

Exit codes:
  0 — passed (warnings printed if any)
  1 — advisory warnings present when --strict is set
  2 — hard structural, lineage, ghostwriting, or usage error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

TURN_HEADER_RE = re.compile(r"^\[(?P<id>[A-Za-z0-9_.-]+)\s+(?P<meta>[^\]]+)\]\s*$")
PHASE_GATE_RE = re.compile(r"^---\s*PHASE(?:\s+GATE|\s+2)\b.*---\s*$", re.IGNORECASE)

STITCH_TAG_RE = re.compile(
    r"\[(?P<kind>V|CUT|JOIN|AUTHOR|GAP|MODEL-BG|EDITOR|CHECK)(?::\s*(?P<arg>[^\]]*))?\]"
)
BRACKET_GLUE_RE = re.compile(r"\[(?P<glue>[^\]]+)\]")
HEADING_RE = re.compile(r"^(?P<hashes>#{1,6})\s+(?P<title>.+?)\s*$")
BEAT_HEADER_RE = re.compile(r"^(?P<bid>B\d{1,3})\s*\|\s*(?P<role>[A-Za-z0-9_-]+)(?:\s*\|.*)?$")

BRIEF_POS_RE = re.compile(r"^###\s+(?P<pid>P\d+)\b")
BRIEF_CHALLENGE_RE = re.compile(
    r"^-\s*\*\*Challenge\s+(?P<oid>O\d+)\s*(?:\(\s*on\s+(?P<target>P\d+)\s*\))?:\*\*",
    re.IGNORECASE,
)
BRIEF_DISPOSITION_RE = re.compile(r"^\s*-\s*\*\*Disposition:\*\*\s*`?(?P<disp>[a-zA-Z0-9_-]+)`?", re.IGNORECASE)
BRIEF_BOUNDARY_RE = re.compile(r"^\s*-\s*\*\*Boundary\s*/\s*reversal:\*\*\s*(?P<val>.+?)\s*$", re.IGNORECASE)

ALLOWED_ROLES = {
    "case",
    "prior",
    "question",
    "demonstration",
    "claim",
    "definition",
    "background",
    "objection",
    "bound",
    "turn",
    "close",
    "observation",
    "distinction",
}

ALLOWED_NEXT_KINDS = {"CONTINUE", "RETURN", "SIBLING", "LINK", "GAP", "END"}

BANNED_CAUSAL_GLUE_WORDS = {
    "because",
    "therefore",
    "however",
    "thus",
    "hence",
    "consequently",
    "although",
    "whereas",
}

SHORTHAND_MAP = {
    "w/": "with",
    "w/o": "without",
    "b/c": "because",
    "mb": "maybe",
    "prob": "probably",
    "def": "definitely",
    "tmrw": "tomorrow",
    "u": "you",
}

SIGNPOST_OPENER_RE = re.compile(
    r"^(?:furthermore|moreover|additionally|in addition|moving on\b|having (?:discussed|established|examined|explored)\b|"
    r"another important\b|it is (?:also )?worth noting\b|in conclusion\b|this brings us to\b)",
    re.IGNORECASE,
)

GHOSTWRITING_REVIEW_PATTERNS = [
    re.compile(r"\byou (?:could|might|can) (?:write|say|phrase it as)\b", re.IGNORECASE),
    re.compile(r"\btry (?:writing|a transition like|a bridge like|phrasing like)\b", re.IGNORECASE),
    re.compile(r"\bsuggested (?:transition|wording|sentence|prose|rewrite|opening|closing)\s*:", re.IGNORECASE),
    re.compile(r"\brewrite as\s*:", re.IGNORECASE),
    re.compile(r"\breplace with\s*:", re.IGNORECASE),
]

TRAVELING_DISPOSITIONS = {"scoped", "held-tension", "overruled"}


@dataclass
class Turn:
    turn_id: str
    speaker: str
    flags: List[str]
    text: str
    phase: int
    line_no: int

    @property
    def is_subject(self) -> bool:
        return self.speaker == "A"

    @property
    def is_assent(self) -> bool:
        return "assent" in self.flags


@dataclass
class CheckReport:
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    stats: Dict[str, object] = field(default_factory=dict)


@dataclass
class ParagraphUnit:
    index: int
    line_no: int
    section: str
    has_h2_seen: bool
    raw_text: str
    clean_text: str
    word_count: int
    first_sentence: str
    last_sentence: str
    tags: List[str]
    signpost_opener: bool


def strip_frontmatter(text: str) -> Tuple[str, int]:
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                return "\n".join(lines[idx + 1 :]), idx + 1
    return text, 0


def split_blocks(text: str) -> List[Tuple[int, str]]:
    body, offset = strip_frontmatter(text)
    blocks: List[Tuple[int, str]] = []
    cur: List[str] = []
    start_line = 1 + offset
    for idx, line in enumerate(body.splitlines(), start=1 + offset):
        if not line.strip():
            if cur:
                blocks.append((start_line, "\n".join(cur)))
                cur = []
        else:
            if not cur:
                start_line = idx
            cur.append(line)
    if cur:
        blocks.append((start_line, "\n".join(cur)))
    return blocks


def parse_record(text: str) -> Dict[str, Turn]:
    turns: Dict[str, Turn] = {}
    phase = 1
    current_id: Optional[str] = None
    current_speaker = ""
    current_flags: List[str] = []
    current_line = 0
    buf: List[str] = []

    def flush() -> None:
        nonlocal current_id, buf
        if current_id is not None:
            turns[current_id] = Turn(
                turn_id=current_id,
                speaker=current_speaker,
                flags=list(current_flags),
                text="\n".join(buf).strip(),
                phase=phase,
                line_no=current_line,
            )
        current_id = None
        buf = []

    for idx, raw_line in enumerate(text.splitlines(), start=1):
        if PHASE_GATE_RE.match(raw_line.strip()):
            flush()
            phase = 2
            continue
        m = TURN_HEADER_RE.match(raw_line.strip())
        if m:
            flush()
            tid = m.group("id")
            if tid in turns:
                raise ValueError(f"Duplicate turn ID '{tid}' at line {idx}")
            parts = m.group("meta").strip().split()
            speaker_raw = parts[0].upper()
            speaker = "M" if speaker_raw.startswith("M") else speaker_raw
            flags = [p.lower() for p in parts[1:]]
            current_id = tid
            current_speaker = speaker
            current_flags = flags
            current_line = idx
            continue
        if current_id is not None:
            buf.append(raw_line)
    flush()
    return turns


def normalize_for_match(s: str, expand_shorthand: bool = True) -> str:
    s = s.strip()
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2014", " — ").replace("\u2013", " - ")
    tokens = s.split()
    if expand_shorthand:
        norm_tokens: List[str] = []
        for tok in tokens:
            lead = ""
            trail = ""
            core = tok
            while core and core[0] in "\"'([":
                lead += core[0]
                core = core[1:]
            while core and core[-1] in "\"'.,;:!?)]":
                trail = core[-1] + trail
                core = core[:-1]
            repl = SHORTHAND_MAP.get(core.lower())
            if repl is not None:
                core = repl
            norm_tokens.append(lead + core + trail)
        tokens = norm_tokens
    return re.sub(r"\s+", " ", " ".join(tokens)).strip()


def strip_bracket_glue(text: str) -> Tuple[str, List[str]]:
    glues: List[str] = []

    def repl(m: re.Match[str]) -> str:
        glues.append(m.group("glue").strip())
        return " "

    cleaned = BRACKET_GLUE_RE.sub(repl, text)
    return cleaned, glues


def find_ordered_segments(source_text: str, segments: Sequence[str]) -> Tuple[bool, Optional[str]]:
    src_norm = normalize_for_match(source_text, expand_shorthand=True)
    cursor = 0
    for raw_seg in segments:
        seg = raw_seg.strip()
        if not seg:
            continue
        seg_norm = normalize_for_match(seg, expand_shorthand=True)
        candidates = [seg_norm]
        if seg_norm and seg_norm[-1] in ".,;":
            candidates.append(seg_norm[:-1].strip())
        matched_pos = -1
        matched_len = 0
        for cand in candidates:
            if not cand:
                continue
            pos = src_norm.find(cand, cursor)
            if pos == -1 and cand[0].isalpha():
                alt = (cand[0].lower() if cand[0].isupper() else cand[0].upper()) + cand[1:]
                pos = src_norm.find(alt, cursor)
            if pos != -1:
                matched_pos = pos
                matched_len = len(cand)
                break
        if matched_pos == -1:
            return False, seg
        cursor = matched_pos + matched_len
    return True, None


def split_sentences(text: str) -> List[str]:
    flat = re.sub(r"\s+", " ", text).strip()
    if not flat:
        return []
    parts = re.split(r"(?<=[.!?])\s+(?=[\"'(\[]?[A-Z0-9])", flat)
    return [p.strip() for p in parts if p.strip()]


def extract_paragraphs(text: str) -> Tuple[List[ParagraphUnit], List[Tuple[int, str, str]]]:
    paragraphs: List[ParagraphUnit] = []
    headings: List[Tuple[int, str, str]] = []
    current_section = "(opening)"
    has_h2_seen = False

    for line_no, block in split_blocks(text):
        stripped = block.strip()
        m_h = HEADING_RE.match(stripped)
        if m_h and "\n" not in stripped:
            level = m_h.group("hashes")
            title = m_h.group("title").strip()
            headings.append((line_no, level, title))
            if len(level) >= 2:
                current_section = title
                has_h2_seen = True
            continue

        tags = [m.group("kind") for m in STITCH_TAG_RE.finditer(stripped)]
        if "EDITOR" in tags:
            continue

        if "GAP" in tags and not any(k in ("V", "CUT", "JOIN", "AUTHOR", "MODEL-BG") for k in tags):
            gap_matches = [m.group("arg") or "" for m in STITCH_TAG_RE.finditer(stripped) if m.group("kind") == "GAP"]
            clean = "[GAP: " + "; ".join(g.strip() for g in gap_matches if g.strip()) + "]"
        else:
            wo_tags = STITCH_TAG_RE.sub("", stripped).strip()
            clean = BRACKET_GLUE_RE.sub(lambda m: m.group("glue"), wo_tags)
            clean = re.sub(r"\s+", " ", clean).strip()

        if not clean:
            continue

        sents = split_sentences(clean)
        first_s = sents[0] if sents else clean
        last_s = sents[-1] if sents else clean
        wc = len(clean.split())
        p_idx = len(paragraphs) + 1
        paragraphs.append(
            ParagraphUnit(
                index=p_idx,
                line_no=line_no,
                section=current_section,
                has_h2_seen=has_h2_seen,
                raw_text=stripped,
                clean_text=clean,
                word_count=wc,
                first_sentence=first_s,
                last_sentence=last_s,
                tags=tags,
                signpost_opener=bool(SIGNPOST_OPENER_RE.search(first_s)),
            )
        )
    return paragraphs, headings


def parse_brief_inventory(brief_text: str) -> Tuple[Set[str], Dict[str, Tuple[Optional[str], str]], Set[str]]:
    """Return (held_positions, challenges={O_id: (target_P, disposition)}, bounded_positions)."""
    positions: Set[str] = set()
    challenges: Dict[str, Tuple[Optional[str], str]] = {}
    bounded_positions: Set[str] = set()

    current_pos: Optional[str] = None
    current_chal: Optional[str] = None
    current_chal_target: Optional[str] = None

    for raw_line in brief_text.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("## "):
            current_pos = None
            current_chal = None
            continue
        m_p = BRIEF_POS_RE.match(stripped)
        if m_p:
            current_pos = m_p.group("pid")
            positions.add(current_pos)
            continue
        if current_pos is not None:
            m_b = BRIEF_BOUNDARY_RE.match(raw_line)
            if m_b:
                val = m_b.group("val").strip().lower().strip("`")
                if val and not any(tok in val for tok in ("none", "unknown", "n/a", "<where")):
                    bounded_positions.add(current_pos)
        m_c = BRIEF_CHALLENGE_RE.match(stripped)
        if m_c:
            current_chal = m_c.group("oid")
            current_chal_target = m_c.group("target")
            challenges[current_chal] = (current_chal_target, "unknown")
            continue
        if current_chal is not None:
            m_d = BRIEF_DISPOSITION_RE.match(raw_line)
            if m_d:
                challenges[current_chal] = (current_chal_target, m_d.group("disp").lower())
    return positions, challenges, bounded_positions


def cmd_seams(args: argparse.Namespace) -> int:
    text = Path(args.draft).read_text(encoding="utf-8")
    paras, _ = extract_paragraphs(text)
    total_words = sum(p.word_count for p in paras)
    pre_h2_words = sum(p.word_count for p in paras if not p.has_h2_seen)
    pre_h2_pct = round((pre_h2_words / total_words) * 100.0, 1) if total_words else 0.0

    sec_totals: Dict[str, int] = {}
    for p in paras:
        sec_totals[p.section] = sec_totals.get(p.section, 0) + p.word_count

    if args.json:
        payload = {
            "total_paragraphs": len(paras),
            "total_words": total_words,
            "opening_before_first_h2_words": pre_h2_words,
            "opening_before_first_h2_pct": pre_h2_pct,
            "sections": [
                {
                    "section": sec,
                    "words": wc,
                    "share_pct": round((wc / total_words) * 100.0, 1) if total_words else 0.0,
                }
                for sec, wc in sec_totals.items()
            ],
            "paragraphs": [
                {
                    "paragraph": f"P{p.index}",
                    "index": p.index,
                    "line": p.line_no,
                    "section": p.section,
                    "words": p.word_count,
                    "first_sentence": p.first_sentence,
                    "last_sentence": p.last_sentence,
                    "tags": p.tags,
                    "signpost_opener": p.signpost_opener,
                }
                for p in paras
            ],
        }
        out_str = json.dumps(payload, indent=2) + "\n"
    else:
        lines: List[str] = [
            f"# Seam & Proportion Map ({len(paras)} paragraphs, {total_words} words)",
            f"- Opening before first H2: {pre_h2_words} words ({pre_h2_pct}%)",
            "- Section shares: "
            + ", ".join(
                f"{sec}: {wc}w ({round((wc / total_words) * 100.0, 1) if total_words else 0.0}%)"
                for sec, wc in sec_totals.items()
            ),
            "",
        ]
        cur_sec = None
        for p in paras:
            if p.section != cur_sec:
                cur_sec = p.section
                lines.append(f"## Section: {cur_sec}")
            flags: List[str] = []
            if p.signpost_opener:
                flags.append("signpost-opener")
            for tk in ("GAP", "MODEL-BG", "CHECK"):
                if tk in p.tags:
                    flags.append(tk)
            flag_str = f" [{', '.join(flags)}]" if flags else ""
            lines.append(f"- ¶{p.index} (L{p.line_no}, {p.word_count}w){flag_str}")
            lines.append(f"  IN : {p.first_sentence}")
            if p.last_sentence != p.first_sentence:
                lines.append(f"  OUT: {p.last_sentence}")
        out_str = "\n".join(lines).rstrip() + "\n"

    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(out_str, encoding="utf-8")
        print(f"Wrote seam map ({len(paras)} paragraphs) to {out_p.as_posix()}")
    else:
        sys.stdout.write(out_str)
    return 0


def compute_stop_indices(total: int, stops: int) -> List[int]:
    if total <= 0:
        return []
    if stops <= 1:
        return [total]
    if stops == 3:
        s1 = min(total, max(1, round(total * 0.25) if total >= 4 else 1))
        if total >= 3 and s1 < 2:
            s1 = 2
        s2 = min(total, max(s1, round(total * 0.55)))
        return [s1, s2, total]
    indices: List[int] = []
    for k in range(1, stops + 1):
        idx = min(total, max(1, round((total * k) / stops)))
        indices.append(idx)
    return indices


def render_reader_slice(paras: Sequence[ParagraphUnit], end_idx: int, stop_num: int, total_stops: int) -> str:
    lines: List[str] = [f"# Cold-Read Slice — Stop {stop_num} of {total_stops} (¶1..¶{end_idx})", ""]
    cur_sec = "(opening)"
    for p in paras[:end_idx]:
        if p.section != cur_sec:
            cur_sec = p.section
            lines.append(f"## {cur_sec}")
            lines.append("")
        prefix_notes: List[str] = []
        if "MODEL-BG" in p.tags:
            prefix_notes.append("[MODEL-BG]")
        if "CHECK" in p.tags:
            prefix_notes.append("[CHECK]")
        note = (" ".join(prefix_notes) + " ") if prefix_notes else ""
        lines.append(f"[¶{p.index}] {note}{p.clean_text}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def cmd_reveal(args: argparse.Namespace) -> int:
    text = Path(args.draft).read_text(encoding="utf-8")
    paras, _ = extract_paragraphs(text)
    stops = max(1, args.stops)
    cutoffs = compute_stop_indices(len(paras), stops)
    written: List[Dict[str, object]] = []

    if args.out_dir:
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        for i, end_idx in enumerate(cutoffs, start=1):
            content = render_reader_slice(paras, end_idx, i, len(cutoffs))
            fp = out_dir / f"stop-{i}.md"
            fp.write_text(content, encoding="utf-8")
            written.append({"stop": i, "end_paragraph": end_idx, "path": fp.as_posix()})
        if args.json:
            print(json.dumps({"total_paragraphs": len(paras), "stops": written}, indent=2))
        else:
            for item in written:
                print(f"Stop {item['stop']}: ¶1..¶{item['end_paragraph']} -> {item['path']}")
        return 0

    if args.json:
        slices = [
            {
                "stop": i,
                "end_paragraph": end_idx,
                "text": render_reader_slice(paras, end_idx, i, len(cutoffs)),
            }
            for i, end_idx in enumerate(cutoffs, start=1)
        ]
        print(json.dumps({"total_paragraphs": len(paras), "stops": slices}, indent=2))
    else:
        chunks = [render_reader_slice(paras, end_idx, i, len(cutoffs)) for i, end_idx in enumerate(cutoffs, start=1)]
        sys.stdout.write("\n---\n\n".join(chunks))
    return 0


def cmd_walkthrough(args: argparse.Namespace) -> int:
    text = Path(args.outline).read_text(encoding="utf-8")
    blocks = split_blocks(text)
    title = "Outline"
    gov_q = "(not specified)"
    parked_lines: List[str] = []
    cues: List[str] = []

    current_beat_label: Optional[str] = None
    beat_counter = 0

    for _, block in blocks:
        stripped = block.strip()
        m_h = HEADING_RE.match(stripped)
        if m_h and len(m_h.group("hashes")) == 1:
            title = m_h.group("title")
            continue

        tags = list(STITCH_TAG_RE.finditer(stripped))
        kinds = [m.group("kind") for m in tags]
        if "EDITOR" in kinds:
            for line in stripped.splitlines():
                l_strip = line.strip()
                if l_strip.lower().startswith("governing question:"):
                    gov_q = l_strip.split(":", 1)[1].strip()
                m_b = BEAT_HEADER_RE.match(l_strip)
                if m_b:
                    current_beat_label = f"{m_b.group('bid')} ({m_b.group('role')})"
                if re.match(r"^-\s*P\d+\s*:\s*PARKED\b", l_strip, re.IGNORECASE) or l_strip.lower().startswith("parked:"):
                    parked_lines.append(l_strip)
            continue

        if "GAP" in kinds:
            for m in tags:
                if m.group("kind") == "GAP":
                    q_txt = (m.group("arg") or "").strip()
                    cues.append(f"   - *Open bridge to answer aloud:* {q_txt}")
            continue

        wo_tags = STITCH_TAG_RE.sub("", stripped).strip()
        clean = BRACKET_GLUE_RE.sub(lambda m: m.group("glue"), wo_tags)
        clean = re.sub(r"\s+", " ", clean).strip()
        if clean:
            beat_counter += 1
            label = current_beat_label or f"Beat {beat_counter}"
            snippet = clean if len(clean) <= 160 else clean[:157].rstrip() + "..."
            cues.append(f"{beat_counter}. **{label}:** \"{snippet}\"")
            current_beat_label = None

    out_lines = [
        f"# Walkthrough Cues — {title}",
        "",
        f"**Governing question:** {gov_q}",
        "",
    ]
    out_lines.extend(cues if cues else ["*(No author anchor blocks found yet)*"])
    if parked_lines:
        out_lines.extend(["", "**Parked outside this piece:**"])
        for pl in parked_lines:
            out_lines.append(f"- {pl.lstrip('- ').strip()}")
    output = "\n".join(out_lines).rstrip() + "\n"

    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(output, encoding="utf-8")
        print(f"Wrote spoken walkthrough strip to {out_p.as_posix()}")
    else:
        sys.stdout.write(output)
    return 0


def verify_outline_document(
    outline_text: str,
    brief_text: Optional[str],
    turns: Optional[Dict[str, Turn]],
    max_beats: int,
    max_gaps: int,
) -> CheckReport:
    rep = CheckReport()
    blocks = split_blocks(outline_text)

    gov_question: Optional[str] = None
    gov_line = 1
    beats_order: List[str] = []
    beat_index: Dict[str, int] = {}
    beat_roles: Dict[str, str] = {}
    beat_requires: Dict[str, List[Tuple[int, str]]] = {}
    beat_next: Dict[str, Tuple[int, str, str]] = {}
    beat_content_kinds: Dict[str, List[str]] = {}
    used_refs: Set[str] = set()
    parked_refs: Set[str] = set()
    waived_refs: Set[str] = set()
    gap_count = 0

    current_beat: Optional[str] = None

    for line_no, block in blocks:
        stripped = block.strip()
        if HEADING_RE.match(stripped) and "\n" not in stripped:
            continue

        tags = list(STITCH_TAG_RE.finditer(stripped))
        if not tags:
            rep.errors.append(
                f"Line {line_no}: Untagged block in outline.md; separate [EDITOR], [V:...], [CUT:...], [GAP:...], or [MODEL-BG:...] blocks cleanly."
            )
            continue

        kinds = [m.group("kind") for m in tags]
        if "EDITOR" in kinds:
            other_kinds = [k for k in kinds if k != "EDITOR"]
            if other_kinds:
                rep.errors.append(
                    f"Line {line_no}: [EDITOR] block merges directly with {sorted(set(other_kinds))} without a blank line; "
                    f"separate with a blank line so verify_view.py render-clean does not drop content."
                )

            in_accounted = False
            for offset, raw_line in enumerate(stripped.splitlines()):
                cur_lno = line_no + offset
                l_strip = raw_line.strip()
                if l_strip == "[EDITOR]" or l_strip.startswith("[EDITOR]"):
                    l_after = STITCH_TAG_RE.sub("", l_strip).strip()
                    if not l_after:
                        continue
                    l_strip = l_after

                if l_strip.lower().startswith("governing question:"):
                    gov_question = l_strip.split(":", 1)[1].strip()
                    gov_line = cur_lno
                    continue

                if l_strip.lower().startswith("accounted for"):
                    in_accounted = True
                    current_beat = None
                    continue
                if l_strip.lower().startswith("decisions"):
                    in_accounted = False
                    continue

                m_b = BEAT_HEADER_RE.match(l_strip)
                if m_b:
                    in_accounted = False
                    bid = m_b.group("bid")
                    role = m_b.group("role").lower()
                    if bid in beat_index:
                        rep.errors.append(f"Line {cur_lno}: Duplicate beat ID '{bid}'.")
                    else:
                        beat_index[bid] = len(beats_order)
                        beats_order.append(bid)
                        beat_roles[bid] = role
                        beat_requires[bid] = []
                        beat_content_kinds[bid] = []
                    if role not in ALLOWED_ROLES:
                        rep.warnings.append(
                            f"Line {cur_lno}: Beat '{bid}' uses non-standard role '{role}' (expected one of {sorted(ALLOWED_ROLES)})."
                        )
                    current_beat = bid
                    continue

                if l_strip.lower().startswith("uses:"):
                    rhs = l_strip.split(":", 1)[1]
                    for tok in re.findall(r"\b(?:P\d+|O\d+|R\d+|J\d+|Q\d+|[A-Za-z0-9_.-]+)\b", rhs):
                        used_refs.add(tok)
                    continue

                if l_strip.lower().startswith("requires:") and current_beat is not None:
                    rhs = l_strip.split(":", 1)[1].strip()
                    for req_bid in re.findall(r"\bB\d{1,3}\b", rhs):
                        beat_requires[current_beat].append((cur_lno, req_bid))
                    continue

                if l_strip.lower().startswith("next:") and current_beat is not None:
                    rhs = l_strip.split(":", 1)[1].strip()
                    m_nk = re.match(r"^(?P<kind>[A-Z-]+)\b(?P<rest>.*)$", rhs)
                    if not m_nk or m_nk.group("kind") not in ALLOWED_NEXT_KINDS:
                        rep.errors.append(
                            f"Line {cur_lno}: Beat '{current_beat}' Next: must begin with one of {sorted(ALLOWED_NEXT_KINDS)}."
                        )
                    else:
                        beat_next[current_beat] = (cur_lno, m_nk.group("kind"), m_nk.group("rest").strip())
                    continue

                if l_strip.lower().startswith("parked:"):
                    rhs = l_strip.split(":", 1)[1]
                    for pid in re.findall(r"\b(?:P\d+|O\d+)\b", rhs):
                        parked_refs.add(pid)
                    continue

                if in_accounted:
                    for m_acc in re.finditer(r"\b(?P<id>P\d+|O\d+)\b[^:\n]*:\s*(?P<disp>PARKED|WAIVED|IN)\b", l_strip, re.IGNORECASE):
                        rid = m_acc.group("id")
                        disp = m_acc.group("disp").upper()
                        if disp == "PARKED":
                            parked_refs.add(rid)
                        elif disp == "WAIVED":
                            waived_refs.add(rid)
                        elif disp == "IN":
                            used_refs.add(rid)
            continue

        if current_beat is not None:
            beat_content_kinds[current_beat].extend(kinds)

        if "GAP" in kinds:
            gap_count += kinds.count("GAP")

        # Optional record provenance verification on non-EDITOR blocks
        if turns is not None:
            body_wo_tags = STITCH_TAG_RE.sub("", stripped).strip()
            for m in tags:
                kind = m.group("kind")
                arg = (m.group("arg") or "").strip()
                if kind == "MODEL-BG" and not arg:
                    rep.errors.append(f"Line {line_no}: [MODEL-BG] requires a source citation ([MODEL-BG:<source>]).")
                elif kind in ("V", "CUT"):
                    if not arg or arg not in turns:
                        rep.errors.append(f"Line {line_no}: [{kind}:{arg}] references unknown turn '{arg}'.")
                        continue
                    t = turns[arg]
                    if not t.is_subject or t.is_assent:
                        rep.errors.append(
                            f"Line {line_no}: [{kind}:{arg}] must reference a non-assent Subject ('A') turn."
                        )
                        continue
                    cleaned, glues = strip_bracket_glue(body_wo_tags)
                    for g in glues:
                        bad = sorted(set(re.findall(r"[a-zA-Z]+", g.lower())) & BANNED_CAUSAL_GLUE_WORDS)
                        if bad:
                            rep.errors.append(
                                f"Line {line_no}: Bracketed glue [{g}] inserts unsourced causal/contrastive connective(s) {bad}."
                            )
                    if kind == "V" and ("..." in cleaned or "\u2026" in cleaned):
                        rep.errors.append(f"Line {line_no}: [V:{arg}] contains ellipsis; use [CUT:{arg}].")
                        continue
                    segs = [cleaned] if kind == "V" else [p.strip() for p in re.split(r"(?:\.\.\.|\u2026)", cleaned) if p.strip()]
                    ok, bad_seg = find_ordered_segments(t.text, segs)
                    if not ok:
                        rep.errors.append(
                            f"Line {line_no}: [{kind}:{arg}] text does not match turn '{arg}' verbatim (around {bad_seg!r})."
                        )

    # Check Governing Question ownership
    if not gov_question:
        rep.errors.append("Outline is missing 'Governing question:' in the [EDITOR] header.")
    else:
        m_turn_ref = re.search(r"\[(?P<ref>[A-Za-z0-9_.:-]+)\]", gov_question)
        is_pending = bool(re.search(r"\b(?:PENDING|UNCONFIRMED)\b", gov_question, re.IGNORECASE))
        if not m_turn_ref and not is_pending:
            rep.errors.append(
                f"Line {gov_line}: Governing question must cite an author turn ID ([S1.N01] / [AUTHOR:...]) or be marked PENDING CONFIRMATION."
            )
        elif m_turn_ref and turns is not None:
            ref_tok = m_turn_ref.group("ref")
            if not ref_tok.upper().startswith(("AUTHOR", "EDITOR")):
                t = turns.get(ref_tok)
                if t is None:
                    rep.errors.append(f"Line {gov_line}: Governing question cites unknown turn '{ref_tok}'.")
                elif not t.is_subject or t.is_assent:
                    rep.errors.append(
                        f"Line {gov_line}: Governing question turn '{ref_tok}' must be a non-assent Subject ('A') turn."
                    )

    # Check beat count & gap cap
    if len(beats_order) > max_beats:
        rep.warnings.append(
            f"Outline has {len(beats_order)} beats (> max {max_beats}); consider parking off-spine beats to prevent catalogue drift."
        )
    if gap_count > max_gaps:
        rep.errors.append(
            f"Outline has {gap_count} open [GAP] blocks (> max {max_gaps}); return missing relationship pairs to extract-view instead of interviewing here."
        )

    # Check backward-only Requires DAG and Next LINK / MODEL-BG rules
    bg_only_beats: Set[str] = set()
    for bid in beats_order:
        ckinds = beat_content_kinds.get(bid, [])
        is_bg = beat_roles.get(bid) == "background" or (
            "MODEL-BG" in ckinds and not any(k in ("V", "CUT", "JOIN", "AUTHOR") for k in ckinds)
        )
        if is_bg:
            bg_only_beats.add(bid)

    for bid in beats_order:
        cur_idx = beat_index[bid]
        reqs = beat_requires.get(bid, [])
        for req_lno, req_bid in reqs:
            if req_bid not in beat_index:
                rep.errors.append(f"Line {req_lno}: Beat '{bid}' Requires unknown beat '{req_bid}'.")
            elif beat_index[req_bid] >= cur_idx:
                rep.errors.append(
                    f"Line {req_lno}: Beat '{bid}' has forward/self dependency on '{req_bid}'; dependencies must point backward."
                )
        req_ids = [r for _, r in reqs if r in beat_index]
        if req_ids and all(r in bg_only_beats for r in req_ids) and bid not in bg_only_beats:
            rep.errors.append(
                f"Beat '{bid}' depends solely on [MODEL-BG]/background beat(s) {req_ids}; surrounding author beats must connect without [MODEL-BG] carrying the seam."
            )

        if bid in beat_next:
            nlno, nkind, nrest = beat_next[bid]
            if nkind == "LINK":
                if bid in bg_only_beats:
                    rep.errors.append(
                        f"Line {nlno}: [MODEL-BG]/background beat '{bid}' cannot carry a substantive LINK seam."
                    )
                if not re.search(r"\b(?:R\d+|J\d+|O\d+|S\d+[A-Za-z0-9_.-]*|AUTHOR:[A-Za-z0-9_.-]+)\b", nrest):
                    rep.errors.append(
                        f"Line {nlno}: Beat '{bid}' declares a substantive LINK handover without citing an author relation (R1) or turn ID (S1.xx)."
                    )

    # Reconcile against view-brief.md if provided
    if brief_text is not None:
        positions, challenges, bounded_positions = parse_brief_inventory(brief_text)
        for pid in sorted(positions):
            if pid not in used_refs and pid not in parked_refs:
                rep.errors.append(
                    f"Held position '{pid}' from view-brief.md is unaccounted for (neither in any beat's Uses: nor marked PARKED)."
                )
        for oid, (target_p, disp) in sorted(challenges.items()):
            if target_p and target_p in used_refs and disp in TRAVELING_DISPOSITIONS:
                if oid not in used_refs and oid not in waived_refs:
                    rep.errors.append(
                        f"Bound/challenge '{oid}' (disposition={disp}, on {target_p}) did not travel with {target_p} (place in a beat's Uses: or mark WAIVED)."
                    )
        for b_pid in sorted(bounded_positions):
            if b_pid in used_refs:
                has_chal_on_p = any(
                    tp == b_pid and (oid in used_refs or oid in waived_refs) for oid, (tp, _) in challenges.items()
                )
                if not has_chal_on_p and len(beats_order) > 0:
                    # Advisory reminder if no O-tag covered the explicit boundary field
                    if "bound" not in beat_roles.values() and "turn" not in beat_roles.values():
                        rep.warnings.append(
                            f"Held position '{b_pid}' has a non-empty Boundary/reversal in view-brief.md; confirm its scope bound stays proximate."
                        )

    rep.stats = {
        "beats": len(beats_order),
        "open_gaps": gap_count,
        "used_refs": sorted(used_refs),
        "parked_refs": sorted(parked_refs),
        "waived_refs": sorted(waived_refs),
    }
    return rep


def cmd_check_outline(args: argparse.Namespace) -> int:
    outline_text = Path(args.outline).read_text(encoding="utf-8")
    brief_text = Path(args.brief).read_text(encoding="utf-8") if args.brief else None
    turns = parse_record(Path(args.record).read_text(encoding="utf-8")) if args.record else None

    rep = verify_outline_document(
        outline_text=outline_text,
        brief_text=brief_text,
        turns=turns,
        max_beats=args.max_beats,
        max_gaps=args.max_gaps,
    )
    return emit_report("check-outline", rep, strict=args.strict, as_json=args.json)


def cmd_check_review(args: argparse.Namespace) -> int:
    review_text = Path(args.review).read_text(encoding="utf-8")
    draft_text = Path(args.draft).read_text(encoding="utf-8")
    turns = parse_record(Path(args.record).read_text(encoding="utf-8")) if args.record else None

    rep = CheckReport()
    draft_norm = normalize_for_match(STITCH_TAG_RE.sub(" ", draft_text), expand_shorthand=True).lower()
    subject_corpus = [
        normalize_for_match(t.text, expand_shorthand=True).lower()
        for t in (turns.values() if turns else [])
        if t.is_subject and not t.is_assent
    ]

    finding_headings = 0
    point_quotes_checked = 0

    for line_no, raw_line in enumerate(review_text.splitlines(), start=1):
        stripped = raw_line.strip()
        if re.match(r"^###\s+\d+\.", stripped):
            finding_headings += 1

        for pat in GHOSTWRITING_REVIEW_PATTERNS:
            if pat.search(raw_line):
                rep.errors.append(
                    f"Line {line_no}: Review contains ghostwritten wording suggestion ({pat.pattern}); emit structural moves or POINT/ASK only."
                )

        if re.search(r"\bPOINT\b", raw_line):
            for m_q in re.finditer(r"[\"“](?P<q>[^\"”]{12,})[\"”]", raw_line):
                q_str = m_q.group("q").strip()
                if len(q_str.split()) < 4:
                    continue
                point_quotes_checked += 1
                q_norm = normalize_for_match(q_str, expand_shorthand=True).lower().rstrip(".,;:")
                in_draft = q_norm in draft_norm
                in_record = any(q_norm in sc for sc in subject_corpus)
                if not in_draft and not in_record:
                    rep.errors.append(
                        f"Line {line_no}: POINT move quotes {q_str!r}, which does not appear verbatim in draft.md or Subject ('A') turns of record.md."
                    )

    if finding_headings > 5:
        rep.warnings.append(
            f"Review lists {finding_headings} priority findings (>5 cap); report at most 5 load-bearing findings, macro-structure first."
        )

    rep.stats = {
        "priority_findings": finding_headings,
        "point_quotes_verified": point_quotes_checked,
    }
    return emit_report("check-review", rep, strict=args.strict, as_json=args.json)


def tokenize_words(text: str) -> List[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def build_ngrams(words: Sequence[str], k: int) -> Set[Tuple[str, ...]]:
    if len(words) < k:
        return set()
    return {tuple(words[i : i + k]) for i in range(len(words) - k + 1)}


def cmd_check_leaks(args: argparse.Namespace) -> int:
    draft_text = Path(args.draft).read_text(encoding="utf-8")
    k = max(4, args.min_words)
    rep = CheckReport()

    author_ngrams: Set[Tuple[str, ...]] = set()
    model_sources: List[Tuple[str, Set[Tuple[str, ...]]]] = []

    if args.record:
        turns = parse_record(Path(args.record).read_text(encoding="utf-8"))
        for t in turns.values():
            w = tokenize_words(t.text)
            if t.is_subject and not t.is_assent:
                author_ngrams |= build_ngrams(w, k)
            elif not t.is_subject:
                model_sources.append((f"record.md [{t.turn_id} {t.speaker}]", build_ngrams(w, k)))

    if args.brief:
        brief_text = Path(args.brief).read_text(encoding="utf-8")
        for idx, line in enumerate(brief_text.splitlines(), start=1):
            if "MAP:" in line:
                map_body = line.split("MAP:", 1)[1]
                model_sources.append((f"view-brief.md L{idx} (MAP)", build_ngrams(tokenize_words(map_body), k)))

    if args.outline:
        outline_text = Path(args.outline).read_text(encoding="utf-8")
        for line_no, block in split_blocks(outline_text):
            tags = [m.group("kind") for m in STITCH_TAG_RE.finditer(block)]
            if "EDITOR" in tags:
                for offset, eline in enumerate(block.splitlines()):
                    # Skip lines that quote a Subject turn directly inside [EDITOR]
                    if re.search(r"\[S\d", eline):
                        continue
                    if ":" in eline:
                        rhs = eline.split(":", 1)[1]
                        model_sources.append(
                            (f"outline.md L{line_no + offset} ([EDITOR])", build_ngrams(tokenize_words(rhs), k))
                        )

    marked_model_bg_blocks = 0
    leaks_found = 0

    for line_no, block in split_blocks(draft_text):
        stripped = block.strip()
        if HEADING_RE.match(stripped) and "\n" not in stripped:
            continue
        tags = [m.group("kind") for m in STITCH_TAG_RE.finditer(stripped)]
        if "EDITOR" in tags:
            continue
        if "MODEL-BG" in tags:
            marked_model_bg_blocks += 1
            continue

        clean = STITCH_TAG_RE.sub(" ", stripped)
        words = tokenize_words(clean)
        if len(words) < k:
            continue
        for i in range(len(words) - k + 1):
            gram = tuple(words[i : i + k])
            if gram in author_ngrams:
                continue
            for src_label, src_grams in model_sources:
                if gram in src_grams:
                    leaks_found += 1
                    phrase = " ".join(gram)
                    rep.errors.append(
                        f"Line {line_no}: Unmarked draft prose matches {k}-word model string {phrase!r} from {src_label}."
                    )
                    break
            if leaks_found and rep.errors and f"Line {line_no}:" in rep.errors[-1]:
                break

    rep.stats = {
        "min_words": k,
        "marked_model_bg_blocks": marked_model_bg_blocks,
        "leaks_found": leaks_found,
    }
    return emit_report("check-leaks", rep, strict=args.strict, as_json=args.json)


def emit_report(mode: str, rep: CheckReport, strict: bool, as_json: bool) -> int:
    ok = len(rep.errors) == 0 and (not strict or len(rep.warnings) == 0)
    if as_json:
        print(
            json.dumps(
                {
                    "command": mode,
                    "ok": ok,
                    "errors": rep.errors,
                    "warnings": rep.warnings,
                    "stats": rep.stats,
                },
                indent=2,
            )
        )
    else:
        status = "PASS" if not rep.errors else "FAIL"
        print(f"[{status}] {mode}: {len(rep.errors)} error(s), {len(rep.warnings)} warning(s) | stats={rep.stats}")
        for e in rep.errors:
            print(f"  ERROR: {e}")
        for w in rep.warnings:
            print(f"  WARN:  {w}")

    if rep.errors:
        return 2
    if strict and rep.warnings:
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Mechanical structural views and anti-ghostwriting checks for structure-nonfiction.")
    sub = p.add_subparsers(dest="command", required=True)

    p_s = sub.add_parser("seams", help="Extract paragraph numbering, entry/exit sentences, and section word shares.")
    p_s.add_argument("draft", help="Path to draft.md, stitched.md, or outline.md")
    p_s.add_argument("--out", help="Optional output file path")
    p_s.add_argument("--json", action="store_true", help="Emit JSON output")
    p_s.set_defaults(func=cmd_seams)

    p_r = sub.add_parser("reveal", help="Emit progressive tag-stripped prefix slices for isolated cold-reader stops.")
    p_r.add_argument("draft", help="Path to draft.md or stitched.md")
    p_r.add_argument("--stops", type=int, default=3, help="Number of progressive stops (default: 3)")
    p_r.add_argument("--out-dir", help="Optional directory to write stop-1.md..stop-N.md")
    p_r.add_argument("--json", action="store_true", help="Emit JSON output")
    p_r.set_defaults(func=cmd_reveal)

    p_w = sub.add_parser("walkthrough", help="Strip [EDITOR] apparatus from outline.md into a clean spoken-walkthrough cue card.")
    p_w.add_argument("outline", help="Path to outline.md")
    p_w.add_argument("--out", help="Optional output file path")
    p_w.set_defaults(func=cmd_walkthrough)

    p_co = sub.add_parser("check-outline", help="Verify outline beat DAG, blank-line safety, brief accounting, bound travel, and record quotes.")
    p_co.add_argument("outline", help="Path to outline.md")
    p_co.add_argument("--brief", help="Optional path to view-brief.md")
    p_co.add_argument("--record", help="Optional path to record.md")
    p_co.add_argument("--max-beats", type=int, default=9, help="Advisory beat cap (default: 9)")
    p_co.add_argument("--max-gaps", type=int, default=3, help="Hard cap on open [GAP] blocks before returning to extract-view (default: 3)")
    p_co.add_argument("--strict", action="store_true", help="Exit 1 when advisory warnings are present")
    p_co.add_argument("--json", action="store_true", help="Emit JSON report")
    p_co.set_defaults(func=cmd_check_outline)

    p_cr = sub.add_parser("check-review", help="Verify structure-review.md contains zero ghostwritten sentences and authentic POINT quotes.")
    p_cr.add_argument("review", help="Path to structure-review.md")
    p_cr.add_argument("--draft", required=True, help="Path to reviewed draft.md")
    p_cr.add_argument("--record", help="Optional path to record.md for POINT quote verification")
    p_cr.add_argument("--strict", action="store_true", help="Exit 1 when advisory warnings are present")
    p_cr.add_argument("--json", action="store_true", help="Emit JSON report")
    p_cr.set_defaults(func=cmd_check_review)

    p_cl = sub.add_parser("check-leaks", help="Check a freehand draft.md for unmarked verbatim leaks from model turns, MAP lines, or [EDITOR] notes.")
    p_cl.add_argument("draft", help="Path to freehand draft.md")
    p_cl.add_argument("--record", help="Optional path to record.md")
    p_cl.add_argument("--brief", help="Optional path to view-brief.md")
    p_cl.add_argument("--outline", help="Optional path to outline.md")
    p_cl.add_argument("--min-words", type=int, default=6, help="Minimum contiguous words to flag a model-text leak (default: 6)")
    p_cl.add_argument("--strict", action="store_true", help="Exit 1 when advisory warnings are present")
    p_cl.add_argument("--json", action="store_true", help="Emit JSON report")
    p_cl.set_defaults(func=cmd_check_leaks)

    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
