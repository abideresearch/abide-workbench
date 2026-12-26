"""Biblical Hebrew (OSHM/WLC), Greek NT (MorphGNT/SBLGNT), and LXX morphological decoder."""

from __future__ import annotations

import glob
import json
import os
import xml.etree.ElementTree as ET
from typing import Any, Dict, List

# ─── Greek MorphGNT Decoding Maps ─────────────────────────────────────────────
GREEK_POS = {
    "A-": "Adjective",
    "C-": "Conjunction",
    "D-": "Adverb",
    "I-": "Interjection",
    "N-": "Noun",
    "P-": "Preposition",
    "RA": "Definite Article",
    "RD": "Demonstrative Pronoun",
    "RI": "Interrogative/Indefinite Pronoun",
    "RP": "Personal Pronoun",
    "RR": "Relative Pronoun",
    "V-": "Verb",
    "X-": "Particle",
}
GREEK_PERSON = {"1": "1st", "2": "2nd", "3": "3rd"}
GREEK_TENSE = {
    "P": "Present",
    "I": "Imperfect",
    "F": "Future",
    "A": "Aorist",
    "X": "Perfect",
    "Y": "Pluperfect",
}
GREEK_VOICE = {"A": "Active", "M": "Middle", "P": "Passive"}
GREEK_MOOD = {
    "I": "Indicative",
    "D": "Imperative",
    "S": "Subjunctive",
    "O": "Optative",
    "N": "Infinitive",
    "P": "Participle",
}
GREEK_CASE = {"N": "Nominative", "G": "Genitive", "D": "Dative", "A": "Accusative", "V": "Vocative"}
GREEK_NUMBER = {"S": "Singular", "P": "Plural"}
GREEK_GENDER = {"M": "Masculine", "F": "Feminine", "N": "Neuter"}

# ─── Hebrew OSHM Decoding Maps ────────────────────────────────────────────────
HEB_STEM = {
    "q": "Qal",
    "N": "Niphal",
    "p": "Piel",
    "P": "Pual",
    "h": "Hiphil",
    "H": "Hophal",
    "t": "Hithpael",
    "o": "Polel",
    "O": "Polal",
    "r": "Hithpolel",
}
HEB_CONJ = {
    "p": "Perfect (Qatal)",
    "q": "Sequential Perfect (Weqatal)",
    "i": "Imperfect (Yiqtol)",
    "w": "Wayyiqtol (Narrative Preterite)",
    "h": "Cohortative",
    "j": "Jussive",
    "v": "Imperative",
    "r": "Active Participle",
    "s": "Passive Participle",
    "a": "Infinitive Absolute",
    "c": "Infinitive Construct",
}
HEB_GENDER = {"m": "Masc.", "f": "Fem.", "b": "Common", "c": "Common"}
HEB_NUM = {"s": "Sg.", "p": "Pl.", "d": "Dual"}
HEB_STATE = {"a": "Absolute", "c": "Construct", "d": "Determined"}

OT_BOOKS = {
    "gen": ("Gen", "Genesis", "gn"),
    "exod": ("Exod", "Exodus", "ex"),
    "lev": ("Lev", "Leviticus", "lv"),
    "num": ("Num", "Numbers", "nm"),
    "deut": ("Deut", "Deuteronomy", "dt"),
    "josh": ("Josh", "Joshua", "js"),
    "judg": ("Judg", "Judges", "jud"),
    "ruth": ("Ruth", "Ruth", "rt"),
    "1sam": ("1Sam", "1 Samuel", "1sm"),
    "2sam": ("2Sam", "2 Samuel", "2sm"),
    "1kgs": ("1Kgs", "1 Kings", "1kgs"),
    "2kgs": ("2Kgs", "2 Kings", "2kgs"),
    "ps": ("Ps", "Psalms", "ps"),
    "isa": ("Isa", "Isaiah", "is"),
    "jer": ("Jer", "Jeremiah", "jr"),
    "ezek": ("Ezek", "Ezekiel", "ez"),
    "dan": ("Dan", "Daniel", "dn"),
}

NT_BOOKS = {
    "matt": ("61-Mt-morphgnt.txt", "Matthew", "mt"),
    "mark": ("62-Mk-morphgnt.txt", "Mark", "mk"),
    "luke": ("63-Lk-morphgnt.txt", "Luke", "lk"),
    "john": ("64-Jn-morphgnt.txt", "John", "jo"),
    "acts": ("65-Ac-morphgnt.txt", "Acts", "act"),
    "rom": ("66-Ro-morphgnt.txt", "Romans", "rm"),
    "1cor": ("67-1Co-morphgnt.txt", "1 Corinthians", "1co"),
    "2cor": ("68-2Co-morphgnt.txt", "2 Corinthians", "2co"),
    "gal": ("69-Ga-morphgnt.txt", "Galatians", "gl"),
    "eph": ("70-Eph-morphgnt.txt", "Ephesians", "eph"),
    "phil": ("71-Php-morphgnt.txt", "Philippians", "ph"),
    "col": ("72-Col-morphgnt.txt", "Colossians", "cl"),
    "1thess": ("73-1Th-morphgnt.txt", "1 Thessalonians", "1ts"),
    "2thess": ("74-2Th-morphgnt.txt", "2 Thessalonians", "2ts"),
    "heb": ("79-Heb-morphgnt.txt", "Hebrews", "hb"),
    "jas": ("80-Jas-morphgnt.txt", "James", "jm"),
    "1pet": ("81-1Pe-morphgnt.txt", "1 Peter", "1pe"),
    "rev": ("87-Re-morphgnt.txt", "Revelation", "re"),
}

