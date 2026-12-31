"""Independent real-linear adjoint test on the archived Al quadrature.

Only the quadrature is taken from CP2K. The AO functions, basis phases,
density variations, and spin kernel are synthetic, not a model of aluminium.
"""

import itertools
import json
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def read_mesh(label):
    files = list((ROOT / "validation-20261018/runs" / label).glob("*/output.out"))
    assert len(files) == 1
    rows = re.findall(r"^ BRILLOUIN\|\s+\d+\s+([.\d]+)\s+([.\d -]+)$", files[0].read_text(), re.M)
    mesh = {}
    for value, xyz in rows:
        k = np.fromstring(xyz, sep=" ")
        index = tuple(np.rint(3 * k).astype(int))
        multiplicity = round(27 * float(value))
        assert len(index) == 3 and index not in mesh
        assert np.max(np.abs(index / np.float64(3) - k)) < 5.1e-6
        assert abs(multiplicity / 27 - float(value)) < 5.1e-6
        mesh[index] = multiplicity
    assert sum(mesh.values()) == 27
    return mesh


def stars():
    # Conventional Cartesian axes, fcc primitive direct lattice vectors as rows.
    a = np.ones((3, 3)) - np.eye(3)
    rotations = []
    for p in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            o = np.eye(3)[list(p)] * signs
            r = a @ o @ np.linalg.inv(a)
            assert np.array_equal(r, np.rint(r))
            rotations.append((o, r.astype(int)))
    pairs = read_mesh("al-canonical-full")
    assert len(pairs) == 14
    mesh = read_mesh("al-canonical-reduced")
    result = []
    seen = set()
    for rep, count in mesh.items():
        members = {}
        for o, r in rotations:
            k = (r @ rep + 1) % 3 - 1
            if tuple(k) in members:
                continue
            # One s and three p functions. Relative Bloch phase models
            # a lattice translation of the p centre, not present in the Al cell.
            u = np.eye(4, dtype=complex)
            u[1:, 1:] = o * np.exp(2j * np.pi * (k[0] - rep[0]) / 3)
            members[tuple(k)] = (u, False)
            if np.any(k):
                members[tuple(-k)] = (u.conj(), True)
        assert len(members) == count and not seen.intersection(members)
        assert np.array_equal(members[rep][0], np.eye(4))
        assert sum(pairs.get(k, 0) for k in members) == count
        seen.update(members)
        result.append(members)
    assert len(seen) == 27 and len(result) == 4
    return result


def run():
    groups = stars()
    rng = np.random.default_rng(42)
    # Generic samples without point-group covariance, but with time reversal.
    samples = {}
    for group in groups:
        for k, (_, reverse) in group.items():
            if reverse:
                samples[k] = samples[tuple(-np.array(k))].conj()
            else:
                samples[k] = rng.normal(size=(11, 4)).astype(complex)
                if any(k):
                    samples[k] += 1j * rng.normal(size=(11, 4))
                samples[k] /= 4
    weights = np.array([len(g) / 27 for g in groups])
    a = rng.normal(size=(22, 22))
    kernel = (a + a.T) / 10

    def variation():
        z = rng.normal(size=(4, 2, 4, 4)) + 1j * rng.normal(size=(4, 2, 4, 4))
        h = (z + z.conj().swapaxes(-1, -2)) / 2
        for i, group in enumerate(groups):
            if len(group) == 1:  # Gamma
                h[i] = h[i].real
        return weights[:, None, None, None] * h

    def density(p):
        n = np.zeros((2, 11))
        for group, block in zip(groups, p):
            for k, (u, reverse) in group.items():
                b = samples[k]
                q = u @ (block.conj() if reverse else block) @ u.conj().T
                n += np.einsum("gi,sij,gj->sg", b.conj(), q, b).real / len(group)
        return n.ravel()

    def pullback(v, single=False):
        result = np.zeros((4, 2, 4, 4), dtype=complex)
        for out, group in zip(result, groups):
            for k, (u, reverse) in group.items():
                b = samples[k]
                potential = b.T @ (v.reshape(2, 11, 1) * b.conj())
                q = u.conj().T @ potential @ u
                if single:
                    # At the representative only, in its original AO gauge.
                    out[:] = q
                    break
                out += (q.conj() if reverse else q) / len(group)
        return result

    def energy(p):
        n = density(p)
        return 0.5 * n @ kernel @ n

    err = []
    for _ in range(32):
        x, y = variation(), variation()
        vx, vy = kernel @ density(x), kernel @ density(y)
        xy = np.vdot(x, pullback(vy)).real
        yx = np.vdot(y, pullback(vx)).real
        one = np.vdot(x, pullback(vy, True)).real - np.vdot(y, pullback(vx, True)).real
        h = 2.0**-10
        fd = (energy(y + h * x) - energy(y - h * x)) / (2 * h)
        err.append([abs(xy - density(x) @ vy), abs(xy - yx), abs(xy - fd), abs(one)])
    maxima = np.max(err, axis=0)
    assert max(maxima[:2]) < 1e-13 and maxima[2] < 1e-10 and maxima[3] > 1e-3
    return {
        "multiplicities": [len(g) for g in groups],
        "pairs": len(err),
        "step": h,
        "max_work_error": maxima[0],
        "max_reciprocity_error": maxima[1],
        "max_finite_difference_error": maxima[2],
        "max_single_member_defect": maxima[3],
    }


if __name__ == "__main__":
    data = json.dumps(run(), indent=2)
    (ROOT / "star-results.json").write_text(data + "\n")
    print(data)
