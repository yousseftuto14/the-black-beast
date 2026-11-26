"""Point d'entrée WSGI pour un hébergeur (Gunicorn / Render / Coolify)."""

from src.online import create_online_app

app = create_online_app()
