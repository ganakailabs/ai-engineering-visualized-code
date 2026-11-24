"""Quantise the toy model's weights and compare on the same split (Chapter 10). [SIM]

Symmetric per-row quantisation: each row of W is scaled so its largest weight
maps to the largest integer for that bit width, rounded, then scaled back.
The toy model is a teaching stand-in; nothing here measures a language model."""
import copy


def quantise_rows(rows, bits):
    q = (1 << (bits - 1)) - 1          # 127 for 8 bits, 7 for 4 bits
    out = []
    for row in rows:
        m = max((abs(x) for x in row), default=0.0) or 1.0
        s = m / q
        out.append([round(x / s) * s for x in row])
    return out


def quantised_copy(model, bits):
    m = copy.deepcopy(model)
    m.W = quantise_rows(model.W, bits)
    return m


def weight_bytes(model, bits):
    n = sum(len(r) for r in model.W) + len(model.b)
    return n * bits // 8


def same_setup(a, b):
    """A matched comparison changes only the bits."""
    keys = ("runtime", "template_id", "decoding", "split_id", "hardware")
    return [k for k in keys if a.get(k) != b.get(k)]
