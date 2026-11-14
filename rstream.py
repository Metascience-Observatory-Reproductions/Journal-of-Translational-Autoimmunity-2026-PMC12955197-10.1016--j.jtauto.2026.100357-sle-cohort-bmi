"""R's default random-number generator in plain NumPy: the same numbers as
`set.seed(seed); runif(n)` and `set.seed(seed); rnorm(n)` in R, without R.

R seeds the Mersenne Twister state by scrambling the integer seed with a linear congruential
generator, then draws 32-bit words and scales them by 2**-32 (kept strictly inside (0, 1)).
rnorm() uses R's default "Inversion" method: two uniforms per normal,
u = floor(2**27 * u1) + u2, then the normal quantile function of u / 2**27 (Wichura's AS 241).
"""
import math

import numpy as np


def runif(seed, n):
    s = np.uint32(seed)
    with np.errstate(over="ignore"):
        for _ in range(50):                       # initial scrambling
            s = np.uint32(69069) * s + np.uint32(1)
        state = np.empty(625, dtype=np.uint32)
        for j in range(625):
            s = np.uint32(69069) * s + np.uint32(1)
            state[j] = s
    rs = np.random.RandomState()
    rs.set_state(("MT19937", state[1:], 624))     # state[0] is R's position word, reset to 624
    words = rs.randint(0, 2**32, size=n, dtype=np.uint32).astype(np.float64)
    u = words * 2.3283064365386963e-10
    u[u <= 0.0] = 0.5 * 2.328306437080797e-10     # R's fixup() keeps the value inside (0, 1)
    u[1.0 - u <= 0.0] = 1.0 - 0.5 * 2.328306437080797e-10
    return u


def _qnorm(p):
    """Standard normal quantile, Wichura (1988) algorithm AS 241 (PPND16), as in R's qnorm()."""
    q = p - 0.5
    if abs(q) <= 0.425:
        r = 0.180625 - q * q
        return q * (((((((r * 2509.0809287301226727 + 33430.575583588128105) * r + 67265.770927008700853) * r
                        + 45921.953931549871457) * r + 13731.693765509461125) * r + 1971.5909503065514427) * r
                      + 133.14166789178437745) * r + 3.387132872796366608) / \
            (((((((r * 5226.495278852545925 + 28729.085735721942674) * r + 39307.89580009271061) * r
                 + 21213.794301586595867) * r + 5394.1960214247511077) * r + 687.1870074920579083) * r
               + 42.313330701600911252) * r + 1.0)
    r = p if q < 0 else 1.0 - p
    r = math.sqrt(-math.log(r))
    if r <= 5.0:
        r -= 1.6
        val = (((((((r * 7.7454501427834140764e-4 + 0.0227238449892691845833) * r + 0.24178072517745061177) * r
                   + 1.27045825245236838258) * r + 3.64784832476320460504) * r + 5.7694972214606914055) * r
                 + 4.6303378461565452959) * r + 1.42343711074968357734) / \
            (((((((r * 1.05075007164441684324e-9 + 5.475938084995344946e-4) * r + 0.0151986665636164571966) * r
                 + 0.14810397642748007459) * r + 0.68976733498510000455) * r + 1.6763848301838038494) * r
               + 2.05319162663775882187) * r + 1.0)
    else:
        r -= 5.0
        val = (((((((r * 2.01033439929228813265e-7 + 2.71155556874348757815e-5) * r + 0.0012426609473880784386) * r
                   + 0.026532189526576123093) * r + 0.29656057182850489123) * r + 1.7848265399172913358) * r
                 + 5.4637849111641143699) * r + 6.6579046435011037772) / \
            (((((((r * 2.04426310338993978564e-15 + 1.4215117583164458887e-7) * r + 1.8463183175100546818e-5) * r
                 + 7.868691311456132591e-4) * r + 0.0148753612908506148525) * r + 0.13692988092273580531) * r
               + 0.59983220655588793769) * r + 1.0)
    return -val if q < 0 else val


def rnorm(seed, n):
    """The first n standard normal draws of `set.seed(seed); rnorm(n)` (two uniforms each)."""
    u = runif(seed, 2 * n)
    big = 134217728.0                              # 2**27
    return np.array([_qnorm((math.floor(big * u[2 * i]) + u[2 * i + 1]) / big) for i in range(n)])
