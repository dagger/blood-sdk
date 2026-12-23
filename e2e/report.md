# End-to-end report

73 of 73 passed on 2026-12-23, with the SDK from `./blood-sdk`, Dagger v1.0.0 and Blood 0.0.20.
Run `e2e/run.py` to repeat it. The times are of whole CLI commands on one machine.

| | What | Expected output | Time |
|---|---|---|---|
| ✔ | install the SDK from ./blood-sdk | `Installed module` | 0.6s |
| ✔ | create a module | `Automatically installed` | 1.2s |
| ✔ | list its functions | `Finds the lines of the source that match a pattern.` | 0.8s |
| ✔ | call a function that returns a container | `/src` | 2.1s |
| ✔ | give the constructor an argument | `alpine:3.21` | 0.8s |
| ✔ | run a pipeline on the workspace | `name = "blood-sdk"` | 0.9s |
| ✔ | add a Dagger module from the Daggerverse |  | 1.4s |
| ✔ | add a Blood package from GitHub |  | 1.4s |
| ✔ | package.lock pins the package |  |  |
| ✔ | one function uses both | `HELLO, BLOOD!!!!!! (18 KB)` | 2.1s |
| ✔ | create an empty module |  | 1.5s |
| ✔ | generate it |  | 1.5s |
| ✔ | defaults and optional arguments | `hi "you", Bob quiet -1 3 a+b` | 0.6s |
| ✔ | given optional arguments | `hi "you", Bob quiet 5 4 a+b` | 0.6s |
| ✔ | constructor arguments | `yo, Bob LOUD -1 3 a+b` | 0.7s |
| ✔ | an enum field | `QUIET` | 0.7s |
| ✔ | an object as a result, with its state | `hi "you", x LOUD -1 3 n2` | 1.0s |
| ✔ | a list of objects | `a ⏎ b` | 0.8s |
| ✔ | a function of each object, and hidden state | `a x 3 7 ⏎ b x 3 7` | 1.2s |
| ✔ | integers and floats | `3.5` | 0.8s |
| ✔ | a boolean set to false | `0` | 0.8s |
| ✔ | a boolean as a result | `false` | 1.4s |
| ✔ | a container as a result | `hey hi "you"` | 2.7s |
| ✔ | an object that is there | `contents of a` | 0.8s |
| ✔ | an object that isn't | `null` | 0.6s |
| ✔ | a list of files | `x0 ⏎ x1 ⏎ x2` | 0.7s |
| ✔ | directories and a platform as arguments | `default/,empty/ ⏎ linux/arm64` | 1.9s |
| ✔ | text that looks like code | `hi "you"}{ z}} " {{` | 0.6s |
| ✔ | two pipelines at once | `one two` | 0.8s |
| ✔ | the exit code of a failed exec, caught | `7` | 0.7s |
| ✔ | a secret as an argument | `secret of 7` | 8.5s |
| ✔ | a service bound to a container | `Welcome to nginx!` | 0.7s |
| ✔ | a directory argument with default_path and ignore | `name = "blood-sdk"` | 1.0s |
| ✔ | an error type of the module's | `TooLoud { level: 11 }` | 0.8s |
| ✔ | an error the module makes | `no "Dockerfile" here` | 0.8s |
| ✔ | a failed exec keeps its exit code and output | `oh no` | 1.0s |
| ✔ | a crash says where | `bounds_check` | 0.6s |
| ✔ | +cache=never runs on every call |  | 1.3s |
| ✔ | a check passes | `1 passed` | 0.7s |
| ✔ | a generator's file is missing | `generated files are not up to date` | 0.8s |
| ✔ | the generator writes it |  | 0.8s |
| ✔ | the file is there |  |  |
| ✔ | what the SDK generated is up to date | `passed` | 1.8s |
| ✔ | create a caller |  | 1.2s |
| ✔ | add the local module to it |  | 1.2s |
| ✔ | generate it |  | 1.4s |
| ✔ | objects, enums and lists cross modules | `ahoy, Joe LOUD -1 5 a+b / ann x 2 7, ben x 2 7 / QUIET / 0.0 / x1 / ./x:beta` | 1.0s |
| ✔ | create another module |  | 1.4s |
| ✔ | two modules use a package outside of both |  | 3.6s |
| ✔ | ci-tools calls it, and it uses another package and the Dagger API | `hi CiTools! 3.21.0` | 11.2s |
| ✔ | publisher calls it, and it uses another package and the Dagger API | `hi Publisher! 3.21.0` | 4.7s |
| ✔ | ci-tools sees an edit of it without generating | `hi CiTools?1798062367239238187 3.21.0` | 1.4s |
| ✔ | publisher sees an edit of it without generating | `hi Publisher?1798062367239238187 3.21.0` | 1.4s |
| ✔ | other files beside it run nothing | `0 processes` | 0.6s |
| ✔ | one more package asks for generating | `run dagger generate after changing the packages that it uses` | 0.7s |
| ✔ | generate again |  | 3.4s |
| ✔ | and it works | `hi Publisher?1798062367239238187 3.21.0` | 3.9s |
| ✔ | refuse a package that isn't there | `there is no lib/nowhere/package.blood` | 1.5s |
| ✔ | an edit builds the module, and one of another file does not | `2 and 1 processes` | 1.4s |
| ✔ | an edited body runs without generating | `oh dear 1798062380723081779` | 0.9s |
| ✔ | a changed signature asks for generating | `run dagger generate after changing them` | 1.0s |
| ✔ | four branches build at once and get their own results, turn 1 | `branch 0, 1798062385284105927 / branch 1, 1798062385284108860 / branch 2, 1798062385284109` | 4.3s |
| ✔ | four branches build at once and get their own results, turn 2 | `branch 0, 1798062389543006438 / branch 1, 1798062389543007866 / branch 2, 1798062389543008` | 7.0s |
| ✔ | refuse a check that returns a value | `a check returns nothing and fails when it finds a problem` | 4.4s |
| ✔ | refuse a type the API has not | `which the API cannot carry: use i64` | 4.4s |
| ✔ | refuse an unknown pragma | ``+chekc` is no pragma of a function` | 2.6s |
| ✔ | refuse an unknown API type | `no type of the Dagger API` | 1.6s |
| ✔ | refuse no main object | `no struct for the main object of the module types-test` | 3.7s |
| ✔ | add a client to a plain program |  | 12.3s |
| ✔ | test it without an engine | `passed=1` | 7.0s |
| ✔ | run it | `hello, plain!` | 0.6s |
| ✔ | generate it as a member of the repository's workspace |  | 2.9s |
| ✔ | build the repository's workspace | `built app.main` | 2.4s |
