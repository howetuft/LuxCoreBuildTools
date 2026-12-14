# LuxCoreBuildTools - Build tools for the LuxCore build environment

## About

**LuxCoreBuildTools provides the build/test *tools* required to build LuxCore
(e.g. `clspv`), starting with version 2.10.**

Unlike [LuxCoreDeps](https://github.com/LuxCoreRender/LuxCoreDeps) (which provides
*libraries* that LuxCore links against), the binaries produced here are meant to be
used as **tools on PATH during the LuxCore build** — they are never incorporated
into LuxCore itself.

LuxCoreBuildTools is based on the Conan dependency manager (https://conan.io/),
with the same design as LuxCoreDeps: pinned conan-center-index, local recipes
(`conan-local-recipes/`, `user/channel = luxcore/luxcore`), per-OS profiles
(`conan-profiles/`), sccache (compiler cache), and a Conan cache archive per platform.

It builds tool sets for the following platforms:
- Linux (manylinux_2_28 x86_64)
- Windows x86_64
- MacOS ARM64

## Provided tools

| Tool | Version | Notes |
|---|---|---|
| [clspv](https://github.com/google/clspv) | commit `e6ddedf9e8f82d5a53177e312b9195433b89c06e` | no release: pinned commit; builds pinned LLVM/Clang + SPIRV-Tools/SPIRV-Headers via `utils/fetch_sources.py` |

To add a new tool: create `conan-local-recipes/recipes/<name>/` (`config.yml`,
`all/conanfile.py`, `all/conandata.yml`), add `<name>` to the re-export loop in
`run-conan.sh`, and add `f"<name>/{<NAME>_VERSION}@luxcore/luxcore"` to the
`requires` of the root `conanfile.py`.

## CI / artifacts

The `LuxCore BuildTools Checker` workflow (push / workflow_dispatch) calls
`build.yml` on a 3-OS matrix and uploads one artifact per OS:

- **`luxcore-build-tools-<os>`** — a zip of the `conan-cache/` directory,
  containing `conan-cache-save.tgz` (the Conan cache with all tool packages)
  and `build-info.json`.

Conan caches are also saved/restored between runs (`tools-<os>-*` cache keys)
and sccache is used, so warm builds are fast.

## How to consume (LuxCore side)

1. Download the `luxcore-build-tools-<os>` artifact for your platform.
2. Unzip it and restore the Conan cache:
   ```sh
   conan cache restore conan-cache/conan-cache-save.tgz
   ```
3. Put each tool package's `bin/` directory on `PATH`, e.g.:
   ```sh
   export PATH="$(conan cache path clspv/<version>@luxcore/luxcore:<pkg_id>)/bin:$PATH"
   # or simply: find "$CONAN_HOME" -type d -name bin -path "*clspv*"
   ```
4. Verify: `clspv --version` (also run automatically as a CI smoke test).
