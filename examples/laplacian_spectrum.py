"""Compare finite Dirichlet eigenvalues with the discrete sine formula.

Run from the repository root: python -m examples.laplacian_spectrum
"""
from __future__ import annotations

import math

from app.adapters.spectrum_laplacian import LaplacianSpectrumAdapter
from examples._common import adapter_receipt, emit_report


def run() -> dict:
    spec = {"gridN": 15, "k": 6}
    result = LaplacianSpectrumAdapter().run(spec, {"purpose": "offline-researcher-example"})
    rep = result.outputRepresentations[0]
    n, k = spec["gridN"], spec["k"]
    h = 1 / (n + 1)
    reference = sorted(
        4 / h**2 * (math.sin(p * math.pi * h / 2)**2 + math.sin(q * math.pi * h / 2)**2)
        for p in range(1, n + 1) for q in range(1, n + 1)
    )[:k]
    computed = [row["value"] for row in rep["pointSpectrum"]]
    max_error = max(abs(a - b) for a, b in zip(computed, reference))
    max_residual = max(result.residuals["eigenpairResidual2"])
    return {
        "inputSpec": spec, "computedEigenvalues": computed,
        "discreteReferenceEigenvalues": reference,
        "maxDiscreteEigenvalueError": max_error, "maxEigenpairResidual2": max_residual,
        "continuumFirstEigenvalueForComparison": 2 * math.pi**2,
        "checks": {
            "adapter_completed": result.status == "completed",
            "requested_eigenvalue_count": len(computed) == k,
            "discrete_sine_formula_agrees_within_1e_minus_8": max_error < 1e-8,
            "eigenpair_residuals_below_1e_minus_8": max_residual < 1e-8,
            "first_finite_eigenvalue_below_continuum_reference": 0 < computed[0] < 2 * math.pi**2,
            "finite_scope_preserved": rep["exactInfinite"] is False,
            "evidence_remains_numerical": all(e.grade == "NUMERICAL INDICATOR" for e in result.evidenceRecords),
        },
        "adapterReceipt": adapter_receipt(result),
        "interpretation": "Agreement concerns a 225 by 225 finite matrix and six eigenvalues; it does not compute an infinite operator spectrum.",
    }


if __name__ == "__main__":
    raise SystemExit(emit_report("laplacian_spectrum", run(), [
        "examples/laplacian_spectrum.py", "app/adapters/spectrum_laplacian.py",
    ]))
