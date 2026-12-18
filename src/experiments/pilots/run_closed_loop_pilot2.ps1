$ErrorActionPreference = "Continue"
$py = "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe"
$c = "$env:USERPROFILE\Downloads\Thesis\code"
Set-Location $c
$env:OMP_NUM_THREADS = "1"; $env:MKL_NUM_THREADS = "1"
New-Item -ItemType Directory "$c\runs\logs2", "$c\runs\closed2", "$c\runs\exp2_logs" -Force | Out-Null

# Phase 1: open-loop logs to train the 5-class attributor (16 runs)
$p1 = @()
foreach ($al in 0.1, 100) { foreach ($sc in "static", "switch") { foreach ($sd in @(@(0, 1), @(2, 3))) {
    $p1 += Start-Process -FilePath $py -ArgumentList "src/experiments/pilots/open_loop_logs.py --alphas $al --schedules $sc --seeds $($sd -join ' ')" -WorkingDirectory $c -RedirectStandardOutput "$c\runs\exp2_logs\p1_$al_$sc_$($sd[0]).txt" -RedirectStandardError "$c\runs\exp2_logs\p1e_${al}_${sc}_$($sd[0]).txt" -WindowStyle Hidden -PassThru } } }
$p1 | Wait-Process

# Phase 2: closed-loop runs (6 conditions x 2 alphas, 4 seeds each)
$p2 = @()
foreach ($al in 0.1, 100) { foreach ($cond in "clean", "none", "median", "binary", "classaware", "oracle") {
    $p2 += Start-Process -FilePath $py -ArgumentList "src/experiments/study/closed_loop_study.py --condition $cond --alpha $al --seeds 10 11 12 13" -WorkingDirectory $c -RedirectStandardOutput "$c\runs\exp2_logs\p2_${cond}_$al.txt" -RedirectStandardError "$c\runs\exp2_logs\p2e_${cond}_$al.txt" -WindowStyle Hidden -PassThru } }
$p2 | Wait-Process
"DONE" | Out-File "$c\runs\exp2_logs\DONE.txt"
