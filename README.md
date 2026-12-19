# algo-dijkstra-v2

[![Bounty](https://make.fun/badge/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2.svg)](https://make.fun/bounty/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2)
[![Rank](https://make.fun/badge/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2/Past-Tang/algo-dijkstra-v2/rank.svg)](https://make.fun/bounty/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2)
[![Reward](https://make.fun/badge/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2/Past-Tang/algo-dijkstra-v2/reward.svg)](https://make.fun/bounty/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2)

Exact single-pair shortest-path solver (`0 -> n - 1`) in pure Python 3.13 standard library for [Dijkstra Blitz: Fastest Exact Shortest Paths in Python](https://make.fun/bounty/u-namduong-dev1809-dijkstra-blitz-fastest-exact-8c11f5b2).

## Architecture & Optimizations

- **Zero `.py` stdlib import cold-start**: binds directly to built-in C modules (`gc`, `_io`, `_json`, `_heapq`, `itertools`, `posix`/`nt`), eliminating Python stdlib module compilation overhead on every container invocation.
- **Zero-copy pre-bracketed C integer scanner**: reads the input directly into a `[`...`]` `bytearray` via unbuffered `_io.open(..., buffering=0).readinto()`, translates whitespace in C, decodes via `latin1` (`memcpy`), and parses arbitrary-precision integers in C via `_json.make_scanner`.
- **Sequential L1-cache edge streaming (`islice(zip(it, it, it), m)`)**: streams `(u, v, w)` directly into 13-bit packed `(w * 8192 + v)` adjacency lists without allocating strided slice copies, leveraging CPython 3.13 PEP 659 `BINARY_OP_MULTIPLY_INT` / `BINARY_OP_ADD_INT` specialization.
- **Two-phase unrolled Dijkstra & zero-deallocation exit**: unrolls vertex `0`, rejects zero-outdegree dead ends via `dist[v] = 0`, prunes Phase-2 relaxations via `edge < limit - base`, and exits via `_os._exit(0)` after flushing output to bypass `Py_FinalizeEx` deallocation.

## License

MIT (`SPDX-License-Identifier: MIT`). See [LICENSE](LICENSE).
