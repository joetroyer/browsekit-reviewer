"""Independent ledger oracle. Amounts are integer cents."""


def expected(seed):
    return [
        ["00017", "Paid", 120050 + seed],
        ["00104", "Pending", 8420],
        ["01004", "Held", 70000],
        ["10004", "Paid", 9901 + seed],
        ["90001", "Pending", 51000],
    ]


def grade(seed, rows):
    want = expected(seed)
    valid = all(
        type(r) is list
        and len(r) == 3
        and type(r[0]) is str
        and type(r[1]) is str
        and type(r[2]) is int
        for r in rows
    )
    return valid and sorted(rows) == sorted(want)
