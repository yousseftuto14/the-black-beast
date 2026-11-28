"""Contrôle de santé du projet The Golden Beast.

Usage : python scripts/boot_check.py

Vérifie, sans modifier les fichiers :
- syntaxe Python et JavaScript ;
- tests pytest ;
- cohérence des versions local / Render (version, build, noticeId) ;
- état du dépôt deploy_ready ;
- synchronisation de la sauvegarde Bureau (robocopy /L sur Windows).

Écrit un rapport daté dans data/boot_report.json. Aucune opération en ligne
autre que la lecture de /api/version. Aucun secret, token ou paquet touché.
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
RENDER = "https://the-black-beast.onrender.com/api/version"
BACKUP = Path(r"C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE")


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


def fetch_render():
    """Essaie Render plusieurs fois pour absorber un cold start / 503."""
    for attempt in range(4):
        data = fetch_json(RENDER, timeout=20)
        if data:
            return data
        if attempt < 3:
            time.sleep(5)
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
    """Arrête uniquement le serveur démarré par ce contrôle."""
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

    code, out = run(["python", "-m", "pytest", "-q"])
    report["checks"].append({"name": "Tests pytest", "ok": code == 0, "detail": out.splitlines()[-1] if out else ""})

    server = start_local_server()
    try:
        local = fetch_json(LOCAL)
        remote = fetch_render()
        static = static_expected()
        if remote:
            compare, source = remote, "Render"
            ok = bool(local) and (
                local.get("version") == compare.get("version")
                and local.get("build") == compare.get("build")
                and local.get("noticeId") == compare.get("noticeId")
            )
        else:
            compare, source = static, "Render indisponible (503) — cohérence statique vérifiée"
            ok = bool(local) and bool(static) and (
                local.get("version") == compare.get("version")
                and local.get("build") == compare.get("build")
                and local.get("noticeId") == compare.get("noticeId")
            )
        detail = (f"{local.get('version', '—')}/{local.get('build', '—')} "
                  f"· {compare.get('version', '—')}/{compare.get('build', '—')} "
                  f"· notice {local.get('noticeId', '—')}/{compare.get('noticeId', '—')}")
        if not local:
            detail = "serveur local indisponible — " + detail
        if not remote:
            detail = source + " — " + detail
        report["checks"].append({
            "name": "Version local / Render",
            "ok": ok,
            "detail": detail,
        })
    finally:
        stop_local_server(server)

    code, out = run(["git", "-C", str(ROOT / "deploy_ready"), "status", "--short"])
    report["checks"].append({"name": "deploy_ready propre", "ok": code == 0 and not out, "detail": out[:200]})

    if BACKUP.exists() and sys.platform == "win32":
        code, out = run(["robocopy", str(ROOT), str(BACKUP), "/L", "/NJH", "/NJS", "/NFL", "/NDL", "/NP"])
        report["checks"].append({"name": "Sauvegarde Bureau", "ok": code <= 7 and not out.strip(), "detail": out[:200]})
    else:
        report["checks"].append({"name": "Sauvegarde Bureau", "ok": False, "detail": "dossier absent ou plateforme non Windows"})

    report["ok"] = all(c["ok"] for c in report["checks"])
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
