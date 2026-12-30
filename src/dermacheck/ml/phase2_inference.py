"""Inferência por bytes de imagem de um artefato local com recibo congelado."""

import json
from pathlib import Path

import numpy as np
import torch

from dermacheck.source import digest

from .data import LABELS
from .inference import load_local
from .phase2_features import WEIGHT, backbone, configure, prepare
from .phase2_models import tail_model, temperature
from .vision import LAYER, WEIGHT_SHA, network, tensor


class FrozenPredictor:
    def __init__(self, root, run, spec=None):
        if spec is None:
            spec = json.loads((run / "freeze.json").read_text())
        self.id = spec["id"]
        self.scale = spec["temperature"]
        if spec.get("labels", LABELS) != LABELS or spec.get("decision", "argmax") != "argmax":
            raise ValueError("Contrato de saída divergente")
        path = run / spec["artifact"]
        if digest(path) != spec["sha256"]:
            raise ValueError("Artefato divergente")
        self.squeeze = self.id == "sq-balanced"
        self.partial = self.id.startswith("tail-")
        if spec["weight_sha256"] != (WEIGHT_SHA if self.squeeze else WEIGHT):
            raise ValueError("Tronco divergente")
        configure()
        if self.squeeze:
            self.net = network(root / "data/ml_cache")
        else:
            self.net = backbone(root)
        if self.partial:
            head = tail_model(self.net)
            head.load_state_dict(torch.load(path, weights_only=True, map_location="cpu"))
            self.net = torch.nn.Sequential(self.net[:-2], head).eval()
        else:
            self.head = load_local(path, spec["sha256"])
            if list(self.head.classes_) != LABELS:
                raise ValueError("Classes divergentes")

    def predict(self, contents):
        if not contents:
            raise ValueError("Lote vazio")
        if self.squeeze:
            self.net.setInput(np.stack([tensor(raw) for raw in contents]))
            x = self.net.forward(LAYER).mean((2, 3))
            p = self.head.predict_proba(x)
        else:
            with torch.inference_mode():
                batch = torch.stack([prepare(raw) for raw in contents]).contiguous(
                    memory_format=torch.channels_last
                )
                result = self.net(batch)
                p = (
                    result.softmax(1).numpy()
                    if self.partial
                    else self.head.predict_proba(result.mean((2, 3)).numpy())
                )
        return temperature(p, self.scale)


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("image", type=Path)
    args = parser.parse_args()
    p = FrozenPredictor(Path.cwd(), args.run).predict([args.image.read_bytes()])[0]
    print(json.dumps(dict(zip(LABELS, p, strict=True))))


if __name__ == "__main__":
    main()
