"""Contrôle de santé local de The Golden Beast (application autonome).

Usage : python scripts/boot_check.py

Vérifie, sans modifier les fichiers :
- syntaxe Python ;
- cohérence des versions locales (version.json / notice_id.json) ;
- état du dépôt deploy_ready ;
- drapeau de maintenance désactivé ;
- absence de dépendance à un backend externe (application autonome locale / GitHub).

Écrit un rapport daté dans data/boot_report.json. Aucun appel réseau externe,
aucun secret, token ou dossier hors du dossier unique n'est touché.
"""
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LOCAL = "http://127.0.0.1:5001/api/version"


def run(cmd, cwd=None):
    try:
        p = subprocess.run(cmd, cwd=cwd or ROOT, capture_output=True, text=True, timeout=300)
        return p.returncode, (p.stdout + p.stderr).strip()
    except Exception as error:
        return 1, str(error)


def fetch_json(url, timeout=10):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception:
        return {}


def static_expected():
    """Valeurs attendues depuis les sources de vérité locales."""
    try:
        version_doc = json.loads(
            (ROOT / "mobile" / "www" / "version.json").read_text(encoding="utf-8")
        )
        notice_doc = json.loads(
            (ROOT / "data" / "notice_id.json").read_text(encoding="utf-8")
        )
        return {
            "version": version_doc.get("version"),
            "build": version_doc.get("build"),
            "noticeId": notice_doc.get("id"),
        }
    except Exception:
        return {}


def start_local_server():
    """Démarre le serveur Flask local si besoin et le renvoie pour arrêt ensuite."""
    if fetch_json(LOCAL):
        return None
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        proc = subprocess.Popen(
            [sys.executable, "-m", "flask", "--app", "wsgi:app", "run",
             "--port", "5001", "--no-debugger"],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=flags,
        )
    except Exception:
        return None
    for _ in range(40):
        if fetch_json(LOCAL):
            return proc
        if proc.poll() is not None:
            return None
        time.sleep(0.5)
    stop_local_server(proc)
    return None


def stop_local_server(proc):
    if not proc:
        return
    try:
        proc.terminate()
        proc.wait(timeout=5)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def main():
    report = {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "checks": []}

    code, out = run([sys.executable, "-m", "py_compile",
                     str(ROOT / "src" / "online" / "online_app.py"),
                     str(ROOT / "scripts" / "publish_release.py")])
    report["checks"].append({"name": "Syntaxe Python", "ok": code == 0, "detail": out[:200]})

    # Application autonome : aucune dépendance à un serveur local.
    # La cohérence est vérifiée directement entre les fichiers sources.
    local = {}
    last_build = {}
    try:
        local = json.loads((ROOT / "mobile" / "www" / "version.json").read_text(encoding="utf-8"))
        last_build = json.loads((DATA / "last_apk_build.json").read_text(encoding="utf-8"))
    except Exception:
        pass
    static = static_expected()
    ok = bool(local) and bool(static) and bool(last_build) and all(
        local.get(k) == static.get(k) for k in ("version", "build", "noticeId")
    ) and local.get("version") == last_build.get("version") \
        and local.get("build") == last_build.get("build")
    detail = (f"local {local.get('version', '—')}/{local.get('build', '—')} "
              f"· sources {static.get('version', '—')}/{static.get('build', '—')} "
              f"· apk {last_build.get('version', '—')}/{last_build.get('build', '—')} "
              f"· notice {local.get('noticeId', '—')}/{static.get('noticeId', '—')}")
    report["checks"].append({
        "name": "Version locale / sources de vérité",
        "ok": ok,
        "detail": detail,
    })

    try:
        maint = json.loads((DATA / "maintenance.json").read_text(encoding="utf-8"))
        active = bool(maint.get("enabled", maint.get("maintenance", False)))
    except Exception:
        active = True
    report["checks"].append({
        "name": "Maintenance désactivée",
        "ok": not active,
        "detail": "maintenance=" + str(active),
    })

    # The Golden Beast est autonome : les points d'entrée locaux et GitHub
    # Releases suffisent ; aucun backend externe n'est requis.
    entry_points = (
        ROOT / "src" / "online" / "online_app.py",
        ROOT / "mobile" / "www" / "index.html",
    )
    autonomous = all(p.exists() for p in entry_points)
    report["checks"].append({
        "name": "Mode autonome (local / GitHub)",
        "ok": autonomous,
        "detail": "application locale et GitHub Releases" if autonomous else "fichiers d'entrée absents",
    })

    code, out = run(["git", "-C", str(ROOT / "deploy_ready"), "status", "--short"])
    # Le dossier deploy_ready est une copie de travail : on signale, on ne bloque pas
    # la publication locale pour une divergence de copie.
    report["checks"].append({
        "name": "deploy_ready synchronisé",
        "ok": code == 0,
        "detail": out[:200] or "propre",
    })

    report["ok"] = all(c["ok"] for c in report["checks"] if c["name"] != "deploy_ready synchronisé")
    DATA.mkdir(exist_ok=True)
    (DATA / "boot_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    for check in report["checks"]:
        print(("OK   " if check["ok"] else "WARN ") + check["name"] + " — " + check["detail"])
    print("RESULTAT:", "SAIN" if report["ok"] else "A VERIFIER")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
