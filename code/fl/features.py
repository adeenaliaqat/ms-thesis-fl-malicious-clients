"""Per-client, per-round update features (computed by the server from received updates only)."""
import torch
import torch.nn.functional as F

FC_OUT, FC_IN = 10, 512
FEATURES = ["cos_med", "cos_prev", "norm_ratio", "sign_agree", "fc_cos_med", "fc_rowmax"]


def round_features(D, prev):
    """D: (n_clients, P) update matrix for this round. prev: (n_clients, P) previous round updates or None."""
    n = D.shape[0]
    med = D.median(0).values
    cos_med = F.cosine_similarity(D, med.unsqueeze(0), dim=1)
    cos_prev = F.cosine_similarity(D, prev, dim=1) if prev is not None else torch.zeros(n)
    norms = D.norm(dim=1)
    norm_ratio = norms / norms.median().clamp_min(1e-12)
    sign_agree = (torch.sign(D) == torch.sign(med)).float().mean(1)
    fc = D[:, -(FC_OUT * FC_IN + FC_OUT):-FC_OUT].reshape(n, FC_OUT, FC_IN)
    fcm = fc.median(0).values
    fc_cos = F.cosine_similarity(fc.reshape(n, -1), fcm.reshape(1, -1), dim=1)
    rn = fc.norm(dim=2)
    fc_rowmax = (rn / rn.median(0).values.clamp_min(1e-12)).max(1).values
    return torch.stack([cos_med, cos_prev, norm_ratio, sign_agree, fc_cos, fc_rowmax], 1).numpy()
