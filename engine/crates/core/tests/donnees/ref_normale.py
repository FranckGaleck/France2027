"""Valeurs de référence en haute précision (module decimal, 120 chiffres) pour Φ et Φ⁻¹."""
from decimal import Decimal as D, getcontext
from statistics import NormalDist
getcontext().prec = 120
PI = D("3.14159265358979323846264338327950288419716939937510582097494459230781640628620899862803482534211706798214808651328230664709384460955058223172535940812848111745028410270193852110555964462294895493038196")
SQRT2 = D(2).sqrt()
def erf(x):
    s = D(0); t = x; n = 0; x2 = x*x
    while True:
        terme = t / (2*n+1)
        s += terme
        if abs(terme) < D(10)**-110 and n > 5: break
        n += 1
        t = -t * x2 / n
    return 2/PI.sqrt()*s
def Phi(x):
    return (1 + erf(x/SQRT2))/2
def dens(x):
    return (-(x*x)/2).exp()/(2*PI).sqrt()
def inv(p):
    p = D(p); x = D(repr(NormalDist().inv_cdf(float(p))))
    for _ in range(8):
        x = x - (Phi(x)-p)/dens(x)
    return x
ps = sorted(set([2.0**-k for k in range(1, 39)] + [i/64 for i in range(1, 64)] + [1-2.0**-k for k in range(1, 39)] + [1e-10, 1e-6, 0.025, 0.975, 0.1, 0.9]))
xs = [i/8 for i in range(-56, 57)]
print("// Généré par un script Python (module decimal, 120 chiffres) : Φ(x) et Φ⁻¹(p) de référence.")
print("pub const PHI: &[(f64, f64)] = &[")
for x in xs:
    print(f"    ({x!r}, {float(Phi(D(x)))!r}),")
print("];")
print("pub const PHI_INV: &[(f64, f64)] = &[")
for p in ps:
    print(f"    ({p!r}, {float(inv(p))!r}),")
print("];")
