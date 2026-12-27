"""Run: QT_QPA_PLATFORM=offscreen python3 tests/test_app.py"""
import importlib.machinery, importlib.util, os, sys, tempfile
tmp = tempfile.mkdtemp()
for k in ("XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"):
    os.environ[k] = os.path.join(tmp, k)
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../src/whatslinux")
sys.dont_write_bytecode = True
ld = importlib.machinery.SourceFileLoader("wl", src)
wl = importlib.util.module_from_spec(importlib.util.spec_from_loader("wl", ld)); ld.exec_module(wl)
H = wl.HOME
for link, want in {
    "whatsapp://send?phone=%2B90%20555%201234567&text=hi%20you": H + "send?phone=905551234567&text=hi+you",
    "whatsapp://send/?phone=905551234567": H + "send?phone=905551234567",
    "whatsapp://": H, "https://wa.me/905551234567": H + "send?phone=905551234567",
    "https://wa.me/905551234567?text=a%26b": H + "send?phone=905551234567&text=a%26b",
    "https://api.whatsapp.com/send?phone=123456": H + "send?phone=123456",
    "https://evil.com/?phone=1": None, "https://web.whatsapp.com.evil.com/": None, "javascript:alert(1)": None,
    "http://web.whatsapp.com/": None, "file:///etc/passwd": None, "https://wa.me/../x": None, "https://[bad": None,
}.items():
    assert wl.to_web(link) == want, (link, wl.to_web(link))
app = wl.QtWidgets.QApplication(["whatslinux"]); app.setApplicationName("whatslinux")
opened = []; wl.QtGui.QDesktopServices.openUrl = lambda u: opened.append(u.toString())
w = wl.Window(); w.show(); Q = wl.QUrl
assert "QtWebEngine" not in w.profile.httpUserAgent() and "Chrome/" in w.profile.httpUserAgent()
w.title("(3) WhatsApp"); assert w.unread == 3 and w.windowTitle() == "(3) WhatsLinux"
w.title("WhatsApp"); assert w.unread == 0
nt = wl.Page.NavigationType.NavigationTypeLinkClicked
assert not w.page.acceptNavigationRequest(Q("https://example.com/"), nt, True) and opened == ["https://example.com/"]
w.go(Q("file:///etc/passwd")); assert len(opened) == 1
assert w.page.acceptNavigationRequest(Q(H), nt, True)
asked = []; B = wl.QtWidgets.QMessageBox.StandardButton
wl.QtWidgets.QMessageBox.question = lambda *a: asked.append(a[2]) or B.No
assert w.allowed(Q(H), "Notifications") and not w.allowed(Q("https://evil.com"), "Notifications")
assert not w.allowed(Q(H), "MediaAudioCapture") and len(asked) == 1 and not w.allowed(Q(H), "Geolocation")
got = []; w.page.loadFinished.connect(got.append); t = wl.QtCore.QTimer.singleShot
t(20000, app.quit); w.page.loadFinished.connect(lambda _: t(500, app.quit)); app.exec()
assert got and got[0], "WhatsApp Web did not load in the main window"
def wait(ms):
    l = wl.QtCore.QEventLoop(); t(ms, l.quit); l.exec()
def js(code):
    out = []; w.page.runJavaScript(code, out.append)
    for _ in range(50):
        if out: return out[0]
        wait(100)
MM = "matchMedia('(prefers-color-scheme: dark)').matches+''+matchMedia('(prefers-color-scheme: light)').matches+matchMedia('(min-width: 1px)').matches"
for theme, want in (("light", "falsetruetrue"), ("dark", "truefalsetrue")):
    w.set_theme(theme); wait(6000)
    assert js(MM) == want, (theme, js(MM))
    assert w.theme_items[theme].isChecked() and w.conf.value("theme") == theme
if hasattr(wl.Settings.WebAttribute, "ForceDarkMode"):
    F = wl.Settings.WebAttribute.ForceDarkMode
    wait(6000); assert w.page.settings().testAttribute(F), "login page is not dark"
    w.login_timer.stop(); w.login_seen("chats"); assert not w.page.settings().testAttribute(F)

# notifications, against a stand-in for notify-send that notes its arguments and "clicks" when told to
fake = os.path.join(tmp, "bin"); os.makedirs(fake); log = os.path.join(tmp, "log")
open(os.path.join(fake, "notify-send"), "w").write(f"""#!/bin/sh
printf '%s|' "$@" >> {log}; echo >> {log}
echo 7
for i in $(seq 100); do [ -e {tmp}/click ] && {{ rm {tmp}/click; echo open; exit; }}; sleep .1; done
""")
open(os.path.join(fake, "gdbus"), "w").write(f"#!/bin/sh\necho \"$@\" >> {log}.close\n")
for f in os.listdir(fake): os.chmod(os.path.join(fake, f), 0o755)
os.environ["PATH"] = fake + ":" + os.environ["PATH"]; os.environ.pop("HYPRLAND_INSTANCE_SIGNATURE", None)
assert js("Notification.permission") == "granted"
PNG = "(()=>{const c=document.createElement('canvas');c.width=c.height=64;c.getContext('2d').fillRect(0,0,64,64);return c.toDataURL()})()"
js("window.hit=0;window.n1=new Notification('Ada',{body:'<b>one</b>',tag:'c1',icon:" + PNG + "});n1.onclick=()=>hit++;1"); wait(1500)
first = open(log).read(); assert "|Ada|&lt;b&gt;one&lt;/b&gt;|" in first and "open=Open chat" in first and "image-path" in first, first
js("window.n2=new Notification('Ada',{body:'two',tag:'c1'});n2.onclick=()=>hit+=10;1"); wait(1500)
assert len(w.popups) == 1 and "-r|7|" in open(log).read().splitlines()[1], open(log).read()
open(tmp + "/click", "w").close(); wait(1500)
assert js("hit") == 10 and not w.popups, js("hit")
js("window.n3=new Notification('Bob',{body:'x',tag:'c2'});1"); wait(1200); js("n3.close();1"); wait(1200)
assert "CloseNotification 7" in open(log + ".close").read()
w.note_items["preview"].setChecked(False); js("new Notification('Cem',{body:'secret',tag:'c3'});1"); wait(1200)
assert "secret" not in open(log).read() and "New message" in open(log).read()
w.note_items["popups"].setChecked(False); n = len(open(log).readlines()); js("new Notification('Dee',{body:'y',tag:'c4'});1"); wait(1200)
assert len(open(log).readlines()) == n
for x in list(w.popups): w.forget(x)
assert not os.listdir(w.pictures.name)

w.zoom(.1); assert abs(w.view.zoomFactor() - 1.1) < .01
base = os.path.join(tmp, "XDG_DATA_HOME", "whatslinux"); assert os.stat(base).st_mode & 0o777 == 0o700, base
w.quit(); w.view.deleteLater(); w.page.deleteLater(); app.processEvents()
print("all app tests passed")
