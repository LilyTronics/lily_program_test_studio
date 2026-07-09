"""
Generate random results.
"""

import random


def random_bool(true_ratio=0.9):
    return random.random() < true_ratio


def random_float(min_value, max_value, in_range_ratio=0.9, outside_factor=0.1):
    if random.random() < in_range_ratio:
        return random.uniform(min_value, max_value)

    diff = (max_value - min_value) * outside_factor / 2

    if random.choice([True, False]):
        return random.uniform(min_value - diff, min_value)

    return random.uniform(max_value, max_value + diff)


if __name__ == "__main__":

    print("Bool:")
    for _ in range(10):
        print(random_bool())
    print("\nFloat:")
    for _ in range(10):
        print(random_float(-1, 1))
