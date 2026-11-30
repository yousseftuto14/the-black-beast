"""Point d'entrée WSGI local (Gunicorn/Flask) — usage local uniquement, aucun hébergeur cloud."""

from src.online import create_online_app

app = create_online_app()
