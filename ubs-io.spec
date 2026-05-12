%define __os_install_post %{nil}
%define debug_package     %{nil}

Name:           ubs-io
Version:        1.0.0
Release:        4
Summary:        ubs-io: High-performance cache acceleration library
License:        Mulan PSL v2
Vendor:         Huawei Technologies Co., Ltd
Source0:        ubs-io.tar.gz
BuildArch:      aarch64 x86_64

BuildRequires:  gcc gcc-c++ make cmake maven hostname fuse-devel automake dos2unix
BuildRequires:  librados-devel libaio-devel libtool numactl-devel libcurl-devel
BuildRequires:  openssl-devel
BuildRequires:  pybind11-devel python3 python3-devel python3-pip python3-setuptools python3-wheel
BuildRequires:  libboundscheck ubs-comm-devel
Requires:       libboundscheck ubs-comm-lib openssl-libs librados2

%description
ubs-io is a high-performance cache acceleration library.

%package test-tools
Summary: ubs-io test tools and benchmarks
Requires: %{name} = %{version}-%{release}

%description test-tools
This package contains test tools, binaries, and configurations for ubs-io.

%package devel
Summary: Development headers and static libraries for ubs-io
Requires: %{name} = %{version}-%{release}

%description devel
Contains header files and development resources for ubs-io.

%prep
%setup -q -n ubs-io

%build
cd ubsio-boostio
dos2unix build.sh
bash -x build.sh -t release --cli

%install
rm -rf %{buildroot}

DIST_ROOT=$RPM_BUILD_DIR/ubs-io/ubsio-boostio/dist

mkdir -p %{buildroot}%{_libdir}
mkdir -p %{buildroot}%{_includedir}/boostio
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_sysconfdir}/boostio
mkdir -p %{buildroot}/opt

SRC_CORE=$DIST_ROOT/boostio
cp -ad $SRC_CORE/lib/*.so* %{buildroot}%{_libdir}/
cp -ad $SRC_CORE/lib/libbio_sdk.a %{buildroot}%{_libdir}/
cp -ad $SRC_CORE/include/* %{buildroot}%{_includedir}/boostio/
cp -ad $SRC_CORE/bin/* %{buildroot}%{_bindir}/
cp -ad $SRC_CORE/conf/bio.conf %{buildroot}%{_sysconfdir}/boostio/

SRC_KV=$DIST_ROOT/boostio/kv
cp -ad $SRC_KV/lib/*.so* %{buildroot}%{_libdir}/
cp -ad $SRC_KV/include/* %{buildroot}%{_includedir}/boostio/
cp -ad $SRC_KV/pkg/*.whl %{buildroot}/opt/

SRC_TEST=$DIST_ROOT/test_tools
mkdir -p %{buildroot}%{_libdir}/boostio/test_tools
mkdir -p %{buildroot}%{_bindir}/boostio/test_tools

cp -ad $SRC_TEST/lib/* %{buildroot}%{_libdir}/boostio/test_tools/
cp -ad $SRC_TEST/bin/* %{buildroot}%{_bindir}/boostio/test_tools/
cp -ad $SRC_TEST/conf/bio_sdk_test.conf %{buildroot}%{_sysconfdir}/boostio/

find %{buildroot}%{_sysconfdir}/boostio -type d -exec chmod 750 {} \;
find %{buildroot}%{_sysconfdir}/boostio -type f -exec chmod 640 {} \;
find %{buildroot}%{_includedir}/boostio -type f -name "*.h" -exec chmod 400 {} \;
find %{buildroot}%{_includedir}/boostio -type f -exec chmod 400 {} \;
find %{buildroot}%{_libdir} -type f -name "*.so*" -exec chmod 550 {} \;
find %{buildroot}%{_libdir} -type f -name "*.a" -exec chmod 400 {} \;
find %{buildroot}%{_bindir} -type f -exec chmod 550 {} \;
find %{buildroot}/opt -type f -exec chmod 400 {} \;

if [ -d "%{buildroot}%{_libdir}/boostio" ]; then
    find %{buildroot}%{_libdir}/boostio -type d -exec chmod 750 {} \;
    find %{buildroot}%{_bindir}/boostio -type d -exec chmod 750 {} \;
fi

%post
# $1 == 1 on install, $1 > 1 on upgrade (for example, rpm -Uvh).
/sbin/ldconfig

%postun
# $1 == 0 on erase, $1 == 1 on upgrade.
/sbin/ldconfig

%files
%defattr(-,root,root,-)
%{_libdir}/libbio_sdk.so.1
%{_libdir}/libbio_sdk.so.1.0.0
%{_libdir}/libubsio_kvc.so.1
%{_libdir}/libubsio_kvc.so.1.0.0
%{_libdir}/*.so
%exclude %{_libdir}/libbio_sdk.so
%exclude %{_libdir}/libubsio_kvc.so
%{_bindir}/bio_daemon
%attr(750,root,root) %dir %{_sysconfdir}/boostio
%config(noreplace) %attr(640,root,root) %{_sysconfdir}/boostio/bio.conf
/opt/*.whl

%files test-tools
%defattr(-,root,root,-)
%attr(750,root,root) %dir %{_libdir}/boostio
%attr(750,root,root) %dir %{_bindir}/boostio
%attr(750,root,root) %dir %{_libdir}/boostio/test_tools
%attr(750,root,root) %dir %{_bindir}/boostio/test_tools

%{_libdir}/boostio/test_tools/*
%{_bindir}/boostio/test_tools/bio_console
%{_bindir}/boostio/test_tools/cli_client
%{_bindir}/boostio/test_tools/cli_server
%config(noreplace) %attr(640,root,root) %{_sysconfdir}/boostio/bio_sdk_test.conf

%files devel
%defattr(-,root,root,-)
%{_includedir}/boostio/
%{_libdir}/libbio_sdk.so
%{_libdir}/libubsio_kvc.so
%{_libdir}/libbio_sdk.a

%clean
rm -rf %{buildroot}

%changelog
* Tue May 12 2026 xxx <xxx@xxx.com> - 1.0.0-4
- support cli package

* Sat Feb 28 2026 xxx <xxx@xxx.com> - 1.0.0-3
- Declare the public IP addresses used in the code

* Sat Feb 28 2026 xxx <xxx@xxx.com> - 1.0.0-2
- fix file permission

* Sat Feb 07 2026 xxx <xxx@xxx.com> - 1.0.0-1
- Initial RPM release
