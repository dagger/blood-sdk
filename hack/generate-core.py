#!/usr/bin/env python3
"""Writes sdk/core.gen.blood and codegen/core-types.json from the engine's schema, at the Dagger
version the SDK targets (targetVersion in blood-sdk.dang). Run it after changing that version or
the generator. It needs the dagger CLI and an engine of that version or later."""
import json, pathlib, re, subprocess, tempfile

SDK = pathlib.Path(__file__).resolve().parent.parent
version = re.search(r'let targetVersion: String! = "([^"]+)"', (SDK / "blood-sdk.dang").read_text())[1]

# The engine gives a client's schema only for a module: this one has nothing of its own.
MANIFEST = 'name = "core-schema"\n\n[entrypoint]\nkind = "dang"\nsource = "./entrypoint"\n'
MAIN = '''type Entrypoint implements ModuleEntrypoint {
  pub types(workspace: Workspace!): [TypeDef!]! {
    [typeDef.withObject("CoreSchema").withConstructor(function("", typeDef.withObject("CoreSchema")))]
  }
  pub call(workspace: Workspace!, receiverType: String!, receiverValue: JSON, fnName: String!, fnArgs: JSON!): JSON! {
    raise "this module has no function"
  }
}
'''
query = """{ directory {
  withNewFile(path: "dagger-module.toml", contents: %s) {
    withNewFile(path: "entrypoint/main.dang", contents: %s) {
      asModuleSource { withEngineVersion(version: %s) { clientSchemaIntrospectionJson { contents } } }
    } } } }""" % tuple(json.dumps(t) for t in (MANIFEST, MAIN, version))


def dagger(*args, **kw):
    return subprocess.run(["dagger", "--progress=report", *args], cwd=SDK, check=True, stdout=subprocess.PIPE, text=True, **kw).stdout


answer = json.loads(dagger("api", "query", input=query))
while "contents" not in answer:
    answer = next(iter(answer.values()))
with tempfile.TemporaryDirectory(dir=SDK) as tmp:
    tmp = pathlib.Path(tmp)
    (tmp / "schema.json").write_text(answer["contents"])
    dagger("api", "call", "-m", ".", "toolchain", "with-directory", "--path=/src", "--source=codegen",
           "with-file", "--path=/schema.json", f"--source={tmp.name}/schema.json",
           "with-exec", "--args=blood,run,codegen.main,--,core,/schema.json,/out/core.gen.blood,/out/core-types.json".replace("/out/", "/"),
           "with-exec", "--args=sh,-c,mkdir /out && cp /core.gen.blood /core-types.json /out && chmod 644 /out/*",
           "directory", "--path=/out", "export", f"--path={tmp}/out")
    (SDK / "sdk/core.gen.blood").write_text((tmp / "out/core.gen.blood").read_text())
    (SDK / "codegen/core-types.json").write_text((tmp / "out/core-types.json").read_text())
print(f"wrote the core API of Dagger {version}")
