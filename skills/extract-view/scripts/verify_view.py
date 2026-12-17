#!/usr/bin/env python3
"""Optional provenance verifier, clean-copy extractor, and reading-copy renderer for extract-view.

Checks textual lineage and speaker attribution only; never scores style, hedges, or rhetoric.
Exit codes:
  0 — hard provenance checks passed (warnings printed if any)
  1 — advisory warnings present when --strict is set
  2 — hard provenance / lineage / usage failure
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

TURN_HEADER_RE = re.compile(r"^\[(?P<id>[A-Za-z0-9_.-]+)\s+(?P<meta>[^\]]+)\]\s*$")
PHASE_GATE_RE = re.compile(r"^---\s*PHASE(?:\s+GATE|\s+2)\b.*---\s*$", re.IGNORECASE)

BRIEF_QUOTE_LINE_RE = re.compile(
    r"^(?:-\s+\*\*[A-Za-z0-9 _/-]+:\*\*\s*)?>\s*\[(?P<id>[A-Za-z0-9_.-]+)\]\s*(?P<quote>.+?)\s*$"
)
SOURCE_REFS_RE = re.compile(r"^\s*-\s*\*\*Source refs:\*\*\s*(?P<refs>.+?)\s*$", re.IGNORECASE)
HELD_HEADING_RE = re.compile(r"^##\s+2\.\s+Held positions\b", re.IGNORECASE)
VOICE_HEADING_RE = re.compile(r"^##\s+7\.\s+Verbatim voice anchors\b", re.IGNORECASE)
H2_RE = re.compile(r"^##\s+")
H3_POS_RE = re.compile(r"^###\s+(?P<pid>P\d+\b.*)$")

STITCH_TAG_RE = re.compile(
    r"\[(?P<kind>V|CUT|JOIN|AUTHOR|GAP|MODEL-BG|EDITOR|CHECK)(?::\s*(?P<arg>[^\]]*))?\]"
)
BRACKET_GLUE_RE = re.compile(r"\[(?P<glue>[^\]]+)\]")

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

QUANTIFIER_WORDS = {"always", "never", "every", "everyone", "nobody", "all", "proves", "prove"}
SPECIFICITY_RE = re.compile(
    r"(?:[$€£]\s*\d+(?:[.,]\d+)?\s*[kKmMbB]?|\b\d+(?:[.,]\d+)?\s*(?:million|billion|[MBK])\b|\bQ[1-4]\s+20\d{2}\b)"
)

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


@dataclass
class Turn:
    turn_id: str
    speaker: str  # 'A', 'Q', 'M', etc.
    flags: List[str]
    text: str
    phase: int  # 1 = pre-gate elicitation, 2 = post-gate stress-test
    line_no: int

    @property
    def is_subject(self) -> bool:
        return self.speaker == "A"

    @property
    def is_assent(self) -> bool:
        return "assent" in self.flags


@dataclass
class VerificationResult:
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    stats: Dict[str, int] = field(default_factory=dict)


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
    """Normalize whitespace and declared chat shorthand without altering lexical words or qualifiers."""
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
    joined = " ".join(tokens)
    joined = re.sub(r"\s+", " ", joined).strip()
    return joined


def strip_outer_quotes_and_punct(s: str) -> str:
    s = s.strip()
    if len(s) >= 2 and s[0] in ('"', "\u201c") and s[-1] in ('"', "\u201d"):
        s = s[1:-1].strip()
    return s


def strip_bracket_glue(text: str) -> Tuple[str, List[str]]:
    """Remove [bracketed] editorial glue (after Stage 2 tags are stripped), returning cleaned text and glue spans."""
    glues: List[str] = []

    def repl(m: re.Match[str]) -> str:
        glues.append(m.group("glue").strip())
        return " "

    cleaned = BRACKET_GLUE_RE.sub(repl, text)
    return cleaned, glues


def find_ordered_segments(source_text: str, segments: Sequence[str]) -> Tuple[bool, Optional[str]]:
    """Verify each segment matches a contiguous span of source_text in monotonic order.

    Allows sentence-initial capitalization differences and trailing period insertion only.
    """
    src_norm = normalize_for_match(source_text, expand_shorthand=True)
    cursor = 0
    for raw_seg in segments:
        seg = raw_seg.strip()
        if not seg:
            continue
        seg_norm = normalize_for_match(seg, expand_shorthand=True)
        # Allow trailing sentence punctuation added at end of cut/quote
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


def split_ellipsis(text: str) -> List[str]:
    parts = re.split(r"(?:\.\.\.|\u2026)", text)
    return [p.strip() for p in parts if p.strip()]


def audit_record_questions(turns: Dict[str, Turn], res: VerificationResult) -> None:
    for t in turns.values():
        if t.speaker == "Q" and t.phase == 1:
            q_marks = t.text.count("?")
            words = t.text.split()
            if q_marks > 1:
                res.warnings.append(
                    f"Record [{t.turn_id}] (Gear 1 question) has {q_marks} question marks; keep Gear 1 to one question per turn."
                )
            if len(words) > 30:
                res.warnings.append(
                    f"Record [{t.turn_id}] (Gear 1 question) is {len(words)} words (>30); prefer short, non-leading probes."
                )
            if re.search(r"\bwhy\b", t.text, re.IGNORECASE):
                res.warnings.append(
                    f"Record [{t.turn_id}] (Gear 1 question) uses 'why'; prefer concrete 'what/when/how' probes in Gear 1."
                )


def verify_brief(brief_text: str, turns: Dict[str, Turn], res: VerificationResult) -> None:
    audit_record_questions(turns, res)

    subject_vocab = set()
    for t in turns.values():
        if t.is_subject and not t.is_assent:
            subject_vocab.update(re.findall(r"[a-zA-Z]+", t.text.lower()))

    section = "header"
    current_pos: Optional[str] = None
    pos_valid_sources: Dict[str, List[str]] = {}
    quote_count = 0

    for line_no, line in enumerate(brief_text.splitlines(), start=1):
        stripped = line.strip()
        if HELD_HEADING_RE.match(stripped):
            section = "held"
            current_pos = None
            continue
        elif VOICE_HEADING_RE.match(stripped):
            section = "voice"
            current_pos = None
            continue
        elif H2_RE.match(stripped):
            section = "other"
            current_pos = None
            continue

        if section == "held":
            m_pos = H3_POS_RE.match(stripped)
            if m_pos:
                current_pos = m_pos.group("pid").strip()
                pos_valid_sources[current_pos] = []
                continue

        # Check Source refs lines inside Held positions
        if section == "held" and current_pos is not None:
            m_refs = SOURCE_REFS_RE.match(line)
            if m_refs:
                ref_ids = [r.strip() for r in re.split(r"[,;\s]+", m_refs.group("refs")) if r.strip()]
                for rid in ref_ids:
                    if rid.lower() in ("none", "n/a"):
                        continue
                    t = turns.get(rid)
                    if t is None:
                        res.errors.append(f"Line {line_no}: Held position '{current_pos}' cites unknown turn '{rid}'.")
                    elif not t.is_subject:
                        res.errors.append(
                            f"Line {line_no}: Held position '{current_pos}' cites non-subject turn '{rid}' (speaker={t.speaker})."
                        )
                    elif not t.is_assent:
                        pos_valid_sources[current_pos].append(rid)

        # Check quoted turns: > [S1.06] "..."
        m_q = BRIEF_QUOTE_LINE_RE.match(stripped)
        if m_q:
            quote_count += 1
            tid = m_q.group("id")
            q_raw = strip_outer_quotes_and_punct(m_q.group("quote"))
            t = turns.get(tid)
            if t is None:
                res.errors.append(f"Line {line_no}: Quote cites unknown turn '{tid}'.")
                continue
            if not t.is_subject:
                res.errors.append(
                    f"Line {line_no}: Quote cites non-subject turn '{tid}' (speaker={t.speaker}); interviewer/model words cannot be quoted as the subject."
                )
                continue
            if t.is_assent and section in ("held", "voice"):
                res.errors.append(
                    f"Line {line_no}: Turn '{tid}' is marked 'assent' and cannot enter Held positions or Verbatim voice anchors without independent restatement."
                )
            elif section == "held" and current_pos is not None and not t.is_assent:
                pos_valid_sources[current_pos].append(tid)

            cleaned_q, _ = strip_bracket_glue(q_raw)
            segments = split_ellipsis(cleaned_q)
            ok, bad_seg = find_ordered_segments(t.text, segments)
            if not ok:
                res.errors.append(
                    f"Line {line_no}: Quoted text for [{tid}] does not match source turn verbatim (mismatch around: {bad_seg!r})."
                )

            if SPECIFICITY_RE.search(q_raw) and not re.search(
                r"\[(synthetic|invented|public)[^\]]*\]", line, re.IGNORECASE
            ):
                res.warnings.append(
                    f"Line {line_no}: Quote [{tid}] contains specific figure/date tokens without a [synthetic] or [public] marker; verify confidentiality."
                )

        # Advisory check on MAP lines for quantifier inflation
        if "MAP:" in stripped:
            map_body = stripped.split("MAP:", 1)[1]
            map_words = set(re.findall(r"[a-zA-Z]+", map_body.lower()))
            inflated = sorted((map_words & QUANTIFIER_WORDS) - subject_vocab)
            if inflated:
                res.warnings.append(
                    f"Line {line_no}: MAP line introduces universal quantifier(s) {inflated} absent from subject turns."
                )

    for pid, valid_refs in pos_valid_sources.items():
        if not valid_refs:
            res.errors.append(
                f"Held position '{pid}' has zero non-assent Subject ('A') turn references; move to Open/Parked or cite a Subject turn."
            )

    res.stats["quotes_checked"] = quote_count
    res.stats["held_positions_checked"] = len(pos_valid_sources)


def split_blocks(text: str) -> List[Tuple[int, str]]:
    """Split markdown into paragraph blocks with starting line numbers."""
    blocks: List[Tuple[int, str]] = []
    cur: List[str] = []
    start_line = 1
    for idx, line in enumerate(text.splitlines(), start=1):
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


def check_glue_connectives(glues: Sequence[str], line_no: int, res: VerificationResult) -> None:
    for g in glues:
        g_words = set(re.findall(r"[a-zA-Z]+", g.lower()))
        bad = sorted(g_words & BANNED_CAUSAL_GLUE_WORDS)
        if bad:
            res.errors.append(
                f"Line {line_no}: Bracketed editorial glue [{g}] inserts causal/contrastive connective(s) {bad}; use a [GAP: ...] instead of inventing logic."
            )


def verify_stitched(stitched_text: str, turns: Dict[str, Turn], res: VerificationResult) -> None:
    subject_words = 0
    glue_words = 0
    model_bg_words = 0
    gaps = 0
    checks = 0

    for line_no, block in split_blocks(stitched_text):
        stripped = block.strip()
        if stripped.startswith("#"):
            continue
        tags = list(STITCH_TAG_RE.finditer(stripped))
        if not tags:
            res.errors.append(
                f"Line {line_no}: Untagged prose block in stitched document; every block must carry [V:...], [CUT:...], [JOIN:...], [AUTHOR:...], [GAP:...], [MODEL-BG:...], [EDITOR], or [CHECK]."
            )
            continue

        body_wo_tags = STITCH_TAG_RE.sub("", stripped).strip()
        kinds = [m.group("kind") for m in tags]

        if "EDITOR" in kinds:
            continue
        if "GAP" in kinds:
            gaps += kinds.count("GAP")
            if not any(k in ("V", "CUT", "JOIN", "AUTHOR", "MODEL-BG") for k in kinds):
                continue
        if "CHECK" in kinds:
            checks += kinds.count("CHECK")

        for m in tags:
            kind = m.group("kind")
            arg = (m.group("arg") or "").strip()

            if kind == "MODEL-BG":
                if not arg:
                    res.errors.append(f"Line {line_no}: [MODEL-BG] requires a source citation ([MODEL-BG:<source>]).")
                model_bg_words += len(body_wo_tags.split())

            elif kind in ("V", "CUT"):
                if not arg:
                    res.errors.append(f"Line {line_no}: [{kind}] requires a turn ID.")
                    continue
                t = turns.get(arg)
                if t is None:
                    res.errors.append(f"Line {line_no}: [{kind}:{arg}] references unknown turn '{arg}'.")
                    continue
                if not t.is_subject or t.is_assent:
                    res.errors.append(
                        f"Line {line_no}: [{kind}:{arg}] must reference a non-assent Subject ('A') turn (got speaker={t.speaker}, flags={t.flags})."
                    )
                    continue
                cleaned, glues = strip_bracket_glue(body_wo_tags)
                check_glue_connectives(glues, line_no, res)
                glue_words += sum(len(g.split()) for g in glues)
                subject_words += len(cleaned.split())
                if kind == "V" and ("..." in cleaned or "\u2026" in cleaned):
                    res.errors.append(
                        f"Line {line_no}: [V:{arg}] contains ellipsis; use [CUT:{arg}] when omitting internal words."
                    )
                    continue
                segments = [cleaned] if kind == "V" else split_ellipsis(cleaned)
                ok, bad_seg = find_ordered_segments(t.text, segments)
                if not ok:
                    res.errors.append(
                        f"Line {line_no}: [{kind}:{arg}] text does not match turn '{arg}' verbatim (mismatch around: {bad_seg!r})."
                    )

            elif kind == "JOIN":
                tids = [x.strip() for x in arg.split(",") if x.strip()]
                if len(tids) < 2:
                    res.errors.append(f"Line {line_no}: [JOIN:...] must list at least two turn IDs separated by commas.")
                    continue
                join_turns: List[Turn] = []
                valid_join = True
                for tid in tids:
                    t = turns.get(tid)
                    if t is None:
                        res.errors.append(f"Line {line_no}: [JOIN] references unknown turn '{tid}'.")
                        valid_join = False
                    elif not t.is_subject or t.is_assent:
                        res.errors.append(
                            f"Line {line_no}: [JOIN] turn '{tid}' must be a non-assent Subject ('A') turn."
                        )
                        valid_join = False
                    else:
                        join_turns.append(t)
                if not valid_join:
                    continue
                # Split around bracket glue and ellipsis/sentence breaks to verify every piece belongs to one of join_turns
                _, glues = strip_bracket_glue(body_wo_tags)
                check_glue_connectives(glues, line_no, res)
                glue_words += sum(len(g.split()) for g in glues)
                pieces = [
                    p.strip()
                    for p in re.split(r"\[[^\]]+\]|(?:\.\.\.|\u2026)|(?<=[.!?])\s+", body_wo_tags)
                    if p.strip()
                ]
                for piece in pieces:
                    subject_words += len(piece.split())
                    if not any(find_ordered_segments(jt.text, [piece])[0] for jt in join_turns):
                        res.errors.append(
                            f"Line {line_no}: [JOIN:{arg}] clause {piece!r} was not found verbatim in any declared turn {tids}."
                        )

            elif kind == "AUTHOR":
                cleaned, _ = strip_bracket_glue(body_wo_tags)
                subject_words += len(cleaned.split())

    res.stats = {
        "subject_words": subject_words,
        "bracketed_glue_words": glue_words,
        "model_bg_words": model_bg_words,
        "open_gaps": gaps,
        "open_checks": checks,
    }


def make_clean_copy(turns: Dict[str, Turn]) -> str:
    lines: List[str] = ["# Clean Copy (Subject turns only)", ""]
    for t in turns.values():
        if t.is_subject and not t.is_assent:
            lines.append(f"[{t.turn_id}]")
            lines.append(t.text)
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_clean_copy(stitched_text: str, allow_open: bool = False) -> Tuple[Optional[str], List[str]]:
    blockers: List[str] = []
    out_blocks: List[str] = []

    for line_no, block in split_blocks(stitched_text):
        stripped = block.strip()
        if stripped.startswith("#"):
            out_blocks.append(stripped)
            continue
        tags = list(STITCH_TAG_RE.finditer(stripped))
        kinds = [m.group("kind") for m in tags]
        if "EDITOR" in kinds:
            continue

        has_open = any(k in ("GAP", "CHECK", "MODEL-BG") for k in kinds)
        if has_open and not allow_open:
            for m in tags:
                if m.group("kind") in ("GAP", "CHECK", "MODEL-BG"):
                    detail = f":{m.group('arg')}" if m.group("arg") else ""
                    blockers.append(f"Line {line_no}: Unresolved [{m.group('kind')}{detail}] blocks clean export.")
            continue

        if has_open and allow_open:
            rendered_lines: List[str] = []
            for m in tags:
                if m.group("kind") in ("GAP", "CHECK", "MODEL-BG"):
                    label = m.group("kind")
                    arg = (m.group("arg") or "").strip()
                    header = f"{label}: {arg}" if arg else label
                    rendered_lines.append(f"> **[{header}]**")
            rem = STITCH_TAG_RE.sub("", stripped).strip()
            rem = BRACKET_GLUE_RE.sub(lambda m: m.group("glue"), rem)
            if rem:
                rendered_lines.append(f"> {rem}")
            out_blocks.append("\n".join(rendered_lines))
            continue

        cleaned = STITCH_TAG_RE.sub("", stripped).strip()
        cleaned = BRACKET_GLUE_RE.sub(lambda m: m.group("glue"), cleaned)
        cleaned = re.sub(r"[ \t]+", " ", cleaned)
        if cleaned:
            out_blocks.append(cleaned)

    if blockers:
        return None, blockers
    return "\n\n".join(out_blocks).rstrip() + "\n", []


def cmd_clean_copy(args: argparse.Namespace) -> int:
    rec_path = Path(args.record)
    turns = parse_record(rec_path.read_text(encoding="utf-8"))
    output = make_clean_copy(turns)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output, encoding="utf-8")
        print(f"Wrote clean copy ({sum(1 for t in turns.values() if t.is_subject and not t.is_assent)} subject turns) to {out_path.as_posix()}")
    else:
        sys.stdout.write(output)
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    target_path = Path(args.target)
    rec_path = Path(args.record)
    turns = parse_record(rec_path.read_text(encoding="utf-8"))
    doc_text = target_path.read_text(encoding="utf-8")

    mode = args.mode
    if mode == "auto":
        mode = "brief" if re.search(r"^#\s+View Brief\b", doc_text, re.MULTILINE | re.IGNORECASE) else "stitched"

    res = VerificationResult()
    if mode == "brief":
        verify_brief(doc_text, turns, res)
    else:
        verify_stitched(doc_text, turns, res)

    ok = len(res.errors) == 0 and (not args.strict or len(res.warnings) == 0)
    if args.json:
        print(
            json.dumps(
                {
                    "mode": mode,
                    "ok": ok,
                    "errors": res.errors,
                    "warnings": res.warnings,
                    "stats": res.stats,
                },
                indent=2,
            )
        )
    else:
        status = "PASS" if not res.errors else "FAIL"
        print(f"[{status}] verify ({mode}): {len(res.errors)} error(s), {len(res.warnings)} warning(s) | stats={res.stats}")
        for e in res.errors:
            print(f"  ERROR: {e}")
        for w in res.warnings:
            print(f"  WARN:  {w}")

    if res.errors:
        return 2
    if args.strict and res.warnings:
        return 1
    return 0


def cmd_render_clean(args: argparse.Namespace) -> int:
    stitched_path = Path(args.stitched)
    rendered, blockers = render_clean_copy(stitched_path.read_text(encoding="utf-8"), allow_open=args.allow_open)
    if blockers:
        print(f"[BLOCKED] Clean render refused ({len(blockers)} unresolved item(s); pass --allow-open to keep them boxed):", file=sys.stderr)
        for b in blockers:
            print(f"  {b}", file=sys.stderr)
        return 2
    assert rendered is not None
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"Wrote clean reading copy to {out_path.as_posix()}")
    else:
        sys.stdout.write(rendered)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Provenance verifier and clean-copy helper for extract-view.")
    sub = p.add_subparsers(dest="command", required=True)

    p_cc = sub.add_parser("clean-copy", help="Extract Subject ('A', non-assent) turns only, stripping all model text.")
    p_cc.add_argument("record", help="Path to record.md")
    p_cc.add_argument("--out", help="Optional output path (prints to stdout if omitted)")
    p_cc.set_defaults(func=cmd_clean_copy)

    p_v = sub.add_parser("verify", help="Verify textual lineage and speaker attribution of a View Brief or stitched draft.")
    p_v.add_argument("target", help="Path to view-brief.md or stitched.md")
    p_v.add_argument("--record", required=True, help="Path to record.md")
    p_v.add_argument("--mode", choices=("auto", "brief", "stitched"), default="auto")
    p_v.add_argument("--strict", action="store_true", help="Exit 1 when advisory warnings are present")
    p_v.add_argument("--json", action="store_true", help="Emit JSON report")
    p_v.set_defaults(func=cmd_verify)

    p_rc = sub.add_parser("render-clean", help="Strip provenance tags into a reading copy (blocks on open GAP/MODEL-BG unless --allow-open).")
    p_rc.add_argument("stitched", help="Path to stitched.md")
    p_rc.add_argument("--out", help="Optional output path (prints to stdout if omitted)")
    p_rc.add_argument("--allow-open", action="store_true", help="Keep unresolved GAP/CHECK/MODEL-BG blocks as visible callouts")
    p_rc.set_defaults(func=cmd_render_clean)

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
