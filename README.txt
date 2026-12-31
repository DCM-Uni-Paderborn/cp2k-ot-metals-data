ORBITAL TRANSFORMATION FOR METALS IN CP2K

Reproducibility materials for the article "Orbital transformation for
metals: coupled finite-temperature free-energy minimization in CP2K"
and its supporting information.

PUBLIC DATASET

The citable cumulative release is validation-2026-12-31:
https://github.com/DCM-Uni-Paderborn/cp2k-ot-metals-data/releases/tag/validation-2026-12-31

It contains the common-source electronic-structure campaign, independent
finite-matrix verification, and eleven additional canonical-density,
recovery-policy, and eight-atom Al controls. This release adds the symmetry-star adjoint
check and corrects the Al table label. No CP2K energies or timings changed.
Earlier releases remain available unchanged.

CONTENTS AND REPRODUCTION

verify_derivatives.py reproduces the fixed-number, complex-rotation,
projector, and frozen-Hamiltonian curvature checks. It does not call CP2K.
requirements.txt pins the numerical environment. Run in an isolated venv:
  python3 -m venv .venv
  .venv/bin/pip install -r requirements.txt
  .venv/bin/python verify_derivatives.py
  .venv/bin/python verify_star.py

verify_star.py reads the two archived Al quadratures. The legacy input
label al-canonical-full denotes 14 representatives (13 opposite pairs
and Gamma), not 27 independent points. The script reconstructs the four
spatial stars and tests the density adjoint with a synthetic two-spin
quadratic functional. The single-member control deliberately ignores
the other members. These are algebraic checks, not CP2K solver timings.

validation-20261018/ contains complete physical inputs, raw outputs,
model definitions, source/build provenance, and the analysis code for the
new common-source campaign. Its README.txt explains model generation,
separate executable configurations, failures, and reproduction. Run:
  .venv/bin/python validation-20261018/analyze.py
  .venv/bin/python validation-20261018/write_tables.py

coverage.json describes the numerical coverage and its limitations.
SHA256SUMS.json checks deposited-file integrity. After inspecting a data
update, regenerate the checksums with prepare_archive.py and verify them
with verify_archive.py. Regeneration does not approve the scientific
interpretation or author declarations.

The checksum manifest describes the deposited file versions. Verify a
downloaded archive before regenerating its contents, because numerical
libraries and rendering tools can produce different output bytes.

stationarity-20261019/ supplements the frozen campaign with independent
canonical-density checks, a matched eight-atom Al calculation, and a
metric-independent recovery-policy control. The baseline negative result
is retained. Its README.txt distinguishes the two executable patches and
the limited scope of the additional measurements. The cumulative follow-up
release is linked above. The original campaign contains 145 cases and
152 retained attempts. No incomplete solve is treated as a converged
physical endpoint. The comparisons do not establish converged material
properties, universal acceleration, or long-time dynamical stability.

CITATION AND LICENSING

DCM-Uni-Paderborn, Reproducibility materials and validation data for orbital
transformation for metals in CP2K, validation-2026-12-31 (2026).
Use the release URL above. No DOI is claimed.

CP2K-derived inputs, numerical data definitions, and source patches retain
their upstream licensing. The CP2K license text is included as
LICENSE.cp2k. The exact upstream source and dependency pins are recorded
in validation-20261018/manifest.json and provenance/dependencies/.
