#!/bin/sh
# What the SDK asks of the image, in the image.
set -eu
mkdir -p /tmp/app && cd /tmp/app
cat > package.blood <<'X'
Package { name: "app", entry: "app.main" }
X
cat > main.blood <<'X'
namespace app

@derive(std.Json)
pub struct Point { x: i64, y: i64 }

pub fn text() -> str { std.json.encode(Point { x: 1, y: 2 }) }

pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } { std.sys.Stdio.write_out(text())? }

test "a point is JSON" { assert text() == "{\"x\":1,\"y\":2}" }
X
# Blood takes the proofs of its standard library from the image: without them it checks a thousand
# definitions more, and every first build is slow.
checks=$(blood --self-profile build --dev -o /tmp/dev 2>&1 | grep -oE '[0-9]+ checks' | head -1 | cut -d' ' -f1)
[ "${checks:-1000}" -lt 100 ] || { echo "Blood checked ${checks:-an unknown number of} definitions: it did not use its store" >&2; exit 1; }
blood build --release -o /tmp/release
[ "$(/tmp/dev)" = '{"x":1,"y":2}' ]
[ "$(/tmp/release)" = '{"x":1,"y":2}' ]
blood test
blood pkg add github:infinitytmbots/humanize.blood@v0.1.0 --name humanize
sed -i 's/std.json.encode(Point { x: 1, y: 2 })/humanize.bytes(1536)/' main.blood
blood build --dev -o /tmp/packaged
[ "$(/tmp/packaged)" = "1.5 KB" ]
# A package can have C code of its own.
mkdir /tmp/ffi && cd /tmp/ffi
cat > package.blood <<'X'
Package {
    name: "ffi_app"
    entry: "ffi_app.main"
    ffi: Ffi { symbols: ["shout"], linux: Link { c_sources: ["shout.c"] } }
}
X
cat > shout.c <<'X'
#include <ctype.h>
#include <stdint.h>
#include <linux/limits.h>
int32_t shout(int32_t c) { return c < PATH_MAX ? toupper(c) : 0; }
X
cat > main.blood <<'X'
namespace ffi_app

extern service Shout { fn shout(c: i32) -> i32 = "shout"; }

pub fn main() -> u8 { provide { Shout } { Shout.shout(97).to_u8() } }
X
blood build --dev -o /tmp/ffi/app
status=0; /tmp/ffi/app || status=$?
[ $status = 65 ]
cd /tmp/app
# The SDK passes sources as a patch.
printf 'diff --git a/new b/new\nnew file mode 100644\n--- /dev/null\n+++ b/new\n@@ -0,0 +1 @@\n+hi\n' | git apply
[ "$(cat new)" = hi ]
