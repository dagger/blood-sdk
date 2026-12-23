#!/usr/bin/env python3
"""Compares this SDK with the Go and Ruby SDKs on the same module, bench/modules, and prints a table.

usage: bench/run.py [ROUNDS]    The SDKs take turns within each round, so that they share the
machine's bad moments. Compare numbers of one run only. TMPDIR chooses where the workspace goes.
"""
import base64, http.client, json, os, pathlib, random, shutil, statistics, subprocess, sys, tempfile, time

SDK = pathlib.Path(__file__).resolve().parent.parent
SOURCES = {"blood": ("main.blood", "main.blood"), "go": ("main.go", "main.go"), "ruby": ("bench_ruby.rb", "lib/bench_ruby.rb")}
FIELD = {"blood": "benchBlood", "go": "benchGo", "ruby": "benchRuby"}


def inner():
    """Runs in a session: times each document of the request on standard input, in milliseconds."""
    todo = json.load(sys.stdin)
    engine = http.client.HTTPConnection("127.0.0.1", int(os.environ["DAGGER_SESSION_PORT"]))
    token = base64.b64encode((os.environ["DAGGER_SESSION_TOKEN"] + ":").encode()).decode()

    def query(document):
        started = time.time()
        engine.request("POST", "/query", json.dumps({"query": document}), {"Authorization": "Basic " + token, "Content-Type": "application/json"})
        answer = json.loads(engine.getresponse().read())
        if answer.get("errors"):
            sys.exit(json.dumps(answer["errors"])[:2000])
        return (time.time() - started) * 1000

    for l in FIELD:
        query('{serveModule(address:"/.dagger/modules/bench-%s")}' % l)
        query('{%s{calls(n:1,salt:"warm")}}' % FIELD[l])
    print(json.dumps([[key, query(document) / share] for key, document, share in todo]))


def main():
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    ws = pathlib.Path(tempfile.mkdtemp(prefix="blood-sdk-bench-"))
    run = lambda *a, **kw: subprocess.run(["dagger", *a], cwd=ws, check=True, capture_output=True, text=True, **kw)
    subprocess.run(["git", "init", "-q", ws], check=True)
    shutil.copytree(SDK, ws / "blood-sdk", symlinks=True, ignore=shutil.ignore_patterns(".git", ".blood", ".dagger", "dagger.toml", "dagger.lock", "e2e", "bench"))
    for l, ref in {"blood": "./blood-sdk", "go": "dagger.io/sdk/go", "ruby": "dagger.io/sdk/ruby"}.items():
        run("module", "install", ref)
        run("module", "init", l, "--name", "bench-" + l, "--template=empty", "-y")
        shutil.copy(SDK / "bench/modules" / SOURCES[l][0], ws / ".dagger/modules" / ("bench-" + l) / SOURCES[l][1])
    run("generate", "-y")

    todo = []
    for _ in range(rounds):
        for l, f in FIELD.items():
            salt = str(random.random())
            ticks = "".join("{tick(by:%d)" % random.randrange(10**8) for _ in range(10))
            todo += [((l, "call a function"), "{%s%s{count}%s}" % (f, ticks, "}" * 10), 10),
                     ((l, "one API request, of 200"), '{%s{calls(n:200,salt:"%s")}}' % (f, salt), 200),
                     ((l, "a request with 90 object arguments"), '{%s{fan(n:90,salt:"%s")}}' % (f, salt), 1)]
    got = {}
    for key, ms in json.loads(run("--progress=report", "api", "with-session", sys.executable, __file__, "--inner", input=json.dumps(todo)).stdout):
        got.setdefault(tuple(key), []).append(ms)

    for _ in range(rounds):
        for l in FIELD:
            source = ws / ".dagger/modules" / ("bench-" + l) / SOURCES[l][1]
            text = (SDK / "bench/modules" / SOURCES[l][0]).read_text()
            for what in ("edit a function's body and call it, with the CLI", "call it again, with the CLI"):
                if what.startswith("edit"):
                    source.write_text(text.replace("EDIT", str(random.randrange(10**9))))
                started = time.time()
                run("--progress=report", "api", "call", "bench-" + l, "calls", "--n", "1", "--salt", str(random.random()))
                got.setdefault((l, what), []).append((time.time() - started) * 1000)
    shutil.rmtree(ws, ignore_errors=True)

    print(f"Median of {rounds} rounds (fastest), in ms.\n\n| | Blood | Go | Ruby |\n|---|---|---|---|")
    for what in dict.fromkeys(k[1] for k in got):
        print("| " + what + " | " + " | ".join("%.1f (%.1f)" % (statistics.median(got[l, what]), min(got[l, what])) for l in FIELD) + " |")


inner() if "--inner" in sys.argv else main()
