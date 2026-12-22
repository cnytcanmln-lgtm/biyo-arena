#!/usr/bin/env python3
"""Biyo-Arena replik denetimi ve MP3 üretimi.

Salt-okunur denetim:
    python ses_denetle_ve_uret.py --sadece-denetle

Eksik, statik olarak çözülebilen kayıtları üretme:
    python ses_denetle_ve_uret.py --motor gemini
    python ses_denetle_ve_uret.py --motor edge

HTML içeriğini değiştirmez. Hash anahtarı için ekranda kullanılan temizlenmiş
repliği korur; sayı/telaffuz normalizasyonu yalnızca üretim metnine uygulanır.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


MODEL_GEMINI = "gemini-3.8-flash-tts"
GEMINI_STATE_FILENAME = ".gemini_ses_durum.json"
GEMINI_MAX_RETRIES = 5
GEMINI_VOICES = {
    "elif": "Sulafat",
    "seda": "Achernar",
    "mert": "Puck",
    "kaan": "Charon",
    "narrator": "Charon",
}
EDGE_VOICES = {
    "elif": "tr-TR-EmelNeural",
    "seda": "tr-TR-EmelNeural",
    "mert": "tr-TR-AhmetNeural",
    "kaan": "tr-TR-AhmetNeural",
    "narrator": "tr-TR-AhmetNeural",
}


@dataclass(frozen=True)
class Chapter:
    key: str
    filename: str
    audio_dir: str
    hash_style: str


CHAPTERS = (
    Chapter("s1", "evrim_arenasi_senaryo1.html", "assets/sesler", "id"),
    Chapter("s2b1", "biyo_arena_senaryo2_bolum1.html", "assets/sesler_s2_b1", "s2b1"),
    Chapter("s2b2", "biyo_arena_senaryo2_bolum2.html", "assets/sesler_s2", "plain"),
    Chapter("s2b3", "biyo_arena_senaryo2_bolum3.html", "assets/sesler_s2_b3", "addressed"),
    Chapter("s3", "biyo_arena_senaryo3.html", "assets/sesler_s3", "addressed_s3"),
)


@dataclass
class Utterance:
    chapter: Chapter
    line: int
    speaker: str
    canonical_text: str | None
    filename: str | None
    source: str
    dynamic_reason: str = ""
    force_tts: bool = False
    speech_text: str | None = None


def line_at(source: str, offset: int) -> int:
    return source.count("\n", 0, offset) + 1


def skip_string(source: str, start: int) -> int:
    quote = source[start]
    index = start + 1
    while index < len(source):
        if source[index] == "\\":
            index += 2
        elif source[index] == quote:
            return index + 1
        else:
            index += 1
    return len(source)


def matching_delimiter(source: str, start: int) -> int:
    """Return the matching bracket index, ignoring strings and comments."""
    pairs = {"(": ")", "[": "]", "{": "}"}
    if start >= len(source) or source[start] not in pairs:
        return start
    stack = [pairs[source[start]]]
    index = start + 1
    while index < len(source) and stack:
        char = source[index]
        if char in "'\"`":
            index = skip_string(source, index)
            continue
        if source.startswith("//", index):
            end = source.find("\n", index + 2)
            index = len(source) if end < 0 else end + 1
            continue
        if source.startswith("/*", index):
            end = source.find("*/", index + 2)
            index = len(source) if end < 0 else end + 2
            continue
        if char in pairs:
            stack.append(pairs[char])
        elif char in ")]}" and char == stack[-1]:
            stack.pop()
            if not stack:
                return index
        index += 1
    return len(source) - 1


def split_top_level(source: str, separator: str = ",") -> list[str]:
    parts: list[str] = []
    start = 0
    index = 0
    while index < len(source):
        char = source[index]
        if char in "'\"`":
            index = skip_string(source, index)
            continue
        if source.startswith("//", index):
            end = source.find("\n", index + 2)
            index = len(source) if end < 0 else end + 1
            continue
        if source.startswith("/*", index):
            end = source.find("*/", index + 2)
            index = len(source) if end < 0 else end + 2
            continue
        if char in "([{":
            index = matching_delimiter(source, index) + 1
            continue
        if char == separator:
            parts.append(source[start:index].strip())
            start = index + 1
        index += 1
    tail = source[start:].strip()
    if tail:
        parts.append(tail)
    return parts


def object_properties(expression: str) -> dict[str, str]:
    expression = expression.strip()
    if not expression.startswith("{"):
        return {}
    end = matching_delimiter(expression, 0)
    inner = expression[1:end]
    result: dict[str, str] = {}
    for field in split_top_level(inner):
        parts = split_top_level(field, ":")
        if len(parts) < 2:
            continue
        key = parts[0].strip().strip("'\"` ")
        result[key] = field[field.find(":") + 1 :].strip()
    return result


def literal_value(expression: str) -> tuple[str | None, str]:
    """Return (literal, reason); template interpolations are dynamic."""
    expression = expression.strip()
    if not expression or expression[0] not in "'\"`":
        return None, "değişken/ifade"
    quote = expression[0]
    end = skip_string(expression, 0)
    if end <= 1:
        return None, "boş veya kapanmamış dize"
    raw = expression[1 : end - 1]
    if quote == "`" and "${" in raw:
        return None, "şablon interpolasyonu"
    raw = raw.replace("\\n", "\n").replace("\\r", "\r").replace("\\t", "\t")
    raw = raw.replace("\\'", "'").replace('\\"', '"').replace("\\`", "`").replace("\\\\", "\\")
    raw = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), raw)
    raw = re.sub(r"\\x([0-9a-fA-F]{2})", lambda m: chr(int(m.group(1), 16)), raw)
    return raw, ""


def iter_calls(source: str, names: Iterable[str]):
    pattern = re.compile(r"\b(" + "|".join(re.escape(name) for name in names) + r")\s*\(")
    for match in pattern.finditer(source):
        prefix = source[max(0, match.start() - 24) : match.start()]
        if re.search(r"(?:function|async\s+function)\s+$", prefix):
            continue
        opening = source.find("(", match.start(), match.end())
        closing = matching_delimiter(source, opening)
        yield match.group(1), match.start(), source[opening + 1 : closing]


def parse_array_objects(expression: str) -> list[dict[str, str]]:
    expression = expression.strip()
    if not expression.startswith("["):
        return []
    end = matching_delimiter(expression, 0)
    return [object_properties(part) for part in split_top_level(expression[1:end]) if part.strip().startswith("{")]


def html_text_for_hash(html_text: str, style: str) -> str:
    if style == "s2b1":
        text = re.sub(r"<[^>]+>", " ", html_text)
    else:
        text = re.sub(r"<[^>]+>", "", html_text)
    text = text.replace("&amp;", "ve")
    if style == "s2b1":
        text = re.sub(r"karbondioksit\s*\(\s*CO[₂2]\s*\)", "karbondioksit", text, flags=re.I)
        text = re.sub(r"CO[₂2]", "karbondioksit", text)
        text = re.sub(r"-15\s*°C", "eksi 15 derece", text)
        text = re.sub(r"25\s*°C", "25 derece", text)
        text = re.sub(r"5\s*°C", "5 derece", text)
    elif style == "plain":
        text = re.sub(r"-15\s*°C", "eksi 15 derece", text)
        text = re.sub(r"25\s*°C", "25 derece", text)
        text = re.sub(r"2n\s*=\s*44", "iki en eşittir 44", text, flags=re.I)
        text = re.sub(r"n\s*=\s*22", "en eşittir 22", text, flags=re.I)
    elif style in {"addressed", "addressed_s3"}:
        text = re.sub(r"25\s*°C", "25 derece", text)
        text = re.sub(r"[-−]35\s*°C", "eksi 35 derece", text)
        if style == "addressed_s3":
            text = re.sub(r"48\s*saat", "kırk sekiz saat", text)
            text = re.sub(r"12\s*yıl", "on iki yıl", text)
    return re.sub(r"\s+", " ", text).strip()


def fnv1a_js(text: str) -> str:
    value = 0x811C9DC5
    encoded = text.encode("utf-16-le", errors="surrogatepass")
    for index in range(0, len(encoded), 2):
        code_unit = encoded[index] | (encoded[index + 1] << 8)
        value ^= code_unit
        value = (value * 0x01000193) & 0xFFFFFFFF
    return f"{value:08x}"


def make_hash_filename(chapter: Chapter, speaker: str, html_text: str, choices: str = "") -> str:
    cleaned = html_text_for_hash(html_text, chapter.hash_style)
    if chapter.hash_style == "addressed_s3" and not re.search(r"baş araştırmacım", cleaned, re.I):
        cleaned = html_text_for_hash(f"Baş Araştırmacım, {html_text}", chapter.hash_style)
    elif chapter.hash_style == "addressed" and not re.search(r"baş araştırmacım", cleaned, re.I):
        cleaned = html_text_for_hash(f"Baş Araştırmacım, {html_text}", chapter.hash_style)
    if chapter.hash_style == "s2b1" and choices:
        cleaned = f"{cleaned}. {choices}"
    return f"{speaker}_{fnv1a_js(speaker + '|' + cleaned)}.mp3"


def choice_text_from_expression(expression: str, style: str) -> tuple[str, str]:
    choices: list[str] = []
    for properties in parse_array_objects(expression):
        label, label_reason = literal_value(properties.get("label", ""))
        if label is None:
            return "", label_reason or "dinamik seçim etiketi"
        badge, _ = literal_value(properties.get("badge", ""))
        prefix = f"{badge} seçeneği: " if badge else ""
        choices.append(prefix + html_text_for_hash(label, style))
    if expression.strip().startswith("["):
        return ". ".join(choices), ""
    return "", "seçenek listesi dinamik"


def add_hash_utterance(records: list[Utterance], chapter: Chapter, source: str, offset: int,
                       speaker_expr: str, text_expr: str, source_name: str,
                       choices_expr: str = "") -> None:
    speaker, speaker_reason = literal_value(speaker_expr) if speaker_expr else ("narrator", "")
    text, text_reason = literal_value(text_expr)
    reason = speaker_reason or text_reason
    if text is None:
        records.append(Utterance(chapter, line_at(source, offset), speaker or "?", None, None,
                                 source_name, reason or "dinamik replik"))
        return
    speaker = speaker or "narrator"
    choices = ""
    if chapter.hash_style == "s2b1" and choices_expr:
        choices, choice_reason = choice_text_from_expression(choices_expr, chapter.hash_style)
        if choice_reason:
            records.append(Utterance(chapter, line_at(source, offset), speaker, None, None,
                                     source_name, choice_reason))
            return
    filename = make_hash_filename(chapter, speaker, text, choices)
    speech_text = html_text_for_hash(text, chapter.hash_style)
    if chapter.hash_style.startswith("addressed") and not re.search(r"baş araştırmacım", speech_text, re.I):
        speech_text = html_text_for_hash(f"Baş Araştırmacım, {text}", chapter.hash_style)
    if chapter.hash_style == "s2b1" and choices:
        speech_text = f"{speech_text}. {choices}"
    records.append(Utterance(chapter, line_at(source, offset), speaker, text, filename,
                             source_name, speech_text=speech_text))


def hash_chapter_records(chapter: Chapter, source: str) -> list[Utterance]:
    records: list[Utterance] = []
    for name, offset, body in iter_calls(source, ("showDialogue", "showQuizFeedback", "speakLine")):
        args = split_top_level(body)
        if name == "showDialogue":
            props = object_properties(args[0]) if args else {}
            text_expr = props.get("text", "")
            speaker_expr = props.get("speaker", "'narrator'")
            choices_expr = props.get("choices", "")
            add_hash_utterance(records, chapter, source, offset, speaker_expr, text_expr,
                               "showDialogue", choices_expr)
        elif name == "showQuizFeedback":
            if len(args) > 1:
                speaker_expr = args[2] if len(args) > 2 else "'elif'"
                add_hash_utterance(records, chapter, source, offset, speaker_expr, args[1],
                                   "showQuizFeedback")
        elif name == "speakLine":
            if args:
                speaker_expr = args[1] if len(args) > 1 else "'narrator'"
                add_hash_utterance(records, chapter, source, offset, speaker_expr, args[0], "speakLine")

    # Senaryo 3 stores the three literal laboratory turns in a data array and
    # passes them later as step.line. They are static MP3 candidates.
    if chapter.key == "s3":
        for properties, offset in extract_object_entries(source):
            if "line" not in properties or "speaker" not in properties:
                continue
            text, reason = literal_value(properties["line"])
            speaker, speaker_reason = literal_value(properties["speaker"])
            if text is not None and speaker is not None:
                filename = make_hash_filename(chapter, speaker, text)
                records.append(Utterance(chapter, line_at(source, offset), speaker, text,
                                         filename, "transferSteps",
                                         speech_text=html_text_for_hash(f"Baş Araştırmacım, {text}", chapter.hash_style)))
            elif reason or speaker_reason:
                records.append(Utterance(chapter, 1, speaker or "?", None, None,
                                         "transferSteps", reason or speaker_reason))
    return records


def extract_object_entries(source: str) -> list[tuple[dict[str, str], int]]:
    """Collect object literals, used only to locate static replikId/line data."""
    result: list[tuple[dict[str, str], int]] = []
    index = 0
    while index < len(source):
        char = source[index]
        if char in "'\"`":
            index = skip_string(source, index)
            continue
        if source.startswith("//", index):
            end = source.find("\n", index + 2)
            index = len(source) if end < 0 else end + 1
            continue
        if source.startswith("/*", index):
            end = source.find("*/", index + 2)
            index = len(source) if end < 0 else end + 2
            continue
        if char == "{":
            end = matching_delimiter(source, index)
            expression = source[index : end + 1]
            props = object_properties(expression)
            if props:
                result.append((props, index))
            # Continue into the object so nested choice/response records are
            # indexed too (e.g. Senaryo 1's intro answer objects).
            index += 1
            continue
        index += 1
    return result


def extract_objects(source: str) -> list[dict[str, str]]:
    return [properties for properties, _ in extract_object_entries(source)]


def id_chapter_records(chapter: Chapter, source: str) -> tuple[list[Utterance], set[str]]:
    records: list[Utterance] = []
    referenced_ids: set[str] = set()
    for properties, offset in extract_object_entries(source):
        id_expr = properties.get("replikId")
        if id_expr is None:
            continue
        replik_id, id_reason = literal_value(id_expr)
        speaker_expr = next((properties[key] for key in ("kim", "kimKonusur", "yanitKim") if key in properties), "")
        speaker, speaker_reason = literal_value(speaker_expr) if speaker_expr else ("?", "")
        text_expr = next((properties[key] for key in ("metin", "replik", "yanit") if key in properties), "")
        text, text_reason = literal_value(text_expr) if text_expr else (None, "replik metni yok")
        if replik_id:
            referenced_ids.add(replik_id)
        if text:
            filename = f"{replik_id}.mp3" if replik_id else None
            records.append(Utterance(chapter, line_at(source, offset), speaker or "?", text, filename,
                                     "replikId nesnesi", id_reason or speaker_reason,
                                     speech_text=html_text_for_hash(text, "plain")))

    for name, offset, body in iter_calls(source, ("canliKonus",)):
        args = split_top_level(body)
        if len(args) < 2:
            continue
        speaker, speaker_reason = literal_value(args[0])
        text, text_reason = literal_value(args[1])
        replik_id, id_reason = literal_value(args[2]) if len(args) > 2 else (None, "replikId belirtilmemiş")
        force_tts = len(args) > 5 and args[5].strip() == "true"
        if replik_id:
            referenced_ids.add(replik_id)
        if text is not None:
            filename = f"{replik_id}.mp3" if replik_id else None
            records.append(Utterance(chapter, line_at(source, offset), speaker or "?", text,
                                     filename, "canliKonus", speaker_reason or text_reason or id_reason,
                                     force_tts, html_text_for_hash(text, "plain")))

    # The briefing IDs are selected from these literal alternatives at runtime.
    for match in re.finditer(r"\b\w+Id\s*=\s*([^;]+);", source):
        for value in re.findall(r"['\"]([a-zA-Z0-9_-]+)['\"]", match.group(1)):
            if value.lower() not in {"true", "false", "null"}:
                referenced_ids.add(value)
    return records, referenced_ids


def source_chapter_records(chapter: Chapter, source: str) -> tuple[list[Utterance], set[str]]:
    if chapter.hash_style != "id":
        return hash_chapter_records(chapter, source), set()
    return id_chapter_records(chapter, source)


def speech_number(value: int) -> str:
    ones = ["sıfır", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
    teens = {10: "on", 11: "on bir", 12: "on iki", 13: "on üç", 14: "on dört", 15: "on beş", 16: "on altı", 17: "on yedi", 18: "on sekiz", 19: "on dokuz"}
    tens = {20: "yirmi", 30: "otuz", 40: "kırk", 50: "elli", 60: "altmış", 70: "yetmiş", 80: "seksen", 90: "doksan"}
    if value < 0:
        return "eksi " + speech_number(-value)
    if value < 10:
        return ones[value]
    if value < 20:
        return teens[value]
    if value < 100:
        return tens[value // 10 * 10] + (" " + ones[value % 10] if value % 10 else "")
    if value < 1000:
        hundreds = "yüz" if value // 100 == 1 else ones[value // 100] + " yüz"
        return hundreds + (" " + speech_number(value % 100) if value % 100 else "")
    if value < 1_000_000:
        thousands = "bin" if value // 1000 == 1 else speech_number(value // 1000) + " bin"
        return thousands + (" " + speech_number(value % 1000) if value % 1000 else "")
    return str(value)


def naturalize_for_speech(text: str) -> str:
    """Pronunciation-only changes; never used to calculate the MP3 hash."""
    text = re.sub(r"\b2n\s*=\s*44\b", "iki en eşittir kırk dört", text, flags=re.I)
    text = re.sub(r"\bn\s*=\s*22\b", "en eşittir yirmi iki", text, flags=re.I)

    def temperature(match: re.Match[str]) -> str:
        raw = match.group(1).replace("−", "-")
        if "." in raw or "," in raw:
            whole, decimal = re.split(r"[.,]", raw, maxsplit=1)
            number = speech_number(int(whole)) + " virgül " + " ".join(speech_number(int(digit)) for digit in decimal)
        else:
            number = speech_number(int(raw))
        return number + " derece"

    text = re.sub(r"([-−]?\d+(?:[.,]\d+)?)\s*°\s*C\b", temperature, text, flags=re.I)

    def percent(match: re.Match[str]) -> str:
        return "yüzde " + speech_number(int(match.group(1)))

    text = re.sub(r"%\s*(\d+)", percent, text)
    text = re.sub(r"\b(\d+)\s*%", percent, text)
    text = re.sub(r"\b(\d+)\b", lambda match: speech_number(int(match.group(1))), text)
    return re.sub(r"\s+", " ", text).strip()


def source_line_text(utterance: Utterance) -> str:
    if utterance.canonical_text is None:
        return f"DİNAMİK — {utterance.dynamic_reason or 'statik metin çözülemedi'}"
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", utterance.canonical_text)).strip()


def actual_assets(audio_dir: Path) -> set[str]:
    if not audio_dir.is_dir():
        return set()
    return {path.name for path in audio_dir.glob("*.mp3") if path.is_file()}


def audit(root: Path, selected: list[Chapter]) -> tuple[list[Utterance], dict[str, set[str]], dict[str, set[str]]]:
    all_records: list[Utterance] = []
    assets_by_chapter: dict[str, set[str]] = {}
    references_by_chapter: dict[str, set[str]] = {}
    for chapter in selected:
        page = root / chapter.filename
        if not page.is_file():
            print(f"UYARI: Sayfa bulunamadı: {chapter.filename}", file=sys.stderr)
            continue
        source = page.read_text(encoding="utf-8-sig")
        records, id_references = source_chapter_records(chapter, source)
        all_records.extend(records)
        audio_dir = root / chapter.audio_dir
        assets_by_chapter[chapter.key] = actual_assets(audio_dir)
        references_by_chapter[chapter.key] = id_references
    return all_records, assets_by_chapter, references_by_chapter


def print_audit(root: Path, selected: list[Chapter], records: list[Utterance],
                assets: dict[str, set[str]], references: dict[str, set[str]]) -> None:
    print("Biyo-Arena ses denetimi — MP3 dosyalarının içeriği dinlenerek doğrulanmamıştır")
    print("Bölüm | Satır | Konuşmacı | Durum | Beklenen MP3 | Replik / kaynak")
    print("-" * 140)
    expected_by_chapter: dict[str, set[str]] = {chapter.key: set() for chapter in selected}
    for record in records:
        chapter_assets = assets.get(record.chapter.key, set())
        if record.filename:
            expected_by_chapter.setdefault(record.chapter.key, set()).add(record.filename)
            status = "VAR" if record.filename in chapter_assets else "EKSİK"
            shown_file = record.filename
        elif record.chapter.hash_style == "id" and record.force_tts:
            status, shown_file = "TTS zorunlu / MP3 yok", "—"
        elif record.chapter.hash_style == "id" and record.canonical_text is not None:
            status, shown_file = "ID YOK / HTML değişmeden bağlanamaz", "—"
        else:
            status, shown_file = "DİNAMİK / hash çözülemedi", "—"
        text = source_line_text(record)
        if len(text) > 150:
            text = text[:147] + "..."
        print(f"{record.chapter.key} | {record.line} | {record.speaker} | {status} | {shown_file} | {text}")

    for chapter in selected:
        present = assets.get(chapter.key, set())
        if chapter.hash_style == "id":
            refs = references.get(chapter.key, set())
            absent = sorted(f"{ref}.mp3" for ref in refs if f"{ref}.mp3" not in present)
            unresolved_files = sorted(present - {f"{ref}.mp3" for ref in refs})
        else:
            absent = sorted(expected_by_chapter.get(chapter.key, set()) - present)
            unresolved_files = sorted(present - expected_by_chapter.get(chapter.key, set()))
        print(f"\n[{chapter.key}] MP3 envanteri: {len(present)}; statik beklenti: {len(expected_by_chapter.get(chapter.key, set()))}")
        print("Eksik:", ", ".join(absent) if absent else "yok / statik olarak saptanmadı")
        print("Statik eşleşme bulunmayan varlıklar (dinamik replikalara ait olabilir):",
              ", ".join(unresolved_files) if unresolved_files else "yok")


def atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix=".ses_", suffix=".tmp", dir=path.parent, delete=False) as temp:
        temp_path = Path(temp.name)
        temp.write(content)
    temp_path.replace(path)


def pcm_to_wav(pcm: bytes, path: Path, sample_rate: int = 24000, channels: int = 1, sample_width: int = 2) -> None:
    with wave.open(str(path), "wb") as wav_file:
        wav_file.setnchannels(channels)
        wav_file.setsampwidth(sample_width)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(pcm)


def wav_to_mp3(wav_path: Path, output_path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        subprocess.run(
            [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav_path),
             "-codec:a", "libmp3lame", "-b:a", "64k", str(output_path)],
            check=True,
        )
        return
    try:
        import lameenc  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError("Gemini WAV çıktısını MP3'e çevirmek için ffmpeg veya Python paketi lameenc gerekir.") from exc
    with wave.open(str(wav_path), "rb") as wav_file:
        channels = wav_file.getnchannels()
        sample_rate = wav_file.getframerate()
        sample_width = wav_file.getsampwidth()
        pcm = wav_file.readframes(wav_file.getnframes())
    if sample_width != 2:
        raise RuntimeError(f"lameenc yalnız 16-bit PCM dönüştürür; WAV sample width={sample_width}.")
    encoder = lameenc.Encoder()
    encoder.set_bit_rate(64)
    encoder.set_in_sample_rate(sample_rate)
    encoder.set_channels(channels)
    encoder.set_quality(5)
    output_path.write_bytes(encoder.encode(pcm) + encoder.flush())


def save_gemini_audio(audio_data: bytes, mime_type: str, output_path: Path) -> None:
    media = mime_type.lower()
    if "mpeg" in media or "mp3" in media:
        atomic_write(output_path, audio_data)
        return
    with tempfile.TemporaryDirectory(prefix="biyo_tts_", dir=output_path.parent) as temp_dir:
        temp_root = Path(temp_dir)
        wav_path = temp_root / "gemini.wav"
        encoded_path = temp_root / "encoded.mp3"
        if audio_data.startswith(b"RIFF") or "wav" in media:
            wav_path.write_bytes(audio_data)
        elif "l16" in media or "pcm" in media:
            rate_match = re.search(r"rate\s*=\s*(\d+)", media)
            pcm_to_wav(audio_data, wav_path, int(rate_match.group(1)) if rate_match else 24000)
        else:
            raise RuntimeError(f"Desteklenmeyen Gemini ses biçimi: {mime_type or 'belirtilmemiş'}")
        wav_to_mp3(wav_path, encoded_path)
        atomic_write(output_path, encoded_path.read_bytes())


def load_gemini_state(root: Path) -> set[str]:
    state_path = root / GEMINI_STATE_FILENAME
    if not state_path.is_file():
        return set()
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"UYARI: Gemini durum dosyası okunamadı; yeni kayıtla devam edilecek: {error}", file=sys.stderr)
        return set()
    generated = state.get("generated", []) if isinstance(state, dict) else []
    if not isinstance(generated, list):
        print("UYARI: Gemini durum dosyasındaki 'generated' alanı geçersiz; boş kayıtla devam edilecek.", file=sys.stderr)
        return set()
    return {path for path in generated if isinstance(path, str)}


def save_gemini_state(root: Path, generated: set[str]) -> None:
    state_path = root / GEMINI_STATE_FILENAME
    content = json.dumps({"generated": sorted(generated)}, ensure_ascii=False, indent=2).encode("utf-8")
    atomic_write(state_path, content)


def generate_gemini(text: str, speaker: str, output_path: Path) -> None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY ortam değişkeni tanımlı değil.")
    voice = GEMINI_VOICES.get(speaker, GEMINI_VOICES["narrator"])
    style = (
        "Speak in natural, clear Turkish (tr-TR), without translating or paraphrasing. "
        "Pronounce the name 'Komutan Kaan' naturally in Turkish; keep the long Turkish a sound in Kaan."
    )
    payload = {
        "contents": [{
            "role": "user",
            "parts": [{"text": text, "speech_metadata": {"style": style}}],
        }],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"voice": voice}},
        },
    }
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_GEMINI}:generateContent",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    for retry in range(GEMINI_MAX_RETRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as error:
            error_text = error.read().decode("utf-8", errors="replace")
            detail = error_text[:1200]
            error.close()
            if retry < GEMINI_MAX_RETRIES and error.code == 429:
                retry_match = re.search(r"Please\s+retry\s+in\s+(\d+(?:\.\d+)?)\s*s\b", error_text, re.I)
                wait_seconds = float(retry_match.group(1)) + 3 if retry_match else 60
                print(f"Gemini HTTP 429; {wait_seconds:g} saniye sonra yeniden denenecek.", file=sys.stderr)
                time.sleep(wait_seconds)
                continue
            if retry < GEMINI_MAX_RETRIES and error.code == 503:
                print("Gemini HTTP 503; 15 saniye sonra yeniden denenecek.", file=sys.stderr)
                time.sleep(15)
                continue
            raise RuntimeError(f"Gemini API HTTP {error.code}: {detail}") from error
        except urllib.error.URLError as error:
            raise RuntimeError(f"Gemini API bağlantısı başarısız: {error.reason}") from error
    else:
        raise RuntimeError("Gemini API yeniden deneme sınırına ulaştı.")

    for candidate in result.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data") or {}
            if inline.get("data"):
                audio_data = base64.b64decode(inline["data"])
                save_gemini_audio(audio_data, inline.get("mimeType") or inline.get("mime_type", "audio/wav"), output_path)
                return
    raise RuntimeError("Gemini yanıtında ses verisi bulunamadı.")


async def generate_edge_async(text: str, speaker: str, output_path: Path) -> None:
    try:
        import edge_tts  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError("Edge motoru için edge-tts Python paketi gerekir.") from exc
    voice = EDGE_VOICES.get(speaker, EDGE_VOICES["narrator"])
    communicate = edge_tts.Communicate(text, voice, rate="+0%", pitch="+0Hz")
    await communicate.save(str(output_path))


def generate_edge(text: str, speaker: str, output_path: Path) -> None:
    asyncio.run(generate_edge_async(text, speaker, output_path))


def generate_records(root: Path, records: list[Utterance], motor: str, force: bool,
                     wait_seconds: float = 21, force_all: bool = False) -> None:
    seen: dict[Path, str] = {}
    generated = 0
    skipped = 0
    gemini_state = load_gemini_state(root) if motor == "gemini" else set()
    if motor == "gemini" and force_all:
        gemini_state.clear()
        save_gemini_state(root, gemini_state)
    gemini_requests = 0
    for record in records:
        if not record.filename or record.canonical_text is None or record.dynamic_reason:
            continue
        output_path = root / record.chapter.audio_dir / record.filename
        canonical = record.speech_text
        if canonical is None:
            canonical = html_text_for_hash(record.canonical_text, record.chapter.hash_style)
            if record.chapter.hash_style.startswith("addressed") and not re.search(r"baş araştırmacım", canonical, re.I):
                canonical = html_text_for_hash(f"Baş Araştırmacım, {record.canonical_text}", record.chapter.hash_style)
            if record.chapter.hash_style == "id":
                canonical = html_text_for_hash(record.canonical_text, "plain")
        previous = seen.get(output_path)
        if previous is not None and previous != canonical:
            print(f"ÇAKIŞMA: {output_path.relative_to(root)} için farklı metinler bulundu; üretim atlandı.")
            skipped += 1
            continue
        seen[output_path] = canonical
        relative_path = output_path.relative_to(root).as_posix()
        if (motor == "gemini" and not force_all and relative_path in gemini_state
                and output_path.is_file()):
            skipped += 1
            continue
        if output_path.exists() and not (force or force_all):
            skipped += 1
            continue
        spoken = naturalize_for_speech(canonical)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if motor == "gemini":
            if gemini_requests:
                time.sleep(wait_seconds)
            gemini_requests += 1
            generate_gemini(spoken, record.speaker, output_path)
            gemini_state.add(relative_path)
            save_gemini_state(root, gemini_state)
        else:
            generate_edge(spoken, record.speaker, output_path)
        print(f"ÜRETİLDİ: {record.chapter.key}:{record.line} → {output_path.relative_to(root)}")
        generated += 1
        if motor == "edge":
            time.sleep(0.35)
    print(f"Üretim özeti: {generated} üretildi, {skipped} mevcut/çakışan kayıt atlandı.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Beş Biyo-Arena bölümünün seslerini denetle ve eksik statik MP3'leri üret.")
    parser.add_argument("--motor", choices=("gemini", "edge"), help="Üretim motoru; --sadece-denetle ile gerekmez.")
    parser.add_argument("--sadece-denetle", action="store_true", help="Yalnız eşleşme tablosu yazdırır; hiçbir dosya üretmez.")
    parser.add_argument("--bolum", choices=("all", *(chapter.key for chapter in CHAPTERS)), default="all", help="Taranacak bölüm (varsayılan: all).")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent, help="Proje kök dizini.")
    parser.add_argument("--yeniden-uret", action="store_true", help="Mevcut MP3 dosyalarını da üretimle değiştirir.")
    parser.add_argument("--bekle", type=float, default=21,
                        help="Gemini üretim istekleri arasındaki saniye (varsayılan: 21; 0 gecikmeyi kapatır).")
    parser.add_argument("--zorla", action="store_true",
                        help="Gemini durum kaydını yok sayıp mevcut MP3'leri de yeniden üretir.")
    args = parser.parse_args()
    if not args.sadece_denetle and not args.motor:
        parser.error("Ses üretmek için --motor gemini veya --motor edge gerekir.")
    if not math.isfinite(args.bekle) or args.bekle < 0:
        parser.error("--bekle sonlu, sıfır veya daha büyük bir sayı olmalıdır.")
    return args


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    selected = list(CHAPTERS) if args.bolum == "all" else [chapter for chapter in CHAPTERS if chapter.key == args.bolum]
    records, assets, references = audit(root, selected)
    print_audit(root, selected, records, assets, references)
    if args.sadece_denetle:
        return 0
    try:
        generate_records(root, records, args.motor, args.yeniden_uret, args.bekle, args.zorla)
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        print(f"HATA: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
