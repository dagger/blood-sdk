# End-to-end report

58 of 58 passed on 2026-12-23, with Dagger v1.0.0 and Blood 0.0.19.
Run `e2e/run.py` to repeat it. The times are of whole CLI commands on one machine.

| | What | Expected output | Time |
|---|---|---|---|
| ✔ | install the SDK by path | `Installed module` | 0.5s |
| ✔ | create a module | `Automatically installed` | 1.4s |
| ✔ | list its functions | `Finds the lines of the source that match a pattern.` | 0.7s |
| ✔ | call a function that returns a container | `/src` | 2.3s |
| ✔ | give the constructor an argument | `alpine:3.21` | 0.6s |
| ✔ | run a pipeline on the workspace | `name = "blood-sdk"` | 1.2s |
| ✔ | add a Dagger module from the Daggerverse |  | 2.0s |
| ✔ | add a Blood package from GitHub |  | 3.6s |
| ✔ | package.lock pins the package |  |  |
| ✔ | one function uses both | `HELLO, BLOOD!!!!!! (18 KB)` | 2.9s |
| ✔ | create an empty module |  | 7.7s |
| ✔ | generate it |  | 1.5s |
| ✔ | defaults and optional arguments | `hi "you", Bob quiet -1 3 a+b` | 1.0s |
| ✔ | given optional arguments | `hi "you", Bob quiet 5 4 a+b` | 1.2s |
| ✔ | constructor arguments | `yo, Bob LOUD -1 3 a+b` | 0.6s |
| ✔ | an enum field | `QUIET` | 0.5s |
| ✔ | an object as a result, with its state | `hi "you", x LOUD -1 3 n2` | 0.8s |
| ✔ | a list of objects | `a ⏎ b` | 0.8s |
| ✔ | a function of each object, and hidden state | `a x 3 7 ⏎ b x 3 7` | 0.7s |
| ✔ | integers and floats | `3.5` | 0.7s |
| ✔ | a boolean set to false | `0` | 0.5s |
| ✔ | a boolean as a result | `false` | 0.7s |
| ✔ | a container as a result | `hey hi "you"` | 0.7s |
| ✔ | an object that is there | `contents of a` | 0.7s |
| ✔ | an object that isn't | `null` | 0.7s |
| ✔ | a list of files | `x0 ⏎ x1 ⏎ x2` | 0.5s |
| ✔ | directories and a platform as arguments | `default/,empty/ ⏎ linux/arm64` | 0.6s |
| ✔ | text that looks like code | `hi "you"}{ z}} " {{` | 0.7s |
| ✔ | two pipelines at once | `one two` | 0.7s |
| ✔ | the exit code of a failed exec, caught | `7` | 0.5s |
| ✔ | a secret as an argument | `secret of 7` | 0.8s |
| ✔ | a service bound to a container | `Welcome to nginx!` | 0.8s |
| ✔ | a directory argument with default_path and ignore | `name = "blood-sdk"` | 1.6s |
| ✔ | an error type of the module's | `TooLoud { level: 11 }` | 0.9s |
| ✔ | an error the module makes | `no "Dockerfile" here` | 0.8s |
| ✔ | a failed exec keeps its exit code and output | `oh no` | 0.7s |
| ✔ | a crash says where | `bounds_check` | 0.6s |
| ✔ | +cache=never runs on every call |  | 1.6s |
| ✔ | a check passes | `1 passed` | 0.7s |
| ✔ | a generator's file is missing | `generated files are not up to date` | 0.7s |
| ✔ | the generator writes it |  | 0.7s |
| ✔ | the file is there |  |  |
| ✔ | what the SDK generated is up to date | `passed` | 1.5s |
| ✔ | create a caller |  | 1.2s |
| ✔ | add the local module to it |  | 1.2s |
| ✔ | generate it |  | 1.6s |
| ✔ | objects, enums and lists cross modules | `ahoy, Joe LOUD -1 5 a+b / ann x 2 7, ben x 2 7 / QUIET / 0.0 / x1 / ./x:beta` | 2.3s |
| ✔ | an edit builds the module, and one of another file does not | `2 and 1 processes` | 1.6s |
| ✔ | an edited body runs without generating | `oh dear 1798043703540085701` | 0.9s |
| ✔ | a changed signature asks for generating | `run dagger generate after changing them` | 1.0s |
| ✔ | refuse a check that returns a value | `a check returns nothing and fails when it finds a problem` | 1.4s |
| ✔ | refuse a type the API has not | `which the API cannot carry: use i64` | 1.5s |
| ✔ | refuse an unknown pragma | ``+chekc` is no pragma of a function` | 1.4s |
| ✔ | refuse an unknown API type | `no type of the Dagger API` | 1.4s |
| ✔ | refuse no main object | `no struct for the main object of the module types-test` | 1.5s |
| ✔ | add a client to a plain program |  | 1.5s |
| ✔ | test it without an engine | `passed=1` | 0.9s |
| ✔ | run it | `hello, plain!` | 1.0s |
