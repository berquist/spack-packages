# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class Flashdimmsim(Package):
    """FlashDIMMSim: a reasonably accurate flash DIMM simulator."""

    homepage = "https://github.com/slunk/FlashDIMMSim"
    git = "https://github.com/slunk/FlashDIMMSim.git"

    maintainers("berquist")

    license("GPL-3.0-or-later", checked_by="berquist")

    version("master", branch="master")

    depends_on("cxx", type="build")  # generated
    depends_on("gmake", type="build")

    build_directory = "src"

    def patch(self):
        """Make the Makefile use Spack's compiler and the platform's
        shared library conventions."""
        with working_dir(self.build_directory):
            filter_file(r"^(\s+)g\+\+ ", r"\1$(CXX) ", "Makefile")
            filter_file(r"^LIB_NAME=libfdsim\.so$", f"LIB_NAME=libfdsim.{dso_suffix}", "Makefile")
            if self.spec.satisfies("platform=darwin"):
                filter_file(
                    "-Wl,-soname,$@", "-Wl,-install_name,@rpath/$@", "Makefile", string=True
                )

    def install(self, spec, prefix):
        with working_dir(self.build_directory):
            make()  # build program
            make(f"libfdsim.{dso_suffix}")  # build shared library

            mkdir(prefix.bin)
            mkdir(prefix.lib)
            mkdir(prefix.include)

            install_tree("ini", join_path(prefix, "ini"))
            install("FDSim", prefix.bin)
            install(f"libfdsim.{dso_suffix}", prefix.lib)
            install("*.h", prefix.include)
