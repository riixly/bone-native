#!/usr/bin/env bash
# Times long lists and large screens on this computer: bash bench/reach/run.sh [ROUNDS]. BLOOD names another way to start Blood.
set -euo pipefail
cd "$(dirname "$0")/../.."
blood=${BLOOD:-blood}
cp workspace.blood workspace.kept; cp package.lock package.kept
trap 'mv workspace.kept workspace.blood; mv package.kept package.lock' EXIT
echo 'Workspace { members: ["bone", "bench/reach"] }' > workspace.blood
$blood pkg lock
mkdir -p build
$blood build bench/reach --release -o build/reach.exe
for _ in $(seq "${1:-1}"); do ./build/reach.exe; done
