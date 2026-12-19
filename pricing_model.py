ROUND_S, THINK_S = 3.537, 15.0
floo = ROUND_S * (0.045 + 0.5 * 0.015) / 3600
e2b = (ROUND_S + THINK_S) * (2 * 0.000014 + 0.5 * 0.0000045)
daytona = (ROUND_S + THINK_S) * (0.0504 + 0.0162) / 3600
cloudflare = (ROUND_S + THINK_S) * (0.0000025 + 4 * 0.00000007) + 0.2 * 0.000020
print(f"floo ${floo:.6f} e2b ${e2b:.6f} daytona ${daytona:.6f} cloudflare ${cloudflare:.6f}")
