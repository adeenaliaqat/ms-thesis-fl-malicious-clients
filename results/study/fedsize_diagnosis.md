## 10 clients, alpha 0.1 (rows true, cols predicted: ['benign', 'sign', 'noise', 'labelflip', 'stealth'])
[[946   0   0  14   0]
 [  0  58   0   0   2]
 [  0   0  58   2   0]
 [ 52   0   0  68   0]
 [  0   0   0   0   0]]

## 10 clients, alpha 100.0 (rows true, cols predicted: ['benign', 'sign', 'noise', 'labelflip', 'stealth'])
[[960   0   0   0   0]
 [  0  60   0   0   0]
 [  0   0  58   2   0]
 [ 16   0   0 104   0]
 [  0   0   0   0   0]]

## 40 clients, alpha 0.1 (rows true, cols predicted: ['benign', 'sign', 'noise', 'labelflip', 'stealth'])
[[3917    0    0  163    0]
 [   0  179    0    0    1]
 [   0    5  115    0    0]
 [  41    0    0  139    0]
 [   0    2    0    0  238]]

## 40 clients, alpha 100.0 (rows true, cols predicted: ['benign', 'sign', 'noise', 'labelflip', 'stealth'])
[[4079    1    0    0    0]
 [   0  180    0    0    0]
 [   0    0  120    0    0]
 [   2    0    0  178    0]
 [   0  192    0    0   48]]

                 cos_med  cos_prev  norm_ratio  sign_agree  fc_cos_med  fc_rowmax
n_clients label                                                                  
10        0        0.410     0.785       0.996       0.685       0.386      1.363
          1       -0.460     0.773       1.127       0.374      -0.431      1.480
          2        0.226     0.162       2.356       0.615       0.231      2.386
          3        0.247     0.725       1.627       0.672       0.171      3.480
40        0        0.363     0.795       1.001       0.649       0.337      1.393
          1       -0.219     0.755       1.080       0.433      -0.196      1.610
          2        0.207     0.158       2.127       0.574       0.245      2.142
          3        0.263     0.761       1.559       0.651       0.206      3.461
          4       -0.141     0.556       0.717       0.306      -0.156      0.833