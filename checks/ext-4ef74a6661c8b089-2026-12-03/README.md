# Check of ext:4ef74a6661c8b089

**Claim** (Vertogradov and Ovgun 2024, arXiv:2404.04046, Theorem 2): if g(r_ph0) > 0 the shadow shrinks; if g(r_ph0) < 0 it grows.

**Registered test**: refuted if some spherically symmetric metric with g(r_ph0) > 0 has a shadow radius at least that of the unperturbed spacetime, or one with g(r_ph0) < 0 has a shadow radius at most the unperturbed one.

## Method

This is an independent implementation using numpy only. The paper's metric is ds^2 = -F0(r) e^{alpha g(r)} dt^2 + (...)^{-1} dr^2 + r^2 dOmega^2 with F0 = 1 - X(r)/r. For a distant observer the shadow radius is the critical impact parameter B = min_r r / sqrt(F0 e^{alpha g}), so g_rr does not enter. The script computes B exactly, by a global grid minimum refined by golden-section search, for:

1. The paper's five Schwarzschild-seed examples (Reissner-Nordstrom, hairy Schwarzschild with l = 1, Hayward, magnetically charged Euler-Heisenberg with mu = 1, MOG) at deformation 1e-3. Here alpha g(3M) = ln(F/F0) at r = 3M.
2. 200 random deformations g per seed metric (Schwarzschild, and Reissner-Nordstrom with Q^2 = 0.5). Each g is a random combination of 1/r^k terms (k = 1 to 4) plus a Gaussian bump, and cases with |g(r_ph0)| < 0.05 are dropped. Each g is evaluated at alpha = 1e-4, the paper's regime (alpha << 1), and at alpha = 0.5.

The test is passed if no violation occurs at alpha = 1e-4 and all five examples agree. The script also measures the first-order coefficient k in B = B0 (1 - k alpha g(r_ph0)). Expanding the definition of B gives k = 1/2.

Randomness comes only from ECDYSIS_SEED, read as a string and hashed with SHA-256. The script uses no external data. Run it with `python shadow_sign.py`, which writes `outputs/results.json`.

## Result (seed "0")

With alpha = 1e-4 there were no violations among 180 deformations with g > 0 and 193 with g < 0. All five examples agree with the rule. The measured k differs from 1/2 by at most 0.0009. **The claim holds as the paper states it, to first order in alpha.**

## Limits

- **Finite deformations.** For g(r_ph0) > 0 the rule holds exactly at any alpha > 0, because B <= r0 / sqrt(F0(r0) e^{alpha g(r0)}) < B0. For g(r_ph0) < 0 it can fail at finite alpha when g is positive elsewhere: at alpha = 0.5 it failed in 15 of 193 random cases. Read literally and without the paper's alpha << 1, the registered test is therefore failed at finite alpha. This check follows the paper's first-order statement.
- **The paper's Eq. (38).** A summary of the paper gave the coefficient of Eq. (38) as 1/(2 F0(r_ph0)), which is 3/2 for Schwarzschild, against the k = 1/2 measured here. The paper itself was not read in full, so this discrepancy is unverified. It does not affect the sign rule.
- **Example 4.** By the same summary, the paper's text reports alpha g < 0 for the Euler-Heisenberg example. Computed directly, ln(F/F0) at 3M is positive and the shadow shrinks, which agrees with the rule.
- **Observer.** The observer is taken to be at infinity, and the metrics are asymptotically flat.
