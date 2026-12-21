import gc
import _io
import _json
from _heapq import heapify, heappop, heappush
from itertools import islice

try:
    import posix as _os
except ImportError:
    import nt as _os


class _JsonScanCtx:
    strict = False
    parse_float = float
    parse_int = int
    parse_constant = None
    object_hook = None
    object_pairs_hook = None
    parse_object = None
    parse_array = None
    parse_string = None
    memo = {}


_DELIM_TRANS = bytes.maketrans(b" \n", b",,")
_FAST_SCAN = _json.make_scanner(_JsonScanCtx())


def _get_env_dir(k_str: str, k_bytes: bytes, fallback: str) -> str:
    env = _os.environ
    val = env.get(k_str) if k_str in env else env.get(k_bytes)
    if not val:
        return fallback
    return val.decode() if isinstance(val, bytes) else val


def _read_int_tokens(in_path: str) -> list[int]:
    f = _io.open(in_path, "rb", buffering=0)
    sz = _os.fstat(f.fileno()).st_size
    buf = bytearray(sz + 1)
    buf[0] = 91  # '['
    mv = memoryview(buf)
    nread = f.readinto(mv[1:])
    while nread < sz:
        more = f.readinto(mv[1 + nread :])
        if not more:
            break
        nread += more

    if nread > 0 and (nread == 1 or buf[nread - 1] != 13):
        if nread == sz and buf[nread] == 10:
            buf[nread] = 93  # ']'
            try:
                text = buf.translate(_DELIM_TRANS).decode("latin1")
                parsed, end_pos = _FAST_SCAN(text, 0)
                if end_pos == len(text):
                    return parsed
            except Exception:
                pass
            buf[nread] = 10
        else:
            try:
                raw = bytes(mv[: 1 + nread])
                if raw[-1] == 10:
                    raw = raw[:-1]
                text = raw.translate(_DELIM_TRANS).decode("latin1") + "]"
                parsed, end_pos = _FAST_SCAN(text, 0)
                if end_pos == len(text):
                    return parsed
            except Exception:
                pass

    return list(map(int, bytes(mv[1 : 1 + nread]).split()))


def _solve_batch(nums: list[int]) -> bytes:
    it = iter(nums)
    it3 = zip(*([it] * 3))
    t_count = next(it)
    out = [None] * t_count

    _pop = heappop
    _push = heappush
    _hify = heapify
    _islice = islice
    inf = 1 << 89

    for t_idx in range(t_count):
        n = next(it)
        m = next(it)
        if n == 1:
            if m:
                for _ in _islice(it3, m):
                    pass
            out[t_idx] = "0"
            continue
        if m == 0:
            out[t_idx] = "-1"
            continue
        if n == 2:
            best_w = inf
            for u, v, w in _islice(it3, m):
                if u == 0 and v == 1 and w < best_w:
                    best_w = w
            out[t_idx] = str(best_w) if best_w is not inf else "-1"
            continue

        target = n - 1
        adj = [[] for _ in range(n)]
        for u, v, w in _islice(it3, m):
            adj[u].append(w * 8192 + v)

        if not adj[0]:
            out[t_idx] = "-1"
            continue
        adj[target] = ()

        dist = [inf if a else 0 for a in adj]
        dist[0] = 0
        dist[target] = inf

        heap = []
        h_app = heap.append
        for edge in adj[0]:
            v = edge & 8191
            if edge < dist[v]:
                dist[v] = edge
                h_app(edge)

        if dist[target] is not inf:
            limit = dist[target] - target
            heap = [e for e in heap if e < limit]
            if len(heap) > 1:
                _hify(heap)
        else:
            if len(heap) > 1:
                _hify(heap)
            limit = inf
            while heap:
                entry = _pop(heap)
                u = entry & 8191
                if entry is not dist[u]:
                    continue
                base = entry - u
                for edge in adj[u]:
                    nd = base + edge
                    v = edge & 8191
                    if nd < dist[v]:
                        dist[v] = nd
                        _push(heap, nd)
                if dist[target] is not inf:
                    limit = dist[target] - target
                    break

        if limit is not inf:
            while heap:
                entry = _pop(heap)
                if entry >= limit:
                    break
                u = entry & 8191
                if entry is not dist[u]:
                    continue
                base = entry - u
                rem = limit - base
                for edge in adj[u]:
                    if edge < rem:
                        nd = base + edge
                        v = edge & 8191
                        if nd < dist[v]:
                            dist[v] = nd
                            if v == target:
                                limit = nd - target
                                rem = limit - base
                            else:
                                _push(heap, nd)
            out[t_idx] = str(limit >> 13)
        else:
            out[t_idx] = "-1"

    return ("\n".join(out) + "\n").encode("ascii")


_WFLAGS = _os.O_WRONLY | _os.O_CREAT | _os.O_TRUNC | getattr(_os, "O_BINARY", 0)


def _write_all_fd(out_dir: str, out_path: str, payload: bytes) -> None:
    try:
        fd = _os.open(out_path, _WFLAGS, 0o644)
    except FileNotFoundError:
        _os.mkdir(out_dir)
        fd = _os.open(out_path, _WFLAGS, 0o644)
    n = len(payload)
    sent = _os.write(fd, payload)
    if sent < n:
        mv = memoryview(payload)
        while sent < n:
            sent += _os.write(fd, mv[sent:])


def main() -> None:
    gc.disable()
    in_dir = _get_env_dir("MAKEFUN_INPUT_DIR", b"MAKEFUN_INPUT_DIR", "/input")
    out_dir = _get_env_dir("MAKEFUN_OUTPUT_DIR", b"MAKEFUN_OUTPUT_DIR", "/output")

    in_path = ""
    out_path = ""
    for entry in _os.listdir(in_dir):
        fname = entry.decode() if isinstance(entry, bytes) else entry
        if fname.endswith(".in"):
            in_path = f"{in_dir}/{fname}"
            out_path = f"{out_dir}/{fname[:-3]}.out"
            break
    if not in_path:
        return

    tokens = _read_int_tokens(in_path)
    payload = _solve_batch(tokens)
    _write_all_fd(out_dir, out_path, payload)
    _os._exit(0)


if __name__ == "__main__":
    main()
