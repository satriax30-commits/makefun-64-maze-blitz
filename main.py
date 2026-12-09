import os
import sys

TAB = bytes.maketrans(b".#SE", b"1001")


def solve(data):
    toks = data.split()
    if not toks:
        return []
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        rows = toks[i:i + r]
        i += r
        raw = b"".join(rows)
        si = raw.find(b"S")
        ei = raw.find(b"E")
        if b"#" not in raw:
            sr, sc = divmod(si, c)
            er, ec = divmod(ei, c)
            out.append(str(abs(sr - er) + abs(sc - ec)))
            continue
        S = c + 1
        g = b"0".join(x.translate(TAB) for x in rows)
        n = len(g)
        op = int(g, 2)
        sbit = 1 << (n - 1 - (si + si // c))
        gbit = 1 << (n - 1 - (ei + ei // c))
        gr, gc = divmod(ei, c)
        full = (1 << c) - 1
        walkable = n > 1500
        openr = {}
        vbase = {}
        wvis = {}
        rem_saved = 0

        def setup(rr):
            o = openr.get(rr)
            if o is None:
                o = int(rows[rr].translate(TAB), 2)
                openr[rr] = o
            v = vbase.get(rr)
            if v is None:
                v = o & ~((rem_saved >> (n - 1 - rr * S - (c - 1))) & full)
                vbase[rr] = v
            return o & ~v & ~wvis.get(rr, 0)

        rem = op
        f = sbit
        rem ^= f
        d = 0
        run = 0
        while True:
            d += 1
            f = (f << 1 | f >> 1 | f << S | f >> S) & rem
            if not f:
                out.append("-1")
                break
            rem ^= f
            if f & gbit:
                out.append(str(d))
                break
            if walkable and (d & 7) == 0:
                if f.bit_count() == 1:
                    run += 1
                else:
                    run = 0
                if run >= 3:
                    pos = f.bit_length() - 1
                    rr0, cc = divmod(n - 1 - pos, S)
                    r = rr0
                    b = 1 << (c - 1 - cc)
                    rem_saved = rem
                    wvis = {}
                    vbase = {}
                    av0 = setup(r - 1) if r > 0 else 0
                    av1 = setup(r)
                    av2 = setup(r + 1) if r + 1 < len(rows) else 0
                    ans = None
                    resume = False
                    while True:
                        nl = av1 & (b << 1) if cc > 0 else 0
                        nr = av1 & (b >> 1) if cc < c - 1 else 0
                        nu = av0 & b if r > 0 else 0
                        nd = av2 & b if r + 1 < len(rows) else 0
                        k = (nl != 0) + (nr != 0) + (nu != 0) + (nd != 0)
                        if k == 0:
                            ans = -1
                            break
                        if k > 1:
                            resume = True
                            break
                        if nl:
                            cc -= 1
                            b <<= 1
                            r2 = r
                        elif nr:
                            cc += 1
                            b >>= 1
                            r2 = r
                        elif nu:
                            r2 = r - 1
                        else:
                            r2 = r + 1
                        d += 1
                        if r2 == gr and cc == gc:
                            ans = d
                            break
                        wvis[r2] = wvis.get(r2, 0) | b
                        if r2 == r:
                            av1 &= ~b
                        elif r2 < r:
                            av2 = av1
                            av1 = av0 & ~b
                            av0 = setup(r2 - 1) if r2 > 0 else 0
                            r = r2
                        else:
                            av0 = av1
                            av1 = av2 & ~b
                            av2 = setup(r2 + 1) if r2 + 1 < len(rows) else 0
                            r = r2
                    if resume:
                        rem = rem_saved
                        for rr, bits in wvis.items():
                            rem &= ~(bits << (n - 1 - rr * S - (c - 1)))
                        f = 1 << (n - 1 - (r * S + cc))
                        run = 0
                        continue
                    out.append(str(ans))
                    break
    return out


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    ins = sorted(x for x in names if x.endswith(".in"))
    if ins:
        name = ins[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        ans = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "wb") as fh:
            fh.write("\n".join(ans).encode() + b"\n")
    else:
        data = sys.stdin.buffer.read()
        ans = solve(data)
        sys.stdout.write("\n".join(ans) + "\n")


if __name__ == "__main__":
    main()
