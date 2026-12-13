# SPDX-FileCopyrightText: 2024 Howetuft
#
# SPDX-License-Identifier: Apache-2.0

from conan import ConanFile

# Gather here the various tool versions, for convenience
# (in alphabetic order)
CLSPV_VERSION = "e6ddedf9e8f82d5a53177e312b9195433b89c06e"  # clspv has no release: pin a commit


class LuxCoreBuildTools(ConanFile):
    name = "luxcorebuildtools"
    # Version should be set by `conan install`
    user = "luxcore"
    channel = "luxcore"

    requires = [
        f"clspv/{CLSPV_VERSION}@luxcore/luxcore",
    ]

    settings = "os", "compiler", "build_type", "arch"
