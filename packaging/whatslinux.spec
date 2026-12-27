Name:           whatslinux
Version:        @VERSION@
Release:        1
Summary:        Unofficial desktop app for WhatsApp Web
License:        MIT
BuildArch:      noarch
Requires:       python3
Requires:       (python3-pyqt6-webengine or python3-PyQt6-WebEngine)
Recommends:     libnotify
Recommends:     glib2

%description
Opens WhatsApp Web in its own window, with a tray icon, notifications,
downloads and whatsapp:// links. Not made or supported by WhatsApp or Meta.

%install
install -Dm755 %{_sourcedir}/whatslinux %{buildroot}/usr/bin/whatslinux
install -Dm644 %{_sourcedir}/whatslinux.desktop %{buildroot}/usr/share/applications/whatslinux.desktop
install -Dm644 %{_sourcedir}/whatslinux.svg %{buildroot}/usr/share/icons/hicolor/scalable/apps/whatslinux.svg
install -Dm644 %{_sourcedir}/LICENSE %{buildroot}/usr/share/licenses/whatslinux/LICENSE

%files
/usr/bin/whatslinux
/usr/share/applications/whatslinux.desktop
/usr/share/icons/hicolor/scalable/apps/whatslinux.svg
%license /usr/share/licenses/whatslinux/LICENSE
