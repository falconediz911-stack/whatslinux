# WhatsLinux

An unofficial Linux desktop app for WhatsApp Web. Not made, endorsed or supported by WhatsApp or Meta,
and it contains none of their code: it opens web.whatsapp.com in its own window.

Run `./build.sh` first (it needs podman, or dpkg-deb and rpmbuild). It puts the installers in `dist/`:

| System | Install |
|---|---|
| Debian 13, Ubuntu 24.04 and newer | `sudo apt install ./dist/whatslinux_1.1.0-1_all.deb` |
| Fedora | `sudo dnf install ./dist/whatslinux-1.1.0-1.noarch.rpm` |
| Arch and others | `./dist/install.sh` (`--system` for everyone, `--uninstall` to remove) |

Features: dark, light and system themes (tray menu, or Ctrl+Shift+D), notifications with photos that open the chat,
tray icon with unread count, downloads, whatsapp:// and wa.me links,
microphone and camera (asks first), zoom (Ctrl +/-/0), reload (Ctrl+R), quit (Ctrl+Q).

- Check that it works: `whatslinux --self-test`
- Your login is kept in `~/.local/share/whatslinux`. Delete that folder to forget it.
- Test: `QT_QPA_PLATFORM=offscreen python3 tests/test_app.py`
