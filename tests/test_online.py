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
    monkeypatch.setattr(mod, "SHARE_REQUESTS_PATH", tmp_path / "share_requests.json")
    monkeypatch.setattr(mod, "RATINGS_PATH", tmp_path / "ratings.json")
    monkeypatch.setattr(mod, "AMR_PATH", tmp_path / "amr_league.json")
    app = create_online_app()
    app.config["TESTING"] = True
    return app.test_client()


def auth_headers(c, nick, password="Secret123"):
    """Crée un compte membre et renvoie les en-têtes de session."""
    res = c.post("/api/member/register", json={"nick": nick, "password": password})
    assert res.status_code == 201, res.get_json()
    return {"X-Member-Token": res.get_json()["token"]}


def test_health_and_version(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    assert c.get("/health").get_json()["ok"] is True
    assert "version" in c.get("/api/version").get_json()


def test_presence_and_text_message(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    state = c.get("/api/online/state?nick=Youssef&after=0").get_json()
    assert any(m["nick"] == "Youssef" for m in state["members"])

    res = c.post("/api/online/message", json={"nick": "Youssef", "type": "text", "text": "Salut!"},
                 headers=auth_headers(c, "Youssef"))
    assert res.status_code == 201
    state = c.get("/api/online/state?nick=Ami&after=0").get_json()
    assert state["messages"][0]["text"] == "Salut!"


def test_image_and_voice_upload(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    data = base64.b64encode(b"fake-image-bytes").decode()
    res = c.post("/api/online/message", json={
        "nick": "Youssef", "type": "image", "data": data,
        "mime": "image/png", "name": "photo.png"
    }, headers=auth_headers(c, "Youssef"))
    assert res.status_code == 201
    state = c.get("/api/online/state?nick=Ami&after=0").get_json()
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
    state = c.get("/api/online/state?nick=Ami&after=0")
    assert state.status_code == 403
    res = c.post("/api/online/admin/promote", json={"admin": "Youssef", "target": "Ami"})
    assert res.status_code == 200
