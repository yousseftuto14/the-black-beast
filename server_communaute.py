"""Lance le serveur communauté (membres, chat, médias, maintenance).

    python server_communaute.py

Par défaut sur http://0.0.0.0:5001. Pour un hébergeur cloud, la variable
d'environnement PORT est utilisée automatiquement (Render, Railway, Fly.io...).
Le port peut aussi être choisi avec : python server_communaute.py 8080
"""

import os
import sys

from src.online import create_online_app

if __name__ == "__main__":
    port = int(os.getenv("PORT") or (sys.argv[1] if len(sys.argv) > 1 else 5001))
    create_online_app().run(host="0.0.0.0", port=port, debug=False)
