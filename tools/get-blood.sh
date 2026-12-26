#!/usr/bin/env bash
# For the checks on GitHub: fetches the Blood that this version needs, and makes sure that it is the right file.
set -euo pipefail
version=0.0.24
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64) file=blood-$version-linux-x86_64.tar.gz; sum=e17a873659d8efbc8b772a50fdfda5d4caa34918f03d69b7bbc519028aceda94 ;;
  Darwin-arm64) file=blood-$version-macos-arm64.tar.gz; sum=092cfc0b1a1b47b59e237d0ccf419a0c39ccc57e2f88b348fea947490574fac7 ;;
  *) echo "No Blood for this machine here. See its releases." >&2; exit 1 ;;
esac
to=${RUNNER_TEMP:-$HOME}/blood; mkdir -p "$to"
curl -fsSL -o "$to/$file" "https://github.com/anomalyco/blood/releases/download/v$version/$file"
echo "$sum  $to/$file" | shasum -a 256 -c -
tar xzf "$to/$file" -C "$to"
bin=$(dirname "$(find "$to" -type f -name blood | head -1)")
[ -z "${GITHUB_PATH:-}" ] || echo "$bin" >> "$GITHUB_PATH"
"$bin/blood" --version
