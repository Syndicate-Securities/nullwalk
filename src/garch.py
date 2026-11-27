"""
GJR-GARCH(1,1) volatility model, used by the turbulence-kept benchmark.

    r(t) = mu + e(t),     e(t) = s(t) * z(t)
    s²(t) = omega + (alpha + gamma * [e(t-1) < 0]) * e²(t-1) + beta * s²(t-1)

A surprise yesterday raises today's variance (alpha), more so after a fall
(gamma), and variance decays back towards its long-run level at rate beta.
omega is set so that the long-run variance omega / (1 - alpha - gamma/2 - beta)
equals the sample variance ("variance targeting"). The remaining three
parameters maximise the Gaussian log-likelihood

    l = -1/2 * sum_t [ log s²(t) + e²(t) / s²(t) ]

found by a grid search that is refined three times. This needs only NumPy.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

MAX_PERSISTENCE = 0.999


@dataclass(frozen=True)
class GarchFit:
    mu: float
    omega: float
    alpha: float
    gamma: float
    beta: float
    loglik: float

    @property
    def persistence(self) -> float:
        return self.alpha + self.gamma / 2 + self.beta

    @property
    def long_run_variance(self) -> float:
        return self.omega / (1.0 - self.persistence)

    def as_dict(self) -> dict:
        return {**asdict(self), "persistence": self.persistence}


def conditional_variance(eps: np.ndarray, omega, alpha, gamma, beta, v0: float) -> np.ndarray:
    """s²(t) for t = 0..n-1, starting from v0, for one parameter set."""
    v = np.empty(len(eps))
    v[0] = v0
    for t in range(1, len(eps)):
        e = eps[t - 1]
        v[t] = omega + (alpha + gamma * (e < 0)) * e * e + beta * v[t - 1]
    return v


def _loglik(eps, s2, alpha, gamma, beta):
    """Log-likelihood for many parameter sets at once (1-D arrays of equal length)."""
    valid = (alpha >= 0) & (gamma >= 0) & (beta >= 0) & (alpha + gamma / 2 + beta < MAX_PERSISTENCE)
    a, g, b = (np.where(valid, x, 0.0) for x in (alpha, gamma, beta))
    omega = s2 * (1.0 - a - g / 2 - b)
    v = np.full(a.shape, s2)
    ll = np.zeros(a.shape)
    for t in range(len(eps)):
        if t:
            e = eps[t - 1]
            v = omega + (a + g * (e < 0)) * e * e + b * v
        ll -= 0.5 * (np.log(v) + eps[t] * eps[t] / v)
    return np.where(valid, ll, -np.inf)


def fit(log_returns: np.ndarray) -> GarchFit:
    """Fit the model to a series of daily log returns."""
    r = np.asarray(log_returns, dtype="float64")
    mu = float(r.mean())
    eps = r - mu
    s2 = float(np.mean(eps * eps))

    axes = (np.linspace(0.0, 0.30, 16), np.linspace(0.0, 0.45, 16), np.linspace(0.0, 0.99, 34))
    for _ in range(4):  # coarse grid, then three refinements around the best point
        A, G, B = (x.ravel() for x in np.meshgrid(*axes, indexing="ij"))
        ll = _loglik(eps, s2, A, G, B)
        i = int(np.argmax(ll))
        best = (A[i], G[i], B[i])
        axes = tuple(np.linspace(c - (ax[1] - ax[0]), c + (ax[1] - ax[0]), 9) for c, ax in zip(best, axes))

    a, g, b = (float(x) for x in best)
    return GarchFit(mu=mu, omega=s2 * (1 - a - g / 2 - b), alpha=a, gamma=g, beta=b, loglik=float(ll[i]))


def standardised_residuals(log_returns: np.ndarray, f: GarchFit) -> tuple[np.ndarray, np.ndarray]:
    """Return (z, s): the real surprises divided by the model's volatility, and that volatility."""
    eps = np.asarray(log_returns, dtype="float64") - f.mu
    s = np.sqrt(conditional_variance(eps, f.omega, f.alpha, f.gamma, f.beta, f.long_run_variance))
    return eps / s, s


def simulate(f: GarchFit, z: np.ndarray, v0: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """
    Run the model forward on given shocks z (shape: days x paths).
    Returns (log returns, volatility), both shape days x paths.
    """
    n, paths = z.shape
    v = np.full(paths, f.long_run_variance if v0 is None else v0)
    r = np.empty((n, paths))
    s = np.empty((n, paths))
    for t in range(n):
        s[t] = np.sqrt(v)
        e = s[t] * z[t]
        r[t] = f.mu + e
        v = f.omega + (f.alpha + f.gamma * (e < 0)) * e * e + f.beta * v
    return r, s
