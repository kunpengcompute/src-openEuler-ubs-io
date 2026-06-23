%define __os_install_post %{nil}
%define debug_package %{nil}

Name:           ubs-io
Version:        1.0.0
Release:        8
Summary:        ubs-io: High-performance cache acceleration library
License:        MulanPSL-2.0
Vendor:         Huawei Technologies Co., Ltd.
Source0:        %{name}-%{version}.tar.gz
ExclusiveArch:  aarch64 x86_64

BuildRequires:  gcc gcc-c++ make cmake hostname fuse-devel automake autoconf dos2unix
BuildRequires:  librados-devel libaio-devel libtool numactl-devel libcurl-devel
BuildRequires:  openssl-devel
BuildRequires:  libboundscheck ubs-comm-devel
BuildRequires:  libzookeeper-mt-devel
Recommends:      %{name}-boostio = %{version}-%{release}

%description
ubs-io contains high-performance cache acceleration components.

%package boostio
Summary:        BoostIO runtime for ubs-io
Requires:       libboundscheck ubs-comm-lib openssl-libs libzookeeper-mt2

%description boostio
Contains BoostIO runtime binaries, libraries, and configuration.

%package boostio-test-tools
Summary:        BoostIO test tools and benchmarks for ubs-io
Requires:       %{name}-boostio = %{version}-%{release}

%description boostio-test-tools
This package contains BoostIO test tools, binaries, and configurations for ubs-io.

%package boostio-devel
Summary:        BoostIO development headers and static libraries for ubs-io
Requires:       %{name}-boostio = %{version}-%{release}

%description boostio-devel
Contains BoostIO header files and development resources for ubs-io.

%package memstore
Summary:        MMS memstore runtime for ubs-io
Requires:       openssl-libs ubs-comm-lib libzookeeper-mt2

%description memstore
Contains MMS memstore binaries, shared libraries, and configuration.

%package memstore-devel
Summary:        MMS memstore development headers and static libraries for ubs-io
Requires:       %{name}-memstore = %{version}-%{release}

%description memstore-devel
Contains MMS memstore header files and development resources for ubs-io.

%prep
%setup -q -n %{name}-%{version}

%build
pushd ubsio-boostio
dos2unix build.sh
bash -x build.sh -t release --cli
popd

pushd ubsio-memstore
dos2unix build.sh
bash -x build.sh -t release --cli
popd

%install
rm -rf %{buildroot}

DIST_ROOT=%{_builddir}/%{name}-%{version}/ubsio-boostio/dist
SRC_CORE=$DIST_ROOT/boostio
SRC_TEST=$DIST_ROOT/test_tools

install -d %{buildroot}%{_libdir}
install -d %{buildroot}%{_includedir}/boostio
install -d %{buildroot}%{_bindir}
install -d %{buildroot}%{_sysconfdir}/boostio
install -d %{buildroot}%{_libdir}/boostio/test_tools
install -d %{buildroot}%{_bindir}/boostio/test_tools

