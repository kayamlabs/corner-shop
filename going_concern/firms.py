"""Selection of the public Corner Shop firms."""

PUBLIC_FIRMS = range(1, 101)


def firm_from_seed(seed: int) -> int:
    return PUBLIC_FIRMS[seed % len(PUBLIC_FIRMS)]


def task_firms(firms: list[int] | None, seed: int | None) -> list[int]:
    """Keep an explicit task list (including an empty one), or select by seed."""
    if firms is not None:
        return firms
    return list(PUBLIC_FIRMS) if seed is None else [firm_from_seed(seed)]
