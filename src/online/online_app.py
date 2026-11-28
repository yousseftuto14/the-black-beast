"""Serveur communauté : présence, chat, médias, administration et proxy API.

- Les amis se connectent avec un compte pseudo + mot de passe (haché côté serveur).
- L'administrateur (Youssef) voit les membres, peut mute/ban/promouvoir et
  activer le mode maintenance.
- Le proxy ``/api/cr/...`` permet aux applications mobiles d'appeler
  l'API Clash Royale sans exposer le token côté appareil.
"""

from __future__ import annotations

import base64
import hashlib
import ipaddress
import json
import os
import re
import secrets
import socket
import sqlite3
import tempfile
import time
import uuid
import urllib.parse
import urllib.request
from flask import redirect, request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = ROOT / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "community.db"
VERSION_PATH = ROOT / "mobile" / "www" / "version.json"
NOTICE_ID_PATH = DATA_DIR / "notice_id.json"
UPDATES_PATH = DATA_DIR / "update_history.json"
DEVELOPER_NOTES_PATH = DATA_DIR / "developer_notes.json"
RATINGS_PATH = DATA_DIR / "ratings.json"
SHARE_REQUESTS_PATH = DATA_DIR / "share_requests.json"
AMR_PATH = DATA_DIR / "amr_league.json"
RESET_CODES_PATH = DATA_DIR / "reset_codes.json"
AUTH_TOKENS_PATH = DATA_DIR / "auth_tokens.json"
AUTH_AUDIT_PATH = DATA_DIR / "auth_audit.json"
_TRANSLATION_CACHE: dict[str, Any] = {}
LANGUAGES = {
    "fr": "Français", "en": "English", "es": "Español", "ar": "العربية",
    "de": "Deutsch", "it": "Italiano", "pt": "Português",
}
TOURNAMENT_SEED_PATH = DATA_DIR / "tournament_seeded.json"
DEV_ACCESS_PATH = DATA_DIR / "dev_access.json"
MAINTENANCE_PATH = DATA_DIR / "maintenance.json"
ADMINS_PATH = DATA_DIR / "admins.json"
ADMIN_SETTINGS_PATH = DATA_DIR / "admin_settings.json"
PUBLIC_URL_PATH = DATA_DIR / "public_url.json"
ADMIN_PASSWORD_PATH = DATA_DIR / "admin_password.json"
_ADMIN_TOKENS: dict[str, float] = {}
ADMIN_TOKENS_PATH = DATA_DIR / "admin_tokens.json"


def _load_admin_tokens() -> dict[str, float]:
    """Conserve les sessions développeur/console entre deux redémarrages du serveur."""
    try:
        raw = json.loads(ADMIN_TOKENS_PATH.read_text(encoding="utf-8"))
        now = time.time()
        return {str(k): float(v) for k, v in raw.items() if float(v) >= now}
    except (OSError, ValueError):
        return {}


