Name:           perl-UUID
Version:        0.37
Release:        1%{?dist}
Summary:        Universally Unique Identifier library for Perl
Summary(ru):    Библиотека UUID (универсальные уникальные идентификаторы) для Perl
License:        Artistic-2.0 AND (GPL-1.0-or-later OR Artistic-1.0-Perl) AND LicenseRef-Fedora-Public-Domain
URL:            https://metacpan.org/release/UUID
Source0:        https://cpan.metacpan.org/authors/id/J/JR/JRM/UUID-%{version}.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

# RU: XS-модуль (архитектурный пакет), поэтому BuildArch не задаём как noarch.
# EN: XS module (arch-dependent), so do not force BuildArch to noarch.

# RU: Сборочные зависимости.
# EN: Build dependencies.
BuildRequires:  coreutils
BuildRequires:  findutils
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl-devel
BuildRequires:  perl(Config)
BuildRequires:  perl(Devel::CheckLib) >= 1.14
BuildRequires:  perl(ExtUtils::MakeMaker) >= 7.06
BuildRequires:  perl(File::Temp) >= 0.10
BuildRequires:  perl(List::Util) >= 1.29
BuildRequires:  perl(strict)
BuildRequires:  perl(warnings)

# RU: Run-time (как BuildRequires для корректной генерации зависимостей и самодостаточной сборки).
# EN: Run-time deps (as BuildRequires for sane dependency generation and self-contained build).
BuildRequires:  perl(Carp)
BuildRequires:  perl(DynaLoader)
BuildRequires:  perl(Exporter)
BuildRequires:  perl(Time::HiRes)
BuildRequires:  perl(vars)

# RU: Тесты.
# EN: Tests.
BuildRequires:  perl(File::Spec)
BuildRequires:  perl(Test::More) >= 0.88
BuildRequires:  perl(Thread::Semaphore)
BuildRequires:  perl(threads)
BuildRequires:  perl(threads::shared)
BuildRequires:  perl(Try::Tiny)
BuildRequires:  perl(version) >= 0.77

# RU: Опциональные тесты (в исходнике заявлено как BuildRequires).
# EN: Optional tests (declared as BuildRequires in the original spec).
BuildRequires:  perl(Digest::SHA1)

# RU: Фильтруем недоопределённые авто-зависимости.
# EN: Filter under-specified auto-generated dependencies.
%global __requires_exclude %{?__requires_exclude:%{__requires_exclude}|}^perl\\((File::Temp|Test::More)\\)$
# RU: Фильтруем приватные модули.
# EN: Filter private modules.
%global __requires_exclude %{__requires_exclude}|^perl\\(MyNote\\)
%global __provides_exclude %{?__provides_exclude:%{__provides_exclude}|}^perl\\(MyNote\\)

%description
The UUID library is used to generate unique identifiers for objects that may be
accessible beyond the local system. The generated UUIDs are compatible with
those created by the Open Software Foundation (OSF) Distributed Computing
Environment (DCE).

All generated UUIDs are either version 1, 3, 4, 5, 6, or version 7. All are
variant 1, meaning compliant with the OSF DCE standard as described in RFC 4122.
Versions 6 and 7 are not standardized. They are presented here as proposed in
RFC 4122bis, version 14, and may change in the future.

%description -l ru
Модуль UUID используется для генерации уникальных идентификаторов объектов,
которые могут быть доступны за пределами локальной системы. Генерируемые UUID
совместимы с UUID, создаваемыми в DCE (Distributed Computing Environment) от OSF.

Генерируются UUID версий 1, 3, 4, 5, 6 или 7; вариант — 1 (совместим с OSF DCE /
RFC 4122). Версии 6 и 7 пока не стандартизованы: они соответствуют предложениям
в проекте RFC 4122bis (v14) и могут измениться в будущем.

%package        tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
License:        Artistic-2.0
BuildArch:      noarch

# RU: Group удалён (канон NiceOS). В исходнике было Group: Development/Testing.
# EN: Group removed (NiceOS canon). The original spec used Group: Development/Testing.

Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl-Test-Harness
Requires:       perl(Test::More) >= 0.88
Requires:       perl(Digest::SHA1)
Requires:       perl(File::Temp) >= 0.10

%description -n %{name}-tests
Tests from %{name}. Execute them with "%{_libexecdir}/%{name}/test".

%description -l ru -n %{name}-tests
Тесты из %{name}. Запуск: "%{_libexecdir}/%{name}/test".

%prep
%autosetup -n UUID-%{version} -p1

# RU: Удаляем тесты, которые всегда пропускаются.
# EN: Remove tests that are always skipped.
for T in t/0gen.t t/5persist/symlink.t t/9benchmark/*.t; do
    rm -f -- "$T"
    perl -i -ne 'print $_ unless m{^\Q'"$T"'\E}' MANIFEST
done

%build
unset AUTOMATED_TESTING NONINTERACTIVE_TESTING PERL_CPAN_REPORTER_CONFIG

PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1 \
    OPTIMIZE="%{optflags}"

%make_build

%install
%make_install
%perl_process_packlist
%perl_gen_filelist

%{_fixperms} -c %{buildroot}

# RU: Устанавливаем тесты в libexec и добавляем стабильный раннер.
# EN: Install tests into libexec and provide a stable runner.
install -d %{buildroot}%{_libexecdir}/%{name}
cp -a t %{buildroot}%{_libexecdir}/%{name}/

cat > %{buildroot}%{_libexecdir}/%{name}/test << 'EOF'
#!/bin/sh
cd %{_libexecdir}/%{name} || exit 1
exec prove -r -I t/0LIB -j "$(getconf _NPROCESSORS_ONLN)"
EOF
chmod 0755 %{buildroot}%{_libexecdir}/%{name}/test

%check
export HARNESS_OPTIONS=j$(perl -e 'if ($ARGV[0] =~ /.*-j([0-9][0-9]*).*/) {print $1} else {print 1}' -- '%{?_smp_mflags}')
make test

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files -f %{name}.files
%license LICENSE
%doc Changes NOTES README

%files -n %{name}-tests
%{_libexecdir}/%{name}

%changelog
* Mon Jan 19 2026 NiceOS Team <niceos@ncsgp.ru> - 0.37-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
