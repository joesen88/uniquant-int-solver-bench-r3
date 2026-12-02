import array
import time

def bench_1d_r3(steps=100_000, half_n=33):
    full_n = 2 * half_n - 1
    m = array.array("d", [1000.0 + (half_n - abs(i - (half_n - 1))) * 25.0 for i in range(full_n)])
    nxt = array.array("d", m)
    a, c = 0.14285714285714285, 1.0 - 2.0 * 0.14285714285714285
    t0 = time.perf_counter()
    for _ in range(steps):
        nxt[0] = (1.0 - a) * m[0] + a * m[1]
        for i in range(1, full_n - 1):
            nxt[i] = a * m[i - 1] + c * m[i] + a * m[i + 1]
        nxt[full_n - 1] = a * m[full_n - 2] + (1.0 - a) * m[full_n - 1]
        m, nxt = nxt, m
    f_ms = (time.perf_counter() - t0) * 1000.0

    st2 = [1000 + (half_n - r) * 25 for r in range(half_n)]
    pairs1 = tuple((r, r + 1) for r in range(1, half_n - 1))
    t0 = time.perf_counter()
    for _ in range(steps):
        s0, cur = st2[0], st2[1]; d0 = (s0 - cur) >> 3; st2[0] = s0 - 2 * d0; cur += d0
        for r0, r1 in pairs1:
            nv = st2[r1]; d = (cur - nv) >> 3; st2[r0] = cur - d; cur = nv + d
        st2[32] = cur
    r2_ms = (time.perf_counter() - t0) * 1000.0

    # Round 3 (v0.3): Zero-inner-loop full-sweep unrolled local register chain
    st3 = [1000 + (half_n - r) * 25 for r in range(half_n)]
    init_i = st3[0] + 2 * sum(st3[1:])
    body = ["def _run1d(st3, steps):", "    c0,c1,c2,c3,c4,c5,c6,c7,c8,c9,c10,c11,c12,c13,c14,c15,c16,c17,c18,c19,c20,c21,c22,c23,c24,c25,c26,c27,c28,c29,c30,c31,c32 = st3"]
    body.append("    for _ in range(steps):")
    body.append("        d=(c0-c1)>>3; c0-=2*d; c1+=d")
    body.extend(f"        d=(c{r}-c{r+1})>>3; c{r}-=d; c{r+1}+=d" for r in range(1, 32))
    body.append("    st3[:] = [c0,c1,c2,c3,c4,c5,c6,c7,c8,c9,c10,c11,c12,c13,c14,c15,c16,c17,c18,c19,c20,c21,c22,c23,c24,c25,c26,c27,c28,c29,c30,c31,c32]")
    fn = compile("\n".join(body), "<r3_1d>", "exec")
    ns = {}
    exec(fn, ns)
    _run1d = ns["_run1d"]
    t0 = time.perf_counter()
    _run1d(st3, steps)
    r3_ms = (time.perf_counter() - t0) * 1000.0
    return ("1. 1D Thermal Pipe (100k)", f_ms, r2_ms, r3_ms, abs((st3[0] + 2 * sum(st3[1:])) - init_i))