def _save_admin_tokens() -> None:
    try:
        DATA_DIR.mkdir(exist_ok=True)
        ADMIN_TOKENS_PATH.write_text(json.dumps(_ADMIN_TOKENS, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


_ADMIN_TOKENS.update(_load_admin_tokens())
DEV_DEVICES_PATH = DATA_DIR / "dev_devices.json"


def _dev_devices() -> dict[str, float]:
    """Appareils autorisés à ouvrir le mode développeur sans ressaisir le code."""
    try:
        raw = json.loads(DEV_DEVICES_PATH.read_text(encoding="utf-8"))
        now = time.time()
        return {str(k): float(v) for k, v in raw.items() if float(v) >= now}
    except (OSError, ValueError):
        return {}


def _save_dev_devices(devices: dict[str, float]) -> None:
    try:
        DATA_DIR.mkdir(exist_ok=True)
        DEV_DEVICES_PATH.write_text(json.dumps(devices, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


DEFAULT_ADMIN_SETTINGS = {
    "accent": "#d99a09",
    "bannerText": "The Golden Beast — Clash Royale API",
    "welcome": "Bienvenue, Commander",
    "maintenanceMessage": "THE GOLDEN BEAST est en maintenance",
}

MAX_UPLOAD_BYTES = 12 * 1024 * 1024
ALLOWED = {
    "image": {".png", ".jpg", ".jpeg", ".webp", ".gif"},
    "video": {".mp4", ".webm", ".3gp"},
    "voice": {".webm", ".mp3", ".m4a", ".ogg", ".wav"},
    "file": {".zip", ".pdf", ".txt", ".json", ".csv", ".cfg", ".md", ".crdeck"},
}
# Cache du finder mondial (2 min) pour respecter le rate-limiting de l'API.
_FINDER_CACHE: dict[str, Any] = {"at": 0.0, "items": []}

DEFAULT_ADMINS = [
    "Youssef", "Youssef The Black Beast", "Tito14",
    "youuseftuto14", "yousefnetcom",
]


def _admins() -> list[str]:
    if ADMINS_PATH.exists():
        try:
            return json.loads(ADMINS_PATH.read_text(encoding="utf-8")).get("admins", DEFAULT_ADMINS)
        except (OSError, ValueError):
            pass
    return list(DEFAULT_ADMINS)


def _save_admins(names: list[str]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    ADMINS_PATH.write_text(json.dumps({"admins": names}, ensure_ascii=False, indent=2), encoding="utf-8")


def _is_admin(nick: str) -> bool:
    return nick.strip().lower() in {a.lower() for a in _admins()}


def _role_level(nick: str) -> int:
    """0=Membre, 1-4=Chefs, 5=Administrateur."""
    if _is_admin(nick):
        return 5
    conn = _db()
    row = conn.execute("SELECT level FROM roles WHERE nick=?", (str(nick).lower(),)).fetchone()
    conn.close()
    return int(row["level"]) if row else 0


def _is_self_target(actor: str, target: str) -> bool:
    """Vrai si l'action administrative vise l'administrateur/développeur courant."""
    a = str(actor or "").strip().lower()
    t = str(target or "").strip().lower()
    return bool(a and t and a == t)


def _bracket_fighting(conn: sqlite3.Connection, bid: int) -> bool:
    """Combat réel : statut 'fighting' ET au moins un joueur verrouillé encore connecté."""
    row = conn.execute("SELECT status FROM brackets WHERE id=?", (bid,)).fetchone()
    if not row or row["status"] != "fighting":
        return False
    online = conn.execute(
        "SELECT COUNT(*) FROM bracket_entries e JOIN presence p ON lower(p.nick)=lower(e.nick) "
        "WHERE e.bracket_id=? AND e.locked=1 AND p.last_seen>?",
        (bid, time.time() - PRESENCE_TTL)
    ).fetchone()[0]
    return online >= 1


_MEMBER_SESSION_DAYS = 30
PRESENCE_TTL = 45


def _password_hash(password: str, salt: str) -> str:
    """Mot de passe haché PBKDF2 : jamais stocké en clair."""
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), 120000).hex()


def _send_reset_email(to: str, code: str) -> bool:
    """Envoie le code par email si une SMTP est configurée dans l'environnement."""
    try:
        import smtplib
        from email.message import EmailMessage
        host = os.getenv("CR_SMTP_HOST", "")
        port = int(os.getenv("CR_SMTP_PORT", "587"))
        user = os.getenv("CR_SMTP_USER", "")
        password = os.getenv("CR_SMTP_PASSWORD", "")
        if not (host and user and password and to):
            return False
        msg = EmailMessage()
        msg["Subject"] = "The Golden Beast — code de réinitialisation"
        msg["From"] = user
        msg["To"] = to
        msg.set_content("Votre code de réinitialisation est " + code + " (valable 10 minutes).")
        with smtplib.SMTP(host, port) as smtp:
            smtp.starttls()
            smtp.login(user, password)
            smtp.send_message(msg)
        return True
    except Exception:
        return False


# ------------------------------------------- authentification email / Google (ajout sans refonte)
AUTH_TOKEN_TTL = 600
AUTH_TICKET_TTL = 300


def _norm_email(value: Any) -> str:
    return str(value or "").strip().lower()[:254]


def _email_ok(email: str) -> bool:
    return "@" in email and "." in email.split("@")[-1] and len(email) >= 6


def _load_json_list(path: Path) -> list[dict[str, Any]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def _save_json_list(path: Path, data: list[dict[str, Any]]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    path.write_text(json.dumps(data[-500:], ensure_ascii=False, indent=2), encoding="utf-8")


def _merge_json(path: Path, updates: dict[str, Any]) -> dict[str, Any]:
    """Fusion atomique : seules les clés fournies changent, les anciennes sont conservées."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            data = {}
    except (OSError, ValueError):
        data = {}
    data.update(updates)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    last_error: OSError | None = None
    # Un fichier temporaire unique par ecrivain evite les collisions entre le
    # serveur, les tests et les scripts qui tournent en parallele sur Windows.
    for attempt in range(5):
        fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
        tmp = Path(tmp_name)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(payload)
            os.replace(tmp, path)
            return data
        except PermissionError as error:
            last_error = error
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
            time.sleep(0.02 * (attempt + 1))
        except Exception:
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
            raise
    raise last_error or OSError("ecriture atomique impossible: " + str(path))


def _auth_token_hash(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _auth_issue(nick: str, email: str, purpose: str, device_id: str = "",
                extra: dict[str, Any] | None = None) -> str:
    """Crée un jeton opaque : seul son empreinte SHA-256 est conservée."""
    raw = secrets.token_urlsafe(32)
    record = {
        "hash": _auth_token_hash(raw), "nick": nick, "email": email,
        "purpose": purpose, "deviceId": device_id[:80], "attempts": 0,
        "created": time.time(),
        "expires": time.time() + (AUTH_TICKET_TTL if purpose == "reset_ticket" else AUTH_TOKEN_TTL),
        "used": False,
    }
    if extra:
        record.update(extra)
    tokens = _load_json_list(AUTH_TOKENS_PATH)
    tokens.append(record)
    _save_json_list(AUTH_TOKENS_PATH, tokens)
    return raw


def _auth_consume(raw: str, purpose: str) -> dict[str, Any] | None:
    """Jeton à usage unique,non expiré, avec au maximum 3 tentatives."""
    h = _auth_token_hash(str(raw or ""))
    tokens = _load_json_list(AUTH_TOKENS_PATH)
    record = next((t for t in tokens if t.get("hash") == h and t.get("purpose") == purpose), None)
    if not record or record.get("used") or float(record.get("expires", 0)) <= time.time():
        return None
    if int(record.get("attempts", 0)) >= 3:
        return None
    record["used"] = True
    _save_json_list(AUTH_TOKENS_PATH, tokens)
    return record


def _auth_audit(event: str, nick: str = "", detail: str = "") -> None:
    logs = _load_json_list(AUTH_AUDIT_PATH)
    logs.append({
        "event": event, "nick": nick, "detail": detail[:120],
        "ip": hashlib.sha256(str(request.remote_addr or "").encode()).hexdigest()[:12],
        "at": time.strftime("%Y-%m-%d %H:%M:%S"),
    })
    _save_json_list(AUTH_AUDIT_PATH, logs)


def _smtp_ready() -> bool:
    return bool(os.getenv("CR_SMTP_HOST") and os.getenv("CR_SMTP_USER") and os.getenv("CR_SMTP_PASSWORD"))


def _send_auth_mail(to: str, subject: str, body: str) -> bool:
    try:
        import smtplib
        from email.message import EmailMessage
        host = os.getenv("CR_SMTP_HOST", "")
        port = int(os.getenv("CR_SMTP_PORT", "587"))
        user = os.getenv("CR_SMTP_USER", "")
        password = os.getenv("CR_SMTP_PASSWORD", "")
        if not (host and user and password and to):
            return False
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = user
        msg["To"] = to
        msg.set_content(body)
        with smtplib.SMTP(host, port) as smtp:
            smtp.starttls()
            smtp.login(user, password)
            smtp.send_message(msg)
        return True
    except Exception:
        return False


def _auth_link_and_mail(nick: str, email: str, purpose: str, device_id: str = "") -> tuple[str, bool]:
    """Crée le lien magique et tente l'envoi. Le jeton brut n'est jamais journalisé."""
    raw = _auth_issue(nick, email, purpose, device_id)
    link = _public_server_base() + "/mobile/?auth_token=" + urllib.parse.quote(raw) + "&purpose=" + purpose
    if purpose == "reset":
        subject = "The Golden Beast — réinitialiser votre mot de passe"
        body = ("Bonjour,\n\nUtilisez ce lien pour choisir un nouveau mot de passe :\n" + link
                + "\n\nCe lien expire dans 10 minutes et ne peut être utilisé qu'une seule fois.\n\n"
                "L'équipe The Golden Beast")
    elif purpose == "verify":
        subject = "The Golden Beast — vérifiez votre adresse email"
        body = ("Bonjour,\n\nConfirmez votre adresse email pour activer la connexion par mail :\n" + link
                + "\n\nCe lien expire dans 10 minutes et ne peut être utilisé qu'une seule fois.\n\n"
                "L'équipe The Golden Beast")
    else:
        subject = "The Golden Beast — votre lien de connexion"
        body = ("Bonjour,\n\nUtilisez ce lien pour vous connecter à The Golden Beast :\n" + link
                + "\n\nCe lien expire dans 10 minutes et ne peut être utilisé qu'une seule fois.\n\n"
                "L'équipe The Golden Beast")
    sent = _send_auth_mail(email, subject, body)
    _auth_audit("email_link_" + purpose, nick, "envoyé" if sent else "en attente SMTP")
    return raw, sent


def _google_ready() -> bool:
    return bool(os.getenv("GOOGLE_CLIENT_ID") and os.getenv("GOOGLE_CLIENT_SECRET"))


def _public_server_base() -> str:
    return os.getenv("CR_PUBLIC_SERVER_URL", "").strip().rstrip("/") or _public_server_url()


def _member_token_nick() -> str:
    """Pseudo du membre authentifié par l'en-tête X-Member-Token."""
    token = str(request.headers.get("X-Member-Token", "")).strip()
    if not token:
        return ""
    conn = _db()
    row = conn.execute("SELECT nick,expires_at FROM member_sessions WHERE token=?", (token,)).fetchone()
    conn.close()
    if row and float(row["expires_at"]) > time.time():
        return str(row["nick"])
    return ""


def _admin_password() -> str:
    # Sur un hébergeur, le mot de passe vient d'une variable secrète (jamais du dépôt public).
    env_password = os.getenv("CR_ADMIN_PASSWORD", "").strip()
    if env_password:
        return env_password
    if ADMIN_PASSWORD_PATH.exists():
        try:
            return json.loads(ADMIN_PASSWORD_PATH.read_text(encoding="utf-8")).get("password", "")
        except (OSError, ValueError):
            pass
    return "BlackBeast2026!"


def _dev_code() -> str:
    """Code du développeur : variable secrète, fichier local, puis valeur par défaut."""
    env_code = os.getenv("CR_DEV_CODE", "").strip()
    if env_code:
        return env_code
    path = DATA_DIR / "dev_code.json"
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8")).get("code", "")
        except (OSError, ValueError):
            pass
    return "Liban1998$"


def _token_admin(req) -> bool:
    token = req.headers.get("X-Admin-Token", "")
    return bool(token and _ADMIN_TOKENS.get(token, 0) >= time.time())


def _official_nick(conn: sqlite3.Connection, raw: str) -> str:
    """Pseudo officiel unique tel qu'enregistré, quelle que soit la casse saisie."""
    nick = str(raw or "").strip()[:40]
    if not nick:
        return ""
    row = conn.execute(
        "SELECT nick FROM member_accounts WHERE lower(nick)=lower(?)", (nick,)
    ).fetchone()
    return str(row["nick"]) if row else nick


def _client_ip(req) -> str:
    """IP réelle derrière un reverse-proxy (Render), sans crash si l'en-tête est absent."""
    forwarded = str(req.headers.get("X-Forwarded-For", "") or "").split(",")[0].strip()
    if forwarded:
        return forwarded[:64]
    real = str(req.headers.get("X-Real-IP", "") or "").strip()
    if real:
        return real[:64]
    return str(getattr(req, "remote_addr", "") or "")[:64]


# --- Diagnostic développeur : IPs validées, journal borné et hygiène des sessions ---
IP_ABSENT = "absent"


def _valid_ip(value: Any) -> str:
    """N'accepte qu'une IPv4/IPv6 valide (ipaddress) ; '' pour toute valeur invalide."""
    text = str(value or "").strip()
    if not text:
        return ""
    try:
        return str(ipaddress.ip_address(text))
    except (ValueError, TypeError):
        return ""


def _ip_type(value: Any) -> str:
    """Classe une IP validée en IPv4/IPv6 + privée/publique, sinon 'absent'."""
    try:
        addr = ipaddress.ip_address(str(value or "").strip())
    except (ValueError, TypeError):
        return IP_ABSENT
    version = "IPv4" if addr.version == 4 else "IPv6"
    return version + ("/private" if addr.is_private else "/public")


def _header_ip(req) -> str:
    """IP publique validée : X-Forwarded-For (1er valide), X-Real-IP, remote_addr."""
    for part in str(req.headers.get("X-Forwarded-For", "") or "").split(","):
        candidate = _valid_ip(part)
        if candidate:
            return candidate
    candidate = _valid_ip(req.headers.get("X-Real-IP", ""))
    if candidate:
        return candidate
    return _valid_ip(getattr(req, "remote_addr", "")) or IP_ABSENT


def _dev_online_log_path() -> Path:
    """Chemin résolu à l'appel pour suivre toujours le DATA_DIR courant (tests inclus)."""
    return DATA_DIR / "dev_online_log.json"


def _load_dev_online_log() -> list[dict[str, Any]]:
    try:
        data = json.loads(_dev_online_log_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if isinstance(data, dict):
        data = data.get("entries", [])
    return [e for e in data if isinstance(e, dict)][-100:]


def _save_dev_online_log(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Persiste un journal borné à 100 entrées via la fusion atomique existante."""
    bounded = [e for e in entries if isinstance(e, dict)][-100:]
    _merge_json(_dev_online_log_path(), {"entries": bounded})
    return bounded


CHEF_PERMS_PATH = DATA_DIR / "chef_permissions.json"
CHEF_SCOPES = ("file", "voice", "message")


def _chef_perms() -> dict[str, dict[str, bool]]:
    try:
        data = json.loads(CHEF_PERMS_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_chef_perms(data: dict[str, dict[str, bool]]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    CHEF_PERMS_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


_PRIVATE_NOTE_WORDS = (
    "avertissement", "dangereux", "play store", "virus",
    "signature de debug", "clé de debug", "code développeur",
)


def _public_notes(notes: Any) -> list[str]:
    """Filtre ce qui est personnel et ne doit jamais apparaître chez les membres."""
    return [str(n).strip() for n in (notes or [])
            if str(n).strip() and not any(w in str(n).lower() for w in _PRIVATE_NOTE_WORDS)]


_MEMBER_HIDDEN_WORDS = (
    "intelligence artificielle", "l'ia", "assistant", "opencode", "open code",
    "terminal", "en local", "serveur local", "session", "fichier", "script",
    "code source", "secret", "token", "github", "debug",
    "développeur", "developpeur",
)


def _public_dev_notes(payload: Any) -> dict[str, Any]:
    """Notes professionnelles diffusées aux membres, sans détail interne (règle 52)."""
    data = payload if isinstance(payload, dict) else {}
    return {
        "title": str(data.get("title", "")),
        "notes": [str(n).strip() for n in (data.get("notes") or [])
                  if str(n).strip() and not any(w in str(n).lower() for w in _MEMBER_HIDDEN_WORDS)][:40],
    }


def _notice_id() -> str:
    """Signal indépendant de la version : force l'affichage des nouveautés."""
    try:
        data = json.loads(NOTICE_ID_PATH.read_text(encoding="utf-8"))
        return str(data.get("id", ""))
    except (OSError, ValueError):
        return "initial"


def _amr_state() -> dict[str, Any]:
    try:
        data = json.loads(AMR_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "players" in data and "matches" in data:
            return data
    except (OSError, ValueError):
        pass
    return {"players": [], "matches": []}


def _save_amr_state(data: dict[str, Any]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    AMR_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _amr_reset(players: list[str]) -> dict[str, Any]:
    p = [{"nick": n, "tag": "", "points": 0, "crowns": 0} for n in players[:10]]
    nick = lambda i: p[i]["nick"] if i < len(p) else None
    matches = [
        {"id": "b1", "round": "Barrages", "a": nick(8), "b": nick(9), "winner": "", "score": "", "next": ("q4", "b")},
        {"id": "q1", "round": "Quarts", "a": nick(0), "b": nick(1), "winner": "", "score": "", "next": ("s1", "a")},
        {"id": "q2", "round": "Quarts", "a": nick(2), "b": nick(3), "winner": "", "score": "", "next": ("s1", "b")},
        {"id": "q3", "round": "Quarts", "a": nick(4), "b": nick(5), "winner": "", "score": "", "next": ("s2", "a")},
        {"id": "q4", "round": "Quarts", "a": nick(6), "b": "", "winner": "", "score": "", "next": ("s2", "b")},
        {"id": "s1", "round": "Demi-finales", "a": "", "b": "", "winner": "", "score": "", "next": ("f1", "a")},
        {"id": "s2", "round": "Demi-finales", "a": "", "b": "", "winner": "", "score": "", "next": ("f1", "b")},
        {"id": "f1", "round": "Finale 👑", "a": "", "b": "", "winner": "", "score": "", "next": None},
    ]
    return {"players": p, "matches": matches}


def _share_requests() -> list[dict[str, Any]]:
    try:
        data = json.loads(SHARE_REQUESTS_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def _save_share_requests(requests: list[dict[str, Any]]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    SHARE_REQUESTS_PATH.write_text(json.dumps(requests, ensure_ascii=False, indent=2), encoding="utf-8")


def _bump_notice_id() -> None:
    """Change le signal de nouveautés pour forcer le rechargement des APK (règle 48)."""
    DATA_DIR.mkdir(exist_ok=True)
    NOTICE_ID_PATH.write_text(json.dumps({
        "id": time.strftime("%Y-%m-%d-%H%M%S")
    }, ensure_ascii=False, indent=2), encoding="utf-8")


def _update_history() -> list[dict[str, Any]]:
    if UPDATES_PATH.exists():
        try:
            data = json.loads(UPDATES_PATH.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except (OSError, ValueError):
            pass
    return []


def _save_update_history(history: list[dict[str, Any]]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    UPDATES_PATH.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")


def _dev_access() -> dict[str, Any]:
    if DEV_ACCESS_PATH.exists():
        try:
            data = json.loads(DEV_ACCESS_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("guests", {})
                data.setdefault("requests", [])
                return data
        except (OSError, ValueError):
            pass
    return {"guests": {}, "requests": []}


def _save_dev_access(data: dict[str, Any]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    DEV_ACCESS_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _dev_role(nick: str) -> tuple[str, list[str]]:
    if _is_admin(nick):
        return "owner", ["all"]
    entry = _dev_access()["guests"].get(nick.strip().lower())
    if entry:
        return "guest", list(entry.get("scopes", []))
    return "none", []


def _public_server_url() -> str:
    """URL du serveur communauté, valable depuis WiFi, 4G ou l'étranger."""
    if PUBLIC_URL_PATH.exists():
        try:
            url = json.loads(PUBLIC_URL_PATH.read_text(encoding="utf-8")).get("url", "")
            if url:
                return url.rstrip("/")
        except (OSError, ValueError):
            pass
    configured = os.getenv("CR_PUBLIC_SERVER_URL", "").strip()
    if configured:
        return configured.rstrip("/")
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            ip = sock.getsockname()[0]
    except OSError:
        ip = "127.0.0.1"
    return f"http://{ip}:5001"


def _admin_settings() -> dict[str, Any]:
    settings = dict(DEFAULT_ADMIN_SETTINGS)
    if ADMIN_SETTINGS_PATH.exists():
        try:
            settings.update(json.loads(ADMIN_SETTINGS_PATH.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
    return settings


def _check_admin(nick: str) -> str | None:
    if not _is_admin(nick):
        return "Accès réservé à l'administrateur."
    return None


def _db() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS messages (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               nick TEXT NOT NULL,
               type TEXT NOT NULL,
               text TEXT DEFAULT '',
               file TEXT DEFAULT '',
               mime TEXT DEFAULT '',
               created_at REAL NOT NULL
           )"""
    )
    # Journal des suppressions : propage les retraits aux site et APK en temps réel.
    conn.execute(
        """CREATE TABLE IF NOT EXISTS message_events (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               kind TEXT NOT NULL,
               message_id INTEGER NOT NULL DEFAULT 0,
               at REAL NOT NULL
           )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS presence (
               nick TEXT PRIMARY KEY,
               last_seen REAL NOT NULL,
               first_seen REAL NOT NULL DEFAULT 0
           )"""
    )
    # Migration d'une ancienne base sans colonne first_seen.
    columns = {row["name"] for row in conn.execute("PRAGMA table_info(presence)").fetchall()}
    if "first_seen" not in columns:
        conn.execute("ALTER TABLE presence ADD COLUMN first_seen REAL NOT NULL DEFAULT 0")
    if "ip" not in columns:
        conn.execute("ALTER TABLE presence ADD COLUMN ip TEXT NOT NULL DEFAULT ''")
    # Comptes membres officiels : mot de passe haché (jamais stocké en clair).
    conn.execute(
        """CREATE TABLE IF NOT EXISTS member_accounts (
               nick TEXT PRIMARY KEY COLLATE NOCASE,
               salt TEXT NOT NULL,
               pw_hash TEXT NOT NULL,
               created_at REAL NOT NULL,
               last_login REAL NOT NULL DEFAULT 0
           )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS member_sessions (
               token TEXT PRIMARY KEY,
               nick TEXT NOT NULL COLLATE NOCASE,
               created_at REAL NOT NULL,
               expires_at REAL NOT NULL
           )"""
    )
    account_columns = {row["name"] for row in conn.execute("PRAGMA table_info(member_accounts)").fetchall()}
    if "email" not in account_columns:
        conn.execute("ALTER TABLE member_accounts ADD COLUMN email TEXT NOT NULL DEFAULT ''")
    if "email_verified" not in account_columns:
        conn.execute("ALTER TABLE member_accounts ADD COLUMN email_verified INTEGER NOT NULL DEFAULT 0")
    if "is_demo" not in account_columns:
        conn.execute("ALTER TABLE member_accounts ADD COLUMN is_demo INTEGER NOT NULL DEFAULT 0")
    if "is_approved" not in account_columns:
        conn.execute("ALTER TABLE member_accounts ADD COLUMN is_approved INTEGER NOT NULL DEFAULT 0")
    # Identités fédérées : un email vérifié ou un compte Google = un seul membre.
    conn.execute(
        """CREATE TABLE IF NOT EXISTS member_identities (
               provider TEXT NOT NULL,
               subject TEXT NOT NULL,
               nick TEXT NOT NULL,
               email TEXT NOT NULL DEFAULT '',
               verified INTEGER NOT NULL DEFAULT 0,
               created_at REAL NOT NULL,
               last_login REAL NOT NULL DEFAULT 0,
               PRIMARY KEY (provider, subject)
           )"""
    )
    conn.execute("CREATE INDEX IF NOT EXISTS idx_member_identities_nick ON member_identities(nick)")
    conn.execute("CREATE TABLE IF NOT EXISTS bans (nick TEXT PRIMARY KEY, created_at REAL NOT NULL)")
    conn.execute("CREATE TABLE IF NOT EXISTS mutes (nick TEXT PRIMARY KEY, until REAL NOT NULL)")

    # --- Extension Master Class : salons, DM, archives, tournois, rôles ---
    message_columns = {row["name"] for row in conn.execute("PRAGMA table_info(messages)").fetchall()}
    for column, definition in (
        ("channel", "TEXT NOT NULL DEFAULT 'général'"),
        ("dm_to", "TEXT NOT NULL DEFAULT ''"),
        ("reply_to", "INTEGER NOT NULL DEFAULT 0"),
        ("pinned", "INTEGER NOT NULL DEFAULT 0"),
        ("is_archived", "INTEGER NOT NULL DEFAULT 0"),
    ):
        if column not in message_columns:
            conn.execute(f"ALTER TABLE messages ADD COLUMN {column} {definition}")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS tournaments (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               title TEXT NOT NULL,
               tag TEXT NOT NULL,
               password TEXT DEFAULT '',
               capacity INTEGER DEFAULT 50,
               starts_at TEXT DEFAULT '',
               rules TEXT DEFAULT '',
               author TEXT NOT NULL,
               pinned INTEGER DEFAULT 0,
               created_at REAL NOT NULL
           )"""
    )
    tournament_columns = {row["name"] for row in conn.execute("PRAGMA table_info(tournaments)").fetchall()}
    for column, definition in (
        ("mode", "TEXT NOT NULL DEFAULT '1v1'"),
        ("winner", "TEXT NOT NULL DEFAULT ''"),
        ("is_free", "INTEGER NOT NULL DEFAULT 1"),
        ("participants", "TEXT NOT NULL DEFAULT ''"),
    ):
        if column not in tournament_columns:
            conn.execute(f"ALTER TABLE tournaments ADD COLUMN {column} {definition}")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS battle_sync (
               tag TEXT PRIMARY KEY,
               last_time TEXT NOT NULL DEFAULT ''
           )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS brackets (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               title TEXT NOT NULL,
               mode TEXT NOT NULL DEFAULT '1v1',
               creator TEXT NOT NULL,
               status TEXT NOT NULL DEFAULT 'open',
               winner TEXT NOT NULL DEFAULT '',
               created_at REAL NOT NULL
           )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS bracket_entries (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               bracket_id INTEGER NOT NULL,
               nick TEXT NOT NULL,
               partner TEXT NOT NULL DEFAULT '',
               slot INTEGER NOT NULL,
               locked INTEGER NOT NULL DEFAULT 0
           )"""
    )
    entry_columns = {row["name"] for row in conn.execute("PRAGMA table_info(bracket_entries)").fetchall()}
    if "locked" not in entry_columns:
        conn.execute("ALTER TABLE bracket_entries ADD COLUMN locked INTEGER NOT NULL DEFAULT 0")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS bracket_results (
               bracket_id INTEGER NOT NULL,
               round TEXT NOT NULL,
               match_index INTEGER NOT NULL,
               winner TEXT NOT NULL,
               created_at REAL NOT NULL
           )"""
    )
    # Plus aucun tournoi d'exemple créé automatiquement : une fois purgé, il ne revient jamais.
    seed_marker = DATA_DIR / "tournament_seeded.json"
    if not seed_marker.exists():
        conn.execute("DELETE FROM tournaments WHERE tag='#TBBEAST' OR title LIKE 'EXEMPLE%'")
        seed_marker.write_text('{"seeded": true, "examples_removed": true}', encoding="utf-8")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS roles (
               nick TEXT PRIMARY KEY,
               level INTEGER NOT NULL DEFAULT 0
           )"""
    )
    conn.commit()
    return conn


def _maintenance() -> dict[str, Any]:
    if MAINTENANCE_PATH.exists():
        try:
            return json.loads(MAINTENANCE_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    return {"maintenance": False, "full": False, "message": "THE GOLDEN BEAST est en maintenance",
            "started_at": 0, "estimate_minutes": 0, "tasks": [], "updated_at": 0}


def _maintenance_payload() -> dict[str, Any]:
    """Une seule forme de réponse maintenance, avec ETA calculée à la volée."""
    state = _maintenance()
    started = float(state.get("started_at") or 0)
    estimate = float(state.get("estimate_minutes") or 0)
    state["eta_seconds"] = max(0, int(started + estimate * 60 - time.time())) if state.get("maintenance") and started else 0
    return state


def _version_manifest() -> dict[str, Any]:
    """Une seule lecture du manifeste de version, utilisée par toutes les routes."""
    try:
        return json.loads(VERSION_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"version": "2.2.21", "build": 0}


def _require_admin(conn: sqlite3.Connection, admin: str) -> str | None:
    if not _is_admin(admin):
        return "Droits administrateur requis."
    row = conn.execute("SELECT 1 FROM bans WHERE nick=?", (admin.lower(),)).fetchone()
    if row:
        return "Administrateur banni."
    return None


def create_online_app() -> Any:
    from flask import Flask, Response, jsonify, request, send_from_directory
    from ..config import settings

    app = Flask(__name__, static_folder=None)

    @app.before_request
    def admin_guard():
        path = request.path
        if not path.startswith("/api/admin/"):
            return None
        if path == "/api/admin/login":
            return None
        if path.startswith("/api/dev/requests/") and not _token_admin(request):
            return jsonify({"error": "Cet endroit est réservé aux développeurs. The Golden Beast."}), 401
        token = request.headers.get("X-Admin-Token", "")
        expires = _ADMIN_TOKENS.get(token, 0)
        if not token or expires < time.time():
            return jsonify({"error": "Cet endroit est réservé aux développeurs. The Golden Beast."}), 401
        return None

    @app.post("/api/admin/login")
    def admin_login():
        payload = request.get_json(silent=True) or {}
        if str(payload.get("password", "")) != _admin_password():
            return jsonify({"error": "Cet endroit est réservé aux développeurs. The Golden Beast."}), 401
        token = secrets.token_hex(24)
        _ADMIN_TOKENS[token] = time.time() + 24 * 3600
        _save_admin_tokens()
        return jsonify({"ok": True, "token": token, "expiresIn": 86400})

    @app.after_request
    def cors(response):
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        response.headers["Access-Control-Allow-Methods"] = "GET,POST,DELETE,OPTIONS"
        if request.path.startswith("/api/") or request.path in ("/health", "/mobile/version.json"):
            response.headers["Cache-Control"] = "no-store, max-age=0"
        return response

    @app.get("/health")
    def health():
        manifest: dict[str, Any] = {}
        try:
            manifest = json.loads(VERSION_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        db_ok = False
        try:
            conn = _db()
            conn.execute("SELECT 1").fetchone()
            conn.close()
            db_ok = True
        except Exception:
            pass
        return jsonify({
            "ok": True, "service": "community",
            "version": manifest.get("version", ""), "build": manifest.get("build"),
            "noticeId": _notice_id(), "maintenance": _maintenance()["maintenance"],
            "dbOk": db_ok,
        })

    @app.get("/api/debug/token")
    def debug_token():
        """Renvoie l'identifiant de la clé API chargée (jamais le token)."""
        import base64
        token = os.getenv("CR_API_TOKEN", "")
        try:
            payload = token.split(".")[1]
            payload += "=" * (-len(payload) % 4)
            data = json.loads(base64.urlsafe_b64decode(payload).decode("utf-8"))
            return jsonify({"jti": data.get("jti"), "cidrs": [
                x.get("cidrs") for x in data.get("limits", []) if x.get("type") == "client"
            ]})
        except Exception:
            return jsonify({"loaded": bool(token), "prefix": token[:12]})

    @app.get("/api/debug/ip")
    def debug_ip():
        """Renvoie l'IP publique de sortie (utile pour autoriser une clé API)."""
        try:
            with urllib.request.urlopen("https://api.ipify.org", timeout=8) as response:
                return jsonify({"ip": response.read().decode("utf-8").strip()})
        except Exception as error:  # pragma: no cover
            return jsonify({"error": str(error)}), 500

    @app.get("/api/amr/state")
    def amr_get_state():
        return jsonify(_amr_state())

    @app.post("/api/amr/join")
    def amr_join():
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()[:40]
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        data = _amr_state()
        if any(str(p.get("nick", "")).lower() == nick.lower() for p in data["players"]):
            return jsonify({"error": "Déjà inscrit."}), 409
        if len(data["players"]) >= 10:
            return jsonify({"error": "Tableau complet : 10 joueurs."}), 400
        data["players"].append({
            "nick": nick, "tag": str(payload.get("tag", ""))[:20], "points": 0, "crowns": 0,
        })
        if not data.get("matches"):
            data = _amr_reset([p["nick"] for p in data["players"]])
        _save_amr_state(data)
        return jsonify(data), 201

    @app.post("/api/amr/result")
    def amr_result():
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        mid = str(payload.get("matchId", ""))
        winner = str(payload.get("winner", "")).strip()[:40]
        score = str(payload.get("score", "")).strip()[:10]
        data = _amr_state()
        match = next((m for m in data["matches"] if m.get("id") == mid), None)
        if not match or winner not in (match.get("a"), match.get("b")):
            return jsonify({"error": "Combat ou joueur invalide."}), 400
        loser = match.get("b") if winner == match.get("a") else match.get("a")
        match["winner"] = winner
        match["score"] = score
        try:
            wc, lc = (int(x) for x in score.split("-")[:2])
        except (ValueError, TypeError):
            wc, lc = 0, 0
        by = {str(p.get("nick", "")).lower(): p for p in data["players"]}
        if winner.lower() in by:
            by[winner.lower()]["points"] = int(by[winner.lower()].get("points", 0)) + 3 + (1 if lc == 0 else 0)
            by[winner.lower()]["crowns"] = int(by[winner.lower()].get("crowns", 0)) + (wc - lc)
        if loser and loser.lower() in by and lc > 0:
            by[loser.lower()]["points"] = int(by[loser.lower()].get("points", 0)) + 1
            by[loser.lower()]["crowns"] = int(by[loser.lower()].get("crowns", 0)) + (lc - wc)
        nxt = match.get("next")
        if nxt:
            target = next((m for m in data["matches"] if m.get("id") == nxt[0]), None)
            if target:
                target[nxt[1]] = winner
        _save_amr_state(data)
        return jsonify(data)

    @app.post("/api/amr/admin/remove")
    def amr_admin_remove():
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        nick = str(payload.get("nick", "")).strip()
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        data = _amr_state()
        low = nick.lower()
        remaining = [p for p in data["players"] if str(p.get("nick", "")).lower() != low]
        if len(remaining) == len(data["players"]):
            return jsonify({"error": "Joueur introuvable."}), 404
        state = _amr_reset([p["nick"] for p in remaining])
        _save_amr_state(state)
        return jsonify(state)

    @app.post("/api/amr/admin/reset")
    def amr_admin_reset():
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        state = _amr_reset([])
        _save_amr_state(state)
        return jsonify(state)

    @app.post("/api/share/request")
    def share_request():
        """Un membre connecté demande l'autorisation de partager l'application."""
        nick = _member_token_nick()
        if not nick:
            return jsonify({"error": "Connectez-vous pour demander le partage."}), 401
        requests = _share_requests()
        low = nick.lower()
        pending = [r for r in requests if str(r.get("nick", "")).lower() == low and r.get("status") == "pending"]
        if pending:
            return jsonify({"ok": True, "status": "pending"})
        approved = [r for r in requests if str(r.get("nick", "")).lower() == low
                    and r.get("status") == "approved"
                    and float(r.get("approved_at", 0)) + 86400 > time.time()]
        if approved:
            return jsonify({"ok": True, "status": "approved"})
        requests.append({
            "id": int(time.time() * 1000), "nick": nick,
            "created_at": time.time(), "status": "pending", "approved_at": 0,
        })
        _save_share_requests(requests)
        return jsonify({"ok": True, "status": "pending"}), 201

    @app.get("/api/share/status")
    def share_status():
        nick = _member_token_nick()
        if not nick:
            return jsonify({"status": "none"})
        low = nick.lower()
        own = [r for r in _share_requests() if str(r.get("nick", "")).lower() == low]
        if not own:
            return jsonify({"status": "none"})
        last = own[-1]
        if last.get("status") == "approved" and float(last.get("approved_at", 0)) + 86400 > time.time():
            return jsonify({"status": "approved"})
        if last.get("status") == "approved":
            return jsonify({"status": "expired"})
        return jsonify({"status": last.get("status", "none")})

    @app.get("/api/share/requests")
    def share_requests_list():
        if not (_token_admin(request) or _role_level(str(request.args.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        return jsonify({"requests": [r for r in _share_requests() if r.get("status") == "pending"]})

    @app.get("/api/member/reset/list")
    def member_reset_list():
        if not (_token_admin(request) or _role_level(str(request.args.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        try:
            codes = json.loads(RESET_CODES_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            codes = []
        return jsonify({"requests": [c for c in codes if float(c.get("expires", 0)) > time.time()]})

    @app.post("/api/share/decide")
    def share_decide():
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        rid = payload.get("id")
        approve = bool(payload.get("approve"))
        requests = _share_requests()
        found = False
        for r in requests:
            if r.get("id") == rid and r.get("status") == "pending":
                r["status"] = "approved" if approve else "denied"
                r["approved_at"] = time.time() if approve else 0
                found = True
        if not found:
            return jsonify({"error": "Demande introuvable."}), 404
        _save_share_requests(requests)
        return jsonify({"ok": True, "status": "approved" if approve else "denied"})

    @app.post("/api/translate")
    def translate_text():
        """Traduction avec détection automatique de la langue source (règle 73)."""
        payload = request.get_json(silent=True) or {}
        text = str(payload.get("q", "")).strip()[:2000]
        target = str(payload.get("target", "fr"))[:10]
        if not text:
            return jsonify({"translated": "", "source": ""})
        if target not in {"fr", "en", "es", "ar", "de", "it", "pt"}:
            target = "fr"
        key = target + "|" + text
        if key in _TRANSLATION_CACHE:
            return jsonify(_TRANSLATION_CACHE[key])
        url = ("https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl="
               + urllib.parse.quote(target) + "&dt=t&q=" + urllib.parse.quote(text))
        try:
            with urllib.request.urlopen(url, timeout=8) as response:
                data = json.loads(response.read().decode("utf-8"))
            translated = "".join(part[0] for part in data[0] if part and part[0])
            source = str(data[2]) if len(data) > 2 and data[2] else ""
            result = {"translated": translated, "source": source}
        except Exception:
            result = {"translated": text, "source": ""}
        _TRANSLATION_CACHE[key] = result
        if len(_TRANSLATION_CACHE) > 500:
            _TRANSLATION_CACHE.clear()
        return jsonify(result)

    @app.get("/api/audit/run")
    def audit_run():
        """Audit complet à la demande : versions, synchronisation, fichiers et syntaxe."""
        checks = []
        local: dict[str, Any] = {}
        try:
            local = json.loads(VERSION_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        remote: dict[str, Any] = {}
        notice = ""
        try:
            with urllib.request.urlopen("https://the-black-beast.onrender.com/api/version", timeout=8) as response:
                remote = json.loads(response.read().decode("utf-8"))
        except Exception:
            pass
        try:
            notice = json.loads(NOTICE_ID_PATH.read_text(encoding="utf-8")).get("id", "")
        except (OSError, ValueError):
            pass

        lv, rv = str(local.get("version", "")), str(remote.get("version", ""))
        lb, rb = local.get("build"), remote.get("build")
        checks.append({"name": "Version locale / publique", "ok": bool(lv and lv == rv), "detail": lv + " / " + rv})
        checks.append({"name": "Build local / public", "ok": bool(lb and lb == rb), "detail": str(lb) + " / " + str(rb)})
        checks.append({"name": "Signal de mise à jour", "ok": bool(notice and notice.endswith("b" + str(lb))), "detail": notice})

        try:
            sw = (ROOT / "mobile" / "www" / "sw.js").read_text(encoding="utf-8")
            checks.append({"name": "Cache du service worker", "ok": ("blackbeast-v" + lv) in sw, "detail": "blackbeast-v" + lv})
        except OSError:
            checks.append({"name": "Cache du service worker", "ok": False, "detail": "fichier absent"})

        try:
            js = (ROOT / "mobile" / "www" / "js" / "app.js").read_text(encoding="utf-8")
            ok = ("checkOnFocus" in js) and ("60000" in js) and ("renderAutoDecks" in js)
            checks.append({"name": "Contrôles temps réel", "ok": ok, "detail": "poll 60 s, retour onglet, decks auto"})
        except OSError:
            checks.append({"name": "Contrôles temps réel", "ok": False, "detail": "fichier absent"})

        try:
            import py_compile
            for path in (ROOT / "src" / "online" / "online_app.py", ROOT / "scripts" / "publish_release.py"):
                py_compile.compile(str(path), doraise=True)
            checks.append({"name": "Syntaxe Python", "ok": True, "detail": "online_app.py, publish_release.py"})
        except Exception as error:
            checks.append({"name": "Syntaxe Python", "ok": False, "detail": str(error)[:120]})

        checks.append({"name": "Fichiers de réglage", "ok": (DATA_DIR / "community.db").exists() and VERSION_PATH.exists(), "detail": "base et version présentes"})
        return jsonify({"ok": all(c["ok"] for c in checks), "checks": checks, "at": time.strftime("%H:%M:%S")})

    @app.get("/api/ratings")
    def get_ratings():
        try:
            data = json.loads(RATINGS_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {"likes": 0, "dislikes": 0}
        return jsonify({
            "likes": int(data.get("likes", 0)),
            "dislikes": int(data.get("dislikes", 0)),
        })

    @app.post("/api/ratings")
    def add_rating():
        kind = str((request.get_json(silent=True) or {}).get("kind", ""))
        if kind not in {"like", "dislike"}:
            return jsonify({"error": "Avis invalide."}), 400
        try:
            data = json.loads(RATINGS_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {"likes": 0, "dislikes": 0}
        key = "likes" if kind == "like" else "dislikes"
        data[key] = int(data.get(key, 0)) + 1
        DATA_DIR.mkdir(exist_ok=True)
        RATINGS_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return jsonify({"ok": True, **data})

    @app.get("/api/version")
    def version():
        manifest = _version_manifest()
        maintenance_state = _maintenance_payload()
        manifest["maintenance"] = maintenance_state["maintenance"]
        manifest["maintenanceState"] = maintenance_state
        manifest["noticeId"] = _notice_id()
        manifest["serverUrl"] = _public_server_url()
        history = _update_history()
        version_name = str(manifest.get("version", ""))
        if version_name and (not history or history[-1].get("version") != version_name):
            history.append({
                "version": version_name,
                "date": time.strftime("%Y-%m-%d"),
                "notes": _public_notes(manifest.get("releaseNotes", [])),
            })
            _save_update_history(history)
        manifest["updateHistory"] = [
            {**h, "notes": _public_notes(h.get("notes", []))}
            for h in history if _public_notes(h.get("notes", []))
        ]
        if DEVELOPER_NOTES_PATH.exists():
            try:
                manifest["developerNotes"] = _public_dev_notes(
                    json.loads(DEVELOPER_NOTES_PATH.read_text(encoding="utf-8"))
                )
            except (OSError, ValueError):
                pass
        return jsonify(manifest)

    @app.get("/api/live/status")
    def live_status():
        """Statut en direct pour la petite page de suivi du travail (règle 53)."""
        local: dict[str, Any] = {}
        try:
            local = json.loads(VERSION_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        last_change = ""
        try:
            history = _update_history()
            if history:
                last_change = " · ".join(str(n) for n in history[-1].get("notes", [])[:3])
        except Exception:
            pass
        remote: dict[str, Any] = {}
        public_base = _public_server_base().strip().lower()
        request_base = request.host_url.rstrip("/").lower()
        on_public_host = bool(public_base and request_base == public_base) or (
            "onrender.com" in request_base
        )
        if on_public_host:
            # Sur l'hébergement public, un auto-appel HTTP peut être bloqué par
            # le réseau Render : le manifeste local IS la version publique.
            remote = dict(local)
            remote["noticeId"] = _notice_id()
        else:
            try:
                with urllib.request.urlopen(
                    public_base + "/api/version", timeout=6
                ) as response:
                    remote = json.loads(response.read().decode("utf-8"))
            except Exception:
                pass
        local_v = str(local.get("version", ""))
        remote_v = str(remote.get("version", ""))
        return jsonify({
            "localVersion": local_v,
            "localBuild": local.get("build"),
            "localNoticeId": _notice_id(),
            "remoteVersion": remote_v,
            "remoteNoticeId": str(remote.get("noticeId", "")),
            "synced": bool(local_v and remote_v and local_v == remote_v),
            "lastChange": last_change,
            "at": time.strftime("%H:%M:%S"),
        })

    @app.get("/api/maintenance")
    def get_maintenance():
        return jsonify(_maintenance_payload())

    @app.post("/api/maintenance")
    def set_maintenance():
        payload = request.get_json(silent=True) or {}
        conn = _db()
        error = _require_admin(conn, str(payload.get("admin", "")))
        conn.close()
        if error and not _token_admin(request):
            return jsonify({"error": error}), 403
        old = _maintenance()
        enabled = bool(payload.get("maintenance", old.get("maintenance", False)))
        started = float(old.get("started_at") or 0) if enabled else 0
        if enabled and not started:
            started = time.time()
        tasks = list(old.get("tasks", [])) if enabled else []
        estimate = float(old.get("estimate_minutes") or 0) if enabled else 0
        task = str(payload.get("task", "")).strip()[:120]
        minutes = float(payload.get("minutes", 0) or 0)
        if enabled and task:
            tasks.append({"label": task, "minutes": minutes, "at": time.strftime("%H:%M")})
            estimate = sum(float(t.get("minutes", 0)) for t in tasks)
        if "estimate" in payload:
            estimate = float(payload.get("estimate") or 0)
        updates = {
            "maintenance": enabled,
            "full": bool(payload["full"]) if "full" in payload else bool(old.get("full", False)),
            "message": str(payload["message"])[:200] if "message" in payload and str(payload["message"]).strip()
                       else str(old.get("message") or _admin_settings().get(
                           "maintenanceMessage", DEFAULT_ADMIN_SETTINGS["maintenanceMessage"])),
            "started_at": started,
            "estimate_minutes": round(estimate, 1),
            "tasks": tasks[-20:],
            "updated_at": time.time(),
        }
        if not enabled:
            updates["full"] = False
        _merge_json(MAINTENANCE_PATH, updates)
        return jsonify(_maintenance_payload())

    # --------------- déverrouillage par code puis accès automatique par appareil
    @app.post("/api/dev/unlock")
    def dev_unlock():
        payload = request.get_json(silent=True) or {}
        if str(payload.get("code", "")) != _dev_code():
            return jsonify({"error": "Code développeur incorrect."}), 401
        token = secrets.token_hex(24)
        _ADMIN_TOKENS[token] = time.time() + 24 * 3600
        _save_admin_tokens()
        device_id = secrets.token_hex(16)
        devices = _dev_devices()
        devices[device_id] = time.time() + 365 * 24 * 3600
        _save_dev_devices(devices)
        return jsonify({"ok": True, "token": token, "deviceId": device_id, "expiresIn": 86400})

    @app.post("/api/dev/auto")
    def dev_auto():
        """Ouverture silencieuse : uniquement pour un appareil déjà enregistré."""
        device_id = str((request.get_json(silent=True) or {}).get("deviceId", ""))
        devices = _dev_devices()
        if not device_id or device_id not in devices or devices[device_id] < time.time():
            return jsonify({"error": "Accès non autorisé."}), 401
        token = secrets.token_hex(24)
        _ADMIN_TOKENS[token] = time.time() + 24 * 3600
        _save_admin_tokens()
        return jsonify({"ok": True, "token": token, "expiresIn": 86400})

    # ------------- autorisations accordées par le développeur aux chefs
    @app.get("/api/dev/permissions")
    def get_dev_permissions():
        if not _token_admin(request):
            return jsonify({"error": "Réservé au développeur."}), 401
        return jsonify(_chef_perms())

    @app.post("/api/dev/permissions")
    def set_dev_permission():
        if not _token_admin(request):
            return jsonify({"error": "Réservé au développeur."}), 401
        payload = request.get_json(silent=True) or {}
        target = str(payload.get("target", "")).strip().lower()
        scope = str(payload.get("scope", "")).strip()
        if scope not in CHEF_SCOPES:
            return jsonify({"error": "Autorisation inconnue."}), 400
        level = _role_level(target)
        if level < 1 or level > 4:
            return jsonify({"error": "Seuls les chefs (niveaux 1 à 4) peuvent recevoir une autorisation."}), 403
        data = _chef_perms()
        entry = dict(data.get(target, {}))
        entry[scope] = bool(payload.get("allowed", False))
        data[target] = entry
        _save_chef_perms(data)
        return jsonify({"ok": True, "target": target, "scope": scope, "allowed": entry[scope]})

    # ------------------------------------- accès développeur sur autorisation
    @app.post("/api/dev/request")
    def request_dev_access():
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()[:40]
        reason = str(payload.get("reason", "")).strip()[:200]
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        role, _ = _dev_role(nick)
        if role != "none":
            return jsonify({"error": "Vous avez déjà un accès, ou il est réservé au développeur."}), 400
        data = _dev_access()
        data["requests"] = [r for r in data["requests"] if str(r.get("nick", "")).lower() != nick.lower()]
        data["requests"].append({
            "id": int(time.time() * 1000), "nick": nick, "reason": reason,
            "scopes": ["chat", "clan"], "at": time.strftime("%H:%M"),
        })
        _save_dev_access(data)
        return jsonify({"ok": True, "message": "Demande envoyée au développeur."})

    @app.post("/api/dev/requests/<int:rid>/approve")
    def approve_dev_request(rid: int):
        payload = request.get_json(silent=True) or {}
        admin = str(payload.get("admin", "")).strip()
        if not _is_admin(admin):
            return jsonify({"error": "Réservé au développeur."}), 403
        data = _dev_access()
        target = next((r for r in data["requests"] if int(r.get("id", 0)) == rid), None)
        if not target:
            return jsonify({"error": "Demande introuvable."}), 404
        scopes = [s for s in (payload.get("scopes") or target.get("scopes") or []) if s in ("chat", "clan")]
        data["guests"][str(target["nick"]).lower()] = {
            "scopes": scopes or ["chat"], "granted_by": admin, "at": time.strftime("%Y-%m-%d %H:%M")
        }
        data["requests"] = [r for r in data["requests"] if int(r.get("id", 0)) != rid]
        _save_dev_access(data)
        return jsonify({"ok": True, "nick": target["nick"], "scopes": scopes})

    @app.post("/api/dev/requests/<int:rid>/reject")
    def reject_dev_request(rid: int):
        admin = str(request.get_json(silent=True) or {}).get("admin", "")
        if not _is_admin(admin):
            return jsonify({"error": "Réservé au développeur."}), 403
        data = _dev_access()
        data["requests"] = [r for r in data["requests"] if int(r.get("id", 0)) != rid]
        _save_dev_access(data)
        return jsonify({"ok": True})

    @app.post("/api/dev/clan-message")
    def set_clan_message():
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()
        role, scopes = _dev_role(nick)
        if role == "none" or (role == "guest" and "clan" not in scopes):
            return jsonify({"error": "Accès non autorisé pour ce message."}), 403
        text = str(payload.get("text", "")).strip()[:500]
        if not text:
            return jsonify({"error": "Message vide."}), 400
        DATA_DIR.mkdir(exist_ok=True)
        (DATA_DIR / "clan_message.json").write_text(
            json.dumps({"text": text, "by": nick, "at": time.time()}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        conn = _db()
        conn.execute(
            "INSERT INTO messages(nick,type,text,channel,created_at) VALUES(?,?,?,?,?)",
            ("The Golden Beast", "system", text, "général", time.time()),
        )
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

    # ------------------------------------------- commandes totales (admin/dev)
    @app.post("/api/online/admin/delete")
    def master_delete_message():
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        try:
            mid = int(payload.get("id", 0))
        except (ValueError, TypeError):
            return jsonify({"error": "Identifiant invalide."}), 400
        conn = _db()
        attached = conn.execute("SELECT file FROM messages WHERE id=?", (mid,)).fetchone()
        cur = conn.execute("DELETE FROM messages WHERE id=?", (mid,))
        if cur.rowcount:
            if attached and attached["file"]:
                try:
                    (UPLOAD_DIR / Path(str(attached["file"])).name).unlink(missing_ok=True)
                except OSError:
                    pass
            conn.execute(
                "INSERT INTO message_events(kind,message_id,at) VALUES('delete',?,?)",
                (mid, time.time())
            )
        conn.commit()
        conn.close()
        if not cur.rowcount:
            return jsonify({"error": "Message introuvable."}), 404
        return jsonify({"ok": True, "deleted": cur.rowcount})

    @app.post("/api/online/admin/delete-all")
    def admin_delete_all_messages():
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        if not bool(payload.get("confirm")):
            return jsonify({"error": "Confirmation requise."}), 400
        conn = _db()
        files = [r[0] for r in conn.execute(
            "SELECT file FROM messages WHERE file<>''"
        ).fetchall()]
        count = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        conn.execute("DELETE FROM messages")
        for fname in files:
            try:
                (UPLOAD_DIR / Path(str(fname)).name).unlink(missing_ok=True)
            except OSError:
                pass
        conn.execute("INSERT INTO message_events(kind,message_id,at) VALUES('purge',0,?)", (time.time(),))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "deleted": count})

    @app.post("/api/online/admin/archive-all")
    def admin_archive_all_messages():
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        conn = _db()
        cur = conn.execute("UPDATE messages SET is_archived=1 WHERE is_archived=0")
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "archived": cur.rowcount})

    # ------------------------------------------- développement (admin uniquement)
    @app.post("/api/notifications/clear")
    def clear_notifications():
        admin = str(request.get_json(silent=True) or {}).get("admin", "")
        if _role_level(admin) < 5 and not _token_admin(request):
            return jsonify({"error": "Réservé au développeur."}), 403
        _save_update_history([])
        _bump_notice_id()
        return jsonify({"ok": True})

    @app.post("/api/developer/notes")
    def save_developer_notes():
        payload = request.get_json(silent=True) or {}
        if _role_level(str(payload.get("admin", ""))) < 5 and not _token_admin(request):
            return jsonify({"error": "Réservé au développeur."}), 403
        DATA_DIR.mkdir(exist_ok=True)
        DEVELOPER_NOTES_PATH.write_text(json.dumps({
            "title": str(payload.get("title", ""))[:80],
            "notes": [str(n).strip()[:300] for n in (payload.get("notes") or []) if str(n).strip()][:40],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        _bump_notice_id()
        return jsonify({"ok": True})

    @app.delete("/api/developer/notes")
    def delete_developer_notes():
        admin = str(request.args.get("admin", ""))
        if _role_level(admin) < 5 and not _token_admin(request):
            return jsonify({"error": "Réservé au développeur."}), 403
        DEVELOPER_NOTES_PATH.unlink(missing_ok=True)
        _bump_notice_id()
        return jsonify({"ok": True})

    # ------------------------------------------------------ proxy Clash API
    @app.get("/api/cr/<path:api_path>")
    def clash_proxy(api_path: str):
        try:
            import requests

            token = settings.api_token
            if not token:
                return jsonify({"error": "Token API non configuré sur le serveur."}), 500
            from urllib.parse import quote

            # Flask a déjà décodé %23 en '#' : on ré-encode pour ne pas en faire un fragment d'URL.
            url = f"{settings.base_url}/{quote(api_path, safe='/')}"
            response = None
            for _attempt in range(3):
                response = requests.get(
                    url, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
                    timeout=30,
                )
                if response.status_code == 200 and response.text.strip():
                    break
            if response is None:
                return jsonify({"error": "Aucune réponse de l'API."}), 502
            try:
                payload = response.json()
            except ValueError:
                return jsonify({"error": "Réponse non-JSON de l'API (code " + str(response.status_code) + ").",
                                "raw": response.text[:200]}), 502
            return jsonify(payload), response.status_code
        except Exception as exc:
            return jsonify({"error": str(exc)}), 502

    # ----------------------------------------------------------- présence
    # ------------------------------------------------------- comptes membres
    @app.post("/api/member/register")
    def member_register():
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()[:40]
        password = str(payload.get("password", ""))
        generated = False
        if not nick:
            nick = "Membre-" + secrets.token_hex(2).upper()
            generated = True
        if len(nick) < 2:
            return jsonify({"error": "Pseudo trop court (2 caractères minimum)."}), 400
        if not password:
            password = secrets.token_urlsafe(9)
            generated = True
        if len(password) < 6:
            return jsonify({"error": "Mot de passe trop court (6 caractères minimum)."}), 400
        conn = _db()
        email = _norm_email(payload.get("email", ""))
        if email and not _email_ok(email):
            conn.close()
            return jsonify({"error": "Adresse email invalide."}), 400
        if conn.execute("SELECT 1 FROM bans WHERE nick=?", (nick.lower(),)).fetchone():
            conn.close()
            return jsonify({"error": "Ce pseudo est banni du serveur."}), 403
        if conn.execute("SELECT 1 FROM member_accounts WHERE nick=?", (nick,)).fetchone():
            conn.close()
            return jsonify({"error": "Ce pseudo existe déjà. Connectez-vous."}), 409
        if email:
            taken = conn.execute(
                "SELECT nick FROM member_identities WHERE subject=? AND verified=1 "
                "AND provider IN ('email','google') AND nick<>? LIMIT 1", (email, nick)
            ).fetchone()
            if taken:
                conn.close()
                return jsonify({"error": "Cette adresse email est déjà associée à un compte."}), 409
        salt = secrets.token_hex(16)
        token = secrets.token_urlsafe(32)
        now = time.time()
        # Production : aucun compte démo/fictif créé par l'inscription publique.
        demo = 0
        conn.execute(
            "INSERT INTO member_accounts(nick,salt,pw_hash,created_at,last_login,email,email_verified,is_demo) "
            "VALUES(?,?,?,?,?,?,0,?)",
            (nick, salt, _password_hash(password, salt), now, now, email, demo),
        )
        if email:
            conn.execute(
                "INSERT OR REPLACE INTO member_identities(provider,subject,nick,email,verified,created_at) "
                "VALUES('email',?,?,?,0,?)", (email, nick, email, now)
            )
        conn.execute(
            "INSERT INTO member_sessions(token,nick,created_at,expires_at) VALUES(?,?,?,?)",
            (token, nick, now, now + _MEMBER_SESSION_DAYS * 86400),
        )
        conn.commit()
        conn.close()
        result = {"ok": True, "nick": nick, "token": token, "level": _role_level(nick), "demo": bool(demo)}
        if generated:
            result["generatedPassword"] = password
        if email:
            raw_verify, _ = _auth_link_and_mail(nick, email, "verify")
            if _token_admin(request):
                result["devToken"] = raw_verify
        return jsonify(result), 201

    @app.post("/api/member/login")
    def member_login():
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()[:40]
        password = str(payload.get("password", ""))
        conn = _db()
        row = conn.execute("SELECT nick,salt,pw_hash FROM member_accounts WHERE nick=?", (nick,)).fetchone()
        if not row or _password_hash(password, row["salt"]) != row["pw_hash"]:
            conn.close()
            return jsonify({"error": "Pseudo ou mot de passe incorrect."}), 401
        official = str(row["nick"])
        if conn.execute("SELECT 1 FROM bans WHERE nick=?", (official.lower(),)).fetchone():
            conn.close()
            return jsonify({"error": "Ce pseudo est banni du serveur."}), 403
        token = secrets.token_urlsafe(32)
        now = time.time()
        conn.execute(
            "INSERT INTO member_sessions(token,nick,created_at,expires_at) VALUES(?,?,?,?)",
            (token, official, now, now + _MEMBER_SESSION_DAYS * 86400),
        )
        conn.execute("UPDATE member_accounts SET last_login=? WHERE nick=?", (now, official))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "nick": official, "token": token, "level": _role_level(official)})

    # -------------------------------------------------- authentification email (magic link)
    @app.get("/api/auth/config")
    def auth_config():
        """Methods disponibles : le front n'affiche que ce qui est réellement actif."""
        methods = ["password"]
        if _smtp_ready():
            methods.append("email")
        if _google_ready():
            methods.append("google")
        return jsonify({"ok": True, "methods": methods,
                        "email": _smtp_ready(), "google": _google_ready()})

    @app.post("/api/auth/email/request")
    def auth_email_request():
        """Envoie un lien à usage unique dans la boîte mail du membre."""
        payload = request.get_json(silent=True) or {}
        email = _norm_email(payload.get("email", ""))
        purpose = str(payload.get("purpose", "login"))
        if purpose not in ("login", "reset", "verify"):
            return jsonify({"error": "Objet de demande invalide."}), 400
        if not _email_ok(email):
            return jsonify({"error": "Adresse email invalide."}), 400
        device_id = str(payload.get("deviceId", "")).strip()[:80]
        tokens = _load_json_list(AUTH_TOKENS_PATH)
        if any(str(t.get("email", "")).lower() == email and t.get("purpose") == purpose
               and float(t.get("created", 0)) > time.time() - 60 for t in tokens):
            return jsonify({"error": "Un lien a déjà été envoyé. Réessayez dans une minute."}), 429

        conn = _db()
        ident = conn.execute(
            "SELECT nick FROM member_identities WHERE subject=? "
            "AND provider IN ('email','google') AND (verified=1 OR ?='verify') LIMIT 1",
            (email, purpose)
        ).fetchone()
        nick = str(ident["nick"]) if ident else ""
        if not nick:
            row = conn.execute(
                "SELECT nick FROM member_accounts WHERE lower(email)=? "
                "AND (email_verified=1 OR ?='verify') LIMIT 1", (email, purpose)
            ).fetchone()
            nick = str(row["nick"]) if row else ""
        banned = bool(nick and conn.execute(
            "SELECT 1 FROM bans WHERE nick=?", (nick.lower(),)
        ).fetchone())
        conn.close()
        if banned:
            return jsonify({"error": "Ce compte est banni du serveur."}), 403

        # Réponse identique pour une adresse inconnue : aucune fuite d'information.
        if not nick:
            return jsonify({"ok": True, "sent": False,
                            "message": "Si cette adresse est associée à un compte, un lien a été envoyé."})

        raw, sent = _auth_link_and_mail(nick, email, purpose, device_id)
        # Sans SMTP, le lien brut n'est visible que du développeur authentifié.
        return jsonify({"ok": True, "sent": sent,
                        "devToken": raw if (not sent and _token_admin(request)) else None})

    @app.post("/api/auth/email/verify")
    def auth_email_verify():
        payload = request.get_json(silent=True) or {}
        raw = str(payload.get("token", "")).strip()
        purpose = str(payload.get("purpose", "login"))
        if purpose not in ("login", "reset", "verify"):
            return jsonify({"error": "Objet invalide."}), 400
        record = _auth_consume(raw, purpose)
        if not record:
            return jsonify({"error": "Lien invalide, expiré ou déjà utilisé."}), 400
        device_id = str(payload.get("deviceId", "")).strip()[:80]
        if record.get("deviceId") and device_id and record["deviceId"] != device_id:
            return jsonify({"error": "Ce lien appartient à un autre appareil."}), 403
        nick = str(record["nick"])
        conn = _db()
        if conn.execute("SELECT 1 FROM bans WHERE nick=?", (nick.lower(),)).fetchone():
            conn.close()
            return jsonify({"error": "Ce compte est banni du serveur."}), 403
        if purpose == "verify":
            conn.execute("UPDATE member_accounts SET email_verified=1 WHERE nick=?", (nick,))
            conn.execute(
                "UPDATE member_identities SET verified=1 WHERE nick=? AND subject=? "
                "AND provider IN ('email','google')", (nick, str(record["email"]))
            )
            conn.commit()
            conn.close()
            _auth_audit("email_verified", nick)
            return jsonify({"ok": True, "verified": True, "nick": nick})
        if purpose == "login":
            token = secrets.token_urlsafe(32)
            now = time.time()
            conn.execute(
                "INSERT INTO member_sessions(token,nick,created_at,expires_at) VALUES(?,?,?,?)",
                (token, nick, now, now + _MEMBER_SESSION_DAYS * 86400)
            )
            conn.execute("UPDATE member_accounts SET last_login=? WHERE nick=?", (now, nick))
            conn.execute("UPDATE member_identities SET last_login=? WHERE nick=?", (now, nick))
            conn.commit()
            conn.close()
            _auth_audit("email_login", nick)
            return jsonify({"ok": True, "nick": nick, "token": token, "level": _role_level(nick)})
        ticket = _auth_issue(nick, str(record["email"]), "reset_ticket")
        conn.close()
        _auth_audit("email_reset_link_ok", nick)
        return jsonify({"ok": True, "nick": nick, "purpose": "reset", "resetTicket": ticket})

    @app.post("/api/auth/email/reset")
    def auth_email_reset():
        payload = request.get_json(silent=True) or {}
        ticket = str(payload.get("ticket", "")).strip()
        password = str(payload.get("password", ""))
        if len(password) < 6:
            return jsonify({"error": "Mot de passe trop court (6 caractères minimum)."}), 400
        record = _auth_consume(ticket, "reset_ticket")
        if not record:
            return jsonify({"error": "Lien de réinitialisation invalide ou expiré."}), 400
        nick = str(record["nick"])
        conn = _db()
        salt = secrets.token_hex(16)
        conn.execute("UPDATE member_accounts SET salt=?,pw_hash=? WHERE nick=?",
                     (salt, _password_hash(password, salt), nick))
        conn.execute("DELETE FROM member_sessions WHERE nick=?", (nick,))
        conn.commit()
        conn.close()
        _auth_audit("email_password_changed", nick)
        return jsonify({"ok": True, "nick": nick})

    # ------------------------------------------- Google OAuth / OIDC (prêt à l'emploi)
    @app.get("/api/auth/google/url")
    def auth_google_url():
        if not _google_ready():
            return jsonify({"error": "Connexion Google non configurée sur ce serveur."}), 503
        state = secrets.token_urlsafe(24)
        verifier = secrets.token_urlsafe(48)
        challenge = base64.urlsafe_b64encode(
            hashlib.sha256(verifier.encode()).digest()
        ).rstrip(b"=").decode()
        tokens = _load_json_list(AUTH_TOKENS_PATH)
        tokens.append({"hash": _auth_token_hash(state), "purpose": "google_state",
                       "verifier": verifier, "created": time.time(),
                       "expires": time.time() + 600, "used": False})
        _save_json_list(AUTH_TOKENS_PATH, tokens)
        params = {
            "client_id": os.getenv("GOOGLE_CLIENT_ID", ""),
            "redirect_uri": _public_server_base() + "/api/auth/google/callback",
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "prompt": "select_account",
        }
        return jsonify({"ok": True, "url": "https://accounts.google.com/o/oauth2/v2/auth?"
                        + urllib.parse.urlencode(params)})

    @app.get("/api/auth/google/callback")
    def auth_google_callback():
        error_url = "/mobile/?auth_error=google"
        code = str(request.args.get("code", ""))
        state = str(request.args.get("state", ""))
        if not code or not state or not _google_ready():
            return redirect(error_url)
        tokens = _load_json_list(AUTH_TOKENS_PATH)
        record = next((t for t in tokens if t.get("purpose") == "google_state"
                       and t.get("hash") == _auth_token_hash(state)
                       and not t.get("used") and float(t.get("expires", 0)) > time.time()), None)
        if not record:
            return redirect(error_url)
        record["used"] = True
        _save_json_list(AUTH_TOKENS_PATH, tokens)
        redirect_uri = _public_server_base() + "/api/auth/google/callback"
        body = urllib.parse.urlencode({
            "code": code, "client_id": os.getenv("GOOGLE_CLIENT_ID", ""),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET", ""),
            "redirect_uri": redirect_uri, "grant_type": "authorization_code",
            "code_verifier": record.get("verifier", ""),
        }).encode()
        try:
            req = urllib.request.Request(
                "https://oauth2.googleapis.com/token", data=body,
                headers={"Content-Type": "application/x-www-form-urlencoded"})
            with urllib.request.urlopen(req, timeout=12) as response:
                token_data = json.loads(response.read().decode())
            id_token = str(token_data.get("id_token", ""))
            if not id_token:
                return redirect(error_url)
            info_url = "https://oauth2.googleapis.com/tokeninfo?id_token=" + urllib.parse.quote(id_token)
            with urllib.request.urlopen(info_url, timeout=12) as response:
                claims = json.loads(response.read().decode())
            if (str(claims.get("aud")) != os.getenv("GOOGLE_CLIENT_ID", "")
                    or str(claims.get("iss")) not in ("accounts.google.com", "https://accounts.google.com")
                    or float(claims.get("exp", 0)) <= time.time()
                    or str(claims.get("email_verified")).lower() != "true"):
                return redirect(error_url)
        except Exception:
            return redirect(error_url)

        sub = str(claims.get("sub", ""))[:120]
        email = _norm_email(claims.get("email", ""))
        if not sub or not _email_ok(email):
            return redirect(error_url)
        conn = _db()
        if conn.execute("SELECT 1 FROM bans WHERE nick IN "
                        "(SELECT nick FROM member_identities WHERE provider='google' AND subject=?)",
                        (sub,)).fetchone():
            conn.close()
            return redirect(error_url)
        ident = conn.execute("SELECT nick FROM member_identities WHERE provider='google' AND subject=?",
                             (sub,)).fetchone()
        nick = str(ident["nick"]) if ident else ""
        now = time.time()
        if not nick:
            row = conn.execute("SELECT nick FROM member_accounts WHERE lower(email)=? LIMIT 1",
                               (email,)).fetchone()
            if row:
                nick = str(row["nick"])
                conn.execute("UPDATE member_accounts SET email_verified=1,email=? WHERE nick=?", (email, nick))
            else:
                base = re.sub(r"[^a-z0-9_]", "", email.split("@")[0].lower())[:20] or "membre"
                nick = base
                suffix = 1
                while conn.execute("SELECT 1 FROM member_accounts WHERE nick=?", (nick,)).fetchone():
                    suffix += 1
                    nick = f"{base}{suffix}"
                salt = secrets.token_hex(16)
                conn.execute(
                    "INSERT INTO member_accounts(nick,salt,pw_hash,created_at,last_login,email,email_verified) "
                    "VALUES(?,?,?,?,?,?,1)",
                    (nick, salt, _password_hash(secrets.token_urlsafe(24), salt), now, now, email)
                )
            conn.execute(
                "INSERT OR REPLACE INTO member_identities(provider,subject,nick,email,verified,created_at,last_login) "
                "VALUES('google',?,?,?,1,?,?)", (sub, nick, email, now, now)
            )
        token = secrets.token_urlsafe(32)
        conn.execute("INSERT INTO member_sessions(token,nick,created_at,expires_at) VALUES(?,?,?,?)",
                     (token, nick, now, now + _MEMBER_SESSION_DAYS * 86400))
        conn.execute("UPDATE member_accounts SET last_login=? WHERE nick=?", (now, nick))
        conn.execute("UPDATE member_identities SET last_login=? WHERE nick=?", (now, nick))
        conn.commit()
        conn.close()
        ticket = _auth_issue(nick, email, "google_ticket",
                             extra={"sessionToken": token, "level": _role_level(nick)})
        _auth_audit("google_login", nick)
        return redirect("/mobile/?google_ticket=" + urllib.parse.quote(ticket))

    @app.post("/api/auth/google/finish")
    def auth_google_finish():
        ticket = str((request.get_json(silent=True) or {}).get("ticket", "")).strip()
        record = _auth_consume(ticket, "google_ticket")
        if not record or not record.get("sessionToken"):
            return jsonify({"error": "Connexion Google invalide ou expirée."}), 400
        return jsonify({"ok": True, "nick": record["nick"],
                        "token": record["sessionToken"], "level": record.get("level", 0)})

    @app.post("/api/member/forgot")
    def member_forgot():
        """Code à 6 chiffres pour réinitialiser soi-même son mot de passe."""
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()[:40]
        conn = _db()
        row = conn.execute("SELECT nick,email FROM member_accounts WHERE nick=?", (nick,)).fetchone()
        conn.close()
        if not row:
            return jsonify({"error": "Compte introuvable."}), 404
        device_id = str(payload.get("deviceId", "")).strip()[:80]
        if not device_id:
            return jsonify({"error": "Appareil non identifié."}), 400
        try:
            codes = json.loads(RESET_CODES_PATH.read_text(encoding="utf-8"))
            if not isinstance(codes, list):
                codes = []
        except (OSError, ValueError):
            codes = []
        recent = [c for c in codes if str(c.get("nick", "")).lower() == nick.lower()
                  and float(c.get("created", 0)) > time.time() - 60]
        if recent:
            return jsonify({"error": "Un code a déjà été envoyé. Réessayez dans une minute."}), 429
        code = "%06d" % secrets.randbelow(1000000)
        codes = [c for c in codes if str(c.get("nick", "")).lower() != nick.lower()]
        ip = str(request.remote_addr or "")
        codes.append({
            "id": int(time.time() * 1000),
            "nick": row["nick"], "email": row["email"], "code": code,
            "deviceId": device_id, "ip": ip, "attempts": 0,
            "status": "pending", "approved_by": "", "approved_at": 0,
            "created": time.time(), "expires": time.time() + 600,
        })
        DATA_DIR.mkdir(exist_ok=True)
        RESET_CODES_PATH.write_text(json.dumps(codes, ensure_ascii=False, indent=2), encoding="utf-8")
        sent = _send_reset_email(row["email"] or str(payload.get("email", "")), code)
        # Le code n'est jamais utilisable avant l'accord explicite du développeur.
        return jsonify({"ok": True, "sent": sent, "status": "pending"})

    @app.get("/api/member/reset-requests")
    def member_reset_requests():
        if not (_token_admin(request) or _role_level(str(request.args.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        try:
            codes = json.loads(RESET_CODES_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            codes = []
        return jsonify({"requests": [c for c in codes if float(c.get("expires", 0)) > time.time()]})

    @app.post("/api/member/reset-decide")
    def member_reset_decide():
        """Le développeur approuve ou refuse une demande, depuis un accès authentifié."""
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        rid = payload.get("id")
        approve = bool(payload.get("approve"))
        try:
            codes = json.loads(RESET_CODES_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            codes = []
        found = False
        for c in codes:
            if c.get("id") == rid and c.get("status") == "pending":
                c["status"] = "approved" if approve else "denied"
                c["approved_by"] = str(payload.get("admin", ""))[:40]
                c["approved_at"] = time.time()
                found = True
        if not found:
            return jsonify({"error": "Demande introuvable."}), 404
        DATA_DIR.mkdir(exist_ok=True)
        RESET_CODES_PATH.write_text(json.dumps(codes, ensure_ascii=False, indent=2), encoding="utf-8")
        return jsonify({"ok": True, "status": "approved" if approve else "denied"})

    @app.post("/api/member/reset-confirm")
    def member_reset_confirm():
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()[:40]
        code = str(payload.get("code", "")).strip()
        password = str(payload.get("password", ""))
        device_id = str(payload.get("deviceId", "")).strip()[:80]
        if len(password) < 6:
            return jsonify({"error": "Mot de passe trop court."}), 400
        try:
            codes = json.loads(RESET_CODES_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            codes = []
        valid = next((c for c in codes if str(c.get("nick", "")).lower() == nick.lower()
                      and str(c.get("code", "")) == code and float(c.get("expires", 0)) > time.time()), None)
        if not valid:
            return jsonify({"error": "Code invalide ou expiré."}), 400
        if valid.get("status") == "denied":
            return jsonify({"error": "Demande refusée par le développeur."}), 403
        if valid.get("status") != "approved":
            return jsonify({"error": "En attente de l'accord du développeur."}), 403
        if valid.get("deviceId") and valid.get("deviceId") != device_id:
            return jsonify({"error": "Ce code appartient à un autre appareil."}), 403
        valid["attempts"] = int(valid.get("attempts", 0)) + 1
        if valid["attempts"] > 3:
            codes = [c for c in codes if c is not valid]
            RESET_CODES_PATH.write_text(json.dumps(codes, indent=2), encoding="utf-8")
            return jsonify({"error": "Trop de tentatives. Demandez un nouveau code."}), 429
        conn = _db()
        salt = secrets.token_hex(16)
        conn.execute("UPDATE member_accounts SET salt=?,pw_hash=? WHERE nick=?",
                     (salt, _password_hash(password, salt), nick))
        conn.execute("DELETE FROM member_sessions WHERE nick=?", (nick,))
        conn.commit()
        conn.close()
        RESET_CODES_PATH.write_text(json.dumps([c for c in codes if c is not valid], indent=2), encoding="utf-8")
        return jsonify({"ok": True})

    @app.post("/api/member/reset")
    def member_reset():
        """Réinitialisation du mot de passe d'un membre, développeur uniquement."""
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        nick = str(payload.get("nick", "")).strip()[:40]
        password = str(payload.get("password", ""))
        if len(nick) < 2 or len(password) < 6:
            return jsonify({"error": "Pseudo ou mot de passe invalide."}), 400
        conn = _db()
        salt = secrets.token_hex(16)
        if conn.execute("SELECT 1 FROM member_accounts WHERE nick=?", (nick,)).fetchone():
            conn.execute(
                "UPDATE member_accounts SET salt=?,pw_hash=?,last_login=? WHERE nick=?",
                (salt, _password_hash(password, salt), time.time(), nick),
            )
        else:
            conn.execute(
                "INSERT INTO member_accounts(nick,salt,pw_hash,created_at,last_login) VALUES(?,?,?,?,?)",
                (nick, salt, _password_hash(password, salt), time.time(), time.time()),
            )
        conn.execute("DELETE FROM member_sessions WHERE nick=?", (nick,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "nick": nick})

    @app.post("/api/member/logout")
    def member_logout():
        token = str(request.headers.get("X-Member-Token", "")).strip()
        if token:
            conn = _db()
            row = conn.execute("SELECT nick FROM member_sessions WHERE token=?", (token,)).fetchone()
            conn.execute("DELETE FROM member_sessions WHERE token=?", (token,))
            if row:
                conn.execute("DELETE FROM presence WHERE lower(nick)=lower(?)", (row["nick"],))
            conn.commit()
            conn.close()
        return jsonify({"ok": True})

    @app.get("/api/member/me")
    def member_me():
        nick = _member_token_nick()
        if not nick:
            return jsonify({"error": "Session invalide ou expirée."}), 401
        conn = _db()
        row = conn.execute("SELECT is_demo FROM member_accounts WHERE lower(nick)=lower(?)", (nick,)).fetchone()
        conn.close()
        return jsonify({"ok": True, "nick": nick, "level": _role_level(nick),
                        "demo": bool(row and row["is_demo"])})

    @app.post("/api/member/demo")
    def member_demo():
        """Marque/unmarque un compte comme démo/test (développeur uniquement)."""
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        nick = str(payload.get("nick", "")).strip()[:40]
        demo = 1 if bool(payload.get("demo")) else 0
        conn = _db()
        cur = conn.execute(
            "UPDATE member_accounts SET is_demo=? WHERE lower(nick)=lower(?)", (demo, nick)
        )
        conn.commit()
        conn.close()
        if not cur.rowcount:
            return jsonify({"error": "Compte introuvable."}), 404
        return jsonify({"ok": True, "nick": nick, "demo": bool(demo)})

    @app.post("/api/member/demo/purge")
    def member_demo_purge():
        """Supprime tous les comptes démo/test : la production n'utilise que des comptes officiels."""
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        conn = _db()
        nicks = [r["nick"] for r in conn.execute(
            "SELECT nick FROM member_accounts WHERE COALESCE(is_demo,0)=1"
        ).fetchall()]
        for n in nicks:
            conn.execute("DELETE FROM member_sessions WHERE lower(nick)=lower(?)", (n,))
            conn.execute("DELETE FROM member_identities WHERE lower(nick)=lower(?)", (n,))
            conn.execute("DELETE FROM presence WHERE lower(nick)=lower(?)", (n,))
        conn.execute("DELETE FROM member_accounts WHERE COALESCE(is_demo,0)=1")
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "removed": len(nicks), "nicks": nicks})

    @app.post("/api/member/sessions/reset")
    def member_sessions_reset():
        """Antidote développeur : sessions et présences résiduelles repartent de zéro."""
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        conn = _db()
        sessions = conn.execute("DELETE FROM member_sessions").rowcount
        presence = conn.execute("DELETE FROM presence").rowcount
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "message": "Sessions et présences réinitialisées.",
                        "sessions": sessions, "presence": presence})

    @app.post("/api/member/approve")
    def member_approve():
        """Marque un compte comme accepté par l'administrateur/développeur."""
        payload = request.get_json(silent=True) or {}
        actor = str(payload.get("admin", "") or _member_token_nick()).strip()
        if not (_token_admin(request) or _role_level(actor) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        nick = _official_nick(_db(), str(payload.get("nick", "")).strip()[:40])
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        if _is_self_target(actor, nick):
            return jsonify({"error": "Vous ne pouvez pas vous approuver vous-même."}), 403
        conn = _db()
        cur = conn.execute("UPDATE member_accounts SET is_approved=1 WHERE lower(nick)=lower(?)", (nick,))
        conn.commit()
        conn.close()
        if not cur.rowcount:
            return jsonify({"error": "Compte introuvable."}), 404
        return jsonify({"ok": True, "approved": True, "nick": nick})

    @app.post("/api/member/kick")
    def member_kick():
        """Fait sortir un membre : présence et sessions supprimées, compte conservé."""
        payload = request.get_json(silent=True) or {}
        actor = str(payload.get("admin", "") or _member_token_nick()).strip()
        if not (_token_admin(request) or _role_level(actor) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        nick = str(payload.get("nick", "")).strip()[:40]
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        if _is_self_target(actor, nick):
            return jsonify({"error": "Vous ne pouvez pas expulser votre propre session."}), 403
        conn = _db()
        conn.execute("DELETE FROM member_sessions WHERE lower(nick)=lower(?)", (nick,))
        cur = conn.execute("DELETE FROM presence WHERE lower(nick)=lower(?)", (nick,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "kicked": nick, "presenceRemoved": bool(cur.rowcount)})

    @app.post("/api/member/delete")
    def member_delete():
        """Supprime définitivement un membre, ses sessions et ses messages (antidote : confirmation)."""
        payload = request.get_json(silent=True) or {}
        actor = str(payload.get("admin", "") or _member_token_nick()).strip()
        if not (_token_admin(request) or _role_level(actor) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        nick = str(payload.get("nick", "")).strip()[:40]
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        if _is_self_target(actor, nick):
            return jsonify({"error": "Vous ne pouvez pas supprimer votre propre compte."}), 403
        if not bool(payload.get("confirm")):
            return jsonify({"error": "Confirmation requise."}), 400
        conn = _db()
        owned = conn.execute(
            "SELECT id,file FROM messages WHERE lower(nick)=lower(?)", (nick,)
        ).fetchall()
        for row in owned:
            if row["file"]:
                try:
                    (UPLOAD_DIR / Path(str(row["file"])).name).unlink(missing_ok=True)
                except OSError:
                    pass
            conn.execute(
                "INSERT INTO message_events(kind,message_id,at) VALUES('delete',?,?)",
                (row["id"], time.time())
            )
        conn.execute("DELETE FROM messages WHERE lower(nick)=lower(?)", (nick,))
        conn.execute("DELETE FROM member_sessions WHERE lower(nick)=lower(?)", (nick,))
        conn.execute("DELETE FROM member_identities WHERE lower(nick)=lower(?)", (nick,))
        conn.execute("DELETE FROM presence WHERE lower(nick)=lower(?)", (nick,))
        conn.execute("DELETE FROM bans WHERE nick=?", (nick.lower(),))
        conn.execute("DELETE FROM mutes WHERE nick=?", (nick.lower(),))
        conn.execute("DELETE FROM roles WHERE nick=?", (nick.lower(),))
        cur = conn.execute("DELETE FROM member_accounts WHERE lower(nick)=lower(?)", (nick,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "deleted": nick, "messages": len(owned),
                        "accountRemoved": bool(cur.rowcount)})

    @app.post("/api/online/leave")
    def online_leave():
        """Déconnexion immédiate à la fermeture de la page (signal de sortie temps réel)."""
        raw = str((request.get_json(silent=True) or {}).get("nick", "")).strip()[:40]
        if not raw:
            return jsonify({"ok": True})
        conn = _db()
        nick = _official_nick(conn, raw)
        conn.execute("DELETE FROM presence WHERE lower(nick)=lower(?)", (nick,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "left": True, "nick": nick})

    @app.post("/api/online/ping")
    def online_ping():
        """Heartbeat léger : maintient la présence sans recharger le chat."""
        raw = str((request.get_json(silent=True) or {}).get("nick", "")).strip()[:40]
        if not raw:
            return jsonify({"ok": True})
        conn = _db()
        nick = _official_nick(conn, raw)
        conn.execute("DELETE FROM presence WHERE lower(nick)=lower(?) AND nick<>?", (nick, nick))
        if conn.execute("SELECT 1 FROM bans WHERE nick=?", (nick.lower(),)).fetchone():
            conn.close()
            return jsonify({"error": "Ce pseudo est banni du serveur."}), 403
        if not conn.execute(
            "SELECT 1 FROM member_accounts WHERE lower(nick)=lower(?)", (nick,)
        ).fetchone() and not _is_admin(nick):
            conn.close()
            return jsonify({"error": "Créez un compte avant de vous connecter."}), 403
        now = time.time()
        row = conn.execute("SELECT first_seen FROM presence WHERE nick=?", (nick,)).fetchone()
        first = (row["first_seen"] if row and row["first_seen"] else now)
        conn.execute(
            "INSERT INTO presence(nick,last_seen,first_seen,ip) VALUES(?,?,?,?) "
            "ON CONFLICT(nick) DO UPDATE SET last_seen=excluded.last_seen, ip=excluded.ip",
            (nick, now, first, _client_ip(request))
        )
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "at": now})

    @app.post("/api/online/admin/presence/refresh")
    def presence_refresh():
        payload = request.get_json(silent=True) or {}
        admin = str(payload.get("admin", "")).strip()
        if not (_token_admin(request) or _role_level(admin) >= 4):
            return jsonify({"error": "Réservé au développeur."}), 403
        now = time.time()
        conn = _db()
        rows = conn.execute(
            "SELECT p.nick,p.last_seen,p.first_seen,p.ip,COALESCE(a.is_demo,0) AS demo,COALESCE(a.is_approved,0) AS approved "
            "FROM presence p LEFT JOIN member_accounts a ON lower(a.nick)=lower(p.nick) "
            "WHERE p.last_seen>? ORDER BY p.last_seen DESC LIMIT 50",
            (now - PRESENCE_TTL,)
        ).fetchall()
        conn.close()
        members = [{
            "nick": r["nick"],
            "online": True,
            "ip": str(r["ip"] or ""),
            "demo": bool(r["demo"]),
            "connected_at": time.strftime("%H:%M", time.localtime(r["first_seen"] or r["last_seen"])),
            "connected_date": time.strftime("%d/%m/%Y", time.localtime(r["first_seen"] or r["last_seen"])),
        } for r in rows]
        return jsonify({"ok": True, "count": len(members), "members": members})

    @app.post("/api/online/admin/presence/reset")
    def presence_reset():
        """Antidote : retire uniquement les présences périmées, sans toucher aux sessions."""
        payload = request.get_json(silent=True) or {}
        admin = str(payload.get("admin", "")).strip()
        if not (_token_admin(request) or _role_level(admin) >= 4):
            return jsonify({"error": "Réservé au développeur."}), 403
        conn = _db()
        cur = conn.execute("DELETE FROM presence WHERE last_seen<?", (time.time() - PRESENCE_TTL,))
        removed = cur.rowcount
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "removed": removed})

    # --------------- vue développeur (jeton admin obligatoire, jamais publique)
    @app.post("/api/online/dev/state")
    def dev_online_state():
        """Présence, IPs validées, doublons, historique et export (développeur seul)."""
        if not _token_admin(request):
            return jsonify({"error": "Réservé au développeur."}), 403
        payload = request.get_json(silent=True) or {}
        now = time.time()
        viewer_ip = _header_ip(request)
        member_nick = _member_token_nick()
        # Une IP privée n'est acceptée que pour le pseudo du membre authentifié,
        # ou pour un pseudo connecté fourni par le développeur (valeur validée).
        target_nick = member_nick or str(payload.get("nick", "")).strip()[:40]
        private_ip = _valid_ip(payload.get("privateIp", ""))

        conn = _db()
        rows = conn.execute(
            "SELECT p.nick,p.last_seen,p.first_seen,p.ip,COALESCE(a.is_demo,0) AS demo,"
            "COALESCE(a.is_approved,0) AS approved "
            "FROM presence p LEFT JOIN member_accounts a ON lower(a.nick)=lower(p.nick) "
            "WHERE p.last_seen>? ORDER BY p.last_seen DESC LIMIT 100",
            (now - PRESENCE_TTL,)
        ).fetchall()
        users: list[dict[str, Any]] = []
        seen: set[str] = set()
        by_ip: dict[str, list[str]] = {}
        for row in rows:
            low = str(row["nick"]).lower()
            if low in seen:
                continue
            seen.add(low)
            last = float(row["last_seen"] or 0)
            first = float(row["first_seen"] or last)
            if now - last >= PRESENCE_TTL:
                user_state = "offline"
            else:
                user_state = "idle" if (now - max(first, last)) > 120 else "online"
            stored_ip = _valid_ip(row["ip"])
            public_ip = stored_ip or viewer_ip
            if public_ip != IP_ABSENT:
                by_ip.setdefault(public_ip, []).append(str(row["nick"]))
            own_private = private_ip if (private_ip and target_nick and low == target_nick.lower()) else ""
            level = _role_level(str(row["nick"]))
            users.append({
                "nick": str(row["nick"]),
                "role": level,
                "level": level,
                "demo": bool(row["demo"]),
                "approved": bool(row["approved"]),
                "state": user_state,
                "connectedAt": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(first)),
                "connectedAtTs": first,
                "lastSeen": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last)),
                "lastSeenTs": last,
                "ipPublic": public_ip,
                "ipPrivate": own_private or IP_ABSENT,
                "ipType": _ip_type(public_ip),
                "ipPrivateType": _ip_type(own_private) if own_private else IP_ABSENT,
            })
        conn.close()

        duplicate_ips = [ip for ip, nicks in by_ip.items() if len(nicks) > 1]
        duplicate_details = [{"ip": ip, "nicks": nicks} for ip, nicks in by_ip.items() if len(nicks) > 1]
        history = _load_dev_online_log()
        mode = str(payload.get("export", "text")).strip().lower()
        at_text = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now))
        if mode == "json":
            export_text = json.dumps({"at": at_text, "users": users}, ensure_ascii=False, indent=2)
        else:
            lines = ["at | nick | role | state | ipPublic | ipPrivate | ipType"]
            for user in users:
                lines.append(" | ".join([
                    at_text, user["nick"], str(user["role"]), user["state"],
                    user["ipPublic"], user["ipPrivate"], user["ipType"],
                ]))
            export_text = "\n".join(lines)
        return jsonify({
            "at": at_text,
            "atTs": now,
            "viewerIp": viewer_ip,
            "count": len(users),
            "users": users,
            "duplicateIps": duplicate_ips,
            "duplicateDetails": duplicate_details,
            "history": history,
            "export": export_text,
        })

    @app.post("/api/online/dev/log")
    def dev_online_log():
        """Journal borné (100) des événements join/leave pour le diagnostic dev."""
        if not _token_admin(request):
            return jsonify({"error": "Réservé au développeur."}), 403
        payload = request.get_json(silent=True) or {}
        if bool(payload.get("clear")):
            if not bool(payload.get("confirm")):
                return jsonify({"error": "Confirmation requise."}), 400
            _save_dev_online_log([])
            return jsonify({"ok": True, "cleared": True, "count": 0, "entries": []})
        nick = str(payload.get("nick", "")).strip()[:40] or IP_ABSENT
        event = str(payload.get("event", "")).strip()[:32] or "join"
        reason = str(payload.get("reason", "")).strip()[:160]
        ip = _valid_ip(payload.get("ip", "")) or _header_ip(request)
        entries = _load_dev_online_log()
        entries.append({
            "at": time.time(),
            "atText": time.strftime("%Y-%m-%d %H:%M:%S"),
            "nick": nick,
            "event": event,
            "reason": reason,
            "ip": ip,
            "ipType": _ip_type(ip),
        })
        saved = _save_dev_online_log(entries)
        return jsonify({"ok": True, "count": len(saved), "entries": saved})

    @app.post("/api/online/dev/cleanup")
    def dev_online_cleanup():
        """Retire les présences périmées et les entrées de journal orphelines (idempotent)."""
        if not _token_admin(request):
            return jsonify({"error": "Réservé au développeur."}), 403
        payload = request.get_json(silent=True) or {}
        try:
            ttl = float(payload.get("ttl", PRESENCE_TTL))
        except (ValueError, TypeError):
            ttl = float(PRESENCE_TTL)
        ttl = max(1.0, min(ttl, 24 * 3600.0))
        cutoff = time.time() - ttl
        conn = _db()
        presence_removed = conn.execute(
            "DELETE FROM presence WHERE last_seen<?", (cutoff,)
        ).rowcount
        live = {str(r[0]).lower() for r in conn.execute("SELECT nick FROM presence").fetchall()}
        conn.commit()
        conn.close()
        entries = _load_dev_online_log()
        kept = [e for e in entries if str(e.get("nick", "")).lower() in live]
        logs_removed = len(entries) - len(kept)
        if logs_removed:
            _save_dev_online_log(kept)
        return jsonify({
            "ok": True,
            "ttl": ttl,
            "presenceRemoved": presence_removed,
            "logsRemoved": logs_removed,
            "removed": presence_removed + logs_removed,
        })

    @app.get("/api/online/state")
    def state():
        nick = str(request.args.get("nick", "")).strip()[:40]
        after = int(request.args.get("after", 0) or 0)
        now = time.time()
        conn = _db()
        if nick:
            nick = _official_nick(conn, nick)
            conn.execute("DELETE FROM presence WHERE lower(nick)=lower(?) AND nick<>?", (nick, nick))
            if conn.execute("SELECT 1 FROM bans WHERE nick=?", (nick.lower(),)).fetchone():
                conn.close()
                return jsonify({"error": "Ce pseudo est banni du serveur."}), 403
            account = conn.execute(
                "SELECT 1 FROM member_accounts WHERE lower(nick)=lower(?)", (nick,)
            ).fetchone()
            if not account and not _is_admin(nick):
                conn.close()
                return jsonify({"error": "Créez un compte avant de vous connecter."}), 403
            previous = conn.execute(
                "SELECT last_seen,first_seen FROM presence WHERE nick=?", (nick,)
            ).fetchone()
            if previous and now - previous["last_seen"] <= PRESENCE_TTL:
                first_seen = previous["first_seen"] or previous["last_seen"]
            else:
                # Nouvelle session après une absence.
                first_seen = now
            conn.execute(
                "INSERT INTO presence(nick,last_seen,first_seen,ip) VALUES(?,?,?,?) "
                "ON CONFLICT(nick) DO UPDATE SET last_seen=excluded.last_seen, "
                "first_seen=excluded.first_seen, ip=excluded.ip",
                (nick, now, first_seen, _client_ip(request)),
            )
            conn.commit()
        # Nettoyage des présences obsolètes (> 24 h) : plus d'anciens utilisateurs fantômes.
        conn.execute("DELETE FROM presence WHERE last_seen<?", (now - 24 * 3600,))
        conn.commit()
        admins = _admins()
        dev_view = _token_admin(request) or _is_admin(nick) or _role_level(nick) >= 4
        exposed_ip = _token_admin(request)
        members = []
        seen_nicks = set()
        rows = conn.execute(
            "SELECT p.nick,p.last_seen,p.first_seen,p.ip,COALESCE(a.is_demo,0) AS demo,COALESCE(a.is_approved,0) AS approved "
            "FROM presence p LEFT JOIN member_accounts a ON lower(a.nick)=lower(p.nick) "
            "WHERE p.last_seen>? ORDER BY p.last_seen DESC LIMIT 50",
            (now - PRESENCE_TTL,)
        ).fetchall()
        for row in rows:
            low = row["nick"].lower()
            if low in seen_nicks:
                continue
            seen_nicks.add(low)
            if row["demo"] and not dev_view:
                continue
            is_online = (now - row["last_seen"]) < PRESENCE_TTL
            first = row["first_seen"] or row["last_seen"]
            last_msg = conn.execute(
                "SELECT MAX(created_at) FROM messages WHERE lower(nick)=?", (low,)
            ).fetchone()[0]
            status = "offline"
            if is_online:
                if last_msg and (now - last_msg) < 45:
                    status = "chatting"
                elif (now - max(last_msg or 0, first)) > 120:
                    status = "idle"
                else:
                    status = "online"
            item = {
                "status": status,
                "nick": row["nick"],
                "demo": bool(row["demo"]), "approved": bool(row["approved"]),
                "seconds_ago": int(now - row["last_seen"]),
                "online": is_online,
                "connected_at": time.strftime("%H:%M", time.localtime(first)),
                "connected_date": time.strftime("%d/%m/%Y", time.localtime(first)),
                "online_seconds": int(now - first) if is_online else 0,
                "away_seconds": 0 if is_online else int(now - row["last_seen"]),
                "admin": low in {a.lower() for a in admins},
                "level": _role_level(row["nick"]),
                "chefPerms": _chef_perms().get(low, {}),
                "muted": bool(conn.execute("SELECT 1 FROM mutes WHERE nick=? AND until>?", (low, now)).fetchone()),
                "banned": bool(conn.execute("SELECT 1 FROM bans WHERE nick=?", (low,)).fetchone()),
            }
            if exposed_ip:
                item["ip"] = str(row["ip"] or "")
            members.append(item)
        channel = str(request.args.get("channel", "")).strip()
        query = "SELECT * FROM messages WHERE id>? AND is_archived=0"
        params: list[Any] = [after]
        if channel:
            query += " AND channel=?"
            params.append(channel)
        query += " ORDER BY id ASC LIMIT 100"
        messages = [
            {
                "id": row["id"], "nick": row["nick"], "type": row["type"],
                "text": row["text"], "file": row["file"], "mime": row["mime"],
                "channel": row["channel"], "dm_to": row["dm_to"],
                "reply_to": row["reply_to"], "pinned": row["pinned"],
                "created_at": row["created_at"],
            }
            for row in conn.execute(query, params).fetchall()
        ]
        dev_role, dev_scopes = _dev_role(nick)
        you = {
            "admin": _is_admin(nick),
            "level": _role_level(nick),
            "muted": bool(nick and conn.execute("SELECT 1 FROM mutes WHERE nick=? AND until>?", (nick.lower(), now)).fetchone()),
            "devRole": dev_role,
            "devScopes": dev_scopes,
            "chefPerms": _chef_perms().get(nick.strip().lower(), {}),
        }
        access = _dev_access()
        pending = access["requests"] if dev_role == "owner" else []
        deleted_ids = [int(r[0]) for r in conn.execute(
            "SELECT message_id FROM message_events WHERE kind='delete' ORDER BY id DESC LIMIT 100"
        ).fetchall()]
        purge_at = float(conn.execute(
            "SELECT MAX(at) FROM message_events WHERE kind='purge'"
        ).fetchone()[0] or 0)
        conn.close()
        return jsonify({
            "members": members, "messages": messages, "you": you,
            "admins": admins, "maintenanceState": _maintenance_payload(),
            "maintenance": _maintenance()["maintenance"],
            "devRequests": pending, "serverTime": now,
            "deletedIds": deleted_ids, "purgeAt": purge_at,
        })

    # ------------------------------------------------------------- chat
    def _save_attachment(payload: dict[str, Any], kind: str) -> str:
        raw = payload.get("data", "")
        if not isinstance(raw, str) or not raw:
            raise ValueError("Données manquantes.")
        data = base64.b64decode(raw, validate=False)
        if len(data) > MAX_UPLOAD_BYTES:
            raise ValueError("Fichier trop volumineux (12 Mo maximum).")
        ext = Path(str(payload.get("name", ""))).suffix.lower()
        if ext not in ALLOWED[kind]:
            ext = ".webm" if kind == "voice" else ".png" if kind == "image" else ".mp4"
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        filename = uuid.uuid4().hex + ext
        (UPLOAD_DIR / filename).write_bytes(data)
        return filename

    @app.post("/api/online/message")
    def post_message():
        payload = request.get_json(silent=True) or {}
        member = _member_token_nick()
        if not member and not _token_admin(request):
            return jsonify({"error": "Connectez-vous avec votre compte membre."}), 401
        nick = member or str(payload.get("nick", "")).strip()[:40]
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        conn = _db()
        if conn.execute("SELECT 1 FROM bans WHERE nick=?", (nick.lower(),)).fetchone():
            conn.close()
            return jsonify({"error": "Vous êtes banni."}), 403
        muted = conn.execute("SELECT 1 FROM mutes WHERE nick=? AND until>?", (nick.lower(), time.time())).fetchone()
        if muted and not _is_admin(nick):
            conn.close()
            return jsonify({"error": "Vous êtes mute."}), 403
        kind = str(payload.get("type", "text"))
        if kind not in {"text", "image", "video", "voice", "file"}:
            conn.close()
            return jsonify({"error": "Type de message invalide."}), 400
        if kind != "text" and not _is_admin(nick):
            scope = "voice" if kind == "voice" else "file"
            if not _chef_perms().get(nick.strip().lower(), {}).get(scope, False):
                conn.close()
                return jsonify({"error": "Autorisation non accordée par le développeur."}), 403
        text = str(payload.get("text", ""))[:2000]
        filename = ""
        mime = str(payload.get("mime", ""))[:120]
        if kind != "text":
            try:
                filename = _save_attachment(payload, kind)
            except (ValueError, OSError) as exc:
                conn.close()
                return jsonify({"error": str(exc)}), 400
        channel = str(payload.get("channel", "général"))[:40] or "général"
        dm_to = str(payload.get("dm_to", ""))[:40]
        reply_to = int(payload.get("reply_to", 0) or 0)
        conn.execute(
            """INSERT INTO messages(nick,type,text,file,mime,channel,dm_to,reply_to,created_at)
               VALUES(?,?,?,?,?,?,?,?,?)""",
            (nick, kind, text, filename, mime, channel, dm_to, reply_to, time.time()),
        )
        conn.execute(
            "INSERT INTO presence(nick,last_seen) VALUES(?,?) "
            "ON CONFLICT(nick) DO UPDATE SET last_seen=excluded.last_seen",
            (nick, time.time()),
        )
        conn.commit()
        message_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.close()
        return jsonify({"ok": True, "id": message_id}), 201

    @app.get("/uploads/<path:filename>")
    def uploads(filename: str):
        return send_from_directory(UPLOAD_DIR, filename)

    # -------------------------------------------------------- admin
    @app.post("/api/online/admin/<action>")
    def admin_action(action: str):
        payload = request.get_json(silent=True) or {}
        admin = str(payload.get("admin", "")).strip()[:40]
        target = str(payload.get("target", "")).strip()[:40]
        # Chaque action exige un grade minimal : 0 membre, 1-4 chefs, 5 admin.
        required = {
            "mute": 2, "unmute": 2, "archive": 3,
            "ban": 4, "unban": 4, "kick": 4,
            "promote": 5, "demote": 5,
        }.get(action, 5)
        if _role_level(admin) < required:
            return jsonify({"error": f"Grade {required} minimum requis pour « {action} »."}), 403
        if action in ("kick", "ban", "mute") and _is_self_target(admin, target):
            return jsonify({"error": "Vous ne pouvez pas effectuer cette action sur vous-même."}), 403
        conn = _db()
        low = target.lower()
        if action == "mute":
            minutes = max(1, min(1440, int(payload.get("minutes", 60))))
            conn.execute("INSERT INTO mutes(nick,until) VALUES(?,?) ON CONFLICT(nick) DO UPDATE SET until=excluded.until",
                         (low, time.time() + minutes * 60))
            result = {"ok": True, "action": "mute", "target": target, "minutes": minutes}
        elif action == "unmute":
            conn.execute("DELETE FROM mutes WHERE nick=?", (low,))
            result = {"ok": True, "action": "unmute", "target": target}
        elif action == "ban":
            conn.execute("INSERT OR REPLACE INTO bans(nick,created_at) VALUES(?,?)", (low, time.time()))
            result = {"ok": True, "action": "ban", "target": target}
        elif action == "unban":
            conn.execute("DELETE FROM bans WHERE nick=?", (low,))
            result = {"ok": True, "action": "unban", "target": target}
        elif action == "kick":
            conn.execute("DELETE FROM presence WHERE lower(nick)=?", (low,))
            result = {"ok": True, "action": "kick", "target": target}
        elif action in ("promote", "demote"):
            # Promotion réservée à l'administrateur, maximum Chef IV (4) :
            # jamais de création d'administrateur (5). Rétrogradation = un grade à la fois.
            if _is_admin(target):
                conn.close()
                return jsonify({"error": "Un administrateur ne peut pas être promu ou rétrogradé ici."}), 403
            row = conn.execute("SELECT level FROM roles WHERE nick=?", (low,)).fetchone()
            current = int(row["level"]) if row else 0
            new = min(4, current + 1) if action == "promote" else max(0, current - 1)
            if action == "promote" and current >= 4:
                result = {"ok": False, "error": "Grade Chef IV maximum — aucun administrateur créé.", "level": current}
            else:
                conn.execute(
                    "INSERT INTO roles(nick,level) VALUES(?,?) ON CONFLICT(nick) DO UPDATE SET level=excluded.level",
                    (low, new),
                )
                result = {"ok": True, "action": action, "target": target, "level": new}
        else:
            conn.close()
            return jsonify({"error": "Action inconnue."}), 400
        conn.commit()
        conn.close()
        if result.get("ok") is False:
            return jsonify(result), 403
        return jsonify(result)

    # ---------------------------------------- MASTER CLASS : fonctions avancées
    @app.get("/api/online/channels")
    def channels():
        return jsonify([
            {"id": "général", "label": "#général"},
            {"id": "partage-decks", "label": "#partage-decks"},
            {"id": "tournois-gratuits", "label": "#tournois-gratuits"},
            {"id": "aide-bot", "label": "#aide-bot"},
            {"id": "enregistrés", "label": "Messages enregistrés (cloud privé)"},
        ])

    @app.get("/api/online/archive")
    def archive():
        channel = str(request.args.get("channel", "")).strip()
        before = int(request.args.get("before", 0) or 0)
        conn = _db()
        query = "SELECT * FROM messages WHERE is_archived=1"
        params: list[Any] = []
        if channel:
            query += " AND channel=?"
            params.append(channel)
        if before:
            query += " AND id<?"
            params.append(before)
        query += " ORDER BY id DESC LIMIT 50"
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return jsonify([{
            "id": r["id"], "nick": r["nick"], "type": r["type"], "text": r["text"],
            "file": r["file"], "channel": r["channel"], "created_at": r["created_at"]
        } for r in rows])

    @app.post("/api/online/pin")
    def pin_message():
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("admin", "")).strip()
        if _role_level(nick) < 2:
            return jsonify({"error": "Chef II requis pour épingler."}), 403
        conn = _db()
        conn.execute("UPDATE messages SET pinned=1 WHERE id=?", (int(payload.get("id", 0)),))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

    @app.post("/api/roles/promote")
    def promote_role():
        payload = request.get_json(silent=True) or {}
        if not _is_admin(str(payload.get("admin", ""))):
            return jsonify({"error": "Administrateur requis."}), 403
        target = str(payload.get("target", "")).strip().lower()
        level = max(0, min(4, int(payload.get("level", 1))))
        conn = _db()
        conn.execute("INSERT INTO roles(nick,level) VALUES(?,?) ON CONFLICT(nick) DO UPDATE SET level=excluded.level",
                     (target, level))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "target": target, "level": level})

    # ------------------------------------- Finder mondial (Tournoi Finder)
    @app.get("/api/tournaments/finder")
    def tournaments_finder():
        error = _check_admin(str(request.args.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        now = time.time()
        if now - _FINDER_CACHE["at"] < 120 and _FINDER_CACHE["items"]:
            return jsonify({
                "items": _FINDER_CACHE["items"],
                "count": len(_FINDER_CACHE["items"]),
                "updatedAt": _FINDER_CACHE["at"],
                "cached": True,
            })
        import requests

        queries = [
            "a", "e", "i", "o", "u", "s", "t", "r", "n", "l", "c", "m",
            "clash", "royale", "royal", "arena", "cup", "war", "open", "free",
            "master", "legend", "family", "best",
        ]
        found: dict[str, dict[str, Any]] = {}
        for name in queries:
            try:
                response = requests.get(
                    f"{settings.base_url}/tournaments",
                    params={"name": name, "limit": 20},
                    headers={"Authorization": f"Bearer {settings.api_token}"},
                    timeout=15,
                )
                if response.status_code != 200:
                    continue
                for tournament in response.json().get("items", []):
                    if tournament.get("type") != "open":
                        continue
                    if tournament.get("status") not in {"inPreparation", "inProgress"}:
                        continue
                    if tournament.get("capacity", 0) >= tournament.get("maxCapacity", 0):
                        continue
                    found[tournament["tag"]] = tournament
            except Exception:
                continue
        items = sorted(
            found.values(),
            key=lambda t: (t.get("maxCapacity", 0) - t.get("capacity", 0), t.get("createdTime", "")),
            reverse=True,
        )[:30]
        _FINDER_CACHE["at"] = now
        _FINDER_CACHE["items"] = items
        return jsonify({"items": items, "count": len(items), "updatedAt": now, "cached": False})

    # ------------------------------------------------------ Tournois gratuits
    @app.get("/api/tournaments")
    def list_tournaments():
        mode = str(request.args.get("mode", "")).strip()
        conn = _db()
        query = "SELECT * FROM tournaments"
        params: list[Any] = []
        if mode and mode != "all":
            query += " WHERE mode=?"
            params.append(mode)
        query += " ORDER BY pinned DESC, created_at DESC LIMIT 50"
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return jsonify([dict(r) for r in rows])

    @app.post("/api/tournaments")
    def create_tournament():
        payload = request.get_json(silent=True) or {}
        author = str(payload.get("author", "")).strip()[:40]
        tag = str(payload.get("tag", "")).strip()[:20]
        title = str(payload.get("title", "")).strip()[:80]
        if not author or not tag or not title:
            return jsonify({"error": "Titre, tag et auteur requis."}), 400
        conn = _db()
        conn.execute(
            """INSERT INTO tournaments(title,tag,password,capacity,starts_at,rules,author,mode,is_free,created_at)
               VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (title, tag, str(payload.get("password", ""))[:60],
             int(payload.get("capacity", 50) or 50), str(payload.get("starts_at", ""))[:40],
             str(payload.get("rules", ""))[:500], author,
             "2v2" if str(payload.get("mode", "1v1")) == "2v2" else "1v1",
             1 if not payload.get("password") else 0, time.time()),
        )
        conn.commit()
        new_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.close()
        return jsonify({"ok": True, "id": new_id}), 201

    @app.delete("/api/tournaments/<int:tid>")
    def delete_tournament(tid: int):
        """Suppression par le créateur du tournoi ou par un administrateur."""
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        conn = _db()
        row = conn.execute("SELECT author FROM tournaments WHERE id=?", (tid,)).fetchone()
        if not row:
            conn.close()
            return jsonify({"error": "Tournoi introuvable."}), 404
        author = str(row["author"] or "")
        if _role_level(nick) < 5 and author.lower() != nick.lower():
            conn.close()
            return jsonify({"error": "Seul le créateur ou un administrateur peut supprimer ce tournoi."}), 403
        conn.execute("DELETE FROM tournaments WHERE id=?", (tid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "deleted": tid})

    @app.post("/api/tournaments/<int:tid>/pin")
    def pin_tournament(tid: int):
        payload = request.get_json(silent=True) or {}
        if _role_level(str(payload.get("admin", ""))) < 3:
            return jsonify({"error": "Chef III requis."}), 403
        conn = _db()
        conn.execute("UPDATE tournaments SET pinned=1 WHERE id=?", (tid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

    @app.post("/api/tournaments/<int:tid>/join")
    def join_tournament(tid: int):
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()[:40]
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        conn = _db()
        row = conn.execute("SELECT tag,participants,password FROM tournaments WHERE id=?", (tid,)).fetchone()
        if not row:
            conn.close()
            return jsonify({"error": "Tournoi introuvable."}), 404
        participants = [p for p in row["participants"].split(",") if p]
        if nick.lower() not in {p.lower() for p in participants}:
            participants.append(nick)
        conn.execute("UPDATE tournaments SET participants=? WHERE id=?", (",".join(participants), tid))
        conn.commit()
        conn.close()
        # On ne renvoie QUE le tag court : aucun texte long, aucun lien.
        return jsonify({"tag": row["tag"], "joined": True, "passwordRequired": bool(row["password"])})

    @app.post("/api/tournaments/<int:tid>/result")
    def tournament_result(tid: int):
        payload = request.get_json(silent=True) or {}
        if _role_level(str(payload.get("admin", ""))) < 2:
            return jsonify({"error": "Chef II requis pour valider un résultat."}), 403
        winner = str(payload.get("winner", "")).strip()[:40]
        conn = _db()
        conn.execute("UPDATE tournaments SET winner=? WHERE id=?", (winner, tid))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "winner": winner})

    @app.post("/api/tournaments/sync")
    def sync_battle():
        """Détecte les nouveaux combats d'un tag via le battlelog officiel.

        L'API Supercell ne pousse pas d'événements en direct : on compare la date
        du dernier combat connu. Le résultat est déduit des couronnes.
        """
        payload = request.get_json(silent=True) or {}
        tag = str(payload.get("tag", "")).strip()
        if not tag:
            return jsonify({"error": "Tag requis."}), 400
        normalized = tag if tag.startswith("#") else "#" + tag
        try:
            import requests
            from urllib.parse import quote

            response = requests.get(
                f"{settings.base_url}/players/{quote(normalized, safe='')}/battlelog",
                headers={"Authorization": f"Bearer {settings.api_token}"}, timeout=15,
            )
            data = response.json()
            battles = data.get("items", data) if isinstance(data, dict) else data
        except Exception as exc:
            return jsonify({"error": str(exc)}), 502
        if not isinstance(battles, list) or not battles:
            return jsonify({"newBattles": []})
        conn = _db()
        row = conn.execute("SELECT last_time FROM battle_sync WHERE tag=?", (normalized,)).fetchone()
        previous = row["last_time"] if row else ""
        latest = str(battles[0].get("battleTime", ""))
        conn.execute(
            "INSERT INTO battle_sync(tag,last_time) VALUES(?,?) ON CONFLICT(tag) DO UPDATE SET last_time=excluded.last_time",
            (normalized, latest),
        )
        conn.commit()
        conn.close()
        fresh = []
        for battle in battles:
            btime = str(battle.get("battleTime", ""))
            if previous and btime <= previous:
                break
            team = (battle.get("team") or [{}])[0]
            foe = (battle.get("opponent") or [{}])[0]
            own, against = int(team.get("crowns", 0) or 0), int(foe.get("crowns", 0) or 0)
            mode = str((battle.get("gameMode") or {}).get("name", ""))
            fresh.append({
                "time": btime,
                "mode": "2v2" if "2v2" in mode.lower() or "2x2" in mode.lower() else "1v1",
                "result": "win" if own > against else "loss" if own < against else "draw",
                "crowns": f"{own}-{against}",
            })
        return jsonify({"newBattles": fresh[:10], "lastTime": latest})

    @app.get("/api/tournaments/lookup/<path:tag>")
    def lookup_tournament(tag: str):
        try:
            import requests
            response = requests.get(
                f"{settings.base_url}/tournaments/{tag}",
                headers={"Authorization": f"Bearer {settings.api_token}"}, timeout=15,
            )
            return jsonify(response.json()), response.status_code
        except Exception as exc:
            return jsonify({"error": str(exc)}), 502

    # -------------------------------------------- Deep link & QR code (§2)
    @app.post("/api/deck/deeplink")
    def deck_deeplink():
        payload = request.get_json(silent=True) or {}
        ids = [str(x) for x in (payload.get("cards") or [])][:8]
        if not ids:
            return jsonify({"error": "Liste de cartes vide."}), 400
        url = "https://link.clashroyale.com/deck/fr?deck=" + ";".join(ids)
        return jsonify({"url": url})

    @app.get("/api/deck/qr")
    def deck_qr():
        import io
        import qrcode

        url = str(request.args.get("url", ""))
        if not url:
            return jsonify({"error": "URL manquante."}), 400
        image = qrcode.make(url)
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return Response(buffer.getvalue(), mimetype="image/png")

    # -------------------------------------- Bot « THE BLACK BEAST GUIDE »
    @app.get("/api/bot/manual")
    def bot_manual():
        return jsonify([
            {"id": 1, "title": "Lier son tag et lire ses stats",
             "text": "Onglet Analyse : saisissez #TAG puis Analyser. Le mode démo utilise votre snapshot ; le mode en ligne interroge l'API officielle."},
            {"id": 2, "title": "Générer un deck et l'ouvrir dans Clash Royale",
             "text": "Onglet Decks : choisissez vos cartes par icône, générez, puis utilisez « Ouvrir dans Clash Royale » (lien + QR code)."},
            {"id": 3, "title": "Créer ou rejoindre un tournoi gratuit",
             "text": "Onglet Tournois : filtrez les tournois gratuits, copiez le tag et collez-le dans l'onglet Tournois de Clash Royale."},
            {"id": 4, "title": "Messagerie : vocaux, fichiers, archives",
             "text": "Onglet En ligne : salons, messages privés, messages enregistrés, photos, vidéos, fichiers et notes vocales. Les anciens messages partent aux archives sans suppression."},
            {"id": 5, "title": "Comprendre les grades",
             "text": "Membre (0), Chef I à IV (1-4), Administrateur (5). Seul l'administrateur modifie le code, les paramètres et les rôles."},
        ])

    @app.post("/api/bot/command")
    def bot_command():
        payload = request.get_json(silent=True) or {}
        command = str(payload.get("command", "")).strip().lower()
        nick = str(payload.get("nick", "")).strip()
        if command in {"/aide", "/manuel"}:
            return jsonify({"reply": "Manuel disponible : GET /api/bot/manual (5 chapitres). Commandes : /deck #TAG, /coffres #TAG, /tournois, /regles."})
        if command == "/regles":
            return jsonify({"reply": "Respectez les membres, pas de spam, pas d'insultes. Les Chefs modèrent, l'Administrateur décide."})
        if command == "/tournois":
            conn = _db()
            count = conn.execute("SELECT COUNT(*) FROM tournaments").fetchone()[0]
            conn.close()
            return jsonify({"reply": f"{count} tournoi(s) communautaire(s) disponible(s) dans l'onglet Tournois."})
        if command.startswith("/deck"):
            return jsonify({"reply": f"Analyse demandée pour {command.split()[-1] if len(command.split()) > 1 else '#TAG'} — utilisez l'onglet Analyse ou Decks."})
        if command.startswith("/coffres"):
            return jsonify({"reply": "Le cycle de coffres n'est pas exposé par l'API officielle ; consultez-le directement dans Clash Royale."})
        return jsonify({"reply": f"Bonjour {nick or 'Commander'} ! Tapez /aide pour voir le manuel."})

    # ------------------------------- ARÈNES : tournois 1v1 / 2v2 (membres)
    @app.get("/api/brackets")
    def list_brackets():
        conn = _db()
        rows = conn.execute(
            "SELECT b.*, (SELECT COUNT(*) FROM bracket_entries e WHERE e.bracket_id=b.id) AS players, "
            "(SELECT COUNT(*) FROM bracket_entries e WHERE e.bracket_id=b.id AND e.locked=1) AS locked "
            "FROM brackets b ORDER BY b.created_at DESC LIMIT 30"
        ).fetchall()
        items = [dict(r) for r in rows]
        for item in items:
            item["fighting"] = _bracket_fighting(conn, int(item["id"]))
            item["entries"] = [dict(e) for e in conn.execute(
                "SELECT nick,slot,locked FROM bracket_entries WHERE bracket_id=? ORDER BY slot",
                (int(item["id"]),)
            ).fetchall()]
        conn.close()
        return jsonify(items)

    @app.post("/api/brackets")
    def create_bracket():
        payload = request.get_json(silent=True) or {}
        title = str(payload.get("title", "")).strip()[:80]
        creator = str(payload.get("nick", "")).strip()[:40]
        mode = "2v2" if payload.get("mode") == "2v2" else "1v1"
        if not title or not creator:
            return jsonify({"error": "Titre et pseudo requis."}), 400
        conn = _db()
        conn.execute(
            "INSERT INTO brackets(title,mode,creator,created_at) VALUES(?,?,?,?)",
            (title, mode, creator, time.time()),
        )
        new_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.execute(
            "INSERT INTO bracket_entries(bracket_id,nick,partner,slot) VALUES(?,?,?,?)",
            (new_id, creator, str(payload.get("partner", ""))[:40], 1),
        )
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "id": new_id}), 201

    @app.post("/api/brackets/<int:bid>/join")
    def join_bracket(bid: int):
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()[:40]
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        conn = _db()
        bracket = conn.execute("SELECT mode, creator FROM brackets WHERE id=?", (bid,)).fetchone()
        if not bracket:
            conn.close()
            return jsonify({"error": "Tournoi introuvable."}), 404
        existing = conn.execute(
            "SELECT 1 FROM bracket_entries WHERE bracket_id=? AND lower(nick)=lower(?)", (bid, nick)
        ).fetchone()
        if existing:
            creator = str(bracket["creator"] or "")
            msg = ("Vous avez créé cette arène : vous êtes déjà inscrit à la place 1."
                   if nick.lower() == creator.lower()
                   else "Vous êtes déjà inscrit dans cette arène.")
            conn.close()
            return jsonify({"error": msg}), 400
        used = {int(r[0]) for r in conn.execute(
            "SELECT slot FROM bracket_entries WHERE bracket_id=?", (bid,)
        ).fetchall()}
        if len(used) >= 8:
            conn.close()
            return jsonify({"error": "Tournoi complet (8 places)."}), 400
        requested = payload.get("slot")
        try:
            slot = int(requested) if requested not in (None, "") else min(set(range(1, 9)) - used)
        except (TypeError, ValueError):
            conn.close()
            return jsonify({"error": "Numéro de case invalide."}), 400
        if slot < 1 or slot > 8:
            conn.close()
            return jsonify({"error": "Choisissez une case entre 1 et 8."}), 400
        if slot in used:
            conn.close()
            return jsonify({"error": "Cette case est déjà occupée."}), 409
        conn.execute(
            "INSERT INTO bracket_entries(bracket_id,nick,partner,slot) VALUES(?,?,?,?)",
            (bid, nick, str(payload.get("partner", ""))[:40], slot),
        )
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "slot": slot, "mode": bracket["mode"], "fighting": False})

    @app.get("/api/brackets/<int:bid>")
    def get_bracket(bid: int):
        conn = _db()
        bracket = conn.execute("SELECT * FROM brackets WHERE id=?", (bid,)).fetchone()
        if not bracket:
            conn.close()
            return jsonify({"error": "Tournoi introuvable."}), 404
        entries = [dict(r) for r in conn.execute(
            "SELECT nick,partner,slot,locked FROM bracket_entries WHERE bracket_id=? ORDER BY slot", (bid,)
        ).fetchall()]
        results = [dict(r) for r in conn.execute(
            "SELECT round,match_index,winner FROM bracket_results WHERE bracket_id=?", (bid,)
        ).fetchall()]
        fighting = _bracket_fighting(conn, bid)
        conn.close()
        return jsonify({**dict(bracket), "entries": entries, "results": results, "fighting": fighting})

    @app.post("/api/brackets/<int:bid>/leave")
    def player_leave_bracket(bid: int):
        """Un joueur quitte volontairement sa case : elle se libère immédiatement pour tous."""
        nick = str((request.get_json(silent=True) or {}).get("nick", "")).strip()[:40]
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        conn = _db()
        cur = conn.execute(
            "DELETE FROM bracket_entries WHERE bracket_id=? AND lower(nick)=lower(?)", (bid, nick)
        )
        if cur.rowcount:
            conn.execute("UPDATE brackets SET status='open' WHERE id=? AND status='fighting'", (bid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "left": bool(cur.rowcount)})

    @app.post("/api/brackets/<int:bid>/lock")
    def lock_bracket(bid: int):
        """Valide et verrouille la case d'un joueur ; prêt pour le combat quand toutes les cases sont bloquées."""
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()[:40]
        if not nick:
            return jsonify({"error": "Pseudo requis."}), 400
        conn = _db()
        row = conn.execute(
            "SELECT id,slot,locked FROM bracket_entries WHERE bracket_id=? AND lower(nick)=lower(?)",
            (bid, nick)
        ).fetchone()
        if not row:
            conn.close()
            return jsonify({"error": "Vous n'êtes pas inscrit dans cette arène."}), 404
        conn.execute("UPDATE bracket_entries SET locked=1 WHERE id=?", (row["id"],))
        total = conn.execute(
            "SELECT COUNT(*) FROM bracket_entries WHERE bracket_id=?", (bid,)
        ).fetchone()[0]
        locked = conn.execute(
            "SELECT COUNT(*) FROM bracket_entries WHERE bracket_id=? AND locked=1", (bid,)
        ).fetchone()[0]
        if total >= 2 and locked == total:
            conn.execute("UPDATE brackets SET status='fighting' WHERE id=?", (bid,))
        else:
            conn.execute("UPDATE brackets SET status='open' WHERE id=? AND status='fighting'", (bid,))
        fighting = _bracket_fighting(conn, bid)
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "slot": row["slot"], "locked": True,
                        "ready": locked == total, "fighting": fighting})

    @app.post("/api/brackets/<int:bid>/reset")
    def reset_bracket(bid: int):
        """Antidote développeur : déverrouie toutes les cases et rouvre l'arène."""
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 4):
            return jsonify({"error": "Réservé au développeur."}), 403
        conn = _db()
        conn.execute("UPDATE bracket_entries SET locked=0 WHERE bracket_id=?", (bid,))
        conn.execute("UPDATE brackets SET status='open' WHERE id=?", (bid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "message": "Cases déverrouillées et arène rouverte."})

    @app.post("/api/brackets/<int:bid>/result")
    def bracket_result(bid: int):
        payload = request.get_json(silent=True) or {}
        nick = str(payload.get("nick", "")).strip()
        if _role_level(nick) < 2:
            return jsonify({"error": "Chef II requis pour valider un résultat."}), 403
        round_name = str(payload.get("round", ""))[:20]
        match_index = int(payload.get("match_index", 0))
        winner = str(payload.get("winner", "")).strip()[:40]
        if not round_name or not winner:
            return jsonify({"error": "Tour et gagnant requis."}), 400
        conn = _db()
        conn.execute(
            """INSERT INTO bracket_results(bracket_id,round,match_index,winner,created_at)
               VALUES(?,?,?,?,?)""",
            (bid, round_name, match_index, winner, time.time()),
        )
        if round_name == "finale":
            conn.execute("UPDATE brackets SET winner=?, status='finished' WHERE id=?", (winner, bid))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "winner": winner, "applause": round_name == "finale"})

    # ------------------------------- ANTIDOTE : suppression des arènes (développeur)
    def _can_clean_brackets(payload: dict[str, Any]) -> bool:
        return bool(_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 4)

    @app.post("/api/brackets/admin/delete")
    def delete_bracket():
        payload = request.get_json(silent=True) or {}
        if not _can_clean_brackets(payload):
            return jsonify({"error": "Réservé au développeur."}), 403
        bid = int(payload.get("id", 0) or 0)
        conn = _db()
        conn.execute("DELETE FROM bracket_results WHERE bracket_id=?", (bid,))
        conn.execute("DELETE FROM bracket_entries WHERE bracket_id=?", (bid,))
        conn.execute("DELETE FROM brackets WHERE id=?", (bid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "message": "Arène supprimée."})

    @app.post("/api/brackets/admin/leave")
    def leave_bracket():
        payload = request.get_json(silent=True) or {}
        if not _can_clean_brackets(payload):
            return jsonify({"error": "Réservé au développeur."}), 403
        bid = int(payload.get("id", 0) or 0)
        nick = str(payload.get("nick", "")).strip()[:40]
        if not bid or not nick:
            return jsonify({"error": "Arène et pseudo requis."}), 400
        if _is_self_target(str(payload.get("admin", "")), nick):
            return jsonify({"error": "Vous ne pouvez pas retirer votre propre session."}), 403
        conn = _db()
        conn.execute("DELETE FROM bracket_results WHERE bracket_id=? AND lower(winner)=lower(?)", (bid, nick))
        conn.execute("DELETE FROM bracket_entries WHERE bracket_id=? AND lower(nick)=lower(?)", (bid, nick))
        conn.execute("UPDATE brackets SET status='open' WHERE id=? AND status='fighting'", (bid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "message": "Joueur retiré de l’arène."})

    @app.post("/api/brackets/admin/clear-all")
    def clear_all_brackets():
        payload = request.get_json(silent=True) or {}
        if not _can_clean_brackets(payload):
            return jsonify({"error": "Réservé au développeur."}), 403
        conn = _db()
        conn.execute("DELETE FROM bracket_results")
        conn.execute("DELETE FROM bracket_entries")
        conn.execute("DELETE FROM brackets")
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "message": "Toutes les arènes ont été effacées."})

    # -------------------------------- CONSOLE ADMINISTRATEUR (séparée)
    @app.get("/api/admin/settings")
    def admin_get_settings():
        error = _check_admin(str(request.args.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        return jsonify(_admin_settings())

    @app.post("/api/admin/settings")
    def admin_set_settings():
        payload = request.get_json(silent=True) or {}
        error = _check_admin(str(payload.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        updates = {}
        for key in DEFAULT_ADMIN_SETTINGS:
            if key in payload:
                updates[key] = str(payload[key])[:200]
        settings = _merge_json(ADMIN_SETTINGS_PATH, updates)
        return jsonify({"ok": True, **settings})

    @app.get("/api/admin/overview")
    def admin_overview():
        error = _check_admin(str(request.args.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        conn = _db()
        members = conn.execute(
            "SELECT COUNT(*) FROM member_accounts WHERE COALESCE(is_demo,0)=0"
        ).fetchone()[0]
        online = conn.execute(
            "SELECT COUNT(*) FROM presence p LEFT JOIN member_accounts a ON lower(a.nick)=lower(p.nick) "
            "WHERE p.last_seen>? AND COALESCE(a.is_demo,0)=0", (time.time() - PRESENCE_TTL,)
        ).fetchone()[0]
        messages = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        archived = conn.execute("SELECT COUNT(*) FROM messages WHERE is_archived=1").fetchone()[0]
        tournaments = conn.execute("SELECT COUNT(*) FROM tournaments").fetchone()[0]
        bans = conn.execute("SELECT COUNT(*) FROM bans").fetchone()[0]
        mutes = conn.execute("SELECT COUNT(*) FROM mutes WHERE until>?", (time.time(),)).fetchone()[0]
        conn.close()
        return jsonify({
            "members": members, "online": online, "messages": messages,
            "archived": archived, "tournaments": tournaments,
            "bans": bans, "mutes": mutes,
            "maintenance": _maintenance(),
            "finder": {"count": len(_FINDER_CACHE["items"]), "updatedAt": _FINDER_CACHE["at"]},
            "serverTime": time.time(),
            "version": _version_manifest().get("version", ""),
        })

    @app.get("/api/admin/members")
    def admin_members():
        error = _check_admin(str(request.args.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        conn = _db()
        now = time.time()
        rows = conn.execute(
            "SELECT p.nick,p.last_seen,p.ip,COALESCE(a.is_demo,0) AS demo,COALESCE(a.is_approved,0) AS approved "
            "FROM presence p LEFT JOIN member_accounts a ON lower(a.nick)=lower(p.nick) "
            "ORDER BY p.last_seen DESC LIMIT 100"
        ).fetchall()
        result = []
        for row in rows:
            low = row["nick"].lower()
            result.append({
                "nick": row["nick"], "level": _role_level(row["nick"]),
                "demo": bool(row["demo"]), "approved": bool(row["approved"]), "ip": str(row["ip"] or ""),
                "online": (now - row["last_seen"]) < PRESENCE_TTL,
                "secondsAgo": int(now - row["last_seen"]),
                "muted": bool(conn.execute("SELECT 1 FROM mutes WHERE nick=? AND until>?", (low, now)).fetchone()),
                "banned": bool(conn.execute("SELECT 1 FROM bans WHERE nick=?", (low,)).fetchone()),
            })
        conn.close()
        return jsonify(result)

    @app.get("/api/admin/messages")
    def admin_messages():
        error = _check_admin(str(request.args.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        limit = max(1, min(200, int(request.args.get("limit", 80))))
        conn = _db()
        rows = conn.execute(
            "SELECT id,nick,type,text,file,channel,pinned,is_archived,created_at "
            "FROM messages ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        conn.close()
        return jsonify([dict(r) for r in rows])

    @app.post("/api/admin/messages/<int:mid>/archive")
    def admin_archive_message(mid: int):
        payload = request.get_json(silent=True) or {}
        error = _check_admin(str(payload.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        conn = _db()
        conn.execute("UPDATE messages SET is_archived=1 WHERE id=?", (mid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "archived": mid})

    @app.delete("/api/admin/messages/<int:mid>")
    def admin_delete_message(mid: int):
        payload = request.get_json(silent=True) or {}
        error = _check_admin(str(payload.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        conn = _db()
        conn.execute("DELETE FROM messages WHERE id=?", (mid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "deleted": mid})

    @app.post("/api/admin/messages/<int:mid>/unpin")
    def admin_unpin_message(mid: int):
        payload = request.get_json(silent=True) or {}
        error = _check_admin(str(payload.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        conn = _db()
        conn.execute("UPDATE messages SET pinned=0 WHERE id=?", (mid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True})

    @app.post("/api/admin/tournaments/purge-examples")
    def admin_purge_example_tournaments():
        """Purge définitive des tournois d'exemple, développeur uniquement."""
        payload = request.get_json(silent=True) or {}
        if not (_token_admin(request) or _role_level(str(payload.get("admin", ""))) >= 5):
            return jsonify({"error": "Réservé au développeur."}), 403
        conn = _db()
        cur = conn.execute("DELETE FROM tournaments WHERE tag='#TBBEAST' OR title LIKE 'EXEMPLE%'")
        conn.commit()
        conn.close()
        marker = DATA_DIR / "tournament_seeded.json"
        DATA_DIR.mkdir(exist_ok=True)
        marker.write_text('{"seeded": true, "examples_removed": true}', encoding="utf-8")
        return jsonify({"ok": True, "deleted": cur.rowcount})

    @app.delete("/api/admin/tournaments/<int:tid>")
    def admin_delete_tournament(tid: int):
        admin = str(request.args.get("admin", ""))
        error = _check_admin(admin)
        if error:
            return jsonify({"error": error}), 403
        conn = _db()
        conn.execute("DELETE FROM tournaments WHERE id=?", (tid,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "deleted": tid})

    @app.post("/api/admin/kick")
    def admin_kick():
        payload = request.get_json(silent=True) or {}
        error = _check_admin(str(payload.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        actor = str(payload.get("admin", "")).strip()
        nick = str(payload.get("nick", "")).strip().lower()
        if _is_self_target(actor, nick):
            return jsonify({"error": "Vous ne pouvez pas expulser votre propre session."}), 403
        conn = _db()
        conn.execute("DELETE FROM presence WHERE lower(nick)=?", (nick,))
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "kicked": nick})

    @app.post("/api/admin/finder/refresh")
    def admin_finder_refresh():
        payload = request.get_json(silent=True) or {}
        error = _check_admin(str(payload.get("admin", "")))
        if error:
            return jsonify({"error": error}), 403
        _FINDER_CACHE["at"] = 0.0
        _FINDER_CACHE["items"] = []
        return jsonify({"ok": True})

    @app.get("/admin/")
    @app.get("/admin/<path:filename>")
    def admin_console(filename: str = "index.html"):
        return send_from_directory(ROOT / "mobile" / "www" / "admin", filename or "index.html")

    @app.get("/privacy/")
    @app.get("/privacy/<path:filename>")
    def privacy(filename: str = "index.html"):
        return send_from_directory(ROOT / "mobile" / "www" / "privacy", filename or "index.html")

    @app.get("/mobile/iphone/")
    @app.get("/mobile/iphone/<path:filename>")
    def iphone_install(filename: str = "index.html"):
        return send_from_directory(ROOT / "mobile" / "www" / "iphone", filename or "index.html")

    @app.get("/mobile/install/")
    @app.get("/mobile/install/<path:filename>")
    def install_page(filename: str = "index.html"):
        return send_from_directory(ROOT / "mobile" / "www" / "install", filename or "index.html")

    @app.get("/download/app.apk")
    def download_apk():
        folder = ROOT / "deploy_ready" / "downloads"
        if not (folder / "app.apk").exists():
            folder = ROOT / "downloads"
        return send_from_directory(
            folder, "app.apk", mimetype="application/vnd.android.package-archive",
            as_attachment=True, download_name="TheBlackBeast.apk",
        )

    @app.get("/mobile/")
    @app.get("/mobile/<path:filename>")
    def mobile(filename: str = "index.html"):
        return send_from_directory(ROOT / "mobile" / "www", filename or "index.html")

    return app


if __name__ == "__main__":
    create_online_app().run(host="0.0.0.0", port=5001)
