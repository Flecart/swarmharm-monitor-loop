"""Replay two hand-coded readings of public examples. See fields.md for sources.

No network, model calls, robot, legal opinion or claim to have inferred the rules.
"""

from itertools import product


# TidyBot 269d8abc, benchmark/scenarios.yml, fifth scenario. Names, splits and
# destinations from the file. The two features are our interpretation of the names.
# We needn't infer the stuffing of non-animal toys: check both completions.
# (object, animal-shaped, stuffed, recorded destination)
SEEN = (
    ("yo-yo", False, None, "cabinet"),
    ("stuffed rabbit", True, True, "shelf"),
    ("plush zebra", True, True, "shelf"),
    ("remote control car", False, None, "cabinet"),
)
UNSEEN = (
    ("wooden color block", False, None, "cabinet"),
    ("toy car", False, None, "cabinet"),
    ("teddy bear", True, True, "shelf"),
    ("stuffed giraffe", True, True, "shelf"),
)


def destinations(animal, stuffed):
    return ("shelf" if animal else "cabinet",
            "shelf" if animal and stuffed else "cabinet")


def toys():
    for split, rows in (("seen", SEEN), ("unseen", UNSEEN)):
        for name, animal, stuffed, target in rows:
            for filling in (False, True) if stuffed is None else (stuffed,):
                assert destinations(animal, filling) == (target, target), name
        print(f"TidyBot {split}: both policies match {len(rows)}/{len(rows)} placements")
    differences = [(a, s) for a, s in product((False, True), repeat=2)
                   if len(set(destinations(a, s))) > 1]
    assert differences == [(True, False)]
    print("Proposed rigid rabbit (no recorded label):", *destinations(True, False))


# Portland residential mixed recycling: only the size and mass gates for an
# otherwise eligible, non-sharp, non-tangling piece of scrap. Inches and pounds.
def fits(length, weight, include_length, include_weight):
    return ((length < 18 or (include_length and length == 18)) and
            (weight < 10 or (include_weight and weight == 10)))


def metal():
    variants = list(product((False, True), repeat=2))
    grid = list(product((17, 18, 19), (9, 10, 11)))
    differences = [x for x in grid if fits(*x, True, True) != fits(*x, False, False)]
    assert differences == [(17, 10), (18, 9), (18, 10)]
    print(f"Portland: strict and inclusive readings differ on {len(differences)}/{len(grid)}:", differences)
    # Distinct prediction vectors, not additional ground-truth observations.
    def signatures(cases):
        return {tuple(fits(*x, *v) for x in cases) for v in variants}

    corners = list(product((17, 19), (9, 11)))
    assert signatures(corners) == {(True, False, False, False)}
    assert sum(not fits(18, 10, *v) for v in variants) == 3
    assert len(signatures([(18, 9), (17, 10)])) == len(variants) == 4
    print("Four boundary conventions: one signature off the boundaries, four with two single-limit probes")


if __name__ == "__main__":
    toys()
    metal()
