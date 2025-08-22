import numpy as np
from typing import List, Tuple

def _split_prefix_num(s: str) -> Tuple[str, int]:
    s = str(s).strip()
    i = len(s)
    while i > 0 and s[i - 1].isdigit():
        i -= 1
    prefix = s[:i]
    if i == len(s):
        raise ValueError(f"Missing numeric suffix in '{s}'")
    return prefix, int(s[i:])

def expand_range_token(token: str) -> List[str]:
    token = str(token).strip()
    if ".." not in token:
        return [token]
    left, right = token.split("..", 1)
    lp, ln = _split_prefix_num(left)
    right = right.strip()
    if right and right[0].isdigit():
        rp, rn = "", int(right)
    else:
        rp, rn = _split_prefix_num(right)
    if lp and rp and lp != rp:
        raise ValueError(f"Range prefixes differ in '{token}': '{lp}' vs '{rp}'")
    prefix = lp or rp
    step = 1 if rn >= ln else -1
    return [f"{prefix}{i}" for i in range(ln, rn + step, step)]

def expand_list(tokens: List[str]) -> List[str]:
    out = []
    for t in tokens:
        out.extend(expand_range_token(t))
    return out

def parse_floats(payload: bytes, prefer_binary=True):
    if prefer_binary and len(payload) % 4 == 0 and len(payload) > 0:
        try:
            return np.frombuffer(payload, dtype="<f4").copy()
        except Exception:
            pass
    try:
        text = payload.decode("utf-8", "ignore").strip()
        if not text:
            return None
        parts = [p for p in text.replace(",", " ").split() if p]
        return np.array([float(p) for p in parts], dtype=np.float32)
    except Exception:
        return None
