"""Measure grid convergence for -Delta u = 2 pi^2 sin(pi x) sin(pi y).

Run from the repository root: python -m examples.poisson_convergence
"""
from __future__ import annotations

import math

import numpy as np

from app.adapters.poisson_fd import PoissonFDAdapter
from examples._common import adapter_receipt, emit_report


def run() -> dict:
    rows = []
    for n in (7, 15, 31):
        spec = {"gridN": n}
        result = PoissonFDAdapter().run(spec, {"purpose": "offline-researcher-example"})
        rep = result.outputRepresentations[0]
        h = 1 / (n + 1)
        coordinates = np.arange(1, n + 1, dtype=float) * h
        exact = np.outer(np.sin(math.pi * coordinates), np.sin(math.pi * coordinates))
        computed = np.asarray(rep["values"])
        # The sampled sine product is an eigenvector of the five-point matrix.
        discrete_eigenvalue = 8 / h**2 * math.sin(math.pi * h / 2)**2
        discrete_reference = (2 * math.pi**2 / discrete_eigenvalue) * exact
        rows.append({
            "inputSpec": spec, "gridSpacing": h,
            "maxGridError": float(np.max(np.abs(computed - exact))),
            "maxDiscreteReferenceError": float(np.max(np.abs(computed - discrete_reference))),
            "residualInf": result.residuals["linf"],
            "adapterReceipt": adapter_receipt(result),
        })
    orders = [math.log2(coarse["maxGridError"] / fine["maxGridError"])
              for coarse, fine in zip(rows, rows[1:])]
    checks = {
        "all_adapters_completed": all(r["adapterReceipt"]["status"] == "completed" for r in rows),
        "grid_errors_decrease": all(b["maxGridError"] < a["maxGridError"] for a, b in zip(rows, rows[1:])),
        "observed_orders_between_1_9_and_2_1": all(1.9 < p < 2.1 for p in orders),
        "discrete_references_agree_within_1e_minus_10": all(r["maxDiscreteReferenceError"] < 1e-10 for r in rows),
        "discrete_residuals_below_1e_minus_8": all(r["residualInf"] < 1e-8 for r in rows),
        "evidence_remains_numerical": all(
            e["grade"] == "NUMERICAL INDICATOR" for r in rows for e in r["adapterReceipt"]["evidenceRecords"]),
    }
    return {"problem": "Unit square, zero Dirichlet boundary, u(x,y)=sin(pi x)sin(pi y)",
            "gridResults": rows, "observedOrders": orders, "checks": checks,
            "interpretation": "Observed second-order behavior on three finite grids; no all-grid convergence proof is performed."}


if __name__ == "__main__":
    raise SystemExit(emit_report("poisson_convergence", run(), [
        "examples/poisson_convergence.py", "app/adapters/poisson_fd.py",
    ]))
