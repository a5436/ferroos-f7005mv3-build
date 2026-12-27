#!/usr/bin/env bash
set -euo pipefail

dest="$1/package/ferro-tailscale"
assets=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
pin=dc016621cac5ab90f0fd4731d96ac9ba920093ba
version=1.106.7
hash=2d94275c1370e6cf1e759fb292ba2b9907cf96de53094b9af19b12ae52abc38e

git init -q "$tmp/packaging"
git -C "$tmp/packaging" fetch --depth 1 https://github.com/GuNanOvO/openwrt-tailscale.git "$pin"
git -C "$tmp/packaging" checkout --detach FETCH_HEAD
test "$(git -C "$tmp/packaging" rev-parse HEAD)" = "$pin"
recipe="$tmp/packaging/package/tailscale"
grep -Fx "PKG_VERSION:=$version" "$recipe/Makefile"
grep -Fx "PKG_HASH:=$hash" "$recipe/Makefile"
tags=$(sed -n 's/^GO_PKG_TAGS:=//p' "$recipe/Makefile")
[[ "$tags" =~ ^[a-z_,]+$ && "$tags" == *ts_include_cli* ]]

curl -fsSL --retry 3 "https://codeload.github.com/tailscale/tailscale/tar.gz/v$version" -o "$tmp/source.tar.gz"
echo "$hash  $tmp/source.tar.gz" | sha256sum -c -
tar -xzf "$tmp/source.tar.gz" -C "$tmp"
mkdir -p "$dest/files"
cp "$assets/tailscale.mk" "$dest/Makefile"
cp "$recipe/files/tailscale.init" "$recipe/files/tailscale.conf" "$dest/files/"
cat > "$dest/files/05-tailscale-firstboot" <<'EOF'
#!/bin/sh
# Keep a fresh installation inactive until the administrator starts it.
if [ ! -e /etc/tailscale/tailscaled.state ]; then
	/etc/init.d/tailscale disable
fi
EOF

cd "$tmp/tailscale-$version"
export GOOS=linux GOARCH=arm64 CGO_ENABLED=0 GOTOOLCHAIN=local
go mod verify
go build -trimpath -mod=readonly -tags "$tags" \
  -ldflags "-s -w -X tailscale.com/version.shortStamp=$version" \
  -o "$dest/files/tailscaled" ./cmd/tailscaled
readelf -h "$dest/files/tailscaled" | grep 'AArch64'
