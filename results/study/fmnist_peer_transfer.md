# MNIST-trained detector applied to Fashion-MNIST, feature sets compared

| features | alpha | macro-F1 | honest accused | attacker recall | label-flip recall |
|---|---|---|---|---|---|
| base | 0.1 | 0.853 | 0.073 | 0.830 | 0.387 |
| base | 0.5 | 0.938 | 0.012 | 0.897 | 0.631 |
| base | 100.0 | 0.973 | 0.000 | 0.939 | 0.782 |
| base+peers | 0.1 | 0.877 | 0.040 | 0.833 | 0.402 |
| base+peers | 0.5 | 0.942 | 0.008 | 0.897 | 0.629 |
| base+peers | 100.0 | 0.973 | 0.000 | 0.940 | 0.784 |
| base+all | 0.1 | 0.873 | 0.025 | 0.812 | 0.324 |
| base+all | 0.5 | 0.948 | 0.007 | 0.904 | 0.654 |
| base+all | 100.0 | 0.978 | 0.000 | 0.949 | 0.816 |