# SPDX-FileCopyrightText: 2024 Howetuft
#
# SPDX-License-Identifier: Apache-2.0

import os
from pathlib import Path

from conan import ConanFile
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy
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

    def layout(self):
        cmake_layout(self)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure(build_script_folder=str(Path(self.source_folder) / "clspv"))
        cmake.build()

    def package(self):
        copy(
            self,
            "clspv*",
            src=self.build_folder,
            dst=os.path.join(self.package_folder, "bin"),
            keep_path=False,
        )
