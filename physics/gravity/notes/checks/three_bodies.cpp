// The three-body equations in Voisin et al. (2020), Appendix A, with
// universal coupling. Carry one derivative through the same calculation.
// Coordinates are in light seconds, velocities in c, masses in GM/c^3.
// Body 0 is the pulsar, 1 the inner white dwarf, 2 the outer white dwarf.
#include <algorithm>
#include <array>
#include <cmath>
using L = long double;
struct R {
    L x, d;
    constexpr R(L x = 0, L d = 0) : x(x), d(d) {}
    R operator+(R y) const { return {x + y.x, d + y.d}; }
    R operator-(R y) const { return {x - y.x, d - y.d}; }
    R operator*(R y) const { return {x * y.x, x * y.d + d * y.x}; }
    R operator/(R y) const {
        L z = x / y.x;
        return {z, (d - z * y.d) / y.x};
    }
    void operator+=(R y) {
        x += y.x;
        d += y.d;
    }
    friend R operator*(L a, R y) { return R(a) * y; }
    friend R operator/(L a, R y) { return R(a) / y; }
};
R root(R r) {
    const L t = std::sqrt(r.x);
    return {t, r.d / (2 * t)};
}
L norm(R y) { return std::max(std::abs(y.x), std::abs(y.d) * 1.e-6L); }

static_assert(sizeof(R) == 2 * sizeof(L));
static_assert(sizeof(L) >= 10);

// Components 0..8 are positions, 9..17 velocities, 18 the accumulated
// deficit in the pulsar mechanism reading. The two potentials are positive.
using State = std::array<R, 19>;
using Triple = std::array<R, 3>;
constexpr int S = 8;

R dot(const R *a, const R *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

State rate(const R *mu, const State &y, int mode, L pivot) {
    State s{};
    Triple v2{}, U{}, d[3][3]{};
    R weight[3][3]{}, inv[3][3]{};
    for (int i = 0; i < 3; ++i) {
        v2[i] = dot(&y[9 + 3 * i], &y[9 + 3 * i]);
        for (int j = 0; j < 3; ++j)
            if (i != j) {
                for (int k = 0; k < 3; ++k)
                    d[i][j][k] = y[3 * j + k] - y[3 * i + k];
                const R rr = dot(d[i][j].data(), d[i][j].data());
                const R pot = mu[j] / root(rr);
                U[i] += pot;
                weight[i][j] = pot / rr;
                inv[i][j] = 1 / rr;
                for (int k = 0; k < 3; ++k)
                    s[9 + 3 * i + k] += weight[i][j] * d[i][j][k];
            }
    }
    // Use the Newtonian accelerations inside the 1PN corrections.
    const State base = s;
    for (int i = 0; i < 3; ++i) {
        const R *v = &y[9 + 3 * i];
        for (int k = 0; k < 3; ++k)
            s[3 * i + k] = v[k];
        for (int j = 0; j < 3; ++j)
            if (i != j) {
                const R *D = d[i][j].data();
                const R *w = &y[9 + 3 * j];
                const R *a = &base[9 + 3 * j];
                const R dw = dot(D, w);
                const R l = v2[i] + 2 * v2[j] - 4 * dot(v, w) -
                            1.5L * dw * dw * inv[i][j] + 0.5L * dot(D, a) -
                            4 * U[i] - U[j];
                const R m = 4 * dot(D, v) - 3 * dw;
                const R h = 3.5L / inv[i][j];
                // The possible departures are differentiated at zero. None changes
                // the reference orbit. Modes 1 and 2 perturb the leading pull.
                R z{};
                if (mode == 1 && (i == 0 || j == 0))
                    z.d = 1;
                if (mode == 2)
                    z.d = -std::log(root(dot(D, D)).x / pivot);
                R pn{1, (mode == 3) ? 1.L : 0.L};
                for (int k = 0; k < 3; ++k)
                    s[9 + 3 * i + k] +=
                        weight[i][j] *
                        (pn * (D[k] * l + (w[k] - v[k]) * m + h * a[k]) + z * D[k]);
            }
    }
    s[18] = v2[0] / 2 + U[0];
    // Test potential and kinetic terms in the mechanism separately.
    if (mode == 4)
        s[18].d = U[0].x;
    if (mode == 5)
        s[18].d = v2[0].x / 2;
    return s;
}

// Eight-stage Gauss collocation. g holds integrals of cardinal
// polynomials up to the eight nodes and finally over the whole step.
// The initial, mass and output buffers contain (value, derivative) pairs.
extern "C" int advance(const L *masses, const L *initial, const L *g, int n,
                       const L *t, L *out, L limit, int mode, L pivot) {
    State y{}, err{}, f[S];
    Triple mu;
    for (int k = 0; k < 3; ++k)
        mu[k] = {masses[2 * k], masses[2 * k + 1]};
    for (int k = 0; k < 19; ++k)
        y[k] = {initial[2 * k], initial[2 * k + 1]};
    L time = 0;
    for (int n0 = 0; n0 < n; ++n0) {
        do {
            L h = t[n0] - time;
            if (h < 0)
                return -1;
            if (!h)
                break;
            bool stop = (h <= limit);
            if (!stop)
                h = limit;
            f[0] = rate(mu.data(), y, mode, pivot);
            for (int i = 1; i < S; ++i)
                f[i] = f[0];
            bool converged = false;
            for (int it = 0; it < 32; ++it) {
                L worst = 0;
                for (int i = 0; i < S; ++i) {
                    State a = y;
                    for (int k = 0; k < 19; ++k) {
                        R x{};
                        for (int j = 0; j < S; ++j)
                            x += g[i * S + j] * f[j][k];
                        a[k] += h * x;
                    }
                    const auto v = rate(mu.data(), a, mode, pivot);
                    for (int k = 0; k < 19; ++k) {
                        L unit = (k < 9 ? 1.0L : 1.e4L);
                        worst = std::max(worst, norm(v[k] - f[i][k]) * unit);
                    }
                    f[i] = v;
                }
                if (worst < 2.e-21L) {
                    converged = true;
                    break;
                }
            }
            if (!converged)
                return n0 + 1;
            // Compensated summation for the accepted step.
            for (int k = 0; k < 19; ++k) {
                R x{};
                for (int j = 0; j < S; ++j)
                    x += g[S * S + j] * f[j][k];
                R step = h * x - err[k];
                R next = y[k] + step;
                err[k] = (next - y[k]) - step;
                y[k] = next;
            }
            time = stop ? t[n0] : time + h;
        } while (time < t[n0]);
        for (int k = 0; k < 19; ++k) {
            *out++ = y[k].x;
            *out++ = y[k].d;
        }
    }
    return 0;
}
