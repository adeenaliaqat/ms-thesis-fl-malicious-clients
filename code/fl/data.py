"""Data loading and Dirichlet non-IID partitioning for the FL simulator."""
import numpy as np
import torch
from torchvision import datasets


def load_mnist(root):
    return _load(datasets.MNIST, root, 0.1307, 0.3081)


def load_fmnist(root):
    return _load(datasets.FashionMNIST, root, 0.2860, 0.3530)


def _load(cls, root, mean, std):
    tr = cls(root, train=True, download=True)
    te = cls(root, train=False, download=True)

    def prep(ds):
        x = ds.data.float().div(255).sub(mean).div(std).unsqueeze(1)
        return x, ds.targets.clone()

    return prep(tr), prep(te)


def dirichlet_partition(labels, n_clients, alpha, samples_per_client, seed, n_classes=10):
    """Label-skew partition. Each client draws class proportions from Dirichlet(alpha)
    and samples `samples_per_client` points (without reuse inside the client).
    Large alpha (e.g. 100) is close to IID, small alpha (e.g. 0.1) is strongly skewed."""
    rng = np.random.default_rng(seed)
    labels = np.asarray(labels)
    pools = {c: rng.permutation(np.where(labels == c)[0]).tolist() for c in range(n_classes)}
    parts = []
    for _ in range(n_clients):
        p = rng.dirichlet(alpha * np.ones(n_classes))
        counts = rng.multinomial(samples_per_client, p)
        idx = []
        for c, k in enumerate(counts):
            take = [pools[c].pop() if pools[c] else int(rng.choice(np.where(labels == c)[0])) for _ in range(k)]
            idx += take
        parts.append(np.array(idx))
    return parts
