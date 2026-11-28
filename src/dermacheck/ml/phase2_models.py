"""Cabeças congeladas, ajuste parcial em mapas espaciais e calibração fora da amostra."""

import copy
from pathlib import Path

import numpy as np
import torch
from scipy.optimize import minimize_scalar
from scipy.special import softmax
from sklearn.metrics import f1_score, log_loss
from torch import nn

from .data import LABELS, folds
from .models import pipeline
from .phase2_features import backbone


def temperature(p, scale):
    p = np.asarray(p, dtype=np.float64)
    if (
        not np.isfinite(scale)
        or scale <= 0
        or p.ndim != 2
        or p.shape[1] != len(LABELS)
        or not np.isfinite(p).all()
        or (p < 0).any()
        or not np.allclose(p.sum(1), 1)
    ):
        raise ValueError("Probabilidades ou temperatura inválidas")
    return softmax(np.log(np.clip(p, 1e-15, 1)) / scale, axis=1)


def fit_temperature(y, p):
    def loss(scale):
        return log_loss(y, temperature(p, scale), labels=LABELS)

    result = minimize_scalar(loss, bounds=(0.35, 4), method="bounded")
    if not result.success:
        raise ValueError("Calibração sem convergência")
    return float(result.x)


def class_weights(y, exponent):
    counts = y.value_counts().reindex(LABELS)
    if counts.isna().any():
        raise ValueError("Treino sem suporte para uma classe")
    return (len(y) / (len(LABELS) * counts)) ** exponent


def frozen(train, x, extra, exponent):
    def fit(indices):
        y = train.dx.iloc[indices]
        weights = class_weights(y, exponent).to_dict()
        model = pipeline("vision", {"C": 0.01, "class_weight": weights})
        matrix = x[indices]
        if extra is not None:
            matrix = np.concatenate([matrix, extra[indices]])
            y = np.tile(y, 2)
        return model.fit(matrix, y)

    oof = np.zeros((len(train), len(LABELS)))
    scores = []
    for a, b in folds(train):
        oof[b] = fit(a).predict_proba(x[b])
        scores.append(
            float(
                f1_score(
                    train.dx.iloc[b],
                    np.array(LABELS)[oof[b].argmax(1)],
                    labels=LABELS,
                    average="macro",
                )
            )
        )
    return fit(np.arange(len(train))), oof, scores


def tail_model(trunk):
    return nn.Sequential(
        copy.deepcopy(trunk[-2:]),
        nn.AdaptiveAvgPool2d(1),
        nn.Flatten(),
        nn.Linear(576, len(LABELS)),
    ).to(memory_format=torch.channels_last)


def tail_prob(model, z):
    model.eval()
    with torch.no_grad():
        return np.concatenate(
            [
                model(torch.from_numpy(z[i : i + 64]).contiguous(memory_format=torch.channels_last))
                .softmax(1)
                .numpy()
                for i in range(0, len(z), 64)
            ]
        )


def train_tail(trunk, train, z, augmented, seed):
    """Early stopping por grupos do treino, seguido de novo ajuste em todos os grupos."""
    inner, check = next(folds(train))
    y = np.searchsorted(LABELS, train.dx)
    history = []

    def run(ix, epochs, monitor):
        torch.manual_seed(seed)
        rng = np.random.default_rng(seed)
        model = tail_model(trunk)
        optimizer = torch.optim.AdamW(
            [
                {"params": model[0].parameters(), "lr": 0.00035},
                {"params": model[-1].parameters(), "lr": 0.002},
            ],
            weight_decay=0.01,
        )
        loss_fn = nn.CrossEntropyLoss(
            weight=torch.tensor(class_weights(train.dx.iloc[ix], 0.5).values, dtype=torch.float32)
        )
        best = -1
        best_epoch = 0
        best_prob = None
        for epoch in range(1, epochs + 1):
            # Avaliação de BN mantém os momentos ImageNet. Gradientes nos dois blocos após a época 1.
            model.eval()
            model[0].requires_grad_(epoch > 1)
            order = rng.permutation(ix)
            for start in range(0, len(order), 48):
                batch = order[start : start + 48]
                use_aug = rng.random(len(batch)) < 0.5
                spatial = z[batch].copy()
                spatial[use_aug] = augmented[batch[use_aug]]
                tensor = torch.from_numpy(spatial).contiguous(memory_format=torch.channels_last)
                optimizer.zero_grad(set_to_none=True)
                loss = loss_fn(model(tensor), torch.as_tensor(y[batch]))
                loss.backward()
                optimizer.step()
            if monitor:
                p = tail_prob(model, z[check])
                score = float(f1_score(y[check], p.argmax(1), average="macro"))
                history.append({"epoch": epoch, "macro_f1": score})
                if score > best:
                    best, best_epoch, best_prob = score, epoch, p.copy()
                elif epoch - best_epoch >= 2:
                    break
        return model, best_epoch, best_prob

    _, epochs, oof = run(inner, 6, True)
    fitted, _, _ = run(np.arange(len(train)), epochs, False)
    return fitted, check, oof, history, epochs


def reload_tail(root: Path, path: Path):
    network = tail_model(backbone(root))
    network.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    return network.eval()


def paired(y, base, alternative, groups):
    truth = np.searchsorted(LABELS, np.asarray(y))
    _, idx = np.unique(groups, return_inverse=True)
    arr = np.zeros((idx.max() + 1, 2, 7, 7), dtype=np.int32)
    for i, p in enumerate([base, alternative]):
        np.add.at(arr, (idx, i, truth, p.argmax(1)), 1)
    rng = np.random.default_rng(2026)
    delta = []
    for _ in range(500):
        cm = arr[rng.integers(len(arr), size=len(arr))].sum(0)
        den = cm.sum(1) + cm.sum(2)
        f = np.divide(2 * cm.diagonal(axis1=1, axis2=2), den, out=np.zeros((2, 7)), where=den > 0)
        delta.append(np.diff(f.mean(1)).item())
    return np.quantile(delta, [0.025, 0.975]).tolist()
