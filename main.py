import os

# Cell codes: 0 wall/visited-own-side is split by side below.
# '.' -> 3 (unvisited), 'S' -> 1 (side A), 'E' -> 2 (side B), else 0.
_CELL = bytes(3 if i == 46 else 1 if i == 83 else 2 if i == 69 else 0
              for i in range(256))
# Bitset table: open cells -> '1', everything else -> '0'.
_BITS = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))


def _cell(chunk, w, s, e):
    """Bidirectional level BFS on a padded byte grid.

    Side A cells keep code 1, side B code 2, unvisited open cells code 3.
    Expanding A, a neighbour with bit 1 set is either unvisited (3) or
    B's frontier (2); expanding B, a neighbour with bit 0 set is either
    unvisited (3) or A's frontier (1).  The first contact between the
    two balls is on a shortest path: the balls are exact distance balls,
    so a shorter path would already have made them touch.
    """
    g = bytearray(w)
    g += chunk.translate(_CELL)
    g += bytes(w)
    s += w
    e += w
    fa = [s]
    fb = [e]
    da = 0
    db = 0
    while fa and fb:
        if len(fa) <= len(fb):
            da += 1
            nxt = []
            ap = nxt.append
            for p in fa:
                n = p - w
                v = g[n]
                if v & 2:
                    if v == 2:
                        return da + db
                    g[n] = 1
                    ap(n)
                n = p - 1
                v = g[n]
                if v & 2:
                    if v == 2:
                        return da + db
                    g[n] = 1
                    ap(n)
                n = p + 1
                v = g[n]
                if v & 2:
                    if v == 2:
                        return da + db
                    g[n] = 1
                    ap(n)
                n = p + w
                v = g[n]
                if v & 2:
                    if v == 2:
                        return da + db
                    g[n] = 1
                    ap(n)
            fa = nxt
        else:
            db += 1
            nxt = []
            ap = nxt.append
            for p in fb:
                n = p - w
                v = g[n]
                if v & 1:
                    if v == 1:
                        return da + db
                    g[n] = 2
                    ap(n)
                n = p - 1
                v = g[n]
                if v & 1:
                    if v == 1:
                        return da + db
                    g[n] = 2
                    ap(n)
                n = p + 1
                v = g[n]
                if v & 1:
                    if v == 1:
                        return da + db
                    g[n] = 2
                    ap(n)
                n = p + w
                v = g[n]
                if v & 1:
                    if v == 1:
                        return da + db
                    g[n] = 2
                    ap(n)
            fb = nxt
    return -1


def _bitset(chunk, w, s, e, manhattan, narrow):
    """Level BFS with the frontier as one big integer bitset.

    Each level is a handful of C-speed shifts/ands over the whole grid,
    which wins when the frontier is wide.  It loses when the frontier is
    a thin corridor and the path is long (cost grows with distance times
    grid size), so every 64 levels we check the frontier width and bail
    out (return None) to the cell search if it stays thin.
    """
    n = len(chunk)
    mask = int(chunk.translate(_BITS), 2)
    f = 1 << (n - 1 - s)
    tgt = 1 << (n - 1 - e)
    rem = mask ^ f
    open_cells = mask.bit_count()
    d = 0
    while True:
        f = (f << 1 | f >> 1 | f << w | f >> w) & rem
        d += 1
        if not f:
            return -1
        if d >= manhattan and f & tgt:
            return d
        rem ^= f
        # A wide frontier grows roughly in step with the distance; a
        # corridor frontier does not.  Bail to the cell search when the
        # frontier is far thinner than a wide search would be by now,
        # unless most of the maze is already reached (the frontier of
        # a finishing wide search also narrows).
        if d & 31 == 0:
            width = f.bit_count()
            # On a long thin grid the frontier saturates near the
            # narrow side instead of growing with the distance.
            if width * 640000 < n * d and width * 10 < narrow * 7 \
                    and rem.bit_count() * 5 > open_cells * 2:
                return None


def _solve_one(chunk):
    if not chunk.endswith(b"\n"):
        chunk += b"\n"
    c = chunk.find(b"\n")
    w = c + 1
    s = chunk.find(b"S")
    e = chunk.find(b"E")
    sr, sc = divmod(s, w)
    er, ec = divmod(e, w)
    manhattan = abs(sr - er) + abs(sc - ec)
    if manhattan == 1:
        return 1
    walls = chunk.count(b"#")
    if walls == 0:
        return manhattan
    rows = len(chunk) // w
    cells = len(chunk) - rows
    # Small mazes and wall-dense mazes (perfect mazes, dense no-path
    # regions) have thin frontiers: cell search straight away.  So do
    # mazes whose ends are close together, where the two cell balls
    # meet after exploring little.  The rest get the bitset search,
    # which itself bails to cell search if the frontier turns out
    # thin (serpentines, winding paths near the percolation share).
    if cells >= 6000 and manhattan > 24 and walls * 20 < cells * 9:
        if c > rows:
            # Big-integer shifts by a whole row are far cheaper when
            # rows are short, so search the transposed maze instead.
            chunk_t = b"\n".join(chunk[i::w] for i in range(c)) + b"\n"
            ans = _bitset(chunk_t, rows + 1, chunk_t.find(b"S"),
                          chunk_t.find(b"E"), manhattan, min(rows, c))
        else:
            ans = _bitset(chunk, w, s, e, manhattan, min(rows, c))
        if ans is not None:
            return ans
    return _cell(chunk, w, s, e)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [_solve_one(chunk) for chunk in data.split(b"\n\n") if chunk]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(("\n".join(map(str, answers)) + "\n").encode())


if __name__ == "__main__":
    main()
