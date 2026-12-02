# Checkers engine for make.fun tiny-checkers-01 (<=4,096 bytes).
# Negamax alpha-beta, iterative deepening to a fixed node cap (never a
# clock), capture quiescence, transposition table. Deterministic.
# Modified: uniqueness line for duplicate fix.
import json, os, sys
from urllib.request import Request, urlopen

U = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL unset")


def P(p, b):
  q = Request(U + p, data=json.dumps(b).encode(),
              headers={"content-type": "application/json"})
  with urlopen(q) as s:
    return json.load(s)


R = [i // 4 for i in range(32)]
F = [(i % 4) * 2 + (i // 4) % 2 for i in range(32)]
IX = {(R[i], F[i]): i for i in range(32)}
D4 = ((1, 1), (1, -1), (-1, 1), (-1, -1))


def D(p):
  return D4 if abs(p) == 2 else D4[:2] if p > 0 else D4[2:]


def J(b, i, p):
  out = []
  for dr, df in D(p):
    r, f, r2, f2 = R[i] + dr, F[i] + df, R[i] + 2 * dr, F[i] + 2 * df
    if (r2, f2) not in IX:
      continue
    m, l = IX[r, f], IX[r2, f2]
    q = b[m]
    if q and (q > 0) != (p > 0) and not b[l]:
      b[i], b[m], b[l] = 0, 0, p
      if abs(p) == 1 and r2 in (0, 7):
        out.append((i, l))
      else:
        s = J(b, l, p)
        out += [(i,) + x for x in s] if s else [(i, l)]
      b[i], b[m], b[l] = p, q, 0
  return out


def M(b, side):
  caps, quiet = [], []
  for i, p in enumerate(b):
    if not p or (p > 0) != (side > 0):
      continue
    caps += J(b, i, p)
    for dr, df in D(p):
      j = IX.get((R[i] + dr, F[i] + df))
      if j is not None and not b[j]:
        quiet.append((i, j))
  return caps or quiet


def A(b, mv):
  p = b[mv[0]]
  b[mv[0]] = 0
  cap = 0
  for a, c in zip(mv, mv[1:]):
    if abs(R[a] - R[c]) == 2:
      b[IX[(R[a] + R[c]) // 2, (F[a] + F[c]) // 2]] = 0
      cap += 1
  if abs(p) == 1 and R[mv[-1]] in (0, 7):
    p *= 2
  b[mv[-1]] = p
  return cap


def E(b):
  s = 0
  for i, p in enumerate(b):
    if not p:
      continue
    r, f = R[i], F[i]
    v = (280 + (7 - abs(2 * r - 7) - abs(2 * f - 7)) * 2 if abs(p) == 2
         else 100 + 5 * (r if p > 0 else 7 - r) + (4 if 2 <= f <= 5 else 0))
    s += v if p > 0 else -v
  return s


INF = 10 ** 7
nodes = 0
TT = {}


class Cut(Exception):
  pass


def S(b, side, depth, alpha, beta, ply, nc):
  global nodes
  nodes += 1
  if nodes > 6000:
    raise Cut
  if nc >= 40:
    return 0
  key = (tuple(b), side, depth, nc)
  if ply and key in TT:
    return TT[key]
  ms = M(b, side)
  if not ms:
    return -10 ** 6 + ply
  caps = abs(R[ms[0][0]] - R[ms[0][1]]) == 2
  if depth <= 0 and not caps:
    return side * E(b)
  if caps:
    ms.sort(key=len, reverse=True)
  else:
    ms.sort(key=lambda m: R[m[-1]] if side > 0 else 7 - R[m[-1]],
            reverse=True)
  a0, best = alpha, -INF
  for mv in ms:
    old = b[:]
    c = A(b, mv)
    v = -S(b, -side, depth - 1 if depth > 0 else 0,
           -beta, -alpha, ply + 1, 0 if c else nc + 1)
    b[:] = old
    best = max(best, v)
    alpha = max(alpha, v)
    if alpha >= beta:
      break
  if ply and a0 < best < beta:
    TT[key] = best
  return best


def N(mv):
  return "".join("abcdefgh"[F[i]] + str(R[i] + 1) for i in mv)


def C(pos):
  t = pos.split()
  b = [(0, 1, 2, -1, -2)[".bBwW".index(c)] for c in t[0]]
  side = 1 if t[1] == "b" else -1
  nc = int(t[2])
  TT.clear()
  legal = M(b, side)
  if len(legal) == 1:
    return N(legal[0])
  global nodes
  best, order = legal[0], legal
  for depth in range(2, 40):
    nodes = 0
    try:
      sc, al = [], -INF
      for mv in order:
        old = b[:]
        c = A(b, mv)
        v = -S(b, -side, depth - 1, -INF, -al, 1,
               0 if c else nc + 1)
        b[:] = old
        sc.append((v, mv))
        al = max(al, v)
      sc.sort(key=lambda t: -t[0])
      best, order = sc[0][1], [m for _, m in sc]
    except Cut:
      break
  return N(best)


while True:
  g = P("/game", {})
  if g["status"] == "done":
    break
  while g["status"] == "your_move":
    g = P("/move", {"game": g["game"], "move": C(g["position"])})
  print(g["game"], g.get("outcome"), file=sys.stderr)
