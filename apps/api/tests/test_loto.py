"""The loto rules, with no database and no HTTP."""

import pytest
from api.loto import CHANCE_POOL, NUMBERS_DRAWN, NUMBERS_POOL, draw_grid, rank_grid, validate_grid


def test_draw_grid_follows_the_rules() -> None:
    numbers, chance_number = draw_grid()
    assert len(numbers) == NUMBERS_DRAWN
    assert len(set(numbers)) == NUMBERS_DRAWN
    assert all(1 <= number <= NUMBERS_POOL for number in numbers)
    assert numbers == sorted(numbers)
    assert 1 <= chance_number <= CHANCE_POOL


def test_two_draws_in_a_row_are_not_equal() -> None:
    assert draw_grid() != draw_grid()


@pytest.mark.parametrize(
    ("numbers", "chance_number"),
    [
        pytest.param([1, 2, 3, 4, 5], 1, id="valid"),
        pytest.param([1, 2, 3, 4], 1, id="too_few"),
        pytest.param([1, 2, 3, 4, 5, 6], 1, id="too_many"),
        pytest.param([1, 2, 3, 4, 5], 0, id="chance_below_pool"),
        pytest.param([1, 2, 3, 4, 5], CHANCE_POOL + 1, id="chance_above_pool"),
        pytest.param([1, 2, 3, 4, 5], 11, id="chance_over_ten"),
        pytest.param([0, 2, 3, 4, 5], 1, id="number_below_one"),
        pytest.param([1, 2, 3, 4, NUMBERS_POOL + 1], 1, id="number_above_pool"),
        pytest.param([1, 1, 3, 4, 5], 1, id="duplicate"),
    ],
)
def test_validate_grid_refuses_a_grid_that_breaks_the_rules(
    numbers: list[int], chance_number: int
) -> None:
    if numbers == [1, 2, 3, 4, 5] and chance_number == 1:
        assert validate_grid(numbers, chance_number) is None
    else:
        with pytest.raises(ValueError):
            validate_grid(numbers, chance_number)


@pytest.mark.parametrize(
    ("numbers", "chance_number", "draw_numbers", "draw_chance", "expected"),
    [
        pytest.param([1, 2, 3, 4, 5], 7, [1, 2, 3, 4, 5], 7, 1, id="five_plus_chance"),
        pytest.param([1, 2, 3, 4, 5], 7, [1, 2, 3, 4, 5], 9, 2, id="five_alone"),
        pytest.param([1, 2, 3, 4, 9], 7, [1, 2, 3, 4, 5], 7, 3, id="four_plus_chance"),
        pytest.param([1, 2, 3, 4, 9], 7, [1, 2, 3, 4, 5], 9, 4, id="four_alone"),
        pytest.param([1, 2, 3, 8, 9], 7, [1, 2, 3, 4, 5], 7, 5, id="three_plus_chance"),
        pytest.param([1, 2, 3, 8, 9], 7, [1, 2, 3, 4, 5], 9, 6, id="three_alone"),
        pytest.param([1, 2, 8, 9, 10], 7, [1, 2, 3, 4, 5], 7, 7, id="two_plus_chance"),
        pytest.param([1, 2, 8, 9, 10], 7, [1, 2, 3, 4, 5], 9, None, id="two_alone_wins_nothing"),
        pytest.param([1, 8, 9, 10, 11], 7, [1, 2, 3, 4, 5], 7, 8, id="one_plus_chance"),
        pytest.param([8, 9, 10, 11, 12], 7, [1, 2, 3, 4, 5], 7, 9, id="chance_alone"),
        pytest.param([8, 9, 10, 11, 12], 6, [1, 2, 3, 4, 5], 7, None, id="nothing"),
    ],
)
def test_rank_grid_scores_like_the_french_loto(
    numbers: list[int],
    chance_number: int,
    draw_numbers: list[int],
    draw_chance: int,
    expected: int | None,
) -> None:
    assert rank_grid(numbers, chance_number, draw_numbers, draw_chance) == expected


def test_rank_grid_ignores_order() -> None:
    assert rank_grid([5, 4, 3, 2, 1], 7, [1, 2, 3, 4, 5], 7) == 1
