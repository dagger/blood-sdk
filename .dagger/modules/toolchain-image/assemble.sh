#!/bin/sh
# Writes what Blood builds with, and nothing else, for one architecture:
#   /out/tools   LLVM, LLD, Clang, the C library's objects and headers, and Git, on top of the base image
#   /out/blood   Blood's own release
# It runs none of it, so it assembles any architecture on any machine.
#
# usage: assemble.sh ARCH BLOOD_VERSION BLOOD_SHA256 SNAPSHOT     /base is the base image's files
set -eu
arch=$1 version=$2 sum=$3 snapshot=$4
case $arch in
  amd64) triple=x86_64-linux-gnu release=x86_64 ;;
  arm64) triple=aarch64-linux-gnu release=arm64 ;;
  *) echo "no Blood release for $arch" >&2; exit 1 ;;
esac

# The packages of one day, the base image's, so that a build next year finds the same ones.
cat > /etc/apt/sources.list.d/debian.sources <<SOURCES
Types: deb
URIs: http://snapshot.debian.org/archive/debian/$snapshot
Suites: trixie trixie-updates
Components: main
Signed-By: /usr/share/keyrings/debian-archive-keyring.pgp

Types: deb
URIs: http://snapshot.debian.org/archive/debian-security/$snapshot
Suites: trixie-security
Components: main
Signed-By: /usr/share/keyrings/debian-archive-keyring.pgp
SOURCES
echo 'Acquire::Check-Valid-Until "false"; Acquire::Retries "5";' > /etc/apt/apt.conf.d/snapshot
dpkg --add-architecture "$arch"
apt-get update -qq
apt-get install -y -qq --no-install-recommends binutils-multiarch ca-certificates curl >/dev/null

# Every package the tools can need, unpacked and not installed.
mkdir -p /debs /all && cd /debs
packages=$(apt-cache depends --recurse --no-recommends --no-suggests --no-conflicts --no-breaks --no-replaces --no-enhances \
  "clang-19:$arch" "libclang-common-19-dev:$arch" "lld-19:$arch" "git:$arch" "libc6-dev:$arch" "libgcc-14-dev:$arch" ca-certificates |
  grep -E "^[a-z0-9]" | sed "s/:$arch\$//" | sort -u)
for p in $packages; do echo "$p:$arch"; done | xargs apt-get download -qq 2>/dev/null || {
  # A name in the list can be a virtual package, or one for all architectures.
  for p in $packages; do apt-get download -qq "$p:$arch" 2>/dev/null || apt-get download -qq "$p" 2>/dev/null || true; done
}
for deb in *.deb; do dpkg-deb -x "$deb" /all; done

# The files Blood opens and runs, then the libraries those need, except what the base has.
tools=/out/tools
lib=usr/lib/$triple gcc=usr/lib/gcc/$triple/14
mkdir -p "$tools"
add() {
  for f in "$@"; do
    [ -e "/base/$f" ] || [ -e "$tools/$f" ] || [ -L "$tools/$f" ] && continue
    [ -e "/all/$f" ] || { echo "missing from the packages: $f" >&2; exit 1; }
    mkdir -p "$tools/$(dirname "$f")"
    cp -a "/all/$f" "$tools/$f"
    if [ -L "/all/$f" ]; then
      case $(readlink "/all/$f") in
        /*) add "$(readlink "/all/$f" | cut -c2-)" ;;
        *) add "$(realpath -m --relative-to=/ "/$(dirname "$f")/$(readlink "/all/$f")")" ;;
      esac
    else
      for need in $(readelf -d "/all/$f" 2>/dev/null | sed -n 's/.*(NEEDED).*\[\(.*\)\]/\1/p'); do
        [ -e "/base/$lib/$need" ] || [ -e "/base/lib/$triple/$need" ] || [ -e "/base/lib64/$need" ] || [ -e "/base/lib/$need" ] ||
          { [ -e "/all/$lib/$need" ] && add "$lib/$need"; } || { [ -e "/all/usr/lib/llvm-19/lib/$need" ] && add "usr/lib/llvm-19/lib/$need"; } ||
          { echo "missing library $need of $f" >&2; exit 1; }
      done
    fi
  done
}
add usr/bin/clang-19 usr/bin/ld.lld-19 usr/bin/wasm-ld-19
add "$lib/libLLVM.so.19.1"
add "$lib/Scrt1.o" "$lib/crt1.o" "$lib/crti.o" "$lib/crtn.o" "$lib/libc.so" "$lib/libc_nonshared.a" "$lib/libm.so"
add "$gcc/crtbegin.o" "$gcc/crtend.o" "$gcc/crtbeginS.o" "$gcc/crtendS.o" "$gcc/libgcc.a" "$gcc/libgcc_s.so"
add usr/bin/git usr/lib/git-core/git-remote-https

# The headers of C, Linux and Clang, for packages with C code of their own.
for p in libc6-dev linux-libc-dev libclang-common-19-dev; do dpkg-deb -x /debs/"$p"_*.deb /headers; done
mkdir -p "$tools/usr/lib/llvm-19/lib/clang/19"
cp -a /headers/usr/include "$tools/usr/include"
cp -a /headers/usr/lib/llvm-19/lib/clang/19/include "$tools/usr/lib/llvm-19/lib/clang/19/include"

# Git reads the certificates from one file, which installing the package would write.
mkdir -p "$tools/etc/ssl/certs"
cat /all/usr/share/ca-certificates/mozilla/*.crt > "$tools/etc/ssl/certs/ca-certificates.crt"

# The licence of each package that a file came from.
for deb in /debs/*.deb; do
  dpkg-deb --fsys-tarfile "$deb" | tar -t | sed 's,^\./,,' | grep -v '/$' | while read -r f; do
    [ -f "$tools/$f" ] && echo yes && break
  done | grep -q yes || continue
  copyright=usr/share/doc/$(dpkg-deb -f "$deb" Package)/copyright
  [ -e "/all/$copyright" ] && mkdir -p "$tools/$(dirname "$copyright")" && cp -L "/all/$copyright" "$tools/$copyright"
done

# Blood's release, checked against its published SHA-256, without the parts that builds don't
# read: its guide for agents, and a second, smaller compiler.
curl -fsSL --retry 3 "https://github.com/anomalyco/blood/releases/download/v$version/blood-$version-linux-$release.tar.gz" -o /tmp/blood.tar.gz
echo "$sum  /tmp/blood.tar.gz" | sha256sum -c - >/dev/null
mkdir -p /out/blood/opt/blood /out/blood/usr/local/bin
tar -xzf /tmp/blood.tar.gz -C /out/blood/opt/blood --no-same-owner --exclude=./share --exclude=share --exclude=./blood-dev --exclude=blood-dev
ln -s /opt/blood/blood /out/blood/usr/local/bin/blood