def bench_2d_r3(steps=2_500, half_n=17):
    full_n = 2 * half_n - 1
    g = [[1000.0 + (half_n - abs(x - (half_n - 1))) * 10.0 for x in range(full_n)] for _ in range(full_n)]
    a = 0.125
    t0 = time.perf_counter()
    for _ in range(steps):
        for y in range(full_n):
            gy = g[y]
            for x in range(full_n - 1):
                d = (gy[x] - gy[x + 1]) * a; gy[x] -= d; gy[x + 1] += d
        for y in range(full_n - 1):
            gy0, gy1 = g[y], g[y + 1]
            for x in range(full_n):
                d = (gy0[x] - gy1[x]) * a; gy0[x] -= d; gy1[x] += d
    f_ms = (time.perf_counter() - t0) * 1000.0

    q2 = [1000 + (half_n - (idx % half_n)) * 10 for idx in range(half_n * half_n)]
    rows1 = tuple((y * half_n, tuple((y * half_n + x, y * half_n + x + 1) for x in range(1, half_n - 1)), y * half_n + 16) for y in range(half_n))
    cols1 = tuple((x, tuple((y * half_n + x, (y + 1) * half_n + x) for y in range(1, half_n - 1)), 16 * half_n + x) for x in range(half_n))
    t0 = time.perf_counter()
    for _ in range(steps):
        for base, rp, rlast in rows1:
            s0, cur = q2[base], q2[base + 1]; d0 = (s0 - cur) >> 3; q2[base] = s0 - 2 * d0; cur += d0
            for i0, i1 in rp:
                nv = q2[i1]; d = (cur - nv) >> 3; q2[i0] = cur - d; cur = nv + d
            q2[rlast] = cur
        for c0, cp, clast in cols1:
            s0, cur = q2[c0], q2[c0 + half_n]; d0 = (s0 - cur) >> 3; q2[c0] = s0 - 2 * d0; cur += d0
            for i0, i1 in cp:
                nv = q2[i1]; d = (cur - nv) >> 3; q2[i0] = cur - d; cur = nv + d
            q2[clast] = cur
    r2_ms = (time.perf_counter() - t0) * 1000.0

    # Round 3 (v0.3): Unrolled 17-cell row/col register sweeps (zero inner loops)
    q3 = [1000 + (half_n - (idx % half_n)) * 10 for idx in range(half_n * half_n)]
    def sum_q3():
        tot = q3[0] + 2 * sum(q3[1:half_n]) + 2 * sum(q3[y * half_n] for y in range(1, half_n))
        return tot + 4 * sum(sum(q3[y * half_n + 1:(y + 1) * half_n]) for y in range(1, half_n))
    init_i = sum_q3()
    r_offs = tuple(y * half_n for y in range(half_n))
    c_offs = tuple(range(half_n))
    vars17 = ",".join(f"c{i}" for i in range(17))
    s_lines = ["def _run2d(q3, steps, r_offs, c_offs):", "    for _ in range(steps):"]
    s_lines.append("        for b in r_offs:")
    s_lines.append(f"            {vars17} = q3[b:b+17]")
    s_lines.append("            d=(c0-c1)>>3; c0-=2*d; c1+=d")
    s_lines.extend(f"            d=(c{i}-c{i+1})>>3; c{i}-=d; c{i+1}+=d" for i in range(1, 16))
    s_lines.append(f"            q3[b:b+17] = ({vars17})")
    s_lines.append("        for x in c_offs:")
    s_lines.append(f"            {vars17} = q3[x::17]")
    s_lines.append("            d=(c0-c1)>>3; c0-=2*d; c1+=d")
    s_lines.extend(f"            d=(c{i}-c{i+1})>>3; c{i}-=d; c{i+1}+=d" for i in range(1, 16))
    s_lines.append(f"            q3[x::17] = ({vars17})")
    fn2 = compile("\n".join(s_lines), "<r3_2d>", "exec")
    ns2 = {}
    exec(fn2, ns2)
    _run2d = ns2["_run2d"]
    t0 = time.perf_counter()
    _run2d(q3, steps, r_offs, c_offs)
    r3_ms = (time.perf_counter() - t0) * 1000.0
    return ("2. 2D Chip Heat Grid (2.5k)", f_ms, r2_ms, r3_ms, abs(sum_q3() - init_i))

if __name__ == "__main__":
    print(f"{'Benchmark Case':<27} | {'Float64':>8} | {'R2 (v0.2)':>9} | {'R3 (v0.3)':>9} | {'R3 vs R2':>8} | {'R3 vs F64':>9} | {'Drift':>6}")
    print("-" * 93)
    for name, f_ms, r2_ms, r3_ms, d in [bench_1d_r3(), bench_2d_r3()]:
        print(f"{name:<27} | {f_ms:6.1f}ms | {r2_ms:7.1f}ms | {r3_ms:7.1f}ms | {r2_ms/r3_ms:7.2f}x | {f_ms/r3_ms:8.2f}x | {d:>6}")
