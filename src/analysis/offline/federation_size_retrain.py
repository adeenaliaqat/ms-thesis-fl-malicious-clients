"""Test whether the 40-client type confusion is a training mismatch: grouped CV by seed on the 40-client logs only."""
import sys

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import GroupKFold

from study_common import COLS, load

df = load("logs_fedsize")
df["n"] = df.file.map(df.groupby("file").client.max() + 1)
d = df[(df.n == 40) & (df.alpha == 100)].reset_index(drop=True)
print("runs", d.file.nunique(), "seeds", sorted(d.seed.unique()))
pred = np.zeros(len(d), int)
for tr, te in GroupKFold(n_splits=min(4, d.seed.nunique())).split(d, groups=d.seed):
    rf = RandomForestClassifier(n_estimators=150, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=6).fit(d.iloc[tr][COLS].values, d.label.values[tr])
    pred[te] = rf.predict(d.iloc[te][COLS].values)
y = d.label.values
print("in-setting CV macro-F1", round(f1_score(y, pred, labels=sorted(set(y.tolist())), average="macro"), 3))
print(confusion_matrix(y, pred, labels=range(5)))
