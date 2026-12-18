"""Minimal federated averaging simulator (CPU).

Week 1: honest clients only. `attack_fn` is the hook where Week 2 plugs in sign flipping,
additive noise and label flipping (it may change a client's labels before training or its
update after training).
"""
import copy
import time

import numpy as np
import torch
import torch.nn.functional as F
from torch.nn.utils import parameters_to_vector, vector_to_parameters

from .data import dirichlet_partition


def local_train(model, x, y, epochs, lr, batch, gen):
    model.train()
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    n = len(y)
    for _ in range(epochs):
        perm = torch.randperm(n, generator=gen)
        for i in range(0, n, batch):
            j = perm[i:i + batch]
            opt.zero_grad()
            F.cross_entropy(model(x[j]), y[j]).backward()
            opt.step()


@torch.no_grad()
def evaluate(model, x, y, bs=2000):
    model.eval()
    correct = 0
    for i in range(0, len(y), bs):
        correct += (model(x[i:i + bs]).argmax(1) == y[i:i + bs]).sum().item()
    return correct / len(y)


@torch.no_grad()
def per_class_recall(model, x, y, n_classes=10, bs=2000):
    model.eval()
    pred = torch.cat([model(x[i:i + bs]).argmax(1) for i in range(0, len(y), bs)])
    return [float((pred[y == c] == c).float().mean()) for c in range(n_classes)]


def run_fedavg(model_fn, train, test, n_clients=40, rounds=40, local_epochs=4, lr=0.05, batch=32,
               alpha=0.5, samples_per_client=1500, participation=1.0, seed=0, attack_fn=None, on_round=None,
               aggregate_fn=None, log=print):
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    rng = np.random.default_rng(seed)
    (xtr, ytr), (xte, yte) = train, test
    parts = dirichlet_partition(ytr.numpy(), n_clients, alpha, samples_per_client, seed)
    gmodel = model_fn()
    work = model_fn()
    hist = []
    for r in range(1, rounds + 1):
        t0 = time.time()
        gvec = parameters_to_vector(gmodel.parameters()).detach().clone()
        chosen = np.arange(n_clients) if participation >= 1 else np.sort(
            rng.choice(n_clients, max(1, int(round(participation * n_clients))), replace=False))
        deltas = []
        for c in chosen:
            idx = torch.as_tensor(parts[c])
            x, y = xtr[idx], ytr[idx]
            if attack_fn is not None:
                y = attack_fn.poison_data(c, r, y)
            vector_to_parameters(gvec.clone(), work.parameters())
            local_train(work, x, y, local_epochs, lr, batch, gen)
            d = parameters_to_vector(work.parameters()).detach() - gvec
            if attack_fn is not None:
                d = attack_fn.poison_update(c, r, d)
            deltas.append(d)
        if attack_fn is not None and hasattr(attack_fn, "finalize"):
            deltas = attack_fn.finalize(r, chosen, deltas)
        if on_round is not None:
            on_round(r, chosen, deltas)
        agg = aggregate_fn(r, chosen, deltas) if aggregate_fn is not None else torch.stack(deltas).mean(0)
        vector_to_parameters(gvec + agg, gmodel.parameters())
        acc = evaluate(gmodel, xte, yte)
        hist.append(dict(round=r, test_acc=acc, sec=time.time() - t0, recall=per_class_recall(gmodel, xte, yte)))
        log(f"round {r:3d}  acc {acc:.4f}  ({hist[-1]['sec']:.1f}s)")
    return gmodel, hist, parts
