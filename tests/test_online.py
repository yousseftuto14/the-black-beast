import base64

import pytest

pytest.importorskip("flask")

from src.online import create_online_app


def client(tmp_path, monkeypatch):
    import src.online.online_app as mod

    monkeypatch.setattr(mod, "DATA_DIR", tmp_path)
    monkeypatch.setattr(mod, "UPLOAD_DIR", tmp_path / "uploads")
    monkeypatch.setattr(mod, "DB_PATH", tmp_path / "community.db")
    monkeypatch.setattr(mod, "MAINTENANCE_PATH", tmp_path / "maintenance.json")
    monkeypatch.setattr(mod, "ADMINS_PATH", tmp_path / "admins.json")
    monkeypatch.setattr(mod, "RESET_CODES_PATH", tmp_path / "reset_codes.json")
    monkeypatch.setattr(mod, "AUTH_TOKENS_PATH", tmp_path / "auth_tokens.json")
    monkeypatch.setattr(mod, "AUTH_AUDIT_PATH", tmp_path / "auth_audit.json")
    monkeypatch.setattr(mod, "SHARE_REQUESTS_PATH", tmp_path / "share_requests.json")
    monkeypatch.setattr(mod, "RATINGS_PATH", tmp_path / "ratings.json")
    monkeypatch.setattr(mod, "AMR_PATH", tmp_path / "amr_league.json")
    for name in (
        "NOTICE_ID_PATH", "UPDATES_PATH", "DEVELOPER_NOTES_PATH", "TOURNAMENT_SEED_PATH",
        "DEV_ACCESS_PATH", "ADMIN_SETTINGS_PATH", "PUBLIC_URL_PATH", "ADMIN_PASSWORD_PATH",
        "ADMIN_TOKENS_PATH", "DEV_DEVICES_PATH", "CHEF_PERMS_PATH",
    ):
        monkeypatch.setattr(mod, name, tmp_path / (name.lower().replace("_path", "") + ".json"))
    app = create_online_app()
    app.config["TESTING"] = True
    return app.test_client()


def online_state(c, nick, after=0):
    """Cr?e le compte si n?cessaire puis ouvre l'?tat de pr?sence."""
    r = c.post("/api/member/register", json={"nick": nick, "password": "Secret123"})
    return c.get(f"/api/online/state?nick={nick}&after={after}")


def auth_headers(c, nick, password="Secret123"):
    """Crée un compte membre et renvoie les en-têtes de session."""
    res = c.post("/api/member/register", json={"nick": nick, "password": password})
    if res.status_code == 409:
        res = c.post("/api/member/login", json={"nick": nick, "password": password})
    assert res.status_code in (200, 201), res.get_json()
    return {"X-Member-Token": res.get_json()["token"]}


