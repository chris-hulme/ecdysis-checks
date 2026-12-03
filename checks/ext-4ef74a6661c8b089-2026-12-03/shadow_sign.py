"""Check of ext:4ef74a6661c8b089 (Vertogradov and Ovgun 2024, Theorem 2).

Metric: ds^2 = -F0(r) e^{alpha g(r)} dt^2 + (...)^{-1} dr^2 + r^2 dOmega^2,
F0 = 1 - X(r)/r. For a distant observer the shadow radius is the critical
impact parameter B = min_r r / sqrt(F0(r) e^{alpha g(r)}); g_rr does not enter.
Theorem 2 (first order in alpha << 1): g(r_ph0) > 0 shrinks the shadow,
g(r_ph0) < 0 enlarges it. No external data. Units M = 1.
"""
import hashlib, json, os
import numpy as np

SEED = os.environ.get("ECDYSIS_SEED", "0")  # a string; never parsed as an integer
rng = np.random.default_rng(int.from_bytes(hashlib.sha256(SEED.encode()).digest()[:8], "big"))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")


def shadow(F, rh, rmax=60.0):
    """Global minimum of b(r) = r / sqrt(F(r)) on (rh, rmax); returns (B, r_min)."""
    r = np.linspace(rh * (1 + 1e-6) + 1e-9, rmax, 120001)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = r / np.sqrt(F(r))
    b[~np.isfinite(b)] = np.inf
    i = int(np.argmin(b))
    lo, hi = r[max(i - 1, 0)], r[min(i + 1, len(r) - 1)]
    gr = (np.sqrt(5) - 1) / 2
    bf = lambda x: x / np.sqrt(F(np.array([x]))[0])
    for _ in range(200):  # golden-section refinement
        c, d = hi - gr * (hi - lo), lo + gr * (hi - lo)
        if bf(c) < bf(d):
            hi = d
        else:
            lo = c
    x = 0.5 * (lo + hi)
    return bf(x), x


def random_g():
    c = rng.normal(0, 1, 4)
    a, rc, w = rng.normal(0, 1), rng.uniform(2.3, 8.0), rng.uniform(0.2, 1.5)
    return lambda r: sum(c[k] * r ** -(k + 1) for k in range(4)) + a * np.exp(-((r - rc) / w) ** 2)


SEEDS = {  # name: (F0, horizon)
    "schwarzschild": (lambda r: 1 - 2 / r, 2.0),
    "reissner_nordstrom_q2_0.5": (lambda r: 1 - 2 / r + 0.5 / r**2, 1 + np.sqrt(0.5)),
}
SMALL, LARGE, N = 1e-4, 0.5, 200
res = {}
viol_small = {"pos": 0, "neg": 0}
viol_large = {"pos": 0, "neg": 0}
n_pos = n_neg = 0
max_dev_coef = 0.0
for name, (F0, rh) in SEEDS.items():
    B0, r0 = shadow(F0, rh)
    for _ in range(N):
        g = random_g()
        g0 = g(np.array([r0]))[0]
        if abs(g0) < 0.05:
            continue
        sgn = "pos" if g0 > 0 else "neg"
        n_pos += sgn == "pos"
        n_neg += sgn == "neg"
        for al, store in ((SMALL, viol_small), (LARGE, viol_large)):
            B, _ = shadow(lambda r: F0(r) * np.exp(al * g(r)), rh)
            if (sgn == "pos" and B >= B0) or (sgn == "neg" and B <= B0):
                store[sgn] += 1
            if al == SMALL:  # first order: B = B0 (1 - k alpha g0), k = 1/2 expected
                k = -(B - B0) / (B0 * al * g0)
                max_dev_coef = max(max_dev_coef, abs(k - 0.5))

# The paper's five Schwarzschild-seed examples, deformation small (eps).
eps = 1e-3
F0s = lambda r: 1 - 2 / r
EX = {
    "ex1_reissner_nordstrom": lambda r: 1 - 2 / r + eps / r**2,
    "ex2_hairy_l1": lambda r: 1 - (2 + eps) / r + eps * np.exp(-r),
    "ex3_hayward": lambda r: 1 - 2 * r**2 / (r**3 + 2 * eps),
    "ex4_eeh_mu1": lambda r: 1 - 2 / r + eps / r**2 - 0.4 * eps**2 / r**6,
    "ex5_mog": lambda r: 1 - 2 * (1 + eps) / r + eps * (1 + eps) / r**2,
}
B0s, _ = shadow(F0s, 2.0)
agree = 0
for k, F in EX.items():
    ag0 = np.log(F(np.array([3.0]))[0] / F0s(np.array([3.0]))[0])  # alpha g(3M)
    rh = 2.0 if k != "ex5_mog" else 1 + eps + np.sqrt((1 + eps) ** 2 - eps * (1 + eps)) + 1e-9
    if k == "ex1_reissner_nordstrom":
        rh = 1 + np.sqrt(1 - eps)
    if k == "ex3_hayward":
        rh = 1.99
    B, _ = shadow(F, rh)
    ok = (ag0 > 0 and B < B0s) or (ag0 < 0 and B > B0s)
    res[k + "_agrees"] = int(ok)
    agree += ok

res.update({
    "n_random_g_pos": int(n_pos), "n_random_g_neg": int(n_neg),
    "violations_small_alpha_pos": viol_small["pos"],
    "violations_small_alpha_neg": viol_small["neg"],
    "violations_alpha_0p5_pos": viol_large["pos"],
    "violations_alpha_0p5_neg": viol_large["neg"],
    "max_abs_dev_first_order_coef_from_half": round(float(max_dev_coef), 6),
    "examples_agreeing": int(agree),
    "test_passed": int(viol_small["pos"] == 0 and viol_small["neg"] == 0 and agree == 5),
})
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "results.json"), "w") as fh:
    json.dump(res, fh, indent=2, sort_keys=True)
print(json.dumps(res, indent=2, sort_keys=True))
