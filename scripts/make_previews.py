"""Génère des aperçus JPEG légers des cartes pour l'affichage dans le README.

Les cartes originales (jusqu'à 11 698 × 8 271 px, plus de 20 Mo) restent
inchangées dans maps/ ; les aperçus sont écrits dans maps/previews/.

Usage : python scripts/make_previews.py [--width 1600] [--quality 85]
Dépendance : Pillow (pip install Pillow)
"""
import argparse
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
Image.MAX_IMAGE_PIXELS = 200_000_000  # cartes de confiance, plus grandes que la limite par défaut


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--width", type=int, default=1600)
    parser.add_argument("--quality", type=int, default=85)
    args = parser.parse_args(argv)
    destination = ROOT / "maps" / "previews"
    destination.mkdir(exist_ok=True)
    for source in sorted((ROOT / "maps").glob("*.jpg")):
        with Image.open(source) as image:
            image.draft("RGB", (args.width, args.width))  # décodage JPEG réduit, plus rapide
            image = image.convert("RGB")
            if image.width > args.width:
                height = round(image.height * args.width / image.width)
                image = image.resize((args.width, height), Image.Resampling.LANCZOS)
            target = destination / source.name
            image.save(target, "JPEG", quality=args.quality, optimize=True, progressive=True)
        print(f"{source.name}: {source.stat().st_size / 1e6:.1f} Mo -> {target.stat().st_size / 1e3:.0f} Ko")


if __name__ == "__main__":
    main()