def test_health_and_version(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    health_response = c.get("/health")
    health = health_response.get_json()
    assert health["ok"] is True
    assert health["version"] and health["dbOk"] is True
    assert "build" in health and "noticeId" in health
    assert "no-store" in health_response.headers["Cache-Control"]

    version_response = c.get("/api/version")
    version = version_response.get_json()
    assert "version" in version
    assert version["maintenance"] is False
    assert version["maintenanceState"]["maintenance"] is False
    assert "no-store" in version_response.headers["Cache-Control"]


def test_live_status_synced_on_public_host(tmp_path, monkeypatch):
    """Le suivi ne doit pas dépendre d'un auto-appel bloqué sur l'hébergement public."""
    import src.online.online_app as mod

    c = client(tmp_path, monkeypatch)
    monkeypatch.setattr(
        mod, "_public_server_base", lambda: "https://example.invalid"
    )

    def blocked(*args, **kwargs):
        raise OSError("auto-appel réseau indisponible")

    monkeypatch.setattr(mod.urllib.request, "urlopen", blocked)
    data = c.get(
        "/api/live/status", base_url="https://example.invalid"
    ).get_json()
    assert data["localVersion"]
    assert data["remoteVersion"] == data["localVersion"]
    assert data["remoteNoticeId"] == data["localNoticeId"]
    assert data["synced"] is True


def test_presence_and_text_message(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    state = online_state(c, "Youssef").get_json()
    assert any(m["nick"] == "Youssef" for m in state["members"])

    res = c.post("/api/online/message", json={"nick": "Youssef", "type": "text", "text": "Salut!"},
                 headers=auth_headers(c, "Youssef"))
    assert res.status_code == 201
    state = online_state(c, "Ami").get_json()
    assert state["messages"][0]["text"] == "Salut!"


def test_image_and_voice_upload(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    data = base64.b64encode(b"fake-image-bytes").decode()
    res = c.post("/api/online/message", json={
        "nick": "Youssef", "type": "image", "data": data,
        "mime": "image/png", "name": "photo.png"
    }, headers=auth_headers(c, "Youssef"))
    assert res.status_code == 201
    state = online_state(c, "Ami").get_json()
    msg = state["messages"][0]
    assert msg["type"] == "image" and msg["file"].endswith(".png")
    assert c.get("/uploads/" + msg["file"]).status_code == 200


def test_reset_requires_developer_approval(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    c.post("/api/member/register", json={"nick": "Ami", "password": "Ancien123"})
    oubli = c.post("/api/member/forgot", json={"nick": "Ami", "deviceId": "dev-test", "ip": "127.0.0.1"})
    assert oubli.status_code == 200
    assert oubli.get_json().get("status") == "pending"
    assert "code" not in oubli.get_json()

    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    liste = c.get("/api/member/reset/list", headers=headers).get_json()["requests"]
    assert len(liste) == 1 and liste[0]["status"] == "pending"
    demande = liste[0]

    bloque = c.post("/api/member/reset-confirm", json={
        "nick": "Ami", "code": demande["code"], "password": "Nouveau123", "deviceId": "dev-test"
    })
    assert bloque.status_code == 403
    avis = c.post("/api/member/reset-decide", json={
        "id": demande["id"], "approve": True, "admin": "Youssef"
    }, headers=headers)
    assert avis.status_code == 200

    ok = c.post("/api/member/reset-confirm", json={
        "nick": "Ami", "code": demande["code"], "password": "Nouveau123", "deviceId": "dev-test"
    })
    assert ok.status_code == 200
    assert c.post("/api/member/login", json={"nick": "Ami", "password": "Nouveau123"}).status_code == 200


def test_maintenance_toggle(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    assert c.get("/api/maintenance").get_json()["maintenance"] is False
    c.post("/api/maintenance", json={"admin": "Youssef", "maintenance": True, "message": "Patch en cours"})
    assert c.get("/api/maintenance").get_json()["maintenance"] is True
    assert c.get("/api/version").get_json()["maintenanceState"]["message"] == "Patch en cours"
    assert online_state(c, "Youssef").get_json()["maintenanceState"]["maintenance"] is True
    res = c.post("/api/maintenance", json={"admin": "Intrus", "maintenance": False})
    assert res.status_code == 403


def test_master_class_endpoints(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    assert len(c.get("/api/online/channels").get_json()) == 5
    assert len(c.get("/api/bot/manual").get_json()) == 5
    reply = c.post("/api/bot/command", json={"nick": "Ami", "command": "/aide"}).get_json()
    assert "Manuel" in reply["reply"]
    res = c.post("/api/tournaments", json={
        "author": "Youssef", "title": "Master Cup", "tag": "#MASTER1", "capacity": 50
    })
    assert res.status_code == 201
    tournaments = c.get("/api/tournaments").get_json()
    assert any(t["title"] == "Master Cup" for t in tournaments)
    assert not any(t.get("tag") == "#TBBEAST" for t in tournaments)
    link = c.post("/api/deck/deeplink", json={"cards": [26000000, 26000001]}).get_json()
    assert link["url"].startswith("https://link.clashroyale.com/deck/fr?deck=")
    qr = c.get("/api/deck/qr?url=" + link["url"])
    assert qr.status_code == 200 and qr.data[:4] == b"\x89PNG"


def test_admin_ban_and_mute(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    ami = auth_headers(c, "Ami")
    c.post("/api/online/message", json={"nick": "Ami", "type": "text", "text": "Bonjour"}, headers=ami)
    res = c.post("/api/online/admin/mute", json={"admin": "Youssef", "target": "Ami", "minutes": 5})
    assert res.status_code == 200
    blocked = c.post("/api/online/message", json={"nick": "Ami", "type": "text", "text": "Test"}, headers=ami)
    assert blocked.status_code == 403
    res = c.post("/api/online/admin/ban", json={"admin": "Youssef", "target": "Ami"})
    assert res.status_code == 200
    state = online_state(c, "Ami")
    assert state.status_code == 403
    res = c.post("/api/online/admin/promote", json={"admin": "Youssef", "target": "Ami"})
    assert res.status_code == 200



def test_email_verification_and_magic_login(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    reg = c.post("/api/member/register", json={
        "nick": "MailUser", "password": "Secret123", "email": "mail@example.com"
    }, headers=headers)
    assert reg.status_code == 201, reg.get_json()
    verify_token = reg.get_json()["devToken"]

    assert c.get("/api/auth/config").get_json()["methods"] == ["password"]
    ok = c.post("/api/auth/email/verify", json={"token": verify_token, "purpose": "verify"})
    assert ok.status_code == 200 and ok.get_json()["verified"] is True
    assert c.post("/api/auth/email/verify", json={"token": verify_token, "purpose": "verify"}).status_code == 400

    req = c.post("/api/auth/email/request", json={
        "email": "mail@example.com", "purpose": "login"
    }, headers=headers)
    assert req.status_code == 200, req.get_json()
    token = req.get_json()["devToken"]
    assert token
    login = c.post("/api/auth/email/verify", json={"token": token, "purpose": "login"})
    assert login.status_code == 200, login.get_json()
    assert login.get_json()["nick"] == "MailUser"
    assert c.post("/api/auth/email/verify", json={"token": token, "purpose": "login"}).status_code == 400


def test_email_link_can_reset_password(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    reg = c.post("/api/member/register", json={
        "nick": "ResetMail", "password": "Ancien123", "email": "reset@example.com"
    }, headers=headers).get_json()
    c.post("/api/auth/email/verify", json={"token": reg["devToken"], "purpose": "verify"})

    req = c.post("/api/auth/email/request", json={
        "email": "reset@example.com", "purpose": "reset"
    }, headers=headers).get_json()
    verified = c.post("/api/auth/email/verify", json={
        "token": req["devToken"], "purpose": "reset"
    }).get_json()
    ticket = verified["resetTicket"]
    changed = c.post("/api/auth/email/reset", json={
        "ticket": ticket, "password": "Nouveau123"
    })
    assert changed.status_code == 200, changed.get_json()
    assert c.post("/api/auth/email/reset", json={"ticket": ticket, "password": "Autre123"}).status_code == 400
    assert c.post("/api/member/login", json={"nick": "ResetMail", "password": "Nouveau123"}).status_code == 200


def test_google_login_disabled_without_credentials(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    assert c.get("/api/auth/google/url").status_code == 503
    assert c.post("/api/auth/google/finish", json={"ticket": "inconnu"}).status_code == 400



def test_arena_antidote_delete_leave_and_clear(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    created = c.post("/api/brackets", json={"title": "Ar?ne test", "mode": "1v1", "nick": "Youssef"})
    assert created.status_code == 201
    bid = created.get_json()["id"]
    c.post("/api/brackets/" + str(bid) + "/join", json={"nick": "Ami"})

    assert c.post("/api/brackets/admin/leave", json={"id": bid, "nick": "Ami"}, headers=headers).status_code == 200
    detail = c.get("/api/brackets/" + str(bid)).get_json()
    assert all(e["nick"] != "Ami" for e in detail["entries"])

    assert c.post("/api/brackets/admin/delete", json={"id": bid}, headers=headers).status_code == 200
    assert c.get("/api/brackets/" + str(bid)).status_code == 404

    c.post("/api/brackets", json={"title": "Autre", "mode": "1v1", "nick": "Youssef"})
    assert c.post("/api/brackets/admin/clear-all", json={}, headers=headers).status_code == 200
    assert c.get("/api/brackets").get_json() == []

    assert c.post("/api/brackets/admin/clear-all", json={}).status_code == 403



def test_admin_cannot_kick_or_block_self(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    online_state(c, "Youssef")
    online_state(c, "Ami")

    blocked = c.post("/api/admin/kick", json={"admin": "Youssef", "nick": "Youssef"}, headers=headers)
    assert blocked.status_code == 403, blocked.get_json()
    assert "vous-meme" in blocked.get_json()["error"].lower() or "propre session" in blocked.get_json()["error"].lower()

    blocked2 = c.post("/api/online/admin/kick", json={"admin": "Youssef", "target": "Youssef"}, headers=headers)
    assert blocked2.status_code == 403
    for action in ("ban", "mute"):
        assert c.post("/api/online/admin/" + action, json={"admin": "Youssef", "target": "Youssef"}, headers=headers).status_code == 403

    ok = c.post("/api/online/admin/kick", json={"admin": "Youssef", "target": "Ami"}, headers=headers)
    assert ok.status_code == 200, ok.get_json()


def test_presence_ping_refresh_and_reset(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    online_state(c, "Ami")
    assert c.post("/api/online/ping", json={"nick": "Ami"}).status_code == 200

    r = c.post("/api/online/admin/presence/refresh", json={"admin": "Youssef"}, headers=headers)
    assert r.status_code == 200, r.get_json()
    assert r.get_json()["count"] >= 1
    assert any(m["nick"] == "Ami" for m in r.get_json()["members"])

    reset = c.post("/api/online/admin/presence/reset", json={"admin": "Youssef"}, headers=headers)
    assert reset.status_code == 200
    assert c.post("/api/online/admin/presence/refresh", json={}).status_code == 403



def test_maintenance_major_block_flag(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    on = c.post("/api/maintenance", json={
        "maintenance": True, "full": True, "message": "THE GOLDEN BEAST est en maintenance"
    }, headers=headers)
    assert on.status_code == 200 and on.get_json()["full"] is True
    off = c.post("/api/maintenance", json={
        "maintenance": False, "full": False, "message": "THE GOLDEN BEAST est en maintenance"
    }, headers=headers)
    assert off.status_code == 200 and off.get_json()["full"] is False



def test_arena_slots_lock_leave_and_live_fighting(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    created = c.post("/api/brackets", json={"title": "Ar?ne test", "mode": "1v1", "nick": "JoueurA"})
    assert created.status_code == 201
    bid = created.get_json()["id"]

    j = c.post("/api/brackets/" + str(bid) + "/join", json={"nick": "JoueurB", "slot": 3})
    assert j.status_code == 200 and j.get_json()["slot"] == 3, j.get_json()
    takeimport base64

import pytest

pytest.importorskip("flask")

from src.online import create_online_app


def client(tmp_path, monkeypatch):
    import src.online.online_app as mod

    monkeypatch.setattr(mod, "DATA_DIR", tmp_path)
    monkeypatch.setattr(mod, "UPLOAD_DIR", tmp_path / "uploads")
    monkeypatch.setattr(mod, "DB_PATH", tn = c.post("/api/brackets/" + str(bid) + "/join", json={"nick": "JoueurC", "slot": 3})
    assert taken.status_code == 409

    online_state(c, "JoueurA")
    online_state(c, "JoueurB")
    assert c.post("/api/brackets/" + str(bid) + "/lock", json={"nick": "JoueurA"}).status_code == 200
    second = c.post("/api/brackets/" + str(bid) + "/lock", json={"nick": "JoueurB"})
    assert second.status_code == 200 and second.get_json()["fighting"] is True, second.get_json()
    listed = c.get("/api/brackets").get_json()
    row = next(x for x in listed if x["id"] == bid)
    assert row["fighting"] is True and row["locked"] == 2

    left = c.post("/api/brackets/" + str(bid) + "/leave", json={"nick": "JoueurB"})
    assert left.status_code == 200 and left.get_json()["left"] is True
    detail = c.get("/api/brackets/" + str(bid)).get_json()
    assert all(e["nick"] != "B" for e in detail["entries"])
    assert detail["fighting"] is False

    c.post("/api/brackets/" + str(bid) + "/lock", json={"nick": "JoueurA"})
    reset = c.post("/api/brackets/" + str(bid) + "/reset", json={"admin": "Youssef"}, headers=headers)
    assert reset.status_code == 200
    detail = c.get("/api/brackets/" + str(bid)).get_json()
    assert detail["status"] == "open" and all(not e["locked"] for e in detail["entries"])



def test_admin_settings_merge_preserves_existing_keys(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    first = c.post("/api/admin/settings", json={
        "admin": "Youssef", "accent": "#123456", "welcome": "Bienvenue chez nous"
    }, headers=headers)
    assert first.status_code == 200
    second = c.post("/api/admin/settings", json={
        "admin": "Youssef", "accent": "#abcdef"
    }, headers=headers)
    assert second.status_code == 200
    data = c.get("/api/admin/settings?admin=Youssef", headers=headers).get_json()
    assert data["accent"] == "#abcdef"
    assert data["welcome"] == "Bienvenue chez nous"
    assert "Clash Royale API" in data["bannerText"]


def test_maintenance_toggle_is_reversible_and_preserves_message(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    on = c.post("/api/maintenance", json={
        "maintenance": True, "full": True, "message": "Intervention en cours"
    }, headers=headers)
    assert on.status_code == 200 and on.get_json()["maintenance"] is True
    assert on.get_json()["full"] is True and on.get_json()["message"] == "Intervention en cours"

    off = c.post("/api/maintenance", json={"maintenance": False}, headers=headers)
    data = off.get_json()
    assert data["maintenance"] is False and data["full"] is False
    assert data["message"] == "Intervention en cours"

    again = c.post("/api/maintenance", json={"maintenance": True}, headers=headers)
    assert again.get_json()["message"] == "Intervention en cours"
    assert c.get("/api/maintenance").get_json()["maintenance"] is True


def test_presence_requires_account_and_assigns_default_nick(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    denied = c.get("/api/online/state?nick=SansCompte&after=0")
    assert denied.status_code == 403
    assert "compte" in denied.get_json()["error"].lower()

    created = c.post("/api/member/register", json={"password": "Secret123"})
    assert created.status_code == 201, created.get_json()
    body = created.get_json()
    assert body["nick"].startswith("Membre-")
    assert body.get("generatedPassword")
    assert online_state(c, body["nick"]).status_code == 200



def test_demo_accounts_hidden_from_members_and_visible_to_dev(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    created = c.post("/api/member/register", json={
        "nick": "DemoUser", "password": "Secret123", "demo": True
    })
    assert created.status_code == 201 and created.get_json()["demo"] is False
    marked = c.post("/api/member/demo", json={
        "admin": "Youssef", "nick": "DemoUser", "demo": True
    }, headers=headers)
    assert marked.status_code == 200 and marked.get_json()["demo"] is True
    real = auth_headers(c, "RealUser")
    online_state(c, "DemoUser")
    online_state(c, "RealUser")

    member_view = c.get("/api/online/state?after=0", headers=real).get_json()["members"]
    assert all(m["nick"] != "DemoUser" for m in member_view)
    assert all("ip" not in m for m in member_view)

    dev_view = c.get("/api/online/state?after=0", headers=headers).get_json()["members"]
    demo = next(m for m in dev_view if m["nick"] == "DemoUser")
    assert demo["demo"] is True and "ip" in demo

    toggled = c.post("/api/member/demo", json={
        "admin": "Youssef", "nick": "DemoUser", "demo": False
    }, headers=headers)
    assert toggled.status_code == 200
    after = c.get("/api/online/state?after=0", headers=headers).get_json()["members"]
    assert next(m for m in after if m["nick"] == "DemoUser")["demo"] is False


def test_client_ip_from_proxy_header_and_no_member_leak(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    dev_headers = {"X-Admin-Token": dev["token"], "X-Forwarded-For": "203.0.113.9, 10.0.0.1"}
    c.post("/api/member/register", json={"nick": "IPUser", "password": "Secret123"})
    c.get("/api/online/state?nick=IPUser&after=0", headers=dev_headers)
    c.post("/api/online/ping", json={"nick": "IPUser"}, headers=dev_headers)

    refresh = c.post("/api/online/admin/presence/refresh", json={
        "admin": "Youssef"
    }, headers=dev_headers)
    assert refresh.status_code == 200
    entry = next(m for m in refresh.get_json()["members"] if m["nick"] == "IPUser")
    assert entry["ip"] == "203.0.113.9"

    member = auth_headers(c, "PlainUser")
    online_state(c, "PlainUser")
    plain = c.get("/api/online/state?after=0", headers=member).get_json()["members"]
    own = next(m for m in plain if m["nick"] == "PlainUser")
    assert "ip" not in own



def test_message_deletion_propagates_to_all_clients(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    h = auth_headers(c, "Auteur")
    sent = c.post("/api/online/message", json={
        "nick": "Auteur", "type": "text", "text": "A supprimer"
    }, headers=h)
    assert sent.status_code == 201
    mid = c.get("/api/online/state?after=0").get_json()["messages"][-1]["id"]

    deleted = c.post("/api/online/admin/delete", json={"id": mid}, headers=headers)
    assert deleted.status_code == 200
    state = c.get("/api/online/state?after=0").get_json()
    assert all(m["id"] != mid for m in state["messages"])
    assert mid in state["deletedIds"]

    purged = c.post("/api/online/admin/delete-all", json={"confirm": True}, headers=headers)
    assert purged.status_code == 200
    state = c.get("/api/online/state?after=0").get_json()
    assert state["messages"] == [] and state["purgeAt"] > 0


def test_demo_purge_removes_only_demo_accounts(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    c.post("/api/member/register", json={"nick": "Officiel", "password": "Secret123"})
    c.post("/api/member/register", json={"nick": "Fictif", "password": "Secret123"})
    marked = c.post("/api/member/demo", json={
        "admin": "Youssef", "nick": "Fictif", "demo": True
    }, headers=headers)
    assert marked.status_code == 200
    purged = c.post("/api/member/demo/purge", json={"admin": "Youssef"}, headers=headers)
    assert purged.status_code == 200 and purged.get_json()["removed"] == 1
    assert c.post("/api/member/login", json={"nick": "Officiel", "password": "Secret123"}).status_code == 200
    assert c.post("/api/member/login", json={"nick": "Fictif", "password": "Secret123"}).status_code in (401, 404)



def test_external_apk_old_notice_id_resyncs_deletion_and_download(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    old_notice = "2026-11-27-v2.2.6-b91"

    h = auth_headers(c, "OldApkUser")
    sent = c.post("/api/online/message", json={
        "nick": "OldApkUser", "type": "text", "text": "a retirer_old_notice"
    }, headers=h)
    assert sent.status_code == 201
    mid = [m["id"] for m in c.get("/api/online/state?after=0").get_json()["messages"]
           if m["text"] == "a retirer_old_notice"][-1]
    removed = c.post("/api/online/admin/delete", json={"id": mid}, headers=headers)
    assert removed.status_code == 200

    version = c.get("/api/version").get_json()
    assert tuple(int(x) for x in version["version"].split(".")) > (2, 2, 6)
    assert version["noticeId"] != old_notice

    state = c.get("/api/online/state?after=0").get_json()
    assert all(m["id"] != mid for m in state["messages"])
    assert mid in state["deletedIds"]

    page = c.get("/mobile/install/")
    assert page.status_code == 200
    assert b"releases/latest" in page.data
    assert b"/mobile/version.json" in page.data
    assert c.get("/mobile/version.json").get_json()["version"] == version["version"]


def test_apk_build_metadata_stays_behind_current_source(tmp_path, monkeypatch):
    import json as _json
    from pathlib import Path as _Path
    root = _Path(__file__).resolve().parent.parent
    current = _json.loads((root / "mobile" / "www" / "version.json").read_text(encoding="utf-8"))
    last_path = root / "data" / "last_apk_build.json"
    assert last_path.exists()
    last = _json.loads(last_path.read_text(encoding="utf-8"))
    assert int(last["build"]) <= int(current["build"])
    assert tuple(int(x) for x in str(last["version"]).split(".")) <= tuple(int(x) for x in str(current["version"]).split("."))



def test_voice_message_delete_removes_file_and_propagates(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    sent = c.post("/api/online/message", json={
        "nick": "Youssef", "type": "voice", "data": "RkFLRUFVRElP",
        "mime": "audio/webm", "name": "voice.webm"
    }, headers=headers)
    assert sent.status_code == 201
    messages = c.get("/api/online/state?after=0").get_json()["messages"]
    voice = next(m for m in messages if m["type"] == "voice")
    upload = tmp_path / "uploads" / voice["file"]
    assert upload.exists()

    deleted = c.post("/api/online/admin/delete", json={"id": voice["id"]}, headers=headers)
    assert deleted.status_code == 200
    assert not upload.exists()
    state = c.get("/api/online/state?after=0").get_json()
    assert all(m["id"] != voice["id"] for m in state["messages"])
    assert voice["id"] in state["deletedIds"]



def test_members_deduplicated_and_old_ghosts_filtered(tmp_path, monkeypatch):
    import sqlite3
    import time as _time
    c = client(tmp_path, monkeypatch)
    online_state(c, "DupUser")
    now = _time.time()
    conn = sqlite3.connect(tmp_path / "community.db")
    conn.execute(
        "INSERT OR REPLACE INTO presence(nick,last_seen,first_seen,ip) VALUES(?,?,?,?)",
        ("DUPUSER", now, now, "1.2.3.4")
    )
    conn.execute(
        "INSERT INTO presence(nick,last_seen,first_seen,ip) VALUES(?,?,?,?)",
        ("GhostOld", now - 90000, now - 90000, "")
    )
    conn.commit()
    conn.close()
    members = c.get("/api/online/state?after=0").get_json()["members"]
    nicks = [m["nick"] for m in members]
    assert sum(1 for n in nicks if n.lower() == "dupuser") == 1
    assert "GhostOld" not in nicks


def test_admin_kick_and_delete_member_with_self_protection(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    auth_headers(c, "Victim")
    online_state(c, "Victim")

    kicked = c.post("/api/member/kick", json={"admin": "Youssef", "nick": "Victim"}, headers=headers)
    assert kicked.status_code == 200
    assert all(m["nick"] != "Victim" for m in c.get("/api/online/state?after=0").get_json()["members"])
    assert c.post("/api/member/login", json={"nick": "Victim", "password": "Secret123"}).status_code == 200

    deleted = c.post("/api/member/delete", json={
        "admin": "Youssef", "nick": "Victim", "confirm": True
    }, headers=headers)
    assert deleted.status_code == 200
    assert c.post("/api/member/login", json={"nick": "Victim", "password": "Secret123"}).status_code in (401, 404)

    blocked = c.post("/api/member/delete", json={
        "admin": "Youssef", "nick": "Youssef", "confirm": True
    }, headers=headers)
    assert blocked.status_code == 403



def test_official_nickname_unique_and_preserved_on_rejoin(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    first = c.post("/api/member/register", json={"nick": "UniqueUser", "password": "Secret123"})
    assert first.status_code == 201 and first.get_json()["nick"] == "UniqueUser"
    duplicate = c.post("/api/member/register", json={"nick": "uniqueuser", "password": "Secret123"})
    assert duplicate.status_code == 409

    login = c.post("/api/member/login", json={"nick": "UNIQUEUSER", "password": "Secret123"})
    assert login.status_code == 200 and login.get_json()["nick"] == "UniqueUser"

    online = c.get("/api/online/state?nick=uniqueuser&after=0").get_json()["members"]
    official = [m["nick"] for m in online if m["nick"].lower() == "uniqueuser"]
    assert official == ["UniqueUser"]

    left = c.post("/api/online/leave", json={"nick": "UNIQUEUSER"})
    assert left.status_code == 200 and left.get_json()["left"] is True
    assert all(m["nick"].lower() != "uniqueuser"
               for m in c.get("/api/online/state?after=0").get_json()["members"])

    again = c.get("/api/online/state?nick=UniqueUser&after=0").get_json()["members"]
    assert [m["nick"] for m in again if m["nick"].lower() == "uniqueuser"] == ["UniqueUser"]


def test_members_see_admin_online_and_admin_sees_members(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    online_state(c, "Youssef")
    h = auth_headers(c, "AmiVisuel")
    online_state(c, "AmiVisuel")

    member_view = c.get("/api/online/state?after=0", headers=h).get_json()["members"]
    assert any(m["nick"] == "Youssef" for m in member_view)
    assert any(m["nick"] == "AmiVisuel" for m in member_view)

    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    admin_view = c.get("/api/online/state?after=0", headers={"X-Admin-Token": dev["token"]}).get_json()["members"]
    nicks = [m["nick"] for m in admin_view]
    assert nicks.count("AmiVisuel") == 1
    assert "Youssef" in nicks

    c.post("/api/online/leave", json={"nick": "AmiVisuel"})
    after = c.get("/api/online/state?after=0", headers={"X-Admin-Token": dev["token"]}).get_json()["members"]
    assert all(m["nick"] != "AmiVisuel" for m in after)



def test_member_approve_and_sessions_reset(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    h = auth_headers(c, "ApprovedUser")
    online_state(c, "ApprovedUser")

    approved = c.post("/api/member/approve", json={
        "admin": "Youssef", "nick": "ApprovedUser"
    }, headers=headers)
    assert approved.status_code == 200 and approved.get_json()["approved"] is True
    member = next(m for m in c.get("/api/online/state?after=0", headers=headers).get_json()["members"]
                  if m["nick"] == "ApprovedUser")
    assert member["approved"] is True

    blocked = c.post("/api/member/approve", json={
        "admin": "Youssef", "nick": "Youssef"
    }, headers=headers)
    assert blocked.status_code == 403

    reset = c.post("/api/member/sessions/reset", json={"admin": "Youssef"}, headers=headers)
    assert reset.status_code == 200
    assert reset.get_json()["sessions"] >= 1
    assert c.get("/api/member/me", headers=h).status_code == 401
    assert all(m["nick"] != "ApprovedUser"
               for m in c.get("/api/online/state?after=0", headers=headers).get_json()["members"])


def test_amr_admin_remove_and_reset(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    for nick in ("Alice", "Bob", "Carole"):
        assert c.post("/api/amr/join", json={"nick": nick, "tag": "#ABC"}).status_code == 201

    # Accès réservé au développeur (ni token ni admin).
    assert c.post("/api/amr/admin/remove", json={"nick": "Bob"}).status_code == 403
    assert c.post("/api/amr/admin/reset", json={}).status_code == 403

    # Pseudo vide -> 400, joueur inconnu -> 404.
    assert c.post("/api/amr/admin/remove", json={"admin": "Youssef", "nick": "   "}).status_code == 400
    assert c.post("/api/amr/admin/remove", json={"admin": "Youssef", "nick": "Personne"}).status_code == 404

    # Suppression insensible à la casse, matches reconstruits et état persisté.
    removed = c.post("/api/amr/admin/remove", json={"admin": "Youssef", "nick": "bOb"})
    assert removed.status_code == 200
    state = removed.get_json()
    assert [p["nick"] for p in state["players"]] == ["Alice", "Carole"]
    assert any(m.get("id") == "b1" for m in state["matches"])
    assert [p["nick"] for p in c.get("/api/amr/state").get_json()["players"]] == ["Alice", "Carole"]

    # Reset intégral : la totalité des joueurs disparaît (nick ignoré).
    reset = c.post("/api/amr/admin/reset", json={"admin": "Youssef", "nick": "Alice"})
    assert reset.status_code == 200
    state = reset.get_json()
    assert state["players"] == []
    assert c.get("/api/amr/state").get_json() == state


# ---------------------------------------------------------------------------
# Diagnostic développeur (idées 207-222, 271, 324)
# ---------------------------------------------------------------------------

def _dev_headers(c):
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    return {"X-Admin-Token": dev["token"]}


def test_dev_online_endpoints_require_admin_token(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    for path in ("/api/online/dev/state", "/api/online/dev/log", "/api/online/dev/cleanup"):
        res = c.post(path, json={})
        assert res.status_code == 403, path
        assert "développeur" in res.get_json()["error"].lower()


def test_dev_online_state_users_export_duplicates_and_private_ip(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    headers = _dev_headers(c)
    for nick in ("Alice", "Bob"):
        assert c.post("/api/member/register", json={"nick": nick, "password": "Secret123"}).status_code == 201
    # Les deux connexions partagent la même IP publique (dernière valeur valide du XFF).
    for nick in ("Alice", "Bob"):
        res = c.get(
            f"/api/online/state?nick={nick}&after=0",
            headers={"X-Forwarded-For": "8.8.8.8, 10.0.0.1"},
        )
        assert res.status_code == 200

    res = c.post("/api/online/dev/state", json={
        "export": "json", "nick": "Alice", "privateIp": "192.168.1.20",
    }, headers=headers)
    assert res.status_code == 200, res.get_json()
    data = res.get_json()
    assert "at" in data and "users" in data and "export" in data and "duplicateIps" in data
    assert "history" in data and "viewerIp" in data
    assert data["count"] >= 2
    users = {u["nick"]: u for u in data["users"]}
    assert {"Alice", "Bob"}.issubset(users)
    alice = users["Alice"]
    assert alice["ipPublic"] == "8.8.8.8"
    assert alice["ipPrivate"] == "192.168.1.20"
    assert alice["ipPrivateType"] == "IPv4/private"
    assert alice["ipType"] in ("IPv4/public", "IPv4/private", "IPv6/public", "IPv6/private")
    assert users["Bob"]["ipPrivate"] == "absent"
    for key in ("role", "state", "connectedAt", "lastSeen"):
        assert key in alice
    assert "8.8.8.8" in data["duplicateIps"]
    assert '"nick": "Alice"' in data["export"]


def test_dev_online_state_rejects_invalid_ips(tmp_path, monkeypatch):
    import sqlite3
    import time as _time

    c = client(tmp_path, monkeypatch)
    headers = _dev_headers(c)
    c.get("/health")  # initialise la base avant l'accès sqlite direct
    now = _time.time()
    conn = sqlite3.connect(tmp_path / "community.db")
    conn.execute(
        "INSERT INTO presence(nick,last_seen,first_seen,ip) VALUES(?,?,?,?)",
        ("BadIP", now, now, "not-an-ip"),
    )
    conn.commit()
    conn.close()

    res = c.post("/api/online/dev/state", json={
        "nick": "BadIP", "privateIp": "999.999.999.999",
    }, headers={
        **headers,
        "X-Forwarded-For": "999.999.999.999",
        "X-Real-IP": "also-bad",
    }, environ_base={"REMOTE_ADDR": "garbage"})
    assert res.status_code == 200
    data = res.get_json()
    assert data["viewerIp"] == "absent"
    bad = next(u for u in data["users"] if u["nick"] == "BadIP")
    assert bad["ipPublic"] == "absent"
    assert bad["ipPrivate"] == "absent"
    assert bad["ipType"] == "absent"


def test_dev_online_log_bounded_and_clear(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    headers = _dev_headers(c)
    for i in range(105):
        res = c.post("/api/online/dev/log", json={
            "nick": f"User{i}", "event": "join" if i % 2 else "leave",
            "reason": "test", "ip": "8.8.8.8" if i % 2 else "not-an-ip",
        }, headers=headers)
        assert res.status_code == 200
    entries = res.get_json()["entries"]
    assert len(entries) == 100
    assert all(entry["ip"] != "not-an-ip" for entry in entries)
    assert all("at" in entry and "event" in entry for entry in entries)

    refused = c.post("/api/online/dev/log", json={"clear": True}, headers=headers)
    assert refused.status_code == 400
    cleared = c.post("/api/online/dev/log", json={
        "clear": True, "confirm": True,
    }, headers=headers)
    assert cleared.status_code == 200 and cleared.get_json()["count"] == 0
    assert c.post("/api/online/dev/state", json={}, headers=headers).get_json()["history"] == []


def test_dev_online_cleanup_removes_stale_presence_and_orphans_idempotently(tmp_path, monkeypatch):
    import sqlite3
    import time as _time

    c = client(tmp_path, monkeypatch)
    headers = _dev_headers(c)
    online_state(c, "Ami")
    now = _time.time()
    conn = sqlite3.connect(tmp_path / "community.db")
    conn.execute(
        "INSERT INTO presence(nick,last_seen,first_seen,ip) VALUES(?,?,?,?)",
        ("Ghost", now - 90000, now - 90000, "8.8.8.8"),
    )
    conn.commit()
    conn.close()
    c.post("/api/online/dev/log", json={"nick": "Ami", "event": "join"}, headers=headers)
    c.post("/api/online/dev/log", json={"nick": "Inconnu", "event": "join"}, headers=headers)

    first = c.post("/api/online/dev/cleanup", json={}, headers=headers)
    assert first.status_code == 200, first.get_json()
    data = first.get_json()
    assert data["presenceRemoved"] == 1 and data["logsRemoved"] == 1
    assert data["removed"] == 2

    again = c.post("/api/online/dev/cleanup", json={}, headers=headers)
    assert again.status_code == 200
    assert again.get_json()["removed"] == 0
    history = c.post("/api/online/dev/state", json={}, headers=headers).get_json()["history"]
    assert [entry["nick"] for entry in history] == ["Ami"]


def test_public_online_state_never_exposes_dev_ip_fields(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    h = auth_headers(c, "PublicUser")
    online_state(c, "PublicUser")
    for headers in ({}, h):
        data = c.get("/api/online/state?after=0", headers=headers).get_json()
        assert "ipPublic" not in data and "ipPrivate" not in data
        assert "duplicateIps" not in data and "history" not in data and "export" not in data
        own = next(m for m in data["members"] if m["nick"] == "PublicUser")
        assert "ipPublic" not in own and "ipPrivate" not in own



def test_native_direct_update_never_falls_back_to_site(tmp_path, monkeypatch):
    """Regression: option 1 stays inside the app; option 2 opens github.io first."""
    from pathlib import Path as _Path

    root = _Path(__file__).resolve().parent.parent
    js = (root / "mobile" / "www" / "js" / "app.js").read_text(encoding="utf-8")
    html = (root / "mobile" / "www" / "index.html").read_text(encoding="utf-8")
    java = (root / "mobile" / "android" / "app" / "src" / "main" / "java" /
            "com" / "youssef" / "clashintel" / "MainActivity.java").read_text(encoding="utf-8")

    start = js.index("async function startDirectUpdate(")
    end = js.index("async function startNativeUpdate(", start)
    body = js[start:end]
    # The only allowed external link is the browser-only branch (no AndroidBridge).
    assert body.count("openExternalUrl(") == 1
    assert "if (!window.AndroidBridge)" in body
    assert "openExternalUrl(url)" in body
    assert "githubReleasesUrl()" not in body
    assert "openApkLink()" not in body
    assert "siteDownloadsUrl()" not in body
    assert "downloadUpdate" in body
    assert "downloadStatus" in body
    assert "installUpdate" in body

    for marker in ("upGithub", "aboutUpdateGithub", "aboutAndroidGithub", "aboutIosGithub"):
        pos = js.index("const " + marker)
        assert "siteDownloadsUrl()" in js[pos:pos + 420]

    assert "siteTelechargements" in js
    assert "golden-beast-downloads.html" in js
    assert "about-update-direct" in html
    assert "about-update-github" in html
    assert "canRequestPackageInstalls" in java
    assert "ACTION_MANAGE_UNKNOWN_APP_SOURCES" in java



def test_b118_bandeau_et_fallback_hors_ligne():
    from pathlib import Path as _Path
    root = _Path(__file__).resolve().parent.parent
    js = (root / "mobile" / "www" / "js" / "app.js").read_text(encoding="utf-8")
    start = js.index("function showUpdateNotice(")
    end = js.index("function ", start + 20)
    bandeau = js[start:end]
    early = bandeau[:900]
    assert "if (!isNew)" in early
    assert "noticeEl.classList.add('hidden')" in early
    assert "version-local-hors-ligne" in js
    assert "Hors ligne : version locale vérifiée" in js


def test_b118_bouton_manuel_ne_dit_plus_impossible_sur_fallback():
    from pathlib import Path as _Path
    root = _Path(__file__).resolve().parent.parent
    js = (root / "mobile" / "www" / "js" / "app.js").read_text(encoding="utf-8")
    start = js.index("const btnCheckUpdates")
    end = js.index("function showUpdateCta", start)
    btn = js[start:end]
    assert "manifest.source === 'version-local-hors-ligne'" in btn
    assert "Hors ligne : version locale vérifiée v" in btn
    assert btn.index("manifest.source === 'version-local-hors-ligne'") < btn.index("toast('Hors ligne : version locale vérifiée v'")
mp_path / "community.db")
    monkeypatch.setattr(mod, "MAINTENANCE_PATH", tmp_path / "maintenance.json")
    monkeypatch.setattr(mod, "ADMINS_PATH", tmp_path / "admins.json")
    monkeypatch.setattr(mod, "RESET_CODES_PATH", tmp_path / "reset_codes.json")
    monkeypatch.setattr(mod, "AUTH_TOKENS_PATH", tmp_path / "auth_tokens.json")
    monkeypatch.setattr(mod, "AUTH_AUDIT_PATH", tmp_path / "auth_audit.json")
    monkeypatch.setattr(mod, "SHARE_REQUESTS_PATH", tmp_path / "share_requests.json")
    monkeypatch.setattr(mod, "RATINGS_PATH", tmp_path / "ratings.json")
    monkeypatch.setattr(mod, "AMR_PATH", tmp_path / "amr_league.json")
    for name in (
        "NOTICE_ID_PATH", "UPDATES_PATH", "DEVELOPER_NOTES_PATH", "TOURNAMENT_SEED_PATH",
        "DEV_ACCESS_PATH", "ADMIN_SETTINGS_PATH", "PUBLIC_URL_PATH", "ADMIN_PASSWORD_PATH",
        "ADMIN_TOKENS_PATH", "DEV_DEVICES_PATH", "CHEF_PERMS_PATH",
    ):
        monkeypatch.setattr(mod, name, tmp_path / (name.lower().replace("_path", "") + ".json"))
    app = create_online_app()
    app.config["TESTING"] = True
    return app.test_client()


def online_state(c, nick, after=0):
    """Cr?e le compte si n?cessaire puis ouvre l'?tat de pr?sence."""
    r = c.post("/api/member/register", json={"nick": nick, "password": "Secret123"})
    return c.get(f"/api/online/state?nick={nick}&after={after}")


def auth_headers(c, nick, password="Secret123"):
    """Crée un compte membre et renvoie les en-têtes de session."""
    res = c.post("/api/member/register", json={"nick": nick, "password": password})
    if res.status_code == 409:
        res = c.post("/api/member/login", json={"nick": nick, "password": password})
    assert res.status_code in (200, 201), res.get_json()
    return {"X-Member-Token": res.get_json()["token"]}


def test_health_and_version(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    health_response = c.get("/health")
    health = health_response.get_json()
    assert health["ok"] is True
    assert health["version"] and health["dbOk"] is True
    assert "build" in health and "noticeId" in health
    assert "no-store" in health_response.headers["Cache-Control"]

    version_response = c.get("/api/version")
    version = version_response.get_json()
    assert "version" in version
    assert version["maintenance"] is False
    assert version["maintenanceState"]["maintenance"] is False
    assert "no-store" in version_response.headers["Cache-Control"]


def test_live_status_synced_on_public_host(tmp_path, monkeypatch):
    """Le suivi ne doit pas dépendre d'un auto-appel bloqué sur l'hébergement public."""
    import src.online.online_app as mod

    c = client(tmp_path, monkeypatch)
    monkeypatch.setattr(
        mod, "_public_server_base", lambda: "https://example.invalid"
    )

    def blocked(*args, **kwargs):
        raise OSError("auto-appel réseau indisponible")

    monkeypatch.setattr(mod.urllib.request, "urlopen", blocked)
    data = c.get(
        "/api/live/status", base_url="https://example.invalid"
    ).get_json()
    assert data["localVersion"]
    assert data["remoteVersion"] == data["localVersion"]
    assert data["remoteNoticeId"] == data["localNoticeId"]
    assert data["synced"] is True


def test_presence_and_text_message(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    state = online_state(c, "Youssef").get_json()
    assert any(m["nick"] == "Youssef" for m in state["members"])

    res = c.post("/api/online/message", json={"nick": "Youssef", "type": "text", "text": "Salut!"},
                 headers=auth_headers(c, "Youssef"))
    assert res.status_code == 201
    state = online_state(c, "Ami").get_json()
    assert state["messages"][0]["text"] == "Salut!"


def test_image_and_voice_upload(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    data = base64.b64encode(b"fake-image-bytes").decode()
    res = c.post("/api/online/message", json={
        "nick": "Youssef", "type": "image", "data": data,
        "mime": "image/png", "name": "photo.png"
    }, headers=auth_headers(c, "Youssef"))
    assert res.status_code == 201
    state = online_state(c, "Ami").get_json()
    msg = state["messages"][0]
    assert msg["type"] == "image" and msg["file"].endswith(".png")
    assert c.get("/uploads/" + msg["file"]).status_code == 200


def test_reset_requires_developer_approval(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    c.post("/api/member/register", json={"nick": "Ami", "password": "Ancien123"})
    oubli = c.post("/api/member/forgot", json={"nick": "Ami", "deviceId": "dev-test", "ip": "127.0.0.1"})
    assert oubli.status_code == 200
    assert oubli.get_json().get("status") == "pending"
    assert "code" not in oubli.get_json()

    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    liste = c.get("/api/member/reset/list", headers=headers).get_json()["requests"]
    assert len(liste) == 1 and liste[0]["status"] == "pending"
    demande = liste[0]

    bloque = c.post("/api/member/reset-confirm", json={
        "nick": "Ami", "code": demande["code"], "password": "Nouveau123", "deviceId": "dev-test"
    })
    assert bloque.status_code == 403
    avis = c.post("/api/member/reset-decide", json={
        "id": demande["id"], "approve": True, "admin": "Youssef"
    }, headers=headers)
    assert avis.status_code == 200

    ok = c.post("/api/member/reset-confirm", json={
        "nick": "Ami", "code": demande["code"], "password": "Nouveau123", "deviceId": "dev-test"
    })
    assert ok.status_code == 200
    assert c.post("/api/member/login", json={"nick": "Ami", "password": "Nouveau123"}).status_code == 200


def test_maintenance_toggle(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    assert c.get("/api/maintenance").get_json()["maintenance"] is False
    c.post("/api/maintenance", json={"admin": "Youssef", "maintenance": True, "message": "Patch en cours"})
    assert c.get("/api/maintenance").get_json()["maintenance"] is True
    assert c.get("/api/version").get_json()["maintenanceState"]["message"] == "Patch en cours"
    assert online_state(c, "Youssef").get_json()["maintenanceState"]["maintenance"] is True
    res = c.post("/api/maintenance", json={"admin": "Intrus", "maintenance": False})
    assert res.status_code == 403


def test_master_class_endpoints(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    assert len(c.get("/api/online/channels").get_json()) == 5
    assert len(c.get("/api/bot/manual").get_json()) == 5
    reply = c.post("/api/bot/command", json={"nick": "Ami", "command": "/aide"}).get_json()
    assert "Manuel" in reply["reply"]
    res = c.post("/api/tournaments", json={
        "author": "Youssef", "title": "Master Cup", "tag": "#MASTER1", "capacity": 50
    })
    assert res.status_code == 201
    tournaments = c.get("/api/tournaments").get_json()
    assert any(t["title"] == "Master Cup" for t in tournaments)
    assert not any(t.get("tag") == "#TBBEAST" for t in tournaments)
    link = c.post("/api/deck/deeplink", json={"cards": [26000000, 26000001]}).get_json()
    assert link["url"].startswith("https://link.clashroyale.com/deck/fr?deck=")
    qr = c.get("/api/deck/qr?url=" + link["url"])
    assert qr.status_code == 200 and qr.data[:4] == b"\x89PNG"


def test_admin_ban_and_mute(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    ami = auth_headers(c, "Ami")
    c.post("/api/online/message", json={"nick": "Ami", "type": "text", "text": "Bonjour"}, headers=ami)
    res = c.post("/api/online/admin/mute", json={"admin": "Youssef", "target": "Ami", "minutes": 5})
    assert res.status_code == 200
    blocked = c.post("/api/online/message", json={"nick": "Ami", "type": "text", "text": "Test"}, headers=ami)
    assert blocked.status_code == 403
    res = c.post("/api/online/admin/ban", json={"admin": "Youssef", "target": "Ami"})
    assert res.status_code == 200
    state = online_state(c, "Ami")
    assert state.status_code == 403
    res = c.post("/api/online/admin/promote", json={"admin": "Youssef", "target": "Ami"})
    assert res.status_code == 200



def test_email_verification_and_magic_login(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    reg = c.post("/api/member/register", json={
        "nick": "MailUser", "password": "Secret123", "email": "mail@example.com"
    }, headers=headers)
    assert reg.status_code == 201, reg.get_json()
    verify_token = reg.get_json()["devToken"]

    assert c.get("/api/auth/config").get_json()["methods"] == ["password"]
    ok = c.post("/api/auth/email/verify", json={"token": verify_token, "purpose": "verify"})
    assert ok.status_code == 200 and ok.get_json()["verified"] is True
    assert c.post("/api/auth/email/verify", json={"token": verify_token, "purpose": "verify"}).status_code == 400

    req = c.post("/api/auth/email/request", json={
        "email": "mail@example.com", "purpose": "login"
    }, headers=headers)
    assert req.status_code == 200, req.get_json()
    token = req.get_json()["devToken"]
    assert token
    login = c.post("/api/auth/email/verify", json={"token": token, "purpose": "login"})
    assert login.status_code == 200, login.get_json()
    assert login.get_json()["nick"] == "MailUser"
    assert c.post("/api/auth/email/verify", json={"token": token, "purpose": "login"}).status_code == 400


def test_email_link_can_reset_password(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    reg = c.post("/api/member/register", json={
        "nick": "ResetMail", "password": "Ancien123", "email": "reset@example.com"
    }, headers=headers).get_json()
    c.post("/api/auth/email/verify", json={"token": reg["devToken"], "purpose": "verify"})

    req = c.post("/api/auth/email/request", json={
        "email": "reset@example.com", "purpose": "reset"
    }, headers=headers).get_json()
    verified = c.post("/api/auth/email/verify", json={
        "token": req["devToken"], "purpose": "reset"
    }).get_json()
    ticket = verified["resetTicket"]
    changed = c.post("/api/auth/email/reset", json={
        "ticket": ticket, "password": "Nouveau123"
    })
    assert changed.status_code == 200, changed.get_json()
    assert c.post("/api/auth/email/reset", json={"ticket": ticket, "password": "Autre123"}).status_code == 400
    assert c.post("/api/member/login", json={"nick": "ResetMail", "password": "Nouveau123"}).status_code == 200


def test_google_login_disabled_without_credentials(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    assert c.get("/api/auth/google/url").status_code == 503
    assert c.post("/api/auth/google/finish", json={"ticket": "inconnu"}).status_code == 400



def test_arena_antidote_delete_leave_and_clear(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    created = c.post("/api/brackets", json={"title": "Ar?ne test", "mode": "1v1", "nick": "Youssef"})
    assert created.status_code == 201
    bid = created.get_json()["id"]
    c.post("/api/brackets/" + str(bid) + "/join", json={"nick": "Ami"})

    assert c.post("/api/brackets/admin/leave", json={"id": bid, "nick": "Ami"}, headers=headers).status_code == 200
    detail = c.get("/api/brackets/" + str(bid)).get_json()
    assert all(e["nick"] != "Ami" for e in detail["entries"])

    assert c.post("/api/brackets/admin/delete", json={"id": bid}, headers=headers).status_code == 200
    assert c.get("/api/brackets/" + str(bid)).status_code == 404

    c.post("/api/brackets", json={"title": "Autre", "mode": "1v1", "nick": "Youssef"})
    assert c.post("/api/brackets/admin/clear-all", json={}, headers=headers).status_code == 200
    assert c.get("/api/brackets").get_json() == []

    assert c.post("/api/brackets/admin/clear-all", json={}).status_code == 403



def test_admin_cannot_kick_or_block_self(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    online_state(c, "Youssef")
    online_state(c, "Ami")

    blocked = c.post("/api/admin/kick", json={"admin": "Youssef", "nick": "Youssef"}, headers=headers)
    assert blocked.status_code == 403, blocked.get_json()
    assert "vous-meme" in blocked.get_json()["error"].lower() or "propre session" in blocked.get_json()["error"].lower()

    blocked2 = c.post("/api/online/admin/kick", json={"admin": "Youssef", "target": "Youssef"}, headers=headers)
    assert blocked2.status_code == 403
    for action in ("ban", "mute"):
        assert c.post("/api/online/admin/" + action, json={"admin": "Youssef", "target": "Youssef"}, headers=headers).status_code == 403

    ok = c.post("/api/online/admin/kick", json={"admin": "Youssef", "target": "Ami"}, headers=headers)
    assert ok.status_code == 200, ok.get_json()


def test_presence_ping_refresh_and_reset(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    online_state(c, "Ami")
    assert c.post("/api/online/ping", json={"nick": "Ami"}).status_code == 200

    r = c.post("/api/online/admin/presence/refresh", json={"admin": "Youssef"}, headers=headers)
    assert r.status_code == 200, r.get_json()
    assert r.get_json()["count"] >= 1
    assert any(m["nick"] == "Ami" for m in r.get_json()["members"])

    reset = c.post("/api/online/admin/presence/reset", json={"admin": "Youssef"}, headers=headers)
    assert reset.status_code == 200
    assert c.post("/api/online/admin/presence/refresh", json={}).status_code == 403



def test_maintenance_major_block_flag(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    on = c.post("/api/maintenance", json={
        "maintenance": True, "full": True, "message": "THE GOLDEN BEAST est en maintenance"
    }, headers=headers)
    assert on.status_code == 200 and on.get_json()["full"] is True
    off = c.post("/api/maintenance", json={
        "maintenance": False, "full": False, "message": "THE GOLDEN BEAST est en maintenance"
    }, headers=headers)
    assert off.status_code == 200 and off.get_json()["full"] is False



def test_arena_slots_lock_leave_and_live_fighting(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    created = c.post("/api/brackets", json={"title": "Ar?ne test", "mode": "1v1", "nick": "JoueurA"})
    assert created.status_code == 201
    bid = created.get_json()["id"]

    j = c.post("/api/brackets/" + str(bid) + "/join", json={"nick": "JoueurB", "slot": 3})
    assert j.status_code == 200 and j.get_json()["slot"] == 3, j.get_json()
    taken = c.post("/api/brackets/" + str(bid) + "/join", json={"nick": "JoueurC", "slot": 3})
    assert taken.status_code == 409

    online_state(c, "JoueurA")
    online_state(c, "JoueurB")
    assert c.post("/api/brackets/" + str(bid) + "/lock", json={"nick": "JoueurA"}).status_code == 200
    second = c.post("/api/brackets/" + str(bid) + "/lock", json={"nick": "JoueurB"})
    assert second.status_code == 200 and second.get_json()["fighting"] is True, second.get_json()
    listed = c.get("/api/brackets").get_json()
    row = next(x for x in listed if x["id"] == bid)
    assert row["fighting"] is True and row["locked"] == 2

    left = c.post("/api/brackets/" + str(bid) + "/leave", json={"nick": "JoueurB"})
    assert left.status_code == 200 and left.get_json()["left"] is True
    detail = c.get("/api/brackets/" + str(bid)).get_json()
    assert all(e["nick"] != "B" for e in detail["entries"])
    assert detail["fighting"] is False

    c.post("/api/brackets/" + str(bid) + "/lock", json={"nick": "JoueurA"})
    reset = c.post("/api/brackets/" + str(bid) + "/reset", json={"admin": "Youssef"}, headers=headers)
    assert reset.status_code == 200
    detail = c.get("/api/brackets/" + str(bid)).get_json()
    assert detail["status"] == "open" and all(not e["locked"] for e in detail["entries"])



def test_admin_settings_merge_preserves_existing_keys(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    first = c.post("/api/admin/settings", json={
        "admin": "Youssef", "accent": "#123456", "welcome": "Bienvenue chez nous"
    }, headers=headers)
    assert first.status_code == 200
    second = c.post("/api/admin/settings", json={
        "admin": "Youssef", "accent": "#abcdef"
    }, headers=headers)
    assert second.status_code == 200
    data = c.get("/api/admin/settings?admin=Youssef", headers=headers).get_json()
    assert data["accent"] == "#abcdef"
    assert data["welcome"] == "Bienvenue chez nous"
    assert "Clash Royale API" in data["bannerText"]


def test_maintenance_toggle_is_reversible_and_preserves_message(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    on = c.post("/api/maintenance", json={
        "maintenance": True, "full": True, "message": "Intervention en cours"
    }, headers=headers)
    assert on.status_code == 200 and on.get_json()["maintenance"] is True
    assert on.get_json()["full"] is True and on.get_json()["message"] == "Intervention en cours"

    off = c.post("/api/maintenance", json={"maintenance": False}, headers=headers)
    data = off.get_json()
    assert data["maintenance"] is False and data["full"] is False
    assert data["message"] == "Intervention en cours"

    again = c.post("/api/maintenance", json={"maintenance": True}, headers=headers)
    assert again.get_json()["message"] == "Intervention en cours"
    assert c.get("/api/maintenance").get_json()["maintenance"] is True


def test_presence_requires_account_and_assigns_default_nick(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    denied = c.get("/api/online/state?nick=SansCompte&after=0")
    assert denied.status_code == 403
    assert "compte" in denied.get_json()["error"].lower()

    created = c.post("/api/member/register", json={"password": "Secret123"})
    assert created.status_code == 201, created.get_json()
    body = created.get_json()
    assert body["nick"].startswith("Membre-")
    assert body.get("generatedPassword")
    assert online_state(c, body["nick"]).status_code == 200



def test_demo_accounts_hidden_from_members_and_visible_to_dev(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    created = c.post("/api/member/register", json={
        "nick": "DemoUser", "password": "Secret123", "demo": True
    })
    assert created.status_code == 201 and created.get_json()["demo"] is False
    marked = c.post("/api/member/demo", json={
        "admin": "Youssef", "nick": "DemoUser", "demo": True
    }, headers=headers)
    assert marked.status_code == 200 and marked.get_json()["demo"] is True
    real = auth_headers(c, "RealUser")
    online_state(c, "DemoUser")
    online_state(c, "RealUser")

    member_view = c.get("/api/online/state?after=0", headers=real).get_json()["members"]
    assert all(m["nick"] != "DemoUser" for m in member_view)
    assert all("ip" not in m for m in member_view)

    dev_view = c.get("/api/online/state?after=0", headers=headers).get_json()["members"]
    demo = next(m for m in dev_view if m["nick"] == "DemoUser")
    assert demo["demo"] is True and "ip" in demo

    toggled = c.post("/api/member/demo", json={
        "admin": "Youssef", "nick": "DemoUser", "demo": False
    }, headers=headers)
    assert toggled.status_code == 200
    after = c.get("/api/online/state?after=0", headers=headers).get_json()["members"]
    assert next(m for m in after if m["nick"] == "DemoUser")["demo"] is False


def test_client_ip_from_proxy_header_and_no_member_leak(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    dev_headers = {"X-Admin-Token": dev["token"], "X-Forwarded-For": "203.0.113.9, 10.0.0.1"}
    c.post("/api/member/register", json={"nick": "IPUser", "password": "Secret123"})
    c.get("/api/online/state?nick=IPUser&after=0", headers=dev_headers)
    c.post("/api/online/ping", json={"nick": "IPUser"}, headers=dev_headers)

    refresh = c.post("/api/online/admin/presence/refresh", json={
        "admin": "Youssef"
    }, headers=dev_headers)
    assert refresh.status_code == 200
    entry = next(m for m in refresh.get_json()["members"] if m["nick"] == "IPUser")
    assert entry["ip"] == "203.0.113.9"

    member = auth_headers(c, "PlainUser")
    online_state(c, "PlainUser")
    plain = c.get("/api/online/state?after=0", headers=member).get_json()["members"]
    own = next(m for m in plain if m["nick"] == "PlainUser")
    assert "ip" not in own



def test_message_deletion_propagates_to_all_clients(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    h = auth_headers(c, "Auteur")
    sent = c.post("/api/online/message", json={
        "nick": "Auteur", "type": "text", "text": "A supprimer"
    }, headers=h)
    assert sent.status_code == 201
    mid = c.get("/api/online/state?after=0").get_json()["messages"][-1]["id"]

    deleted = c.post("/api/online/admin/delete", json={"id": mid}, headers=headers)
    assert deleted.status_code == 200
    state = c.get("/api/online/state?after=0").get_json()
    assert all(m["id"] != mid for m in state["messages"])
    assert mid in state["deletedIds"]

    purged = c.post("/api/online/admin/delete-all", json={"confirm": True}, headers=headers)
    assert purged.status_code == 200
    state = c.get("/api/online/state?after=0").get_json()
    assert state["messages"] == [] and state["purgeAt"] > 0


def test_demo_purge_removes_only_demo_accounts(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    c.post("/api/member/register", json={"nick": "Officiel", "password": "Secret123"})
    c.post("/api/member/register", json={"nick": "Fictif", "password": "Secret123"})
    marked = c.post("/api/member/demo", json={
        "admin": "Youssef", "nick": "Fictif", "demo": True
    }, headers=headers)
    assert marked.status_code == 200
    purged = c.post("/api/member/demo/purge", json={"admin": "Youssef"}, headers=headers)
    assert purged.status_code == 200 and purged.get_json()["removed"] == 1
    assert c.post("/api/member/login", json={"nick": "Officiel", "password": "Secret123"}).status_code == 200
    assert c.post("/api/member/login", json={"nick": "Fictif", "password": "Secret123"}).status_code in (401, 404)



def test_external_apk_old_notice_id_resyncs_deletion_and_download(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    old_notice = "2026-11-27-v2.2.6-b91"

    h = auth_headers(c, "OldApkUser")
    sent = c.post("/api/online/message", json={
        "nick": "OldApkUser", "type": "text", "text": "a retirer_old_notice"
    }, headers=h)
    assert sent.status_code == 201
    mid = [m["id"] for m in c.get("/api/online/state?after=0").get_json()["messages"]
           if m["text"] == "a retirer_old_notice"][-1]
    removed = c.post("/api/online/admin/delete", json={"id": mid}, headers=headers)
    assert removed.status_code == 200

    version = c.get("/api/version").get_json()
    assert tuple(int(x) for x in version["version"].split(".")) > (2, 2, 6)
    assert version["noticeId"] != old_notice

    state = c.get("/api/online/state?after=0").get_json()
    assert all(m["id"] != mid for m in state["messages"])
    assert mid in state["deletedIds"]

    page = c.get("/mobile/install/")
    assert page.status_code == 200
    assert b"releases/latest" in page.data
    assert b"/mobile/version.json" in page.data
    assert c.get("/mobile/version.json").get_json()["version"] == version["version"]


def test_apk_build_metadata_stays_behind_current_source(tmp_path, monkeypatch):
    import json as _json
    from pathlib import Path as _Path
    root = _Path(__file__).resolve().parent.parent
    current = _json.loads((root / "mobile" / "www" / "version.json").read_text(encoding="utf-8"))
    last_path = root / "data" / "last_apk_build.json"
    assert last_path.exists()
    last = _json.loads(last_path.read_text(encoding="utf-8"))
    assert int(last["build"]) <= int(current["build"])
    assert tuple(int(x) for x in str(last["version"]).split(".")) <= tuple(int(x) for x in str(current["version"]).split("."))



def test_voice_message_delete_removes_file_and_propagates(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    sent = c.post("/api/online/message", json={
        "nick": "Youssef", "type": "voice", "data": "RkFLRUFVRElP",
        "mime": "audio/webm", "name": "voice.webm"
    }, headers=headers)
    assert sent.status_code == 201
    messages = c.get("/api/online/state?after=0").get_json()["messages"]
    voice = next(m for m in messages if m["type"] == "voice")
    upload = tmp_path / "uploads" / voice["file"]
    assert upload.exists()

    deleted = c.post("/api/online/admin/delete", json={"id": voice["id"]}, headers=headers)
    assert deleted.status_code == 200
    assert not upload.exists()
    state = c.get("/api/online/state?after=0").get_json()
    assert all(m["id"] != voice["id"] for m in state["messages"])
    assert voice["id"] in state["deletedIds"]



def test_members_deduplicated_and_old_ghosts_filtered(tmp_path, monkeypatch):
    import sqlite3
    import time as _time
    c = client(tmp_path, monkeypatch)
    online_state(c, "DupUser")
    now = _time.time()
    conn = sqlite3.connect(tmp_path / "community.db")
    conn.execute(
        "INSERT OR REPLACE INTO presence(nick,last_seen,first_seen,ip) VALUES(?,?,?,?)",
        ("DUPUSER", now, now, "1.2.3.4")
    )
    conn.execute(
        "INSERT INTO presence(nick,last_seen,first_seen,ip) VALUES(?,?,?,?)",
        ("GhostOld", now - 90000, now - 90000, "")
    )
    conn.commit()
    conn.close()
    members = c.get("/api/online/state?after=0").get_json()["members"]
    nicks = [m["nick"] for m in members]
    assert sum(1 for n in nicks if n.lower() == "dupuser") == 1
    assert "GhostOld" not in nicks


def test_admin_kick_and_delete_member_with_self_protection(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    auth_headers(c, "Victim")
    online_state(c, "Victim")

    kicked = c.post("/api/member/kick", json={"admin": "Youssef", "nick": "Victim"}, headers=headers)
    assert kicked.status_code == 200
    assert all(m["nick"] != "Victim" for m in c.get("/api/online/state?after=0").get_json()["members"])
    assert c.post("/api/member/login", json={"nick": "Victim", "password": "Secret123"}).status_code == 200

    deleted = c.post("/api/member/delete", json={
        "admin": "Youssef", "nick": "Victim", "confirm": True
    }, headers=headers)
    assert deleted.status_code == 200
    assert c.post("/api/member/login", json={"nick": "Victim", "password": "Secret123"}).status_code in (401, 404)

    blocked = c.post("/api/member/delete", json={
        "admin": "Youssef", "nick": "Youssef", "confirm": True
    }, headers=headers)
    assert blocked.status_code == 403



def test_official_nickname_unique_and_preserved_on_rejoin(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    first = c.post("/api/member/register", json={"nick": "UniqueUser", "password": "Secret123"})
    assert first.status_code == 201 and first.get_json()["nick"] == "UniqueUser"
    duplicate = c.post("/api/member/register", json={"nick": "uniqueuser", "password": "Secret123"})
    assert duplicate.status_code == 409

    login = c.post("/api/member/login", json={"nick": "UNIQUEUSER", "password": "Secret123"})
    assert login.status_code == 200 and login.get_json()["nick"] == "UniqueUser"

    online = c.get("/api/online/state?nick=uniqueuser&after=0").get_json()["members"]
    official = [m["nick"] for m in online if m["nick"].lower() == "uniqueuser"]
    assert official == ["UniqueUser"]

    left = c.post("/api/online/leave", json={"nick": "UNIQUEUSER"})
    assert left.status_code == 200 and left.get_json()["left"] is True
    assert all(m["nick"].lower() != "uniqueuser"
               for m in c.get("/api/online/state?after=0").get_json()["members"])

    again = c.get("/api/online/state?nick=UniqueUser&after=0").get_json()["members"]
    assert [m["nick"] for m in again if m["nick"].lower() == "uniqueuser"] == ["UniqueUser"]


def test_members_see_admin_online_and_admin_sees_members(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    online_state(c, "Youssef")
    h = auth_headers(c, "AmiVisuel")
    online_state(c, "AmiVisuel")

    member_view = c.get("/api/online/state?after=0", headers=h).get_json()["members"]
    assert any(m["nick"] == "Youssef" for m in member_view)
    assert any(m["nick"] == "AmiVisuel" for m in member_view)

    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    admin_view = c.get("/api/online/state?after=0", headers={"X-Admin-Token": dev["token"]}).get_json()["members"]
    nicks = [m["nick"] for m in admin_view]
    assert nicks.count("AmiVisuel") == 1
    assert "Youssef" in nicks

    c.post("/api/online/leave", json={"nick": "AmiVisuel"})
    after = c.get("/api/online/state?after=0", headers={"X-Admin-Token": dev["token"]}).get_json()["members"]
    assert all(m["nick"] != "AmiVisuel" for m in after)



def test_member_approve_and_sessions_reset(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    headers = {"X-Admin-Token": dev["token"]}
    h = auth_headers(c, "ApprovedUser")
    online_state(c, "ApprovedUser")

    approved = c.post("/api/member/approve", json={
        "admin": "Youssef", "nick": "ApprovedUser"
    }, headers=headers)
    assert approved.status_code == 200 and approved.get_json()["approved"] is True
    member = next(m for m in c.get("/api/online/state?after=0", headers=headers).get_json()["members"]
                  if m["nick"] == "ApprovedUser")
    assert member["approved"] is True

    blocked = c.post("/api/member/approve", json={
        "admin": "Youssef", "nick": "Youssef"
    }, headers=headers)
    assert blocked.status_code == 403

    reset = c.post("/api/member/sessions/reset", json={"admin": "Youssef"}, headers=headers)
    assert reset.status_code == 200
    assert reset.get_json()["sessions"] >= 1
    assert c.get("/api/member/me", headers=h).status_code == 401
    assert all(m["nick"] != "ApprovedUser"
               for m in c.get("/api/online/state?after=0", headers=headers).get_json()["members"])


def test_amr_admin_remove_and_reset(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    for nick in ("Alice", "Bob", "Carole"):
        assert c.post("/api/amr/join", json={"nick": nick, "tag": "#ABC"}).status_code == 201

    # Accès réservé au développeur (ni token ni admin).
    assert c.post("/api/amr/admin/remove", json={"nick": "Bob"}).status_code == 403
    assert c.post("/api/amr/admin/reset", json={}).status_code == 403

    # Pseudo vide -> 400, joueur inconnu -> 404.
    assert c.post("/api/amr/admin/remove", json={"admin": "Youssef", "nick": "   "}).status_code == 400
    assert c.post("/api/amr/admin/remove", json={"admin": "Youssef", "nick": "Personne"}).status_code == 404

    # Suppression insensible à la casse, matches reconstruits et état persisté.
    removed = c.post("/api/amr/admin/remove", json={"admin": "Youssef", "nick": "bOb"})
    assert removed.status_code == 200
    state = removed.get_json()
    assert [p["nick"] for p in state["players"]] == ["Alice", "Carole"]
    assert any(m.get("id") == "b1" for m in state["matches"])
    assert [p["nick"] for p in c.get("/api/amr/state").get_json()["players"]] == ["Alice", "Carole"]

    # Reset intégral : la totalité des joueurs disparaît (nick ignoré).
    reset = c.post("/api/amr/admin/reset", json={"admin": "Youssef", "nick": "Alice"})
    assert reset.status_code == 200
    state = reset.get_json()
    assert state["players"] == []
    assert c.get("/api/amr/state").get_json() == state


# ---------------------------------------------------------------------------
# Diagnostic développeur (idées 207-222, 271, 324)
# ---------------------------------------------------------------------------

def _dev_headers(c):
    dev = c.post("/api/dev/unlock", json={"code": "Liban1998$"}).get_json()
    return {"X-Admin-Token": dev["token"]}


def test_dev_online_endpoints_require_admin_token(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    for path in ("/api/online/dev/state", "/api/online/dev/log", "/api/online/dev/cleanup"):
        res = c.post(path, json={})
        assert res.status_code == 403, path
        assert "développeur" in res.get_json()["error"].lower()


def test_dev_online_state_users_export_duplicates_and_private_ip(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    headers = _dev_headers(c)
    for nick in ("Alice", "Bob"):
        assert c.post("/api/member/register", json={"nick": nick, "password": "Secret123"}).status_code == 201
    # Les deux connexions partagent la même IP publique (dernière valeur valide du XFF).
    for nick in ("Alice", "Bob"):
        res = c.get(
            f"/api/online/state?nick={nick}&after=0",
            headers={"X-Forwarded-For": "8.8.8.8, 10.0.0.1"},
        )
        assert res.status_code == 200

    res = c.post("/api/online/dev/state", json={
        "export": "json", "nick": "Alice", "privateIp": "192.168.1.20",
    }, headers=headers)
    assert res.status_code == 200, res.get_json()
    data = res.get_json()
    assert "at" in data and "users" in data and "export" in data and "duplicateIps" in data
    assert "history" in data and "viewerIp" in data
    assert data["count"] >= 2
    users = {u["nick"]: u for u in data["users"]}
    assert {"Alice", "Bob"}.issubset(users)
    alice = users["Alice"]
    assert alice["ipPublic"] == "8.8.8.8"
    assert alice["ipPrivate"] == "192.168.1.20"
    assert alice["ipPrivateType"] == "IPv4/private"
    assert alice["ipType"] in ("IPv4/public", "IPv4/private", "IPv6/public", "IPv6/private")
    assert users["Bob"]["ipPrivate"] == "absent"
    for key in ("role", "state", "connectedAt", "lastSeen"):
        assert key in alice
    assert "8.8.8.8" in data["duplicateIps"]
    assert '"nick": "Alice"' in data["export"]


def test_dev_online_state_rejects_invalid_ips(tmp_path, monkeypatch):
    import sqlite3
    import time as _time

    c = client(tmp_path, monkeypatch)
    headers = _dev_headers(c)
    c.get("/health")  # initialise la base avant l'accès sqlite direct
    now = _time.time()
    conn = sqlite3.connect(tmp_path / "community.db")
    conn.execute(
        "INSERT INTO presence(nick,last_seen,first_seen,ip) VALUES(?,?,?,?)",
        ("BadIP", now, now, "not-an-ip"),
    )
    conn.commit()
    conn.close()

    res = c.post("/api/online/dev/state", json={
        "nick": "BadIP", "privateIp": "999.999.999.999",
    }, headers={
        **headers,
        "X-Forwarded-For": "999.999.999.999",
        "X-Real-IP": "also-bad",
    }, environ_base={"REMOTE_ADDR": "garbage"})
    assert res.status_code == 200
    data = res.get_json()
    assert data["viewerIp"] == "absent"
    bad = next(u for u in data["users"] if u["nick"] == "BadIP")
    assert bad["ipPublic"] == "absent"
    assert bad["ipPrivate"] == "absent"
    assert bad["ipType"] == "absent"


def test_dev_online_log_bounded_and_clear(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    headers = _dev_headers(c)
    for i in range(105):
        res = c.post("/api/online/dev/log", json={
            "nick": f"User{i}", "event": "join" if i % 2 else "leave",
            "reason": "test", "ip": "8.8.8.8" if i % 2 else "not-an-ip",
        }, headers=headers)
        assert res.status_code == 200
    entries = res.get_json()["entries"]
    assert len(entries) == 100
    assert all(entry["ip"] != "not-an-ip" for entry in entries)
    assert all("at" in entry and "event" in entry for entry in entries)

    refused = c.post("/api/online/dev/log", json={"clear": True}, headers=headers)
    assert refused.status_code == 400
    cleared = c.post("/api/online/dev/log", json={
        "clear": True, "confirm": True,
    }, headers=headers)
    assert cleared.status_code == 200 and cleared.get_json()["count"] == 0
    assert c.post("/api/online/dev/state", json={}, headers=headers).get_json()["history"] == []


def test_dev_online_cleanup_removes_stale_presence_and_orphans_idempotently(tmp_path, monkeypatch):
    import sqlite3
    import time as _time

    c = client(tmp_path, monkeypatch)
    headers = _dev_headers(c)
    online_state(c, "Ami")
    now = _time.time()
    conn = sqlite3.connect(tmp_path / "community.db")
    conn.execute(
        "INSERT INTO presence(nick,last_seen,first_seen,ip) VALUES(?,?,?,?)",
        ("Ghost", now - 90000, now - 90000, "8.8.8.8"),
    )
    conn.commit()
    conn.close()
    c.post("/api/online/dev/log", json={"nick": "Ami", "event": "join"}, headers=headers)
    c.post("/api/online/dev/log", json={"nick": "Inconnu", "event": "join"}, headers=headers)

    first = c.post("/api/online/dev/cleanup", json={}, headers=headers)
    assert first.status_code == 200, first.get_json()
    data = first.get_json()
    assert data["presenceRemoved"] == 1 and data["logsRemoved"] == 1
    assert data["removed"] == 2

    again = c.post("/api/online/dev/cleanup", json={}, headers=headers)
    assert again.status_code == 200
    assert again.get_json()["removed"] == 0
    history = c.post("/api/online/dev/state", json={}, headers=headers).get_json()["history"]
    assert [entry["nick"] for entry in history] == ["Ami"]


def test_public_online_state_never_exposes_dev_ip_fields(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    h = auth_headers(c, "PublicUser")
    online_state(c, "PublicUser")
    for headers in ({}, h):
        data = c.get("/api/online/state?after=0", headers=headers).get_json()
        assert "ipPublic" not in data and "ipPrivate" not in data
        assert "duplicateIps" not in data and "history" not in data and "export" not in data
        own = next(m for m in data["members"] if m["nick"] == "PublicUser")
        assert "ipPublic" not in own and "ipPrivate" not in own



def test_native_direct_update_never_falls_back_to_site(tmp_path, monkeypatch):
    """Regression: option 1 stays inside the app; option 2 opens github.io first."""
    from pathlib import Path as _Path

    root = _Path(__file__).resolve().parent.parent
    js = (root / "mobile" / "www" / "js" / "app.js").read_text(encoding="utf-8")
    html = (root / "mobile" / "www" / "index.html").read_text(encoding="utf-8")
    java = (root / "mobile" / "android" / "app" / "src" / "main" / "java" /
            "com" / "youssef" / "clashintel" / "MainActivity.java").read_text(encoding="utf-8")

    start = js.index("async function startDirectUpdate(")
    end = js.index("async function startNativeUpdate(", start)
    body = js[start:end]
    # The only allowed external link is the browser-only branch (no AndroidBridge).
    assert body.count("openExternalUrl(") == 1
    assert "if (!window.AndroidBridge)" in body
    assert "openExternalUrl(url)" in body
    assert "githubReleasesUrl()" not in body
    assert "openApkLink()" not in body
    assert "siteDownloadsUrl()" not in body
    assert "downloadUpdate" in body
    assert "downloadStatus" in body
    assert "installUpdate" in body

    for marker in ("upGithub", "aboutUpdateGithub", "aboutAndroidGithub", "aboutIosGithub"):
        pos = js.index("const " + marker)
        assert "siteDownloadsUrl()" in js[pos:pos + 420]

    assert "siteTelechargements" in js
    assert "golden-beast-downloads.html" in js
    assert "about-update-direct" in html
    assert "about-update-github" in html
    assert "canRequestPackageInstalls" in java
    assert "ACTION_MANAGE_UNKNOWN_APP_SOURCES" in java
