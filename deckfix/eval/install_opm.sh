#!/usr/bin/env bash
# Install the grader's pinned OPM Flow 2026.10 and opm Python package on Ubuntu 24.04 (noble), as root: Halo's
# vLLM and hopper 1.3.0 images are both noble. apt takes OPM Flow from OPM's Launchpad PPA, verified with the PPA's
# signing key committed beside this script (fingerprint 91121C48A10BAC661586B42A50BDC27473618B59); pip takes the opm
# package by hash into DECKFIX_DEPS. Skips what is already installed at the pinned version. Prints `flow --version`.
#   bash deckfix/eval/install_opm.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
OPM_VERSION=2026.10-1~noble
DEPS=${DECKFIX_DEPS:-/opt/deckfix_deps}
PY=${PYTHON:-python3}

. /etc/os-release
[ "${VERSION_CODENAME:-}" = noble ] || { echo "install_opm.sh: needs Ubuntu 24.04 (noble), found ${PRETTY_NAME:-unknown}" >&2; exit 1; }

if [ "$(dpkg-query -W -f='${Version}' libopm-simulators-bin 2>/dev/null || true)" != "$OPM_VERSION" ]; then
  install -D -m 644 "$HERE/opm-ppa.asc" /etc/apt/keyrings/opm-ppa.asc
  echo "deb [signed-by=/etc/apt/keyrings/opm-ppa.asc] https://ppa.launchpadcontent.net/opm/ppa/ubuntu noble main" \
    > /etc/apt/sources.list.d/deckfix-opm.list
  # every OPM package at the pinned release, whatever newer one the PPA may publish later
  printf 'Package: libopm-*\nPin: version %s\nPin-Priority: 1001\n' "$OPM_VERSION" > /etc/apt/preferences.d/deckfix-opm
  apt-get update -qq
  # The vLLM image ships rdma-core 60.0 with no -dev package, while OPM's DUNE dependency reaches Ubuntu's
  # libibverbs-dev 50.0 through libopenmpi-dev, which would pin the RDMA runtime back to 50.0. A placeholder at the
  # installed version stands in for those headers, which OPM Flow never reads, and leaves the image's runtime alone.
  IBV=$(dpkg-query -W -f='${Version}' libibverbs1 2>/dev/null || true)
  if [ -n "$IBV" ] && [ "$(apt-cache policy libibverbs-dev | awk '/Candidate:/ {print $2}')" != "$IBV" ]; then
    PH=$(mktemp -d)
    mkdir "$PH/DEBIAN"
    printf 'Package: libibverbs-dev\nVersion: %s\nArchitecture: %s\nMaintainer: deckfix\nDepends: libibverbs1 (= %s)\nDescription: placeholder for RDMA headers OPM Flow does not use\n' \
      "$IBV" "$(dpkg --print-architecture)" "$IBV" > "$PH/DEBIAN/control"
    dpkg-deb --build "$PH" "$PH.deb" > /dev/null
    dpkg -i "$PH.deb" > /dev/null
  fi
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
    "libopm-simulators-bin=$OPM_VERSION" "libopm-simulators=$OPM_VERSION" "libopm-grid=$OPM_VERSION" \
    "libopm-common=$OPM_VERSION" > /dev/null
fi

"$PY" -m pip install -q --no-deps --require-hashes --target "$DEPS" -r "$HERE/requirements.txt"
PYTHONPATH="$DEPS" "$PY" -c "import opm.io.ecl"
flow --version
