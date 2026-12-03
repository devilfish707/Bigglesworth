# -*- coding: utf-8 -*-
"""Small helpers used by the Python 3 port of Bigglesworth."""

import numbers


def old_div(a, b):
    """Python 2 style division: floor division if both operands are integers,
    true division otherwise (keeps the original integer results that Qt
    methods expect, e.g. for pixel coordinates)."""
    if isinstance(a, numbers.Integral) and isinstance(b, numbers.Integral):
        return a // b
    return a / b
