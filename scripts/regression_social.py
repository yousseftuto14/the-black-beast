#!/usr/bin/env python3
"""Script de non-régression social — vérifie que les fonctions de base
connexion, messagerie, présence et salons fonctionnent après toute modification.

À exécuter à chaque modification avant déploiement :
    python scripts/regression_social.py

Les flux sociaux sont testés avec un client Flask en mémoire (base temporaire) :
aucun compte réel n'est créé et aucune donnée de production n'est touchée.
"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def check_version_consistency():
    """Vérifier que version.json, build.gradle et DOCUMENTATION_TOTALE.md sont cohérents."""
    errors = []

    version_file = ROOT / "mobile" / "www" / "version.json"
    if version_file.exists():
        with open(version_file, "r", encoding="utf-8") as f:
            v = json.load(f)
        ver = str(v.get("version", "?"))
        build = int(v.get("build", 0) or 0)
        print(f"[OK] version.json : {ver}/build {build}")
    else:
        errors.append("mobile/www/version.json introuvable")
        ver, build = "?", 0

    gradle_file = ROOT / "mobile" / "android" / "app" / "build.gradle"
    if gradle_file.exists():
        content = gradle_file.read_text(encoding="utf-8")
        if f"versionName '{ver}'" in content:
            print(f"[OK] build.gradle versionName : {ver}")
        else:
            errors.append(f"build.gradle versionName != {ver}")
    else:
        errors.append("build.gradle introuvable")

    md_file = ROOT / "DOCUMENTATION_TOTALE.md"
    if md_file.exists():
        if f"Version courante : {ver} (build {build})." in md_file.read_text(encoding="utf-8"):
            print(f"[OK] DOCUMENTATION_TOTALE.md version : {ver} (build {build})")
        else:
            errors.append(f"DOCUMENTATION_TOTALE.md non alignée sur {ver}/build {build}")
    else:
        errors.append("DOCUMENTATION_TOTALE.md introuvable")

    return errors


def check_boot():
    """Lancer boot_check.py et en interpréter la sortie."""
    import subprocess
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "boot_check.py")],
        capture_output=True, text=True, cwd=str(ROOT)
    )
    print(result.stdout.strip())
    if result.returncode != 0:
        print(f"[ERREUR] boot_check.py returncode: {result.returncode} {result.stderr.strip()}")
    return result.returncode == 0


def check_tests():
    """Lancer la suite pytest complète."""
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        capture_output=True, text=True, cwd=str(ROOT)
    )
    tail = result.stdout.strip()[-500:]
    print(tail)
    return result.returncode == 0


def check_backup():
    """Vérifier la présence des fichiers clés dans la sauvegarde miroir."""
    backup_dest = Path(r"C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE")
    if not backup_dest.exists():
        print("  ⚠️ Dossier de sauvegarde introuvable :", backup_dest)
        return False
    ok = True
    for name in ("DOCUMENTATION_TOTALE.md", "MEMOIRE_CONVERSATIONS.md", "server_communaute.py"):
        present = (backup_dest / name).exists()
        print(f"  {name} {'présent' if present else 'MANQUANT'} en sauvegarde")
        ok = ok and present
    return ok


def check_social_flows():
    """Vrais tests HTTP : connexion, message, présence, salons, bot."""
    import src.online.online_app as mod
    from src.online import create_online_app

    path_names = [
        n for n in dir(mod)
        if n.isupper() and n != "ROOT" and isinstance(getattr(mod, n), Path)
    ]
    saved = {n: getattr(mod, n) for n in path_names}
    try:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for n in path_names:
                setattr(mod, n, tmp_path / n.lower())
            app = create_online_app()
            app.config["TESTING"] = True
            c = app.test_client()

            reg = c.post("/api/member/register", json={
                "nick": "TestSocial", "password": "Secret123", "email": "test@example.com"
            })
            assert reg.status_code == 201, reg.get_json()
            token = reg.get_json()["token"]
            headers = {"X-Member-Token": token}
            print("  [OK] inscription membre + session")

            assert c.get("/api/member/me", headers=headers).status_code == 200
            assert c.post("/api/member/login", json={
                "nick": "TestSocial", "password": "Secret123"
            }).status_code == 200
            print("  [OK] connexion + session valide")

            msg = c.post("/api/online/message", json={
                "nick": "TestSocial", "type": "text", "text": "Non-régression sociale"
            }, headers=headers)
            assert msg.status_code == 201, msg.get_json()
            c.post("/api/member/register", json={"nick": "Ami", "password": "Secret123"})
            state = c.get("/api/online/state?nick=Ami&after=0").get_json()
            assert any(m["nick"] == "TestSocial" for m in state["members"])
            assert any(m["text"] == "Non-régression sociale" for m in state["messages"])
            print("  [OK] présence + messagerie en direct")

            assert len(c.get("/api/online/channels").get_json()) == 5
            assert len(c.get("/api/bot/manual").get_json()) == 5
            print("  [OK] salons + manuel du bot")
            return True
    except Exception as exc:
        print(f"  [ERREUR] flux social : {exc}")
        return False
    finally:
        for n, value in saved.items():
            setattr(mod, n, value)


def main():
    print("=" * 60)
    print("SCRIPT DE NON-RÉGRESSION — Social (connexion, messagerie, présence, salons)")
    print("=" * 60)
    print()

    print("[1/5] Cohérence des versions...")
    errors = check_version_consistency()
    for e in errors:
        print("  ERREUR :", e)
    if not errors:
        print("  Aucune erreur de version détectée.")
    print()

    print("[2/5] boot_check.py...")
    boot_ok = check_boot()
    print()

    print("[3/5] Tests unitaires pytest...")
    tests_ok = check_tests()
    print()

    print("[4/5] Flux sociaux réels (client Flask en mémoire)...")
    social_ok = check_social_flows()
    print()

    print("[5/5] Sauvegarde Bureau...")
    backup_ok = check_backup()
    print()

    ok = not errors and boot_ok and tests_ok and social_ok and backup_ok
    print("=" * 60)
    print("Non-regression sociale :", "SAINE [OK]" if ok else "ANORMALE [ECHEC]")
    print("=" * 60)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
