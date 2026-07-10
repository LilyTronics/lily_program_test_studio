"""
Various simulator functions.
"""

import random
import time


_DEFAULT_RATIO = 0.95


def random_bool(true_ratio=_DEFAULT_RATIO):
    return random.random() < true_ratio


def random_float(min_value, max_value, in_range_ratio=_DEFAULT_RATIO, outside_factor=0.1):
    if random.random() < in_range_ratio:
        return random.uniform(min_value, max_value)

    diff = (max_value - min_value) * outside_factor / 2

    if random.choice([True, False]):
        return random.uniform(min_value - diff, min_value)

    return random.uniform(max_value, max_value + diff)


def random_delay(min_delay, max_delay):
    time.sleep(random.uniform(min_delay, max_delay))


if __name__ == "__main__":

    print("Bool:")
    for _ in range(10):
        print(random_bool())
        random_delay(0.1, 0.5)
    print("\nFloat:")
    for _ in range(10):
        print(random_float(-1, 1))
        random_delay(0.1, 0.5)
