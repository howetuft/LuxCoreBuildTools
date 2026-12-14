# SPDX-FileCopyrightText: 2024 Howetuft
#
# SPDX-License-Identifier: Apache-2.0

import os
from pathlib import Path

from conan import ConanFile
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, replace_in_file
from conan.tools.scm import Git


class ClspvConan(ConanFile):
    name = "clspv"
    user = "luxcore"
    channel = "luxcore"
    package_type = "application"
    settings = "os", "arch", "compiler", "build_type"
    homepage = "https://github.com/google/clspv"
    license = "Apache-2.0"

    def source(self):
        # clspv has no release: check out the commit pinned in conandata.yml
        commit = self.conan_data["sources"][self.version]["commit"]
        src = Path(self.source_folder) / "clspv"
        git = Git(self)
        git.clone("https://github.com/google/clspv.git", target=str(src))
        Git(self, str(src)).run(f"checkout {commit}")
        # Fetch the pinned third-party deps (LLVM/Clang, SPIRV-Tools,
        # SPIRV-Headers) into third_party/, as described in clspv's README
        self.run("python3 utils/fetch_sources.py", cwd=str(src))
        if self.settings_build.os == "Windows":
            # lib/CMakeLists.txt compiles SPIRVProducerPass.cpp with "/Wall /WX"
            # under MSVC (clang-cl sets MSVC=TRUE). clang-cl enables extra
            # clang-only warnings under /Wall (-Wreserved-macro-identifier,
            # -Wlanguage-extension-token, ...) that /WX then promotes to errors.
            # Drop /WX, keep the warnings.
            replace_in_file(self, str(src / "lib" / "CMakeLists.txt"),
                            "/Wall /WX ", "/Wall ")
            # SPIRV-Tools adds "/W2 /WX" unconditionally in its MSVC branch
            # (clang-cl sets MSVC=TRUE and CMAKE_CXX_SIMULATE_ID=MSVC), which
            # promotes clang-only warnings to errors. Drop the /WX.
            replace_in_file(self, str(src / "third_party" / "SPIRV-Tools" / "CMakeLists.txt"),
                            "/W2 /WX)", "/W2)")

    def layout(self):
        cmake_layout(self)

    def generate(self):
        tc = CMakeToolchain(self)
        # LLVM enables -Werror by default; with clang-cl on Windows its headers
        # trip -Wreserved-macro-identifier / -Wlanguage-extension-token. Keep
        # them as warnings.
        tc.cache_variables["LLVM_ENABLE_WERROR"] = "OFF"
        # SPIRV-Tools defaults SPIRV_WERROR=ON, which adds /WX (MSVC frontend,
        # i.e. clang-cl too) and promotes clang-only warnings to errors
        tc.cache_variables["SPIRV_WERROR"] = "OFF"
        if self.settings.os == "Windows":
            # With clang-cl as C/CXX compiler, the RC compiler can resolve to
            # clang-cl, which cannot compile .rc files ("no such file or directory:
            # '/fo'"). CI exports RC=<full path to rc.exe>; use it (full path beats
            # any PATH/quote ambiguity).
            rc = os.environ.get("RC", "rc")
            tc.cache_variables["CMAKE_RC_COMPILER"] = rc
            tc.cache_variables["CMAKE_C_COMPILER_FRONTEND_VARIANT"] = "MSVC"
            tc.cache_variables["CMAKE_CXX_COMPILER_FRONTEND_VARIANT"] = "MSVC"
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure(build_script_folder=str(Path(self.source_folder) / "clspv"))
        cmake.build()

    def package(self):
        # Multi-config generators (Xcode/VS) append the config to build_folder,
        # while the binaries land in <build>/bin or <build>/<config>/bin:
        # walk the whole build root to be layout-agnostic
        import fnmatch

        dst = os.path.join(self.package_folder, "bin")
        for root, _, files in os.walk(self.folders.build_folder):
            for f in files:
                if fnmatch.fnmatch(f, "clspv*") and not f.endswith((".h", ".hpp", ".inc")):
                    copy(self, f, src=root, dst=dst, keep_path=False)
