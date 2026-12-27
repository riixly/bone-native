#!/usr/bin/env bash
# For the checks on GitHub: fetches the Blood that this version needs, and makes sure that it is the right file.
set -euo pipefail
version=0.0.25
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64) file=blood-$version-linux-x86_64.tar.gz; sum=0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84 ;;
  Darwin-arm64) file=blood-$version-macos-arm64.tar.gz; sum=d480f13c805a11a829297fd5dcc9cb0cef71fbcbbacae87725dd3edaabdbe566 ;;
  *) echo "No Blood for this machine here. See its releases." >&2; exit 1 ;;
esac
to=${RUNNER_TEMP:-$HOME}/blood; mkdir -p "$to"
curl -fsSL -o "$to/$file" "https://github.com/anomalyco/blood/releases/download/v$version/$file"
echo "$sum  $to/$file" | shasum -a 256 -c -
tar xzf "$to/$file" -C "$to"
bin=$(dirname "$(find "$to" -type f -name blood | head -1)")
[ -z "${GITHUB_PATH:-}" ] || echo "$bin" >> "$GITHUB_PATH"
"$bin/blood" --version
