# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.autotools import AutotoolsPackage

from spack.package import *


class SstDumpi(AutotoolsPackage):
    """The DUMPI package provides libraries to collect and read traces of MPI
    applications. Traces are created by linking an application with a library
    that uses the PMPI interface to intercept MPI calls. DUMPI records
    signatures of all MPI-1 and MPI-2 subroutine calls, return values, request
    information, and PAPI counters.
    """

    homepage = "https://github.com/sstsimulator/sst-dumpi"
    url = "https://github.com/sstsimulator/sst-dumpi/archive/refs/tags/v13.0.0_Final.tar.gz"
    git = "https://github.com/sstsimulator/sst-dumpi.git"

    maintainers("berquist", "jmlapre")

    license("BSD-3-Clause")

    version("13.0.0", sha256="0eaa5cf5826c9fbba6cfeed42f52af67c5a7d45bc8cbb485c2a3867b7438229b")
    version("12.1.0", sha256="b718658cbb0be957d28883f7cc914617bff97b3629fad7017cd62e14ed667d9d")
    version("12.0.1", sha256="6e74e5f16ee26c83b17ecd5c272a61ec37977f07f531066533dd610805f9117b")
    version("12.0.0", sha256="04989c900adb253262808e59897d9f9b8df5dbd497a03820c3340640055dcf4f")
    version("11.1.0", sha256="58144b4b7543705ef648ca86ea4ebf3c739554ea8a472123aadc2967a8201cdd")

    version("master", branch="master")

    variant("libdumpi", default=False, description="Build libdumpi, the MPI trace library")
    variant("fortran", default=False, when="+libdumpi", description="Build Fortran bindings")
    variant("otf2", default=False, description="Build libotf2dump and the OTF2 converter")
    variant("papi", default=False, description="Record PAPI counters")

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("fortran", type="build", when="+fortran")

    depends_on("autoconf@1.68:", type="build")
    depends_on("automake@1.11.1:", type="build")
    depends_on("libtool@1.2.4:", type="build")
    depends_on("m4", type="build")

    depends_on("mpi", when="+libdumpi")
    depends_on("otf2", when="+otf2")
    # The OTF2 link check adds -lz.
    depends_on("zlib-api", when="+otf2")
    depends_on("papi", when="+papi")

    # Temporary patches, from sst-nix.  Each one should go upstream, to
    # sst-dumpi; remove it here when the fix is on the master branch.  They
    # are tested only on master (97d96d9), the commit of the sst-macro
    # submodule.
    #
    # OTF2 3 added an argument to three writer calls in libotf2dump.  Uses
    # "#if OTF2_VERSION_MAJOR >= 3", so it also builds with OTF2 2.
    # Upstream: yes.
    patch("otf2-3.patch", when="@master +otf2")
    # MPI-3 removed MPI_Type_extent, MPI_Type_hvector and MPI_Type_hindexed,
    # which the coverage tests use (Open MPI 5).
    # Upstream: yes.
    patch("mpi3-test.patch", when="@master +libdumpi")
    # PAPI 6 removed the high-level counter API.
    # Upstream: yes.
    patch("papi-6.patch", when="@master +papi")

    def setup_build_environment(self, env):
        # libdumpi wraps MPI, so configure must use the MPI compiler wrappers.
        if self.spec.satisfies("+libdumpi"):
            env.set("CC", self.spec["mpi"].mpicc)
            env.set("CXX", self.spec["mpi"].mpicxx)
            if self.spec.satisfies("+fortran"):
                env.set("F77", self.spec["mpi"].mpif77)
                env.set("FC", self.spec["mpi"].mpifc)

    def configure_args(self):
        spec = self.spec
        args = []
        args.extend(self.enable_or_disable("libdumpi"))
        if spec.satisfies("+fortran"):
            args.extend(["--enable-f77", "--enable-f90"])
        # The coverage tests need libdumpi.
        if self.run_tests and spec.satisfies("+libdumpi"):
            args.append("--enable-test")
        if spec.satisfies("+otf2"):
            args.append("--enable-otf2={0}".format(spec["otf2"].prefix))
        else:
            args.append("--disable-otf2")
        # Without a value, configure looks for PAPI by itself.
        if spec.satisfies("+papi"):
            args.append("--enable-papi={0}".format(spec["papi"].prefix))
        else:
            args.append("--disable-papi")
        return args
