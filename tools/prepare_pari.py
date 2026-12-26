"""Stage the exact P7 source archive for pip. Print only its path to stdout."""
from hashlib import sha256
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time


# Read the preserved recipe without putting the unbuilt package on sys.path.
ROOT = Path(__file__).resolve().parents[1]
RECIPE = ROOT / "research-ide/mathscope-m3/p7/pari_runtime/src/mathscope_p7_pari"
PINS = runpy.run_path(str(RECIPE / "__init__.py"))
SIZE, SHA256 = PINS["SOURCE_BYTES"], PINS["SOURCE_SHA256"]
# Debian's pari_2.19.0.orig.tar.gz. The snapshot ID locates the file. Both
# sources and every cache hit must match the project's independent SHA-256.
SNAPSHOT = "https://snapshot.debian.org/file/1d04fadc68e46b31131bd3072adf3444a68975eb"
SOURCES = (PINS["SOURCE_URL"], SNAPSHOT)


def valid(path):
    return (path.is_file() and not path.is_symlink() and path.stat().st_size == SIZE
            and sha256(path.read_bytes()).hexdigest() == SHA256)


def download(url, target):
    # Bound the whole transfer, including redirects and slow partial responses.
    subprocess.run([
        "curl", "--disable", "--fail", "--silent", "--show-error", "--location",
        "--proto", "=https", "--proto-redir", "=https", "--max-redirs", "3",
        "--connect-timeout", "10", "--max-time", "35", "--max-filesize", str(SIZE),
        "--output", str(target), url,
    ], check=True, timeout=40)


def prepare(cache):
    cache = Path(cache).resolve() / "mathscope-pari"
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / f"{SHA256}.tar.gz"
    if valid(archive):
        print(f"Reusing verified PARI source {SHA256}", file=sys.stderr)
        return archive
    for attempt in range(2):
        if attempt:
            time.sleep(2)
        for url in SOURCES:
            print(f"Fetching {url} (round {attempt + 1}/2)", file=sys.stderr)
            with tempfile.TemporaryDirectory(dir=cache) as work:
                partial = Path(work) / "source.tar.gz"
                try:
                    download(url, partial)
                except subprocess.SubprocessError as exc:
                    print(f"PARI download failed ({type(exc).__name__})", file=sys.stderr)
                    continue
                if not valid(partial):
                    print("Rejected PARI source with incorrect length or SHA-256", file=sys.stderr)
                    continue
                partial.replace(archive)
                print(f"Verified {SIZE} bytes, SHA-256 {SHA256}", file=sys.stderr)
                return archive
    raise RuntimeError("Could not obtain a PARI source with the required size and SHA-256 after two rounds")


if __name__ == "__main__":
    pip_cache = subprocess.check_output([sys.executable, "-m", "pip", "cache", "dir"], text=True).strip()
    print(prepare(pip_cache))
