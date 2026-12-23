#!/usr/bin/env python3
"""Runs the SDK as a user does, through the dagger CLI, in a workspace it makes, and writes what
it saw to e2e/report.md. It needs the dagger CLI, git, an engine and the network, and no Blood.

usage: e2e/run.py [--sdk ADDRESS] [--keep]

--sdk installs the SDK from an address, such as github.com/dagger/blood-sdk@main, instead of this
checkout. TMPDIR chooses where the workspace goes, and --keep leaves it there.
"""
import argparse, datetime, os, pathlib, re, shutil, subprocess, sys, tempfile, time

SDK = pathlib.Path(__file__).resolve().parent.parent
FIXTURES = SDK / "e2e/fixtures"
HELLO = "github.com/shykes/daggerverse/hello@v0.3.0"
HUMANIZE = 'Dep { name: "humanize", source: .Git { url: "https://github.com/infinitytmbots/humanize.blood.git", tag: "v0.1.0" }, caps: [] }'
options = argparse.ArgumentParser(description="End-to-end run of the Blood SDK")
options.add_argument("--sdk", default="./blood-sdk")
options.add_argument("--keep", action="store_true")
options = options.parse_args()
rows = []


def dagger(*args, cwd=None, env=None):
    started = time.time()
    r = subprocess.run(["dagger", *args], cwd=cwd or ws, env={**os.environ, "NO_COLOR": "1", **(env or {})},
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    r.seconds, r.text = time.time() - started, r.stdout + r.stderr
    return r


def expect(what, ok, saw="", seconds=0.0):
    rows.append((ok, what, saw.replace("\n", " ⏎ ")[:90], seconds))
    print(f"{'ok  ' if ok else 'FAIL'} {seconds:6.2f}s  {what}  {'' if ok else saw}", flush=True)


def check(what, run, want="", code=0, exact=False):
    """A command, the text its output must have, and its exit status: a number, or a set."""
    out = run.stdout.strip() if exact else run.text
    ok = run.returncode in (code if isinstance(code, set) else {code}) and (out == want if exact else want in out)
    expect(what, ok, want, run.seconds)
    if not ok:
        print(f"     want {code} {want!r}\n     got  {run.returncode} {run.text[-1500:]}")


def call(module, *args, **kw):
    return dagger("--progress=report", "api", "call", module, *args, **kw)


def processes(run):
    """How many processes the engine ran for a command, rather than finding their results."""
    return len(re.findall(r"exec\.processRun DONE", run.text))


ws = pathlib.Path(tempfile.mkdtemp(prefix="blood-sdk-e2e-"))
mods = ws / ".dagger/modules"
subprocess.run(["git", "init", "-q", ws], check=True)
# The checkout is also the files that the modules' functions read.
shutil.copytree(SDK, ws / "blood-sdk", symlinks=True, ignore=shutil.ignore_patterns(".git", ".blood", ".dagger", "dagger.toml", "dagger.lock", "e2e"))

# ── Install the SDK and create a module ──────────────────────────────────────────────────────
check(f"install the SDK from {options.sdk}", dagger("module", "install", options.sdk), "Installed module")
check("create a module", dagger("module", "init", "blood", "--name", "ci-tools", "-y"), "Automatically installed")
check("list its functions", dagger("api", "functions", "ci-tools"), "Finds the lines of the source that match a pattern.")
check("call a function that returns a container", call("ci-tools", "container", "with-exec", "--args=pwd", "stdout"), "/src", exact=True)
check("give the constructor an argument", call("ci-tools", "--base-image=alpine:3.21", "base-image"), "alpine:3.21", exact=True)
check("run a pipeline on the workspace", call("ci-tools", "grep", "--pattern=^name = .blood-sdk"), 'name = "blood-sdk"')

# ── Third-party modules and packages ─────────────────────────────────────────────────────────
ci = mods / "ci-tools"
check("add a Dagger module from the Daggerverse", dagger("module", "client", "add", HELLO, "-y", cwd=ci))
with open(ci / "main.blood", "a") as f:
    f.write((FIXTURES / "greet/append.blood").read_text())
manifest = (ci / "package.blood").read_text()
(ci / "package.blood").write_text(manifest.replace('Dep { name: "dagger" }\n', f'Dep {{ name: "dagger" }}\n        {HUMANIZE}\n'))
check("add a Blood package from GitHub", dagger("generate", "-y"))
expect("package.lock pins the package", "LockedDep" in (ci / "package.lock").read_text())
check("one function uses both", call("ci-tools", "greet"), "HELLO, BLOOD!!!!!! (18 KB)", exact=True)

# ── Values, errors and state ─────────────────────────────────────────────────────────────────
check("create an empty module", dagger("module", "init", "blood", "--name", "types-test", "--template=empty", "-y"))
types = mods / "types-test/main.blood"
types.write_text((FIXTURES / "types/main.blood").read_text())
check("generate it", dagger("generate", "-y", "dag://#WorkspaceSDK.generate"))
T = "types-test"
for what, args, want in [
    ("defaults and optional arguments", ["hello", "--name", "Bob"], 'hi "you", Bob quiet -1 3 a+b'),
    ("given optional arguments", ["hello", "--name", "Bob", "--maybe", "5", "--level", "4"], 'hi "you", Bob quiet 5 4 a+b'),
    ("constructor arguments", ["--greeting", "yo", "--volume", "LOUD", "hello", "--name", "Bob"], "yo, Bob LOUD -1 3 a+b"),
    ("an enum field", ["volume"], "QUIET"),
    ("an object as a result, with its state", ["louder", "--by=LOUD", "--all-of=QUIET,LOUD", "hello", "--name", "x"], 'hi "you", x LOUD -1 3 n2'),
    ("a list of objects", ["people", "--names=a,b", "name"], "a\nb"),
    ("a function of each object, and hidden state", ["people", "--names=a,b", "shout", "--times", "3"], "a x 3 7\nb x 3 7"),
    ("integers and floats", ["add", "--a", "2", "--b", "1.5"], "3.5"),
    ("a boolean set to false", ["add", "--a", "2", "--b", "1.5", "--c=false"], "0"),
    ("a boolean as a result", ["flip", "--on"], "false"),
    ("a container as a result", ["container-echo", "--string-arg", "hey", "stdout"], 'hey hi "you"'),
    ("an object that is there", ["maybe-file", "--there", "contents"], "contents of a"),
    ("an object that isn't", ["maybe-file"], "null"),
    ("a list of files", ["files", "contents"], "x0\nx1\nx2"),
    ("directories and a platform as arguments", ["read-all", "--dirs=./blood-sdk/templates", "--platform", "linux/arm64"], "default/,empty/\nlinux/arm64"),
    ("text that looks like code", ["last"], 'hi "you"}{ z}} " {{'),
    ("two pipelines at once", ["both"], "one two"),
    ("the exit code of a failed exec, caught", ["exit-code"], "7"),
]:
    check(what, call(T, *args), want, exact=True)
check("a secret as an argument", call(T, "read-all", "--dirs=./blood-sdk/templates", "--secret", "env://E2E_SECRET", env={"E2E_SECRET": "hunter2"}), "secret of 7")
check("a service bound to a container", call(T, "fetch"), "Welcome to nginx!")
check("a directory argument with default_path and ignore", call(T, "grep-dir", "--pattern", "^name = .blood-sdk"), 'name = "blood-sdk"')
check("an error type of the module's", call(T, "hello", "--name", "Bob", "--level", "11"), "TooLoud { level: 11 }", code=1)
check("an error the module makes", call(T, "fail-own"), 'no "Dockerfile" here', code=1)
check("a failed exec keeps its exit code and output", call(T, "fail-exec"), "oh no", code=7)
check("a crash says where", call(T, "crash"), "bounds_check", code={1, 101})
a, b = call(T, "random"), call(T, "random")
expect("+cache=never runs on every call", a.stdout != b.stdout, seconds=a.seconds + b.seconds)

# ── Checks and generators ────────────────────────────────────────────────────────────────────
check("a check passes", dagger("check", "dag://#TypesTest.passes"), "1 passed")
check("a generator's file is missing", dagger("check", "dag://#TypesTest.stamp.stale"), "generated files are not up to date", code=1)
check("the generator writes it", dagger("generate", "-y", "dag://#TypesTest.stamp"))
expect("the file is there", (ws / "stamp.txt").read_text() == "stamped\n")
check("what the SDK generated is up to date", dagger("check", "dag://#WorkspaceSDK.generate.stale"), "passed")

# ── A Blood module that uses another ─────────────────────────────────────────────────────────
check("create a caller", dagger("module", "init", "blood", "--name", "caller", "-y"))
check("add the local module to it", dagger("module", "client", "add", "../types-test", "-y", cwd=mods / "caller"))
with open(mods / "caller/main.blood", "a") as f:
    f.write("\n" + (FIXTURES / "caller/append.blood").read_text())
check("generate it", dagger("generate", "-y", "dag://#WorkspaceSDK.generate"))
check("objects, enums and lists cross modules", call("caller", "relay", "--name", "Joe"), "ahoy, Joe LOUD -1 5 a+b / ann x 2 7, ben x 2 7 / QUIET / 0.0 / x1 / ./x:beta", exact=True)

# ── Packages that modules share ──────────────────────────────────────────────────────────────
shutil.copytree(FIXTURES / "shared", ws, dirs_exist_ok=True, ignore=shutil.ignore_patterns("append.blood"))
check("create another module", dagger("module", "init", "blood", "--name", "publisher", "--template=empty", "-y"))
sharers = {"ci-tools": "CiTools", "publisher": "Publisher"}
for module, name in sharers.items():
    with open(mods / module / "main.blood", "a") as f:
        f.write((FIXTURES / "shared/append.blood").read_text().replace("{{Object}}", name))
    package = mods / module / "package.blood"
    package.write_text(package.read_text().replace('Dep { name: "dagger" }\n', 'Dep { name: "dagger" }\n        Dep { name: "shared", source: .Path { path: "../../../lib/shared" } }\n'))
check("two modules use a package outside of both", dagger("generate", "-y", "dag://#WorkspaceSDK.generate"))
for module, name in sharers.items():
    check(f"{module} calls it, and it uses another package and the Dagger API", call(module, "shared-greeting"), f"hi {name}! 3.21.0", exact=True)
util = ws / "lib/util/util.blood"
own = f"?{time.time_ns()}"
util.write_text(util.read_text().replace("$text!", f"$text{own}"))
for module, name in sharers.items():
    check(f"{module} sees an edit of it without generating", call(module, "shared-greeting"), f"hi {name}{own} 3.21.0", exact=True)
shared_trace = ["-vvv", "--debug", "--progress=plain", "api", "call", "publisher", "shared-greeting"]
dagger(*shared_trace)
(ws / "lib/util/README.md").write_text(own)
(ws / "lib/util/util_tests.blood").write_text('namespace util\ntest "loud" { assert loud("a") != "a" }\n')
other = dagger(*shared_trace)
expect("other files beside it run nothing", other.returncode == 0 and processes(other) == 0, f"{processes(other)} processes", other.seconds)
shutil.copytree(ws / "lib/util", ws / "lib/more")
(ws / "lib/more/package.blood").write_text('Package { name: "more" }')
for f in (ws / "lib/more").glob("util*.blood"):
    f.write_text(f.read_text().replace("namespace util", "namespace more"))
package = ws / "lib/shared/package.blood"
package.write_text(package.read_text().replace('Dep { name: "util" }', 'Dep { name: "util" }\n        Dep { name: "more", source: .Path { path: "../more" } }'))
check("one more package asks for generating", call("publisher", "shared-greeting"), "run dagger generate after changing the packages that it uses", code=1)
check("generate again", dagger("generate", "-y", "dag://#WorkspaceSDK.generate"))
check("and it works", call("publisher", "shared-greeting"), f"hi Publisher{own} 3.21.0", exact=True)
package = mods / "publisher/package.blood"
linked = package.read_text()
package.write_text(linked.replace("lib/shared", "lib/nowhere"))
check("refuse a package that isn't there", dagger("generate", "-y", "dag://#WorkspaceSDK.generate"), "there is no lib/nowhere/package.blood", code=1)
package.write_text(linked)

# ── What an edit costs ───────────────────────────────────────────────────────────────────────
# The engine keeps the results of earlier runs, so each run edits differently.
mark = f"oh dear {time.time_ns()}"
trace = ["-vvv", "--debug", "--progress=plain", "api", "call", T, "volume"]
dagger(*trace)
(mods / "types-test/README.md").write_text(mark)
readme = dagger(*trace)
types.write_text(types.read_text().replace("oh no", mark))
edit = dagger(*trace)
expect("an edit builds the module, and one of another file does not",
       edit.returncode == readme.returncode == 0 and processes(edit) == processes(readme) + 1,
       f"{processes(edit)} and {processes(readme)} processes", edit.seconds)
check("an edited body runs without generating", call(T, "fail-exec"), mark, code=7)
good = types.read_text()
types.write_text(good.replace("add(m: TypesTest, a: i64", "add(m: TypesTest, a: str"))
check("a changed signature asks for generating", call(T, "volume"), "run dagger generate after changing them", code=1)

# ── Branches of one module, on one engine ────────────────────────────────────────────────────
types.write_text(good)
branches = [pathlib.Path(shutil.copytree(ws, f"{ws}-branch{i}", symlinks=True)) for i in range(4)]
for turn in (1, 2):
    marks = [f"branch {i}, {time.time_ns()}" for i in range(len(branches))]
    for branch, own in zip(branches, marks):
        (branch / ".dagger/modules/types-test/main.blood").write_text(good.replace("contents of a", own))
    started = time.time()
    running = [subprocess.Popen(["dagger", "--progress=report", "api", "call", T, "maybe-file", "--there", "contents"], cwd=branch,
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for branch in branches]
    answers = [p.communicate()[0].strip() for p in running]
    expect(f"four branches build at once and get their own results, turn {turn}", answers == marks, " / ".join(answers), time.time() - started)
for branch in branches:
    shutil.rmtree(branch, ignore_errors=True)

# ── What generation refuses ──────────────────────────────────────────────────────────────────
for what, old, new, want in [
    ("a check that returns a value", "/// Runs a container.", "/// +check", "a check returns nothing and fails when it finds a problem"),
    ("a type the API has not", "at: i64 = 9", "at: u64 = 9", "which the API cannot carry: use i64"),
    ("an unknown pragma", "/// Runs a container.", "/// +chekc", "`+chekc` is no pragma of a function"),
    ("an unknown API type", "-> dagger.Service", "-> dagger.Servant", "no type of the Dagger API"),
    ("no main object", "pub struct TypesTest {", "pub struct Tests {", "no struct for the main object of the module types-test"),
]:
    types.write_text(good.replace(old, new))
    check("refuse " + what, dagger("generate", "-y", "dag://#WorkspaceSDK.generate"), want, code=1)
types.write_text(good)

# ── A program that is no module ──────────────────────────────────────────────────────────────
app = ws / "tools/app"
shutil.copytree(FIXTURES / "plain", app)
check("add a client to a plain program", dagger("module", "client", "add", HELLO, "-y", cwd=app))
tools = ["blood-sdk", "toolchain", "with-directory", "--path=/src", "--source=tools/app", "with-exec"]
check("test it without an engine", call(*tools, "--args=blood,test", "combined-output"), "passed=1")
check("run it", call(*tools, "--args=blood,run", "stdout"), "hello, plain!")
(app / "workspace.blood").unlink()
(app / "package.blood").write_text((app / "package.blood").read_text().replace('Dep { name: "dagger" }', 'Dep { name: "dagger" }, Dep { name: "util" }'))
(ws / "workspace.blood").write_text('Workspace { members: ["lib/*", "tools/app", "tools/app/dagger"] }\n')
check("generate it as a member of the repository's workspace", dagger("generate", "-y", "dag://#WorkspaceSDK.generate"))
check("build the repository's workspace", call("blood-sdk", "toolchain", "with-directory", "--path=/src", "--source=.", "with-exec", "--args=blood,build,--dev,app.main,-o,/tmp/app", "combined-output"), "built app.main")

passed = sum(1 for r in rows if r[0])
version = dagger("version").stdout.split()[1]
blood = call("blood-sdk", "toolchain", "with-exec", "--args=blood,--version", "stdout").stdout.split()[1]
report = [f"# End-to-end report\n\n{passed} of {len(rows)} passed on {datetime.date.today()}, with the SDK from `{options.sdk}`, Dagger {version} and Blood {blood}.",
          "Run `e2e/run.py` to repeat it. The times are of whole CLI commands on one machine.\n",
          "| | What | Expected output | Time |", "|---|---|---|---|"]
report += [f"| {'✔' if ok else '✘'} | {what} | {'`' + want.replace('|', chr(92) + '|') + '`' if want else ''} | {f'{s:.1f}s' if s else ''} |" for ok, what, want, s in rows]
(SDK / "e2e/report.md").write_text("\n".join(report) + "\n")
print(f"\n{passed} of {len(rows)} passed; see e2e/report.md")
if options.keep:
    print("workspace:", ws)
else:
    shutil.rmtree(ws, ignore_errors=True)
sys.exit(0 if passed == len(rows) else 1)