_CUV_CACHE: Dict[str, Any] | None = None


def decode_greek_morph(pos: str, code: str) -> str:
    """Decode MorphGNT POS + 8-char parse string into human-readable academic grammar."""
    parts = [GREEK_POS.get(pos, pos)]
    if len(code) == 8:
        p, t, v, m, c, n, g, _ = list(code)
        if t in GREEK_TENSE:
            parts.append(GREEK_TENSE[t])
        if v in GREEK_VOICE:
            parts.append(GREEK_VOICE[v])
        if m in GREEK_MOOD:
            parts.append(GREEK_MOOD[m])
        if p in GREEK_PERSON:
            parts.append(f"{GREEK_PERSON[p]} Person")
        if c in GREEK_CASE:
            parts.append(GREEK_CASE[c])
        if n in GREEK_NUMBER:
            parts.append(GREEK_NUMBER[n])
        if g in GREEK_GENDER:
            parts.append(GREEK_GENDER[g])
    return " · ".join(parts)


def decode_hebrew_morph(morph: str) -> str:
    """Decode Open Scriptures Hebrew Morphology (OSHM) tags like `HC/Vqw3ms` or `HR/Ncmsc/Sp1cp`."""
    if not morph:
        return ""
    body = morph[1:] if morph.startswith(("H", "A")) else morph
    segments = body.split("/")
    decoded: List[str] = []
    for seg in segments:
        if not seg:
            continue
        t = seg[0]
        if t == "C":
            decoded.append("Conjunction (waw)")
        elif t == "R":
            decoded.append("Preposition" + (" + Def. Art." if "d" in seg[1:] else ""))
        elif t == "T":
            if len(seg) > 1 and seg[1] == "d":
                decoded.append("Definite Article")
            elif len(seg) > 1 and seg[1] == "o":
                decoded.append("Direct Object Marker (ʾet)")
            else:
                decoded.append("Particle")
        elif t == "V":
            bits = ["Verb"]
            if len(seg) > 1 and seg[1] in HEB_STEM:
                bits.append(HEB_STEM[seg[1]])
            if len(seg) > 2 and seg[2] in HEB_CONJ:
                bits.append(HEB_CONJ[seg[2]])
            rest = seg[3:]
            for ch in rest:
                if ch in ("1", "2", "3"):
                    bits.append(f"{ch}p")
                elif ch in HEB_GENDER:
                    bits.append(HEB_GENDER[ch])
                elif ch in HEB_NUM:
                    bits.append(HEB_NUM[ch])
                elif ch in HEB_STATE:
                    bits.append(HEB_STATE[ch])
            decoded.append(" ".join(bits))
        elif t == "N":
            bits = ["Noun"]
            if len(seg) > 1:
                if seg[1] == "p":
                    bits.append("Proper")
                elif seg[1] == "c":
                    bits.append("Common")
            if len(seg) > 2 and seg[2] in HEB_GENDER:
                bits.append(HEB_GENDER[seg[2]])
            if len(seg) > 3 and seg[3] in HEB_NUM:
                bits.append(HEB_NUM[seg[3]])
            if len(seg) > 4 and seg[4] in HEB_STATE:
                bits.append(HEB_STATE[seg[4]])
            decoded.append(" ".join(bits))
        elif t == "A":
            decoded.append("Adjective")
        elif t == "P":
            decoded.append("Pronoun")
        elif t == "D":
            decoded.append("Adverb")
        elif t == "S":
            bits = ["Pronominal Suffix"]
            for ch in seg[2:]:
                if ch in ("1", "2", "3"):
                    bits.append(f"{ch}p")
                elif ch in HEB_GENDER:
                    bits.append(HEB_GENDER[ch])
                elif ch in HEB_NUM:
                    bits.append(HEB_NUM[ch])
            decoded.append(" ".join(bits))
        else:
            decoded.append(seg)
    return " + ".join(decoded)


def _load_cuv(cuv_json_path: str, abbrev: str, ch: int, v_start: int, v_end: int) -> Dict[int, str]:
    global _CUV_CACHE
    if not cuv_json_path or not os.path.exists(cuv_json_path):
        return {}
    if _CUV_CACHE is None:
        with open(cuv_json_path, encoding="utf-8") as f:
            _CUV_CACHE = json.load(f)
    for b in _CUV_CACHE:
        if b.get("abbrev") == abbrev:
            chapters = b.get("chapters", [])
            if 1 <= ch <= len(chapters):
                vs = chapters[ch - 1]
                return {v: vs[v - 1] for v in range(v_start, v_end + 1) if 1 <= v <= len(vs)}
    return {}


