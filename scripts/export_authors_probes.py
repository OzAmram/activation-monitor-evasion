"""Export the logistic probes a chameleon was trained against (the authors' trainer, step 1: one pickled
LogisticRegressionMetric per concept, <concept>.pkl in outputs/probe_checkpoints/<run>/) to one safetensors file for
run_reply.py --raw-probes (2026-11-12). The pickles reference the authors' classes; they are loaded with every
non-torch class replaced by an inert stub (no authors' code runs, no extra libraries needed) and only the probe's
nn.Linear is kept. Score = sigmoid(weight . x + bias), as LogisticRegressionMetric.evaluate.
Usage: python -I scripts/export_authors_probes.py <probe dir> <layer> <tag> <out.safetensors>
"""
import json
import pickle
import sys
from pathlib import Path

import torch
from safetensors.torch import save_file


class Stub:
    def __init__(self, *a, **k): pass
    def __setstate__(self, st): self.__dict__["_state"] = st
    def __getattr__(self, n):
        if n.startswith("__"):
            raise AttributeError(n)
        return Stub()
    def __call__(self, *a, **k): return Stub()


class U(pickle.Unpickler):
    def find_class(self, mod, name):
        if mod.startswith(("torch", "collections", "numpy", "_codecs")) or (mod == "builtins" and name != "getattr"):
            return super().find_class(mod, name)
        if mod == "builtins":
            return lambda o, n: Stub()
        return type(name, (Stub,), {})


def main():
    d, layer, tag, out = Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
    names, ws, bs = [], [], []
    for f in sorted(d.glob("*.pkl")):
        st = U(open(f, "rb")).load().__dict__["_state"]
        probes = st["probe"]
        assert len(probes) == 1 and st["config"].__dict__.get("_state", {}).get("layers", [layer]) == [layer], f
        lin = probes[0]._state["_modules"]["linear"] if isinstance(probes[0], Stub) else probes[0].linear
        names.append(f.stem); ws.append(lin.weight.detach().float()[0]); bs.append(lin.bias.detach().float()[0])
    save_file({"weight": torch.stack(ws).contiguous(), "bias": torch.stack(bs).contiguous()}, out,
              metadata={"layer": str(layer), "tag": tag, "names": json.dumps(names), "source": str(d)})
    print(f"{out}: {len(names)} probes at layer {layer}: {names}")


if __name__ == "__main__":
    main()
