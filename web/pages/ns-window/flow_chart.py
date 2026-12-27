"""NS_Band_Kit.zip의 CSV, 그래프 내장 JSON, 수치 관계를 표준 라이브러리로 대조한다.
사용법: python flow_chart.py NS_Band_Kit.zip
첨부 프로그램을 실행하지 않는다. 연속 PDE의 수치 오차 보증은 포함하지 않는다.
"""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from decimal import Decimal as D, getcontext
from math import factorial
from pathlib import Path
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("Run without -O")
getcontext().prec = 90
path = Path(sys.argv[1])
print("sha256", hashlib.sha256(path.read_bytes()).hexdigest())
archive = ZipFile(path)


def rows(name):
    return list(csv.DictReader(archive.read(name).decode("utf-8-sig").splitlines()))


def dataset(name):
    bands = defaultdict(list)
    for a in rows(name):
        k = D(a["lo"])
        assert D(a["hi"]) == 2*k
        bands[k].append({x: D(y) for x, y in a.items() if x != "run"})
    for curve in bands.values():
        assert all(a["t"] < b["t"] for a, b in zip(curve, curve[1:]))
    return bands


def embedded(key):
    html = archive.read("NS_Band_Explorer_KO.html").decode()
    # Read only the JSON literal after the declaration. Never execute HTML/JS.
    prefix = "const " + key + "="
    assert html.count(prefix) == 1
    return json.JSONDecoder(parse_float=D, parse_int=D).raw_decode(html.split(prefix)[1])[0]


def maxima(curve):
    return [i for i in range(1, len(curve)-1) if curve[i-1] < curve[i] > curve[i+1]]


data = embedded("data")
files = dict(cube="cube/cube_budget.csv", cube96="cube/cube_visc96.csv",
             inviscid="cube/cube_fine.csv", face="face/long.csv",
             small="face/tiny.csv", shear="yshear.csv")
assert data.keys() == files.keys()
cache = {}
for model, name in files.items():
    raw = cache[name] = dataset(name)
    fields = ["t", "residual", "total"]
    if model in ("cube", "face", "small"):
        fields += ["net", "source", "dissipation"]
    if model == "shear":
        fields = ["t", "y_gradient", "x_residual"]
    assert sorted(k for k, _ in data[model]) == sorted(raw)
    count = 0
    for k, points in data[model]:
        assert len(points) == len(raw[k])
        for a, p in zip(raw[k], points):
            assert len(p) == len(fields) and a["t"] == p[0]
            for key, value in zip(fields, p):
                assert abs(value-a[key]) <= D("5.01e-11")*abs(a[key]), (name,k,key,value,a[key])
                count += 1
        assert maxima([p[1] for p in points]) == maxima([a[fields[1]] for a in raw[k]])
    print("HTML vs CSV", model, len(raw), "bands", count, "numbers")

# Reconstruct interior maxima, first threshold crossings and endpoint flags.
models = ["cube/cube_visc.csv", "cube/cube_visc96.csv", "cube/cube_visc_half.csv",
          "face/long.csv", "face/longref.csv", "face/tiny.csv", "face/ref.csv"]
actual = []
for name in models:
    raw = cache[name] = cache.get(name) or dataset(name)
    for k, points in raw.items():
        times = [a["t"] for a in points]
        y = [a["residual"] for a in points]
        if name == models[0]:
            assert [(a["t"], a["residual"], a["total"]) for a in points] == [
                (a["t"], a["residual"], a["total"]) for a in cache[files["cube"]][k]]
        first = next((t for t,h in zip(times,y) if h > D(".001")), None)
        peaks = maxima(y)
        for n,i in enumerate(peaks or [None], 1):
            meta = (n, times[i], y[i]) if peaks else (None, None, None)
            actual.append((name, k, 2*k, first, *meta, int(y[-1] == max(y))))
        if name in (models[0], models[1], models[3]):
            print(name, "K", k, "max", times[y.index(max(y))], max(y), "interior",
                  " ".join(f"{times[i]}@{y[i]}" for i in peaks))
published = [(a["model"], *(D(a[x]) if a[x] else None for x in
             "lo hi first_time_above_0.001 interior_peak_order time height max_at_last_sample".split()))
             for a in rows("peaks.csv")]
assert len(actual) == len(published) == 75 and set(actual) == set(published)
print("peak rows matched", len(actual))

triad = embedded("triad")
signs = {}
err = D(0)
for a in rows("cube/triad.csv"):
    N, k, t = int(a["N"]), int(a["lo"]), D(a["t"])
    j,l,r,s,d,net = [D(a[x]) for x in
        "previous_previous low_other other source dissipation net".split()]
    b = cache[files["cube" if N == 64 else "cube96"]][k][int(32*t)]
    assert b["t"] == t and b["residual"] == D(a["residual"])
    if N == 64:
        assert all(abs(b[x]-D(a[x])) < D("1e-15") for x in ("source","dissipation","net"))
    assert triad.pop(f"{N}_{k}_{int(32*t)}") == [j,l,r,s,d,net]
    err = max(err, abs(j+l-D(a["low_low"])), abs(j+l+r-s), abs(s-d-net))
    signs[N,k,t] = (s > d)
    if t in (5,6):
        assert (s > d) == ((k,t) in ((4,6),(8,5)))
        if k == 4:
            assert (j > d) == (t == 5)
        print("N K t J L R S D S-D", N,k,t,j,l,r,s,d,s-d)
assert err < D("1e-15") and not triad and len(signs) == 260
print("triad verified", len(signs), "max abs algebra discrepancy", err)
print("S>D differs between resolutions at (K,t)",
      [(k,str(t)) for N,k,t in signs if N == 64 and signs[N,k,t] != signs[96,k,t]])

# Independent Decimal Bessel series. Local numerical check, not a global certificate.
def shear(k, t):
    js = {}
    x = t/2
    for m in range(k-1, 2*k+1):
        term = total = x**m/factorial(m)
        for n in range(1, 201):
            term *= -x*x/(n*(n+m))
            total += term
        assert abs(term) < D("1e-80")
        js[m] = total
    return (sum(m*m*js[m]**2 for m in range(k,2*k)),
            sum(m*m*js[m]*(js[m-1]-js[m+1]) for m in range(k,2*k)))


for a in rows("y_peaks.csv"):
    k = int(a["K"])
    p = max(cache["yshear.csv"][k], key=lambda x: x["y_gradient"])
    t = p["t"]
    assert t == D(a["sample_max_time"]) and abs(shear(k,t)[0]-p["y_gradient"]) < D("1e-10")
    left, right = t-D(1)/16, t+D(1)/16
    assert shear(k,left)[1] > 0 > shear(k,right)[1]
    for _ in range(36):
        mid = (left+right)/2
        if shear(k,mid)[1] > 0:
            left = mid
        else:
            right = mid
    height = shear(k,mid)[0]
    assert abs(mid-D(a["local_refinement_time"])) < D("2e-6")
    assert abs(height-D(a["B_value"])) < D("1e-10")
    print(f"Y-shear K {k} sample {t} nearby numerical peak {mid:.10f} {height:.12f}")
archive.close()
print("PASS: tabulated experiment only")
