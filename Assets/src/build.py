"""Draws every image used in the profile README.

    python Assets/src/build.py --repos <folder holding a clone of TanjakSyn>

Needs numpy and Pillow. The tanjak on its card is scaled down from the app's own artwork.
"""
import argparse
from pathlib import Path

import banner
import cards
import minis

OUT = Path(__file__).resolve().parents[1] / "profile"

ap = argparse.ArgumentParser()
ap.add_argument("--repos", type=Path, required=True)
repos = ap.parse_args().repos

OUT.mkdir(parents=True, exist_ok=True)
banner.build(OUT / "banner.svg")
cards.ocr(OUT / "card-ocr.svg")
cards.tanjak(OUT / "card-tanjak.svg", repos)
cards.lock(OUT / "card-lock.svg")
cards.rooms(OUT / "card-rooms.svg")
cards.water(OUT / "card-water.svg")
cards.kasir(OUT / "card-kasir.svg")
cards.road(OUT / "card-road.svg")
cards.site(OUT / "card-site.svg")
minis.build(OUT)
for key, label in (("linkedin", "LinkedIn"), ("instagram", "Instagram"), ("x", "X"), ("repos", "Repositories")):
    cards.button(OUT / f"btn-{key}.svg", key, label)
cards.button(OUT / "btn-email.svg", "email", "Email", hot=True)
cards.divider(OUT / "divider.svg")