cp -ad $SRC_CORE/lib/*.so* %{buildroot}%{_libdir}/
cp -ad $SRC_CORE/lib/libbio_sdk.a %{buildroot}%{_libdir}/
cp -ad $SRC_CORE/include/* %{buildroot}%{_includedir}/boostio/
cp -ad $SRC_CORE/bin/* %{buildroot}%{_bindir}/
cp -ad $SRC_CORE/conf/bio.conf %{buildroot}%{_sysconfdir}/boostio/

if [ -d "$SRC_TEST" ]; then
    cp -ad $SRC_TEST/lib/* %{buildroot}%{_libdir}/boostio/test_tools/
    cp -ad $SRC_TEST/bin/* %{buildroot}%{_bindir}/boostio/test_tools/
    cp -ad $SRC_TEST/conf/bio_sdk_test.conf %{buildroot}%{_sysconfdir}/boostio/
fi

MMS_ROOT=%{_builddir}/%{name}-%{version}/ubsio-memstore/output/mmscore

install -d %{buildroot}%{_includedir}/mms
install -d %{buildroot}%{_sysconfdir}/mms

cp -ad $MMS_ROOT/bin/mmsd %{buildroot}%{_bindir}/
cp -ad $MMS_ROOT/bin/cli_client %{buildroot}%{_bindir}/
cp -ad $MMS_ROOT/bin/cli_server %{buildroot}%{_bindir}/
cp -ad $MMS_ROOT/bin/mms_console %{buildroot}%{_bindir}/

cp -ad $MMS_ROOT/lib/libmms_client.so %{buildroot}%{_libdir}/
cp -ad $MMS_ROOT/lib/libmms_server.so %{buildroot}%{_libdir}/
cp -ad $MMS_ROOT/lib/libcli_agent.so %{buildroot}%{_libdir}/
cp -ad $MMS_ROOT/lib/libclient_diagnose.so %{buildroot}%{_libdir}/
cp -ad $MMS_ROOT/lib/libserver_diagnose.so %{buildroot}%{_libdir}/

install -m 400 "$MMS_ROOT/include/mms_c.h" %{buildroot}%{_includedir}/mms/mms_c.h

install -m 640 "$MMS_ROOT/conf/mms.conf" %{buildroot}%{_sysconfdir}/mms/mms.conf

find %{buildroot}%{_sysconfdir}/boostio -type d -exec chmod 750 {} \;
find %{buildroot}%{_sysconfdir}/boostio -type f -exec chmod 640 {} \;
find %{buildroot}%{_sysconfdir}/mms -type d -exec chmod 750 {} \;
find %{buildroot}%{_sysconfdir}/mms -type f -exec chmod 640 {} \;
find %{buildroot}%{_includedir}/boostio -type f -name "*.h" -exec chmod 400 {} \;
find %{buildroot}%{_includedir}/boostio -type f -exec chmod 400 {} \;
find %{buildroot}%{_includedir}/mms -type f -exec chmod 400 {} \;
find %{buildroot}%{_libdir} -type f -name "*.so*" -exec chmod 550 {} \;
find %{buildroot}%{_libdir} -type f -name "*.a" -exec chmod 400 {} \;
find %{buildroot}%{_bindir} -type f -exec chmod 550 {} \;
find %{buildroot}%{_libdir}/boostio -type d -exec chmod 750 {} \;
find %{buildroot}%{_bindir}/boostio -type d -exec chmod 750 {} \;

%post boostio -p /sbin/ldconfig
%postun boostio -p /sbin/ldconfig

%post memstore -p /sbin/ldconfig
%postun memstore -p /sbin/ldconfig

%files
%defattr(-,root,root,-)

%files boostio
%defattr(-,root,root,-)
%{_libdir}/libbio_sdk.so.1
%{_libdir}/libbio_sdk.so.1.0.0
%{_libdir}/*.so
%exclude %{_libdir}/libbio_sdk.so
%exclude %{_libdir}/libmms_client.so
%exclude %{_libdir}/libmms_server.so
%exclude %{_libdir}/libcli_agent.so
%exclude %{_libdir}/libclient_diagnose.so
%exclude %{_libdir}/libserver_diagnose.so
%exclude %{_libdir}/libboundscheck.so
%exclude %{_libdir}/libhcom.so
%{_bindir}/bio_daemon
%attr(750,root,root) %dir %{_sysconfdir}/boostio
%config(noreplace) %attr(640,root,root) %{_sysconfdir}/boostio/bio.conf

%files boostio-test-tools
%defattr(-,root,root,-)
%attr(750,root,root) %dir %{_libdir}/boostio
%attr(750,root,root) %dir %{_bindir}/boostio
%attr(750,root,root) %dir %{_libdir}/boostio/test_tools
%attr(750,root,root) %dir %{_bindir}/boostio/test_tools
%{_libdir}/boostio/test_tools/*
%{_bindir}/boostio/test_tools/bio_console
%config(noreplace) %attr(640,root,root) %{_sysconfdir}/boostio/bio_sdk_test.conf

%files boostio-devel
%defattr(-,root,root,-)
%{_includedir}/boostio/
%{_libdir}/libbio_sdk.so
%{_libdir}/libbio_sdk.a

%files memstore
%defattr(-,root,root,-)
%{_bindir}/mmsd
%{_bindir}/cli_client
%{_bindir}/cli_server
%{_bindir}/mms_console
%{_libdir}/libmms_client.so
%{_libdir}/libmms_server.so
%{_libdir}/libcli_agent.so
%{_libdir}/libclient_diagnose.so
%{_libdir}/libserver_diagnose.so
%attr(750,root,root) %dir %{_sysconfdir}/mms
%config(noreplace) %attr(640,root,root) %{_sysconfdir}/mms/mms.conf

%files memstore-devel
%defattr(-,root,root,-)
%{_includedir}/mms/

%clean
rm -rf %{buildroot}

%changelog
* Wed Jun 17 2026 lujiajun <lujiajun14@h-partners.com> - 1.0.0-8
- Add BoostIO and memstore subpackages

* Wed May 20 2026 lujiajun <lujiajun14@h-partners.com> - 1.0.0-7
- Make the RPM spec compliant with packaging conventions

* Tue May 19 2026 lujiajun <lujiajun14@h-partners.com> - 1.0.0-6
- perf interceptor read and write

* Tue May 12 2026 lujiajun <lujiajun14@h-partners.com> - 1.0.0-5
- poc for interceptor to dts

* Tue Apr 28 2026 lujiajun <lujiajun14@h-partners.com> - 1.0.0-4
- poc for interceptor

* Sat Feb 28 2026 lujiajun <lujiajun14@h-partners.com> - 1.0.0-3
- Declare the public IP addresses used in the code

* Sat Feb 28 2026 lujiajun <lujiajun14@h-partners.com> - 1.0.0-2
- fix file permission

* Sat Feb 07 2026 lujiajun <lujiajun14@h-partners.com> - 1.0.0-1
- Initial RPM release
