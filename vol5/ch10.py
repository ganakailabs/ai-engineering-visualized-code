"""Chapter 10: one checkpoint, three storage widths, one setup. [SIM toy model]"""
import quant
import toytrain
from lab import setup
from scorecard import score


def main():
    tickets, split, part, *_ = setup()
    model, _ = toytrain.train(part["train"], part["dev"], epochs=30, lr=1.0)
    ev = part["dev"] + part["regression"]
    for bits, m in ((32, model), (8, quant.quantised_copy(model, 8)),
                    (4, quant.quantised_copy(model, 4)), (2, quant.quantised_copy(model, 2))):
        s = score(ev, {t["id"]: m.predict(t["text"]) for t in ev})
        flips = sum(m.predict(t["text"]) != model.predict(t["text"]) for t in ev)
        print(f"{bits:>2}-bit weights: {quant.weight_bytes(model, bits):>5} bytes  "
              f"dev+regression {s['right']}/{s['n']}  critical={len(s['critical'])}  "
              f"labels changed vs 32-bit: {flips}")
    a = {"runtime": "mlx", "template_id": "055caa330b", "decoding": "greedy", "split_id": "v0", "hardware": "mac"}
    b = dict(a, runtime="ollama", decoding="temp 0.8")
    print("compare 4-bit in runtime B with 16-bit in runtime A? differs on:", quant.same_setup(a, b))


if __name__ == "__main__":
    main()
