Name:           unreal-fab-linux-fix
Version:        0.1.0
Release:        0.1.alpha%{?dist}
Summary:        User-scoped Fab compatibility launcher for Unreal Engine 5.6.1
License:        MIT
Source0:        unreal-engine-fab-linux-fix-%{version}-alpha.tar.gz
BuildArch:      noarch
Requires:       python3
Requires:       bash
BuildRequires:  python3
BuildRequires:  gcc

%description
Unofficial launcher for the Unreal Engine 5.6.1 bundled CEF 128
runtime. Does not contain Unreal Engine or Fab binaries. Requires an
existing x86-64 Linux editor installation. After installation, run
unreal-fab-fix configure as a normal user.

%prep
%setup -q -n unreal-engine-fab-linux-fix-%{version}-alpha

%build
# Pure Python launcher; no compilation needed.

%install
install -Dpm 0755 launcher/unreal-fab-fix %{buildroot}%{_bindir}/unreal-fab-fix

%check
# The tests require a normal user, not root.
test "$(id -u)" != 0
python3 tests/test_launcher.py

%files
%license LICENSE
%doc README.md SECURITY.md CHANGELOG.md docs/
%{_bindir}/unreal-fab-fix

%changelog
* Fri Dec 25 2026 Unreal Engine Fab Linux Fix contributors - 0.1.0-0.1.alpha
- Initial experimental launcher package
