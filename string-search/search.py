"""대소문자를 구분해 처음 일치하는 인덱스를 반환한다."""

BASE = 257
MODULUS = 1_000_000_007


def naive(text, pattern):
    n, m = len(text), len(pattern)
    for start in range(n - m + 1):
        for j in range(m):
            if text[start + j] != pattern[j]:
                break
        else:
            return start
    return -1


def prefix_table(pattern):
    table = [0] * len(pattern)
    i, matched = 1, 0
    while i < len(pattern):
        if pattern[i] == pattern[matched]:
            matched += 1
            table[i] = matched
            i += 1
        elif matched:
            matched = table[matched - 1]
        else:
            i += 1
    return table


def kmp(text, pattern):
    n, m = len(text), len(pattern)
    if not m:
        return 0
    if m > n:
        return -1
    table = prefix_table(pattern)
    i = matched = 0
    while i < n:
        if text[i] == pattern[matched]:
            i += 1
            matched += 1
            if matched == m:
                return i - m
        elif matched:
            matched = table[matched - 1]
        else:
            i += 1
    return -1


def rabin_karp(text, pattern, modulus=MODULUS, collisions=None):
    n, m = len(text), len(pattern)
    if not m:
        return 0
    if m > n:
        return -1
    high = pow(BASE, m - 1, modulus)
    window = target = 0
    for j in range(m):
        window = (window * BASE + ord(text[j])) % modulus
        target = (target * BASE + ord(pattern[j])) % modulus
    for start in range(n - m + 1):
        if window == target:
            for j in range(m):
                if text[start + j] != pattern[j]:
                    break
            else:
                return start
            if collisions is not None:
                collisions[0] += 1
        if start < n - m:
            window = ((window - ord(text[start]) * high) * BASE
                      + ord(text[start + m])) % modulus
    return -1


METHODS = {"Naive": naive, "KMP": kmp, "RK": rabin_karp}
