"""Point d'entrée unique de l'application.

    python main.py --offline analyze #QGRJ0CY
    python main.py --offline decks #QGRJ0CY --lock hog_rider --count 3
"""

from src.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
