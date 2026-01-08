def main(*args):
    t0 = 25
    x = t0
    t1 = 30
    y = t1
    t2 = x > t1
    if not t2: pass  # goto L0
    max = x
    # goto L1
# L0
    max = y
# L1
    print(y)
    t3 = x == t1
    if not t3: pass  # goto L2
    t4 = 0
    result = t4
    # goto L3
# L2
    t5 = x < t1
    if not t5: pass  # goto L4
    t6 = 1
    result = t6
    # goto L5
# L4
    t7 = 2
    result = t7
# L5
# L3
    print(t7)
    return None
    return None
# halt