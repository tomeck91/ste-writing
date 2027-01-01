#!/usr/bin/env python3
"""Dictionary lookup and rule check for ASD-STE100 (Simplified Technical English).

  ste.py lookup WORD [WORD ...]      status, meaning and approved alternatives
  ste.py check FILE [--type T]       report possible rule violations ("-" = stdin)
  ste.py build [--pdf PATH]          rebuild the local dictionary index

The dictionary is copyright ASD, so it is not part of this skill. The first run
reads it from your own PDF and caches an index in ~/.cache/ste100/.
PDF path: --pdf, then $STE_PDF, then the default below. "build" needs PyMuPDF.
Without the PDF, "check" examines the sentence rules only, and "lookup" is not available.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

DEFAULT_PDF = "C:/AI/ASD-STE100_ISSUE9.pdf"
CACHE = Path.home() / ".cache" / "ste100" / "index.json"
POS = r"(?:n|v|adj|adv|pron|art|prep|conj)"
HEAD = re.compile(rf"^(.+?)\s*\(({POS}(?:\s*,\s*{POS})*)\)\s*,?\s*(.*)$")


class NoDictionary(Exception):
    """The dictionary index does not exist and cannot be built."""


# ---------- index ----------

def build(pdf):
    if not Path(pdf).is_file():
        raise NoDictionary(f"PDF not found: {pdf}\n"
                           "Download ASD-STE100 Issue 9 free of charge from https://www.asd-ste100.org\n"
                           "Then run: ste.py --pdf PATH build")
    try:
        import pymupdf
    except ImportError:
        raise NoDictionary("PyMuPDF is necessary to build the index: pip install pymupdf")

    try:
        doc = pymupdf.open(pdf)
    except Exception as e:                           # damaged file, or not a PDF
        raise NoDictionary(f"Cannot open {pdf}: {e}")
    entries, current = [], None
    for page in doc:
        if not re.search(r"Page 2-1-[A-Z]+\d+", page.get_text()):
            continue
        spans = [
            (s["bbox"][0], s["bbox"][1], "Bold" in s["font"], s["text"].strip())
            for b in page.get_text("dict")["blocks"]
            for ln in b.get("lines", [])
            for s in ln["spans"]
            if s["text"].strip()
        ]
        col2 = next((x for x, _, b, t in spans if b and t.startswith("Approved meaning")), None)
        col3 = next((x for x, _, b, t in spans if b and t == "STE EXAMPLE"), None)
        top = next((y for _, y, b, t in spans if b and t.startswith("(part of speech)")), None)
        if None in (col2, col3, top):
            continue
        body = [s for s in spans if top + 8 < s[1] < 715]
        rows = {1: {}, 2: {}}
        for x, y, bold, text in body:
            col = 1 if x < col2 - 6 else 2 if x < col3 - 6 else 0
            if col == 1 and not bold:
                continue
            if col:
                rows[col].setdefault(round(y), []).append((x, text))

        # Head words: join column-1 lines until a part of speech closes the entry.
        starts, pending, pending_y, more = [], "", None, False
        for y in sorted(rows[1]):
            line = " ".join(t for _, t in sorted(rows[1][y]))
            if starts and not pending and (more or line.startswith("(")):
                starts[-1][3] += " " + line          # verb forms, comparatives
                more = line.endswith(",")
                continue
            candidate = f"{pending} {line}".strip()
            m = HEAD.match(candidate)
            if m:
                starts.append([pending_y or y, m.group(1).strip(), m.group(2), m.group(3)])
                pending, pending_y, more = "", None, line.endswith(",")
            else:
                pending, pending_y = candidate, pending_y or y

        text2 = [(y, " ".join(t for _, t in sorted(rows[2][y]))) for y in sorted(rows[2])]
        for y, line in text2:                        # continuation from the previous page
            if current and (not starts or y < starts[0][0] - 5):
                current["text"].append(line)
        for i, (y, word, pos, forms) in enumerate(starts):
            end = starts[i + 1][0] if i + 1 < len(starts) else 10_000
            current = {
                "word": word,
                "pos": pos,
                "approved": word == word.upper(),
                "forms": sorted(set(re.findall(r"[A-Z][A-Z'-]+", forms))),
                "text": [ln for yy, ln in text2 if y - 5 <= yy < end - 5],
            }
            entries.append(current)

    if not entries:                                  # do not cache an empty index
        raise NoDictionary(f"No dictionary found in {pdf}. Is it ASD-STE100 Issue 9?")
    for i, e in enumerate(entries):
        e["word"] = re.sub(r"(?<=[A-Z])- (?=[A-Z])", "", e["word"])      # line-break hyphen
        stray = re.match(r"^((?:[A-Z]+,?\s+)+|re- \(prefix\)\s+)(?=[a-z])", e["word"])
        if stray:                                    # tail of the entry above
            if i and stray.group(1).isupper():
                entries[i - 1]["forms"] += re.findall(r"[A-Z]+", stray.group(1))
            e["word"] = e["word"][stray.end():]
        e["text"] = re.sub(r"\s+", " ", " ".join(e["text"])).strip()
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")
    return entries


def load(pdf):
    if CACHE.is_file():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    return build(pdf)


def stems(word):
    """Candidate base forms of an inflected English word, the word itself first."""
    w, out = word.lower(), [word.lower()]
    for suffix, repl in (("ies", "y"), ("ied", "y"), ("es", ""), ("s", ""), ("ed", ""),
                         ("ed", "e"), ("d", ""), ("ing", ""), ("ing", "e")):
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            base = w[: -len(suffix)] + repl
            out.append(base)
            if suffix in ("ed", "ing") and not repl and len(base) > 3 and base[-1] == base[-2]:
                out.append(base[:-1])
    return out


def make_maps(entries):
    approved, rejected = {}, {}
    for e in entries:
        target = approved if e["approved"] else rejected
        for key in {e["word"].lower(), *(f.lower() for f in e["forms"])}:
            target.setdefault(key, []).append(e)
    return approved, rejected


# ---------- lookup ----------

def lookup(words, entries):
    approved, rejected = make_maps(entries)
    for word in words:
        found = []
        for s in stems(word):
            found = approved.get(s, []) + rejected.get(s, [])
            if found:
                break
        if not found:
            print(f"{word}: NOT IN DICTIONARY. Use it only as a technical noun or a technical verb.")
        for e in found:
            status = "APPROVED" if e["approved"] else "NOT APPROVED, use"
            forms = f" [{', '.join(e['forms'])}]" if e["forms"] else ""
            print(f"{e['word']} ({e['pos']}){forms}: {status}: {e['text']}")


# ---------- check ----------

ING_OK = {"during", "something", "anything", "nothing", "everything", "lighting", "opening",
          "routing", "servicing", "mating", "missing", "remaining", "string", "ring", "spring",
          "bring", "thing", "king", "wing", "sling", "ping", "swing", "sting", "bearing",
          "warning", "meaning", "training", "morning", "ceiling", "setting", "settings", "building", "heading", "engineering", "being"}
IRREGULAR = ("built|chosen|done|drawn|driven|found|given|held|hidden|kept|known|left|lost|made|"
             "put|read|run|seen|sent|set|shown|shut|split|stored|taken|thrown|told|used|written")
PARTICIPLE = rf"(?:\w{{2,}}ed|{IRREGULAR})"
PASSIVE = re.compile(rf"\b(?:can|could|must|may|might|should|will|to|has|have|had)\s+(?:not\s+)?be(?:en)?\s+(?:\w+ly\s+)?{PARTICIPLE}\b"
                     rf"|\b(?:is|are|was|were)\s+(?:not\s+)?(?:\w+ly\s+)?{PARTICIPLE}\s+by\b", re.I)
PERFECT = re.compile(rf"\b(?:has|have|had)\s+(?:not\s+|already\s+|\w+ly\s+)?(?:been|{PARTICIPLE})\b", re.I)
CONTRACTION = re.compile(r"\b(?:\w+n['’]t|(?:it|that|there|what|let|he|she|who)['’]s|\w+['’](?:re|ve|ll|d|m))\b", re.I)
LATIN = re.compile(r"\b(?:e\.g\.|i\.e\.|etc\b\.?|via\b|vs\.?(?=\s))", re.I)
LATE_CONDITION = re.compile(r"^(?!(?:if|when|before|after|while|until)\b)[^,]*?\s(if|when)\s", re.I)
STEP = re.compile(r"^\s*(?:\d+[.)]|\(\w\)|[A-Z][.)])\s+")
EMPHASIS = re.compile(r"(?<![\w*])(\*{1,3}|_{1,3})(\S.*?\S|\S)\1(?![\w*])")
BULLET = re.compile(r"^\s*[-*+•]\s+(?:\[[ xX]\]\s+)?")


def units(text):
    """Yield (line, kind, paragraph id, sentence). Markdown code, tables and headings are skipped."""
    fence, para, para_id, start, kind = None, [], 0, 1, "text"
    out = []

    def flush():
        nonlocal para, para_id
        if para:
            joined = EMPHASIS.sub(r"\2", " ".join(para))
            for sent in re.split(r"(?<=[.!?:])\s+(?=[\"'(`*_]*[A-Z0-9`])", joined):
                if re.search(r"[A-Za-z]", sent):
                    out.append((start, kind, para_id, sent.strip()))
            para, para_id = [], para_id + 1

    lines = text.splitlines()
    front = bool(lines) and lines[0].strip() == "---"
    for n, raw in enumerate(lines, 1):
        if front:
            front = not (n > 1 and raw.strip() == "---")
            continue
        mark = re.match(r"^\s*(```+|~~~+)", raw)
        if mark or fence:
            if mark and not fence:
                flush()
                fence = mark.group(1)[:3]
            elif mark and mark.group(1).startswith(fence):
                fence = None
            continue
        if not raw.strip() or re.match(r"^\s*(#|\||<|---+\s*$)", raw):
            flush()
            continue
        is_step, is_bullet = STEP.match(raw), BULLET.match(raw)
        if is_step or is_bullet:
            flush()
            raw = raw[(is_step or is_bullet).end():]
        if not para:
            start, kind = n, "step" if is_step else "bullet" if is_bullet else "text"
        para.append(re.sub(r"^\s*>\s?", "", raw).strip())
    flush()
    return out


def clean(sentence):
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", sentence)
    s = re.sub(r"`[^`]*`", " CODE ", s)
    s = re.sub(r"https?://\S+", " URL ", s)
    return s


def count_words(s):
    """Rules 8.4 to 8.7: parentheses, quoted text, hyphenated words, number + unit = one word."""
    s = re.sub(r"\([^()]*\)", " PAREN ", s)
    s = re.sub(r"[\"“][^\"”]*[\"”]", " QUOTE ", s)
    s = re.sub(r"\b\d[\d.,]*\s?(?:%|°?C|ms|s|min|h|[kKMGT]i?B|[kMG]?Hz|[mck]?m|k?g|V|A|W|px)\b", " NUM ", s)
    return len(re.findall(r"[A-Za-z0-9][\w'’./-]*", s))


def check(text, kind_opt, entries, unknown):
    """Without a dictionary (entries is None), examine the sentence rules only."""
    approved, rejected = make_maps(entries or [])
    findings, vocab, missing, per_para = [], {}, {}, {}

    for line, kind, pid, raw in units(text):
        s = clean(raw)
        add = lambda rule, msg: findings.append((line, rule, msg, raw))
        procedural = kind_opt == "procedure" or (kind_opt == "auto" and kind == "step")
        limit, rule = (20, "5.1") if procedural else (25, "6.3")
        n = count_words(s)
        if n > limit:
            add(rule, f"{n} words, maximum {limit}")
        if ";" in s:
            add("8.1", "semicolon: write two sentences")
        for m in CONTRACTION.finditer(s):
            add("4.2", f"contraction: {m.group()}")
        for m in LATIN.finditer(s):
            add("GR-6", f"Latin word or abbreviation: {m.group()}")
        passive = PASSIVE.search(s)
        if passive:
            add("3.6", f"possible passive voice: {passive.group()}")
        else:
            m = PERFECT.search(s)
            if m:
                add("3.4", f"perfect tense: {m.group()}")
        if procedural and LATE_CONDITION.search(s):
            add("5.4", f"possible late condition: put \"{LATE_CONDITION.search(s).group(1)} ...\" first")
        if kind == "text":
            per_para.setdefault(pid, [line, 0, raw])[1] += 1

        for w in re.findall(r"[A-Za-z][A-Za-z'’-]*", re.sub(r"\b(?:CODE|URL)\b", " ", s)):
            low = w.lower().strip("'’-")
            if len(low) < 2 or (w.isupper() and len(w) > 1):
                continue
            if low.endswith("ing") and len(low) > 4 and low not in ING_OK and low not in approved:
                add("3.5", f"-ing word, permitted only in a technical noun: {w}")
                continue
            if any(x in approved for x in stems(low)[:1]):
                continue
            hit = next((rejected[x] for x in stems(low) if x in rejected and x not in approved), None)
            if hit:
                vocab.setdefault(low, [hit, []])[1].append(line)
            elif not any(x in approved for x in stems(low)):
                missing.setdefault(low, []).append(line)

    for line, n, raw in per_para.values():
        if n > 6:
            findings.append((line, "6.6", f"{n} sentences in the paragraph, maximum 6", raw))

    print(f"RULES: {len(findings)} possible violation(s)")
    for line, rule, msg, raw in sorted(findings, key=lambda f: f[0]):
        print(f"  line {line} [{rule}] {msg}\n      {raw[:110]}{'...' if len(raw) > 110 else ''}")
    if entries is None:
        print("\nWORDS: NOT CHECKED, because there is no dictionary index.")
        return
    print(f"\nWORDS: {len(vocab)} not approved (ignore technical nouns and technical verbs)")
    for low, (hit, lines) in sorted(vocab.items()):
        alts = " | ".join(f"({e['pos']}) {e['text'][:90]}" for e in hit)
        print(f"  {low} (line {', '.join(map(str, sorted(set(lines))[:5]))}): {alts}")
    if unknown:
        print(f"\nNOT IN DICTIONARY: {', '.join(sorted(missing)) or 'none'}")


def main():
    for stream in (sys.stdout, sys.stdin):
        stream.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pdf", default=os.environ.get("STE_PDF", DEFAULT_PDF))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    sub.add_parser("lookup").add_argument("words", nargs="+")
    c = sub.add_parser("check")
    c.add_argument("file")
    c.add_argument("--type", choices=("auto", "procedure", "description"), default="auto",
                   help="auto: numbered steps get the 20-word limit, other text gets 25")
    c.add_argument("--unknown", action="store_true", help="also list words that are not in the dictionary")
    a = p.parse_args()

    if a.cmd == "check":
        text = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8-sig")
        try:
            entries, reason = load(a.pdf), None
        except NoDictionary as e:
            entries, reason = None, e
        check(text, a.type, entries, a.unknown)
        if reason:
            print(reason)
        return
    try:
        if a.cmd == "build":
            e = build(a.pdf)
            print(f"{sum(x['approved'] for x in e)} approved, {sum(not x['approved'] for x in e)} not approved -> {CACHE}")
        else:
            lookup(a.words, load(a.pdf))
    except NoDictionary as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
