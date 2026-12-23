# End-to-end report

57 of 57 passed on 2026-12-23, with Dagger v1.0.0 and Blood 0.0.19.
Run `e2e/run.py` to repeat it. The times are of whole CLI commands on one machine.

| | What | Expected output | Time |
|---|---|---|---|
| ✔ | install the SDK by path | `Installed module` | 0.7s |
| ✔ | create a module | `Automatically installed` | 1.4s |
| ✔ | list its functions | `Finds the lines of the source that match a pattern.` | 1.0s |
| ✔ | call a function that returns a container | `/src` | 8.1s |
| ✔ | give the constructor an argument | `alpine:3.21` | 0.8s |
| ✔ | run a pipeline on the workspace | `name = "blood-sdk"` | 0.7s |
| ✔ | add a Dagger module from the Daggerverse |  | 1.7s |
| ✔ | add a Blood package from GitHub |  | 3.4s |
| ✔ | package.lock pins the package | `LockedDep` |  |
| ✔ | one function uses both | `HELLO, BLOOD!!!!!! (18 KB)` | 8.4s |
| ✔ | create an empty module |  | 1.5s |
| ✔ | generate it |  | 3.4s |
| ✔ | defaults and optional arguments | `hi "you", Bob quiet -1 3 a+b` | 0.8s |
| ✔ | given optional arguments | `hi "you", Bob quiet 5 4 a+b` | 0.6s |
| ✔ | constructor arguments | `yo, Bob LOUD -1 3 a+b` | 0.7s |
| ✔ | an enum field | `QUIET` | 0.7s |
| ✔ | an object as a result, with its state | `hi "you", x LOUD -1 3 n2` | 1.2s |
| ✔ | a list of objects | `a ⏎ b` | 0.7s |
| ✔ | a function of each object, and hidden state | `a x 3 7 ⏎ b x 3 7` | 0.9s |
| ✔ | integers and floats | `3.5` | 0.8s |
| ✔ | a boolean set to false | `0` | 0.8s |
| ✔ | a container as a result | `hey hi "you"` | 0.8s |
| ✔ | an object that is there | `contents of a` | 0.8s |
| ✔ | an object that isn't | `null` | 0.6s |
| ✔ | a list of files | `x0 ⏎ x1 ⏎ x2` | 0.8s |
| ✔ | directories and a platform as arguments | `default/,empty/ ⏎ linux/arm64` | 0.8s |
| ✔ | text that looks like code | `hi "you"}{ z}} " {{` | 0.9s |
| ✔ | two pipelines at once | `one two` | 0.6s |
| ✔ | the exit code of a failed exec, caught | `7` | 0.7s |
| ✔ | a secret as an argument | `secret of 7` | 0.8s |
| ✔ | a service bound to a container | `Welcome to nginx!` | 2.6s |
| ✔ | a directory argument with default_path and ignore | `name = "blood-sdk"` | 0.7s |
| ✔ | an error type of the module's | `TooLoud { level: 11 }` | 0.8s |
| ✔ | an error the module makes | `no "Dockerfile" here` | 0.9s |
| ✔ | a failed exec keeps its exit code and output | `oh no` | 0.8s |
| ✔ | a crash says where | `bounds_check` | 0.8s |
| ✔ | +cache=never runs on every call |  | 1.5s |
| ✔ | a check passes | `1 passed` | 0.7s |
| ✔ | a generator's file is missing | `generated files are not up to date` | 0.7s |
| ✔ | the generator writes it |  | 0.7s |
| ✔ | the file is there | `stamped` |  |
| ✔ | what the SDK generated is up to date | `passed` | 1.4s |
| ✔ | create a caller |  | 1.3s |
| ✔ | add the local module to it |  | 1.3s |
| ✔ | generate it |  | 1.5s |
| ✔ | objects, enums and lists cross modules | `ahoy, Joe LOUD -1 5 a+b / ann x 2 7, ben x 2 7 / QUIET / x1 / ./x:beta` | 2.4s |
| ✔ | an edit builds the module, and one of another file does not | `2 and 1 processes` | 1.5s |
| ✔ | an edited body runs without generating | `oh dear` | 0.7s |
| ✔ | a changed signature asks for generating | `run dagger generate after changing them` | 0.9s |
| ✔ | refuse a check that returns a value | `a check returns nothing and fails when it finds a problem` | 1.6s |
| ✔ | refuse a type the API has not | `which the API cannot carry: use i64` | 1.4s |
| ✔ | refuse an unknown pragma | ``+chekc` is no pragma of a function` | 1.3s |
| ✔ | refuse an unknown API type | `no type of the Dagger API` | 1.3s |
| ✔ | refuse no main object | `no struct for the main object of the module types-test` | 1.4s |
| ✔ | add a client to a plain program |  | 1.5s |
| ✔ | test it without an engine | `passed=1` | 2.5s |
| ✔ | run it | `hello, plain!` | 3.3s |
