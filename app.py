from __future__ import annotations

import hashlib
import os
from dataclasses import asdict, dataclass
from pathlib import Path

from flask import Flask, jsonify, render_template, request


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


@dataclass(frozen=True)
class Signature:
    label: str
    extensions: tuple[str, ...]
    magic: bytes
    offset: int = 0
    severity: str = "medium"


SIGNATURES = (
    Signature("Windows executable", ("exe", "dll", "scr", "com"), b"MZ", severity="critical"),
    Signature("PDF document", ("pdf",), b"%PDF-"),
    Signature("PNG image", ("png",), b"\x89PNG\r\n\x1a\n"),
    Signature("JPEG image", ("jpg", "jpeg"), b"\xff\xd8\xff"),
    Signature("GIF image", ("gif",), b"GIF8"),
    Signature("ZIP archive / Office package", ("zip", "docx", "xlsx", "pptx", "jar", "apk"), b"PK\x03\x04"),
    Signature("RAR archive", ("rar",), b"Rar!\x1a\x07"),
    Signature("7-Zip archive", ("7z",), b"7z\xbc\xaf\x27\x1c"),
    Signature("GZIP archive", ("gz", "tgz"), b"\x1f\x8b"),
    Signature("ELF executable", ("elf", "bin", "so"), b"\x7fELF", severity="critical"),
    Signature("Windows shortcut", ("lnk",), b"L\x00\x00\x00\x01\x14\x02\x00", severity="high"),
)

RISKY_EXTENSIONS = {"exe", "dll", "scr", "com", "bat", "cmd", "ps1", "js", "vbs", "jar", "msi", "lnk"}
DECOY_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "gif", "txt", "doc", "docx", "xls", "xlsx"}


def suffixes(filename: str) -> list[str]:
    return [part.lstrip(".").lower() for part in Path(filename).suffixes if part.lstrip(".")]


def identify(data: bytes) -> Signature | None:
    for signature in SIGNATURES:
        start = signature.offset
        if data[start : start + len(signature.magic)] == signature.magic:
            return signature
    return None


def analyze_file(filename: str, data: bytes) -> dict:
    exts = suffixes(filename)
    stated = exts[-1] if exts else ""
    detected = identify(data)
    warnings: list[str] = []
    score = 0

    mismatch = bool(detected and stated and stated not in detected.extensions)
    if mismatch:
        score += 55
        warnings.append(f"Extension .{stated} does not match the detected {detected.label} format.")
    if len(exts) >= 2 and exts[-2] in DECOY_EXTENSIONS and exts[-1] in RISKY_EXTENSIONS:
        score += 35
        warnings.append(f"Deceptive double extension detected: .{exts[-2]}.{exts[-1]}.")
    if stated in RISKY_EXTENSIONS:
        score += 25
        warnings.append(f"The .{stated} extension can execute code and should be handled cautiously.")
    if detected and detected.severity == "critical" and stated not in detected.extensions:
        score += 25
        warnings.append(f"File content is executable ({detected.label}) despite its displayed name.")
    if not detected:
        score += 15
        warnings.append("The file type is unknown to the built-in signature database.")
    if not stated:
        score += 10
        warnings.append("The filename has no extension.")

    score = min(score, 100)
    level = "critical" if score >= 75 else "high" if score >= 50 else "caution" if score >= 20 else "low"
    if not warnings:
        warnings.append("No obvious extension/signature mismatch was found.")

    return {
        "filename": Path(filename).name,
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "stated_extension": f".{stated}" if stated else "None",
        "detected_type": detected.label if detected else "Unknown",
        "magic_hex": data[:16].hex(" ").upper() or "Empty file",
        "mismatch": mismatch,
        "risk_score": score,
        "risk_level": level,
        "warnings": warnings,
        "privacy": "Analyzed in memory; the uploaded file was not saved.",
    }


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ready"})


@app.post("/api/analyze")
def analyze():
    upload = request.files.get("file")
    if not upload or not upload.filename:
        return jsonify({"error": "Choose a file to analyze."}), 400
    data = upload.read(app.config["MAX_CONTENT_LENGTH"] + 1)
    if len(data) > app.config["MAX_CONTENT_LENGTH"]:
        return jsonify({"error": "File exceeds the 10 MB demonstration limit."}), 413
    return jsonify(analyze_file(upload.filename, data))


@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "File exceeds the 10 MB demonstration limit."}), 413


if __name__ == "__main__":
    # Port 5000 is commonly occupied by AirPlay Receiver on macOS.
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "5050")), debug=False)
