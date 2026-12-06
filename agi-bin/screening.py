#!/usr/bin/env python3
import sys
import os
import re
import json
import sqlite3
import urllib.request
import uuid
from difflib import SequenceMatcher
from pathlib import Path

DB_PATH = Path("/var/lib/asterisk/rcs/screening.db")
NAMES_PATH = Path("/etc/rcs/allowed_names.json")
WHISPER_URL = os.environ.get(
    "RCS_WHISPER_URL",
    "http://127.0.0.1:18080/inference",
)

def read_agi_env():
    env = {}
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        line = line.rstrip("\r\n")
        if not line:
            break
        if ":" in line:
            key, value = line.split(":", 1)
            env[key.strip()] = value.strip()
    return env

def agi(command):
    print(command, flush=True)
    return sys.stdin.readline().strip()

def setvar(name, value):
    safe = str(value).replace('"', "")
    agi(f'SET VARIABLE {name} "{safe}"')

def canonical_number(value):
    digits = re.sub(r"\D", "", value or "")
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) > 10:
        digits = digits[-10:]
    return digits

def normalize_words(value):
    return " ".join(re.findall(r"[a-z0-9]+", (value or "").lower()))

def connect_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS trusted ("
        "number TEXT PRIMARY KEY, label TEXT, added_at TEXT DEFAULT CURRENT_TIMESTAMP)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS blocked ("
        "number TEXT PRIMARY KEY, label TEXT, added_at TEXT DEFAULT CURRENT_TIMESTAMP)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS blocked_prefix ("
        "prefix TEXT PRIMARY KEY, label TEXT, added_at TEXT DEFAULT CURRENT_TIMESTAMP)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS call_log ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "ts TEXT DEFAULT CURRENT_TIMESTAMP, number TEXT, action TEXT, "
        "transcript TEXT, matched_name TEXT)"
    )
    conn.commit()
    return conn

def lookup_action(conn, number):
    if not number:
        return "unknown"
    if conn.execute("SELECT 1 FROM blocked WHERE number=?", (number,)).fetchone():
        return "blocked"
    prefixes = conn.execute("SELECT prefix FROM blocked_prefix").fetchall()
    if any(number.startswith(row[0]) for row in prefixes):
        return "blocked"
    if conn.execute("SELECT 1 FROM trusted WHERE number=?", (number,)).fetchone():
        return "trusted"
    return "unknown"

def load_names():
    try:
        payload = json.loads(NAMES_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    raw = payload.get("names", []) if isinstance(payload, dict) else payload
    if not isinstance(raw, list):
        return []
    names = []
    for item in raw:
        normalized = normalize_words(str(item))
        if normalized and normalized not in names:
            names.append(normalized)
    return names

def match_name(transcript, names):
    text = normalize_words(transcript)
    if not text:
        return None
    tokens = text.split()
    for name in names:
        if re.search(r"(^| )" + re.escape(name) + r"( |$)", text):
            return name
    for name in names:
        if " " in name or len(name) < 4:
            continue
        for token in tokens:
            if abs(len(token) - len(name)) <= 2:
                if SequenceMatcher(None, token, name).ratio() >= 0.88:
                    return name
    return None

def whisper(path):
    audio = Path(path).read_bytes()
    boundary = "----rcsphone" + uuid.uuid4().hex
    body = bytearray()
    def field(name, value):
        body.extend(f"--{boundary}\r\n".encode())
        body.extend(
            f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode()
        )
        body.extend(str(value).encode())
        body.extend(b"\r\n")
    field("response_format", "json")
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(
        b'Content-Disposition: form-data; name="file"; filename="answer.wav"\r\n'
    )
    body.extend(b"Content-Type: audio/wav\r\n\r\n")
    body.extend(audio)
    body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode())
    req = urllib.request.Request(
        WHISPER_URL,
        data=bytes(body),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return str(payload.get("text", "")).strip()

def log(conn, number, action, transcript="", matched=""):
    conn.execute(
        "INSERT INTO call_log(number,action,transcript,matched_name) "
        "VALUES(?,?,?,?)",
        (number, action, transcript, matched),
    )
    conn.commit()

def do_lookup(conn, number):
    action = lookup_action(conn, number)
    log(conn, number, "lookup:" + action)
    setvar("SCREEN_ACTION", action)

def do_recognize(conn, number, wav_path):
    try:
        names = load_names()
        if not names:
            raise RuntimeError("no_allowed_names")
        transcript = whisper(wav_path)
    except Exception as exc:
        log(conn, number, "recognize:error:" + type(exc).__name__)
        setvar("SCREEN_RESULT", "error")
        setvar("SCREEN_TRANSCRIPT", "")
        return
    finally:
        try:
            Path(wav_path).unlink(missing_ok=True)
            Path(str(wav_path).replace(".wav", "-mix.wav")).unlink(missing_ok=True)
        except OSError:
            pass

    matched = match_name(transcript, names)
    setvar("SCREEN_TRANSCRIPT", transcript[:180])
    if matched:
        if number:
            conn.execute(
                "INSERT INTO trusted(number,label) VALUES(?,?) "
                "ON CONFLICT(number) DO UPDATE SET label=excluded.label",
                (number, "learned:" + matched),
            )
            conn.commit()
        log(conn, number, "recognize:pass", transcript, matched)
        setvar("SCREEN_MATCHED_NAME", matched)
        setvar("SCREEN_RESULT", "pass")
        return
    if not normalize_words(transcript):
        log(conn, number, "recognize:empty", transcript)
        setvar("SCREEN_RESULT", "empty")
        return
    log(conn, number, "recognize:reject", transcript)
    setvar("SCREEN_RESULT", "reject")

def main():
    read_agi_env()
    if len(sys.argv) < 2:
        return 2
    action = sys.argv[1]
    number = canonical_number(sys.argv[2] if len(sys.argv) > 2 else "")
    conn = connect_db()
    try:
        if action == "lookup":
            do_lookup(conn, number)
        elif action == "recognize" and len(sys.argv) > 3:
            do_recognize(conn, number, sys.argv[3])
        else:
            setvar("SCREEN_RESULT", "error")
            return 2
    finally:
        conn.close()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
