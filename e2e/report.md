# End-to-end report

60 of 60 passed on 2026-12-23, with the SDK from `./blood-sdk`, Dagger v1.0.0 and Blood 0.0.20.
Run `e2e/run.py` to repeat it. The times are of whole CLI commands on one machine.

| | What | Expected output | Time |
|---|---|---|---|
| ✔ | install the SDK from ./blood-sdk | `Installed module` | 4.7s |
| ✔ | create a module | `Automatically installed` | 39.7s |
| ✔ | list its functions | `Finds the lines of the source that match a pattern.` | 4.4s |
| ✔ | call a function that returns a container | `/src` | 22.5s |
| ✔ | give the constructor an argument | `alpine:3.21` | 5.9s |
| ✔ | run a pipeline on the workspace | `name = "blood-sdk"` | 3.5s |
| ✔ | add a Dagger module from the Daggerverse |  | 8.5s |
| ✔ | add a Blood package from GitHub |  | 11.2s |
| ✔ | package.lock pins the package |  |  |
| ✔ | one function uses both | `HELLO, BLOOD!!!!!! (18 KB)` | 25.4s |
| ✔ | create an empty module |  | 7.1s |
| ✔ | generate it |  | 8.3s |
| ✔ | defaults and optional arguments | `hi "you", Bob quiet -1 3 a+b` | 10.7s |
| ✔ | given optional arguments | `hi "you", Bob quiet 5 4 a+b` | 1.5s |
| ✔ | constructor arguments | `yo, Bob LOUD -1 3 a+b` | 2.1s |
| ✔ | an enum field | `QUIET` | 1.1s |
| ✔ | an object as a result, with its state | `hi "you", x LOUD -1 3 n2` | 2.0s |
| ✔ | a list of objects | `a ⏎ b` | 3.9s |
| ✔ | a function of each object, and hidden state | `a x 3 7 ⏎ b x 3 7` | 2.2s |
| ✔ | integers and floats | `3.5` | 11.1s |
| ✔ | a boolean set to false | `0` | 2.5s |
| ✔ | a boolean as a result | `false` | 3.9s |
| ✔ | a container as a result | `hey hi "you"` | 1.8s |
| ✔ | an object that is there | `contents of a` | 1.6s |
| ✔ | an object that isn't | `null` | 1.4s |
| ✔ | a list of files | `x0 ⏎ x1 ⏎ x2` | 1.6s |
| ✔ | directories and a platform as arguments | `default/,empty/ ⏎ linux/arm64` | 3.5s |
| ✔ | text that looks like code | `hi "you"}{ z}} " {{` | 2.3s |
| ✔ | two pipelines at once | `one two` | 2.0s |
| ✔ | the exit code of a failed exec, caught | `7` | 1.7s |
| ✔ | a secret as an argument | `secret of 7` | 1.4s |
| ✔ | a service bound to a container | `Welcome to nginx!` | 4.1s |
| ✔ | a directory argument with default_path and ignore | `name = "blood-sdk"` | 1.6s |
| ✔ | an error type of the module's | `TooLoud { level: 11 }` | 1.1s |
| ✔ | an error the module makes | `no "Dockerfile" here` | 1.4s |
| ✔ | a failed exec keeps its exit code and output | `oh no` | 1.2s |
| ✔ | a crash says where | `bounds_check` | 1.4s |
| ✔ | +cache=never runs on every call |  | 4.9s |
| ✔ | a check passes | `1 passed` | 1.2s |
| ✔ | a generator's file is missing | `generated files are not up to date` | 1.2s |
| ✔ | the generator writes it |  | 1.1s |
| ✔ | the file is there |  |  |
| ✔ | what the SDK generated is up to date | `passed` | 2.7s |
| ✔ | create a caller |  | 4.7s |
| ✔ | add the local module to it |  | 2.4s |
| ✔ | generate it |  | 2.1s |
| ✔ | objects, enums and lists cross modules | `ahoy, Joe LOUD -1 5 a+b / ann x 2 7, ben x 2 7 / QUIET / 0.0 / x1 / ./x:beta` | 10.7s |
| ✔ | an edit builds the module, and one of another file does not | `2 and 1 processes` | 4.4s |
| ✔ | an edited body runs without generating | `oh dear 1798057102330524996` | 2.9s |
| ✔ | a changed signature asks for generating | `run dagger generate after changing them` | 2.6s |
| ✔ | four branches build at once and get their own results, turn 1 | `branch 0, 1798057114818182968 / branch 1, 1798057114818188934 / branch 2, 1798057114818190` | 11.3s |
| ✔ | four branches build at once and get their own results, turn 2 | `branch 0, 1798057126079335828 / branch 1, 1798057126079341678 / branch 2, 1798057126079343` | 19.8s |
| ✔ | refuse a check that returns a value | `a check returns nothing and fails when it finds a problem` | 1.9s |
| ✔ | refuse a type the API has not | `which the API cannot carry: use i64` | 1.8s |
| ✔ | refuse an unknown pragma | ``+chekc` is no pragma of a function` | 3.7s |
| ✔ | refuse an unknown API type | `no type of the Dagger API` | 2.1s |
| ✔ | refuse no main object | `no struct for the main object of the module types-test` | 1.8s |
| ✔ | add a client to a plain program |  | 2.1s |
| ✔ | test it without an engine | `passed=1` | 2.9s |
| ✔ | run it | `hello, plain!` | 5.1s |
