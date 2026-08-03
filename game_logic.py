import random

try:
    import debug_mode
except ImportError:
    debug_mode = None


SEQUENCE_POOLS = {
    0: (1, 2, 3),
    1: (1, 3, 5, 7),
    2: (1, 2, 3, 7, 8, 9),
}


def get_available_numbers(hit_count, used_fourth_numbers=None):
    if hit_count in SEQUENCE_POOLS:
        return list(SEQUENCE_POOLS[hit_count])

    used = set(used_fourth_numbers or ())
    return [number for number in range(10) if number not in used]


def is_valid_user_choice(hit_count, user_value, used_fourth_numbers=None):
    if hit_count > 3:
        return True

    return user_value in get_available_numbers(
        hit_count,
        used_fourth_numbers,
    )


def generate_number(hit_count, used_fourth_numbers=None):
    available_numbers = get_available_numbers(hit_count, used_fourth_numbers)

    if not available_numbers:
        raise RuntimeError("There are no numbers available for the draw.")

    return random.choice(available_numbers)


def judge(user_value, selected_number):
    if debug_mode is not None:
        result = debug_mode.get_result()
        if result is not None:
            return result

    if selected_number < user_value:
        return "upper"

    if selected_number > user_value:
        return "low"

    return "hit"
