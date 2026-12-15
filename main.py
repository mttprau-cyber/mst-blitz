from os import environ, listdir, makedirs


def main():
    inp = environ.get("MAKEFUN_INPUT_DIR", "/input")
    out = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(inp)[0]

    with open(inp + "/" + name, "rb") as f:
        data = f.read()

    # Lazy int conversion: the early exits below never pay to convert
    # the edge tokens, only the C-speed split has run.
    it = map(int, data.split())
    n = next(it, 0)
    m = next(it, 0)

    if n == 1:
        ans = 0
    elif n == 0 or m < n - 1:
        ans = -1
    else:
        # zip(it, it, it) walks the same iterator three steps at a
        # time, yielding (u, v, w) triples; store flipped as
        # (w, u, v) so list.sort() orders by weight. Self-loops
        # are dropped here and never reach the sort.
        edges = [(w, u, v) for u, v, w in zip(it, it, it) if u != v]
        need = n - 1
        if len(edges) < need:
            ans = -1
        else:
            edges.sort()
            parent = list(range(n))
            size = [1] * n
            total = 0
            # Kruskal with inlined path-halving finds and union by
            # size; everything touched in the loop is a local.
            for w, u, v in edges:
                ru = u
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                rv = v
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                if ru != rv:
                    if size[ru] < size[rv]:
                        ru, rv = rv, ru
                    parent[rv] = ru
                    size[ru] += size[rv]
                    total += w
                    need -= 1
                    if not need:
                        break
            ans = total if not need else -1

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    try:
        with open(out + "/" + out_name, "wb") as f:
            f.write(b"%d\n" % ans)
    except FileNotFoundError:
        makedirs(out, exist_ok=True)
        with open(out + "/" + out_name, "wb") as f:
            f.write(b"%d\n" % ans)


main()
