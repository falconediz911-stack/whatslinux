#!/usr/bin/env bash
# Builds dist/: install.sh, the .deb and the .rpm. Uses dpkg-deb and rpmbuild, or podman when they are missing.
set -euo pipefail
cd "$(dirname "$0")"
v=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' src/whatslinux)
w=$(mktemp -d); trap 'rm -rf -- "$w"' EXIT
rm -rf dist; mkdir -p dist

python3 - "$v" <<'P'
import sys
t = open("packaging/install.sh.in").read().replace("@VERSION@", sys.argv[1])
for k, f in (("@APP@", "whatslinux"), ("@DESKTOP@", "whatslinux.desktop"), ("@ICON@", "whatslinux.svg")):
    t = t.replace(k, open("src/" + f).read().rstrip("\n"))
open("dist/install.sh", "w").write(t)
P
chmod 755 dist/install.sh

r="$w/deb"
install -Dm755 src/whatslinux "$r/usr/bin/whatslinux"
install -Dm644 src/whatslinux.desktop "$r/usr/share/applications/whatslinux.desktop"
install -Dm644 src/whatslinux.svg "$r/usr/share/icons/hicolor/scalable/apps/whatslinux.svg"
install -Dm644 LICENSE "$r/usr/share/doc/whatslinux/copyright"
mkdir -p "$r/DEBIAN"
sed "s/@VERSION@/$v/; s/@SIZE@/$(du -sk "$r/usr" | cut -f1)/" packaging/control > "$r/DEBIAN/control"
chmod -R u=rwX,go=rX "$r"
deb="whatslinux_$v-1_all.deb"
if command -v dpkg-deb >/dev/null; then dpkg-deb --root-owner-group -b "$r" "dist/$deb"
else podman run --rm --network none -v "$w:/w:Z" docker.io/library/debian:trixie dpkg-deb --root-owner-group -b /w/deb "/w/$deb"; cp "$w/$deb" dist/; fi

mkdir -p "$w/rpm/SOURCES" "$w/rpm/SPECS"
cp src/* LICENSE "$w/rpm/SOURCES/"
sed "s/@VERSION@/$v/" packaging/whatslinux.spec > "$w/rpm/SPECS/whatslinux.spec"
if command -v rpmbuild >/dev/null; then rpmbuild --quiet -bb --define "_topdir $w/rpm" "$w/rpm/SPECS/whatslinux.spec"
else podman run --rm -v "$w/rpm:/r:Z" registry.fedoraproject.org/fedora:latest sh -c 'dnf -qy install rpm-build >/dev/null 2>&1 && rpmbuild --quiet -bb --define "_topdir /r" /r/SPECS/whatslinux.spec'; fi
cp "$w"/rpm/RPMS/noarch/*.rpm dist/
(cd dist && sha256sum -- * > SHA256SUMS)
ls -l dist
