# End-to-end report

58 of 58 passed on 2026-12-23, with the SDK from `./blood-sdk`, Dagger v1.0.0 and Blood 0.0.19.
Run `e2e/run.py` to repeat it. The times are of whole CLI commands on one machine.

| | What | Expected output | Time |
|---|---|---|---|
| ✔ | install the SDK from ./blood-sdk | `Installed module` | 4.2s |
| ✔ | create a module | `Automatically installed` | 4.6s |
| ✔ | list its functions | `Finds the lines of the source that match a pattern.` | 0.7s |
| ✔ | call a function that returns a container | `/src` | 8.4s |
| ✔ | give the constructor an argument | `alpine:3.21` | 0.8s |
| ✔ | run a pipeline on the workspace | `name = "blood-sdk"` | 2.2s |
| ✔ | add a Dagger module from the Daggerverse |  | 2.5s |
| ✔ | add a Blood package from GitHub |  | 4.1s |
| ✔ | package.lock pins the package |  |  |
| ✔ | one function uses both | `HELLO, BLOOD!!!!!! (18 KB)` | 7.8s |
| ✔ | create an empty module |  | 1.5s |
| ✔ | generate it |  | 3.4s |
| ✔ | defaults and optional arguments | `hi "you", Bob quiet -1 3 a+b` | 1.7s |
| ✔ | given optional arguments | `hi "you", Bob quiet 5 4 a+b` | 1.9s |
| ✔ | constructor arguments | `yo, Bob LOUD -1 3 a+b` | 3.1s |
| ✔ | an enum field | `QUIET` | 2.1s |
| ✔ | an object as a result, with its state | `hi "you", x LOUD -1 3 n2` | 3.1s |
| ✔ | a list of objects | `a ⏎ b` | 2.5s |
| ✔ | a function of each object, and hidden state | `a x 3 7 ⏎ b x 3 7` | 2.8s |
| ✔ | integers and floats | `3.5` | 3.7s |
| ✔ | a boolean set to false | `0` | 2.7s |
| ✔ | a boolean as a result | `false` | 3.7s |
| ✔ | a container as a result | `hey hi "you"` | 2.6s |
| ✔ | an object that is there | `contents of a` | 2.3s |
| ✔ | an object that isn't | `null` | 8.5s |
| ✔ | a list of files | `x0 ⏎ x1 ⏎ x2` | 3.4s |
| ✔ | directories and a platform as arguments | `default/,empty/ ⏎ linux/arm64` | 1.5s |
| ✔ | text that looks like code | `hi "you"}{ z}} " {{` | 2.5s |
| ✔ | two pipelines at once | `one two` | 2.1s |
| ✔ | the exit code of a failed exec, caught | `7` | 5.4s |
| ✔ | a secret as an argument | `secret of 7` | 14.0s |
| ✔ | a service bound to a container | `Welcome to nginx!` | 3.1s |
| ✔ | a directory argument with default_path and ignore | `name = "blood-sdk"` | 0.8s |
| ✔ | an error type of the module's | `TooLoud { level: 11 }` | 1.1s |
| ✔ | an error the module makes | `no "Dockerfile" here` | 1.5s |
| ✔ | a failed exec keeps its exit code and output | `oh no` | 1.7s |
| ✔ | a crash says where | `bounds_check` | 0.8s |
| ✔ | +cache=never runs on every call |  | 4.8s |
| ✔ | a check passes | `1 passed` | 2.0s |
| ✔ | a generator's file is missing | `generated files are not up to date` | 2.1s |
| ✔ | the generator writes it |  | 1.5s |
| ✔ | the file is there |  |  |
| ✔ | what the SDK generated is up to date | `passed` | 1.8s |
| ✔ | create a caller |  | 2.5s |
| ✔ | add the local module to it |  | 2.9s |
| ✔ | generate it |  | 5.1s |
| ✔ | objects, enums and lists cross modules | `ahoy, Joe LOUD -1 5 a+b / ann x 2 7, ben x 2 7 / QUIET / 0.0 / x1 / ./x:beta` | 3.7s |
| ✔ | an edit builds the module, and one of another file does not | `2 and 1 processes` | 2.3s |
| ✔ | an edited body runs without generating | `oh dear 1798048231430732564` | 1.1s |
| ✔ | a changed signature asks for generating | `run dagger generate after changing them` | 1.9s |
| ✔ | refuse a check that returns a value | `a check returns nothing and fails when it finds a problem` | 2.4s |
| ✔ | refuse a type the API has not | `which the API cannot carry: use i64` | 1.8s |
| ✔ | refuse an unknown pragma | ``+chekc` is no pragma of a function` | 1.7s |
| ✔ | refuse an unknown API type | `no type of the Dagger API` | 1.6s |
| ✔ | refuse no main object | `no struct for the main object of the module types-test` | 2.4s |
| ✔ | add a client to a plain program |  | 2.1s |
| ✔ | test it without an engine | `passed=1` | 2.7s |
| ✔ | run it | `hello, plain!` | 9.3s |