def normalize_book_key(raw: str) -> str:
    k = raw.strip().lower().replace(" ", "").rstrip(".")
    aliases = {
        "genesis": "gen", "ge": "gen", "创世记": "gen", "创": "gen",
        "exodus": "exod", "ex": "exod", "出埃及记": "exod",
        "leviticus": "lev", "利未记": "lev",
        "psalms": "ps", "psa": "ps", "诗篇": "ps",
        "isaiah": "isa", "以赛亚书": "isa",
        "matthew": "matt", "mt": "matt", "马太福音": "matt",
        "john": "john", "jn": "john", "约翰福音": "john",
        "acts": "acts", "ac": "acts", "使徒行传": "acts",
        "romans": "rom", "ro": "rom", "rm": "rom", "罗马书": "rom", "罗": "rom",
        "ephesians": "eph", "以弗所书": "eph",
        "galatians": "gal", "加拉太书": "gal",
        "hebrews": "heb", "希伯来书": "heb",
    }
    return aliases.get(k, k)


def fetch_passage(cfg: Dict[str, Any], book: str, chapter: int, v_start: int, v_end: int) -> Dict[str, Any]:
    key = normalize_book_key(book)
    if key in OT_BOOKS:
        osis_bk, display_name, cuv_ab = OT_BOOKS[key]
        xml_path = os.path.join(cfg["morphhb_wlc_dir"], f"{osis_bk}.xml")
        if not os.path.exists(xml_path):
            return {"error": f"OSHB XML not found at {xml_path}"}
        ns = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
        root = ET.parse(xml_path).getroot()
        cuv = _load_cuv(cfg.get("cuv_json_path", ""), cuv_ab, chapter, v_start, v_end)

        # Optional LXX lookup
        lxx_by_v: Dict[int, str] = {}
        lxx_dir = cfg.get("lxx_morph_dir", "")
        if lxx_dir and os.path.isdir(lxx_dir):
            matches = glob.glob(os.path.join(lxx_dir, f"*-{osis_bk}.txt"))
            if matches:
                tmp: Dict[int, List[str]] = {}
                with open(matches[0], encoding="utf-8") as lf:
                    for line in lf:
                        parts = line.strip().split()
                        if len(parts) >= 4 and len(parts[0]) == 9:
                            c_n, v_n = int(parts[0][3:6]), int(parts[0][6:9])
                            if c_n == chapter and v_start <= v_n <= v_end:
                                tmp.setdefault(v_n, []).append(parts[3])
                lxx_by_v = {v: " ".join(ws) for v, ws in tmp.items()}

        verses = []
        for v in range(v_start, v_end + 1):
            v_el = root.find(f".//o:verse[@osisID='{osis_bk}.{chapter}.{v}']", ns)
            if v_el is None:
                continue
            words = []
            for w in v_el.findall("o:w", ns):
                surf = (w.text or "").replace("/", "")
                lem = w.attrib.get("lemma", "")
                mor = w.attrib.get("morph", "")
                words.append({
                    "surface": surf,
                    "lemma": lem,
                    "morph_code": mor,
                    "morph_decoded": decode_hebrew_morph(mor),
                })
            verses.append({
                "ref": f"{display_name} {chapter}:{v}",
                "verse": v,
                "cuv": cuv.get(v, ""),
                "original_text": " ".join(x["surface"] for x in words),
                "lxx_text": lxx_by_v.get(v, ""),
                "words": words,
            })
        return {
            "testament": "OT",
            "language": "Hebrew (WLC/OSHB)",
            "book": display_name,
            "chapter": chapter,
            "verses": verses,
        }

    if key in NT_BOOKS:
        fname, display_name, cuv_ab = NT_BOOKS[key]
        fpath = os.path.join(cfg["sblgnt_dir"], fname)
        if not os.path.exists(fpath):
            return {"error": f"MorphGNT file not found at {fpath}"}
        cuv = _load_cuv(cfg.get("cuv_json_path", ""), cuv_ab, chapter, v_start, v_end)
        by_v: Dict[int, List[Dict[str, str]]] = {}
        with open(fpath, encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) >= 7:
                    c_n, v_n = int(parts[0][2:4]), int(parts[0][4:6])
                    if c_n == chapter and v_start <= v_n <= v_end:
                        by_v.setdefault(v_n, []).append({
                            "surface": parts[3],
                            "normalized": parts[4],
                            "lemma": parts[6],
                            "pos": parts[1],
                            "morph_code": f"{parts[1]} {parts[2]}",
                            "morph_decoded": decode_greek_morph(parts[1], parts[2]),
                        })
        verses = []
        for v in range(v_start, v_end + 1):
            ws = by_v.get(v, [])
            if not ws:
                continue
            verses.append({
                "ref": f"{display_name} {chapter}:{v}",
                "verse": v,
                "cuv": cuv.get(v, ""),
                "original_text": " ".join(x["surface"] for x in ws),
                "words": ws,
            })
        return {
            "testament": "NT",
            "language": "Greek (SBLGNT/MorphGNT)",
            "book": display_name,
            "chapter": chapter,
            "verses": verses,
        }

    return {"error": f"Unsupported book key: {book}"}
