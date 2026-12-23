# Performance

What makes modules on this SDK quick, which ideas come from the recent work on [dagger/go](https://github.com/dagger/go), [dagger/rust](https://github.com/dagger/rust) and the Go and Ruby SDKs, and what didn't carry over.

All numbers are from one laptop (i7-1370P, 20 threads) that was also in use. Compare the numbers of one row, not of two.

## Against the Go and Ruby SDKs

`bench/run.py 11`, the same small module in each language, with the SDKs taking turns:

Median of 11 rounds (fastest), in ms.

| | Blood | Go | Ruby |
|---|---|---|---|
| call a function | 47.7 (40.8) | 57.2 (50.9) | 312.6 (280.9) |
| one API request, of 200 | 2.6 (2.1) | 2.9 (2.6) | 3.7 (3.4) |
| a request with 90 object arguments | 534.7 (472.2) | 567.9 (468.8) | 832.4 (734.2) |
| edit a function's body and call it, with the CLI | 1743.6 (1376.6) | 3376.9 (3101.6) | 1581.2 (1351.2) |
| call it again, with the CLI | 812.5 (590.4) | 1437.1 (1112.1) | 1121.9 (942.9) |

From an engine with nothing cached to the first result (install, init, first call; one run each, so mostly the network's speed): Blood 66 s, Ruby 119 s, Go 354 s.

## What a call costs

| | Before | After |
|---|---|---|
| Definitions Blood checks in a cold build | 3,923 | 75 |
| CPU time of that build | 25 s | 9 s |
| Compile time after an edit, without and with the store | 2.3–3.0 s | 0.5–0.9 s |
| `generateScope` after an edit | 7.9 s | 0.6 s |
| Engine requests per call | 49 | 15 |
| Engine requests per call, module of 82 files | 183 | 15 |
| Time per call, module of 82 files | 384 ms | 72 ms |

## Ideas that carried over

| Idea | Where it comes from | Here |
|---|---|---|
| Key a build by the content of the files it reads | dagger/go 4beea52, 6d83e7f, 9d03377; dagger/rust `KeyByContent` | `BloodSources`. A part of a module's source is keyed by the whole module, so an exec that mounts it ran again after any edit. An edit of a README or a test now builds nothing |
| Ask the engine for less, and at once | dagger/go 917e87b, e5a3a6c, fcc8be2 | Every call evaluates the entrypoint, so its requests are paid each time. A build's sources are one patch file, however many they are, and what it needs is asked for side by side |
| Compile incrementally on a cache volume | dagger/rust 5185444, cf4bd72 | Blood's store is on a volume per module and release of Blood. Unlike rustc's, only one build can have it at a time, so builds of the same module wait for each other ([below](#one-build-at-a-time)). A build killed midway leaves a store that works. The build drops Blood's record of file times, which mean nothing across containers, and replaces a store Blood can't read |
| Don't optimize what doesn't need it | dagger/rust cf4bd72 builds its helpers at `opt-level=1` | Modules and the generator build with `--dev`. A call takes the same time as with `--release` (46.6 and 46.5 ms). The generator takes 7–11 s of CPU to build, instead of 44–53 s |
| Load types without running the module | Go and Ruby SDKs | The entrypoint has the types as literals. It has no source positions, so moving a function doesn't make generated files stale |
| Keep connections to the engine | go-sdk 23a3091 | 1.30 instead of 1.46 ms for the cheapest request. Hard to see in a real call |
| Remember an object's ID | go-sdk 23a3091 | By the text of its query, but for fields the engine evaluates on each use |
| Ask for the IDs of arguments together | dagger/go e5a3a6c | Blood's traits can't have effects, so encoding a value only notes which IDs it needs, and one request gets them all: 505 instead of 592 ms for 90 objects |
| One image, by digest | dagger/go 9728c45, 4dd8528 | Modules build and run on the same Debian image |
| Let the engine build ahead | dagger/go 39a913f | The entrypoint declares `prebuild` and `runtimeImage` |
| Fetch dependencies by the lock alone | dagger/go d3ff71d | `blood pkg fetch` reads only the manifests. It is one exec for all packages, not one for each |

## Ideas that didn't

| Idea | Why not |
|---|---|
| One exec per package or crate (gobuild, dagger/rust's planner) | Go and Rust can compile a package from its dependencies' export data. Blood has no such command: `blood build` takes a whole program and does its own per-definition caching, which the store volume keeps |
| No cache volumes (dagger/go be92d99) | It follows from the one above. The cost: an engine without the volume compiles from nothing, about 2–5 s |
| Pipelining, critical-path scheduling, export-data cutoff | Blood does this inside the compiler, on all cores |
| Per-test caching, retries and selection | It belongs in a module that tests Blood projects, not in an SDK |

## Tried and dropped

- **A layer that compiles the SDK with a stand-in for the module.** It halved the build after an edit, until the fix below. After it, a build on the layer took 11.5 s of CPU, against 13.4 s without it.
- **Splitting the core API** into a file and batch per type: no change. Blood compiles only what a program reaches, so the 1,100 functions a module doesn't call are nearly free.
- **Overlapping the toolchain's downloads:** slower, 29–36 s against 29–31 s. Unpacking Clang takes the time.

## One build at a time

Up to v0.0.2, builds shared a module's store freely, which we had tested with two builds of the same source. With builds of different sources, such as two branches, or modules of two projects with the same name, Blood reports that its "source was superseded by a newer owner", or can't read the store. Of 24 builds, four at once, 17 failed. None gave another branch's result. Now each waits for the store, and none of 24 failed. Waiting is no slower: four builds take 7–8 s together, against 9 s when they broke each other's store and started over. `e2e/run.py` builds four branches at once.

## Trait methods with common names

Blood ships proofs of its standard library, so that a program doesn't check it again. A program loses them all when it declares a trait with a method whose name std looks up too, whether or not the trait is used:

```blood
pub trait Wire { fn decode(c: str) -> Self }   // checks 1,220 definitions of std
pub trait Wire { fn dekode(c: str) -> Self }   // checks 1
```

`cmp`, `decode`, `eq`, `get`, `hash`, `len`, `next`, `push`, `read`, `show` and `write` do it, and `encode` and `parse` don't. Functions, methods of a type and operations of a service can have any name. The SDK's trait has `from_wire` and `to_wire`. `blood --self-profile build --dev` shows the count, as "checks" in its "query wave" line.

It is so in Blood 0.0.19 and 0.0.20, and reported as [anomalyco/blood#2611](https://github.com/anomalyco/blood/issues/2611) and [#2637](https://github.com/anomalyco/blood/issues/2637), which has the cause.

## The toolchain image

Modules build on `ghcr.io/dagger/blood`, which `.dagger/modules/toolchain-image` builds. v0.0.1 installed Clang and LLD from Debian and Blood from its release instead. Medians of 6 rounds, each on an engine with nothing cached, the two taking turns:

| | Installed | Image |
|---|---|---|
| Until the toolchain is there | 88 s (55–106) | 34 s (14–50) |
| Install the SDK, create a module and call it | 94 s (68–144) | 46 s (41–168) |
| On disk | 1.18 GB | 0.58 GB |

The spread is wide because the times are mostly downloads. In the round of 168 s, the image was there as usual and the first call took 117 s instead of about 12; we didn't find out why.

- **What is in it** comes from a trace of the files Blood opens. Clang runs only to say how to link, and for packages with C code: Blood generates code with LLVM's library, and links with LLD. Debian's packages bring sanitizers, C++, Perl and more.
- **Compression.** 238 MB to download, 44 MB of it one file of Blood's proofs that doesn't compress. zstd made the image 9% smaller and no quicker to unpack, and Debian's layer would no longer be the one the runtime image has.

## What is left

In a first use, the engine compiles the SDK's generator, for about 5 s. The rest is downloads.
