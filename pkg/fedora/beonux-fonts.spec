# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0

Name:           beonux-fonts
Version:        0.0.1
Release:        1%{?dist}
Summary:        The fonts of Beonux, for reading, titles, code and other scripts
License:        OFL-1.1
URL:            https://github.com/beonux/%{name}
Source0:        %{url}/releases/download/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  make

%description
Beonux Sans, Mono, Display, Serif and Edition, and fonts for other scripts,
symbols and emoji. They are adapted from Inter, Noto and Source Serif 4.
Installing them changes no setting: the desktop chooses its font.

%prep
%autosetup

%build

%install
%make_install

%files
%{_datadir}/fonts/beonux-*/
%{_datadir}/licenses/beonux-*/

%changelog
* Thu Dec 31 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com> - 0.0.1-1
- First version. It is not released yet.
