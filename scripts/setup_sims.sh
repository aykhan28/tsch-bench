#!/usr/bin/env bash
# Fetch and build the three simulators at the commits pinned in docs/VERSIONS.md, and the local Python deps of the
# 6TiSCH Simulator. Used by docker/Dockerfile and by native installs (run from the repository root).
#
#   scripts/setup_sims.sh            # everything (idempotent: existing clones are checked, not re-cloned)
#
# Needs: git, a C toolchain, Java 25 (OpenJDK 25 from your distribution, or let Gradle's toolchain fetch one),
# Python 3 with pip, Node.js >= 8.
set -euo pipefail
cd "$(dirname "$0")/.."

CONTIKI_COMMIT=0c5e78b9f08f6a022acb09847865619155271bb8
COOJA_COMMIT=fabff3ee41eeeb6f3de7bd11f7c9cdf0a7d7dfc4
SIXTISCH_COMMIT=5b6e9f289a86624b91a46897c800309595ee81c3
TSCHSIM_COMMIT=20890b2be626343209f32ed8d425b25681384672
K7_VERSION=0.4.2

mkdir -p repos

clone() {  # url dir commit
  if [ ! -d "$2/.git" ]; then git clone -q "$1" "$2"; fi
  git -C "$2" checkout -q "$3"
  echo "$2 @ $(git -C "$2" rev-parse HEAD)"
}

clone https://github.com/contiki-ng/contiki-ng.git repos/contiki-ng "$CONTIKI_COMMIT"
# only the Cooja submodule is needed for the native (cooja) platform used by the benchmark
git -C repos/contiki-ng submodule update -q --init tools/cooja
[ "$(git -C repos/contiki-ng/tools/cooja rev-parse HEAD)" = "$COOJA_COMMIT" ] || { echo "unexpected Cooja commit"; exit 1; }

clone https://bitbucket.org/6tisch/simulator.git repos/6tisch-simulator "$SIXTISCH_COMMIT"

clone https://github.com/edi-riga/tsch-sim.git repos/tsch-sim "$TSCHSIM_COMMIT"
if git -C repos/tsch-sim apply --check ../../patches/tsch-sim-heap-fix.patch 2>/dev/null; then
  git -C repos/tsch-sim apply ../../patches/tsch-sim-heap-fix.patch && echo "tsch-sim: heap fix applied"
else
  git -C repos/tsch-sim apply --reverse --check ../../patches/tsch-sim-heap-fix.patch && echo "tsch-sim: heap fix already applied"
fi

# 6TiSCH Simulator deps, kept local; k7 is taken from its sdist (its wheel pulls numpy/pandas versions that clash)
python3 -m pip install -q --target .pydeps future netaddr gitpython psutil
if [ ! -d .pydeps/k7 ]; then
  tmp=$(mktemp -d)
  python3 -m pip download -q --no-deps --no-binary :all: "k7==$K7_VERSION" -d "$tmp"
  tar xzf "$tmp/k7-$K7_VERSION.tar.gz" -C "$tmp"
  cp -r "$tmp/k7-$K7_VERSION/k7" .pydeps/
  rm -rf "$tmp"
fi

# Cooja jar. JAVA_HOME should point at a JDK 25; Maven Central sometimes answers 429, so retry.
if [ ! -f repos/contiki-ng/tools/cooja/build/libs/cooja.jar ]; then
  for i in 1 2 3 4 5 6; do
    (cd repos/contiki-ng/tools/cooja && ./gradlew -q jar) && break
    echo "gradle failed (try $i), retrying in 60 s"; sleep 60
  done
fi
test -f repos/contiki-ng/tools/cooja/build/libs/cooja.jar
echo "setup done"
