"""The rules of the loto, with no database and no HTTP: draw a grid, check one, rank a win.

Randomness comes from the operating system's cryptographically strong source (`random.SystemRandom`),
not a seeded generator: a draw must not be reproducible or predictable.
"""

import random

NUMBERS_POOL = 49
NUMBERS_DRAWN = 5
CHANCE_POOL = 10

_rng = random.SystemRandom()

# The French loto's win ranks: how many numbers matched, whether the chance number matched, which
# rank that is. Every rank is a win when the chance number matched, and 5 numbers win alone.
RANKS: dict[tuple[int, bool], int] = {
    (5, True): 1,
    (5, False): 2,
    (4, True): 3,
    (4, False): 4,
    (3, True): 5,
    (3, False): 6,
    (2, True): 7,
    (1, True): 8,
    (0, True): 9,
}


def draw_grid() -> tuple[list[int], int]:
    """A drawn grid: 5 distinct numbers from 1 to 49, sorted, and a chance number from 1 to 10."""
    numbers = sorted(_rng.sample(range(1, NUMBERS_POOL + 1), NUMBERS_DRAWN))
    chance_number = _rng.randint(1, CHANCE_POOL)
    return numbers, chance_number


def validate_grid(numbers: list[int], chance_number: int) -> None:
    """Raise ``ValueError`` unless the grid follows the rules a player's grid must follow."""
    if len(numbers) != NUMBERS_DRAWN:
        raise ValueError(f"Une grille comporte {NUMBERS_DRAWN} numéros")
    if any(not isinstance(number, int) or number < 1 or number > NUMBERS_POOL for number in numbers):
        raise ValueError(f"Chaque numéro doit être entre 1 et {NUMBERS_POOL}")
    if len(set(numbers)) != NUMBERS_DRAWN:
        raise ValueError("Les numéros d'une grille doivent être tous différents")
    if not isinstance(chance_number, int) or chance_number < 1 or chance_number > CHANCE_POOL:
        raise ValueError(f"Le numéro chance doit être entre 1 et {CHANCE_POOL}")


def rank_grid(numbers: list[int], chance_number: int, draw_numbers: list[int], draw_chance: int) -> int | None:
    """The win rank of one grid against one draw, or ``None`` when it wins nothing."""
    matches = len(set(numbers) & set(draw_numbers))
    chance_matched = chance_number == draw_chance
    return RANKS.get((matches, chance_matched))
