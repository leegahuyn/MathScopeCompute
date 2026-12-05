"""Compare a sampled linear ODE with its analytic exponential solution.

Run from the repository root: python -m examples.ode_decay
"""
from __future__ import annotations

import math

from app.adapters.ode_ivp import ODEIVPAdapter
from examples._common import adapter_receipt, emit_report


def run() -> dict:
    spec = {"model": "linear_scalar", "a": -0.5, "y0": 2.0,
            "t0": 0.0, "t1": 4.0, "samples": 81,
            "rtol": 1e-10, "atol": 1e-12}
    result = ODEIVPAdapter().run(spec, {"purpose": "offline-researcher-example"})
    trajectory = result.outputRepresentations[0]
    times = trajectory["time"]
    values = trajectory["state"]
    exact = [spec["y0"] * math.exp(spec["a"] * (t - spec["t0"])) for t in times]
    max_error = max(abs(y - ref) for y, ref in zip(values, exact))
    checks = {
        "adapter_completed": result.status == "completed",
        "sample_count_matches_request": len(times) == len(values) == spec["samples"],
        "interval_endpoints_match": times[0] == spec["t0"] and times[-1] == spec["t1"],
        "max_sample_error_below_1e_minus_8": max_error < 1e-8,
        "positive_decreasing_samples": all(v > 0 for v in values) and all(
            later < earlier for earlier, later in zip(values, values[1:])),
        "evidence_remains_numerical": all(e.grade == "NUMERICAL INDICATOR" for e in result.evidenceRecords),
    }
    return {"inputSpec": spec, "checks": checks,
            "reference": "y(t) = 2 exp(-t/2)",
            "endpoint": {"time": times[-1], "computed": values[-1], "reference": exact[-1]},
            "maxSampleError": max_error, "adapterReceipt": adapter_receipt(result)}


if __name__ == "__main__":
    raise SystemExit(emit_report("ode_decay", run(), [
        "examples/ode_decay.py", "app/adapters/ode_ivp.py",
    ]))
