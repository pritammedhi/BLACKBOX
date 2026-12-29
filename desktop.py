"""Optional native Windows host. No login registration or background installation."""


def launch(url, query):
    import pystray
    import updates
    import webview
    from PIL import Image, ImageDraw

    window = webview.create_window(
        "P14 BLACKBOX", url, width=1180, height=850, min_size=(640, 520)
    )
    image = Image.new("RGB", (64, 64), "#11151d")
    draw = ImageDraw.Draw(image)
    for x, y in [(10, 31), (23, 10), (36, 21), (49, 37)]:
        draw.rectangle((x, y, x + 6, 54), fill="#c4fa72")
    icon = pystray.Icon(
        "P14",
        image,
        "BLACKBOX",
        pystray.Menu(
            pystray.MenuItem("Show dashboard", lambda: window.show(), default=True),
            pystray.MenuItem("Hide window", lambda: window.hide()),
            pystray.MenuItem("Pause recording", lambda: query("pause", 2**40)),
            pystray.MenuItem(f"Check for updates (v{updates.VERSION})", lambda: updates.start_check()),
            pystray.MenuItem("Check GitHub on launch", lambda: updates.toggle(), checked=lambda item: updates.PREF.exists()),
            pystray.MenuItem("Quit", lambda: window.destroy()),
        ),
    )
    if updates.PREF.exists():
        updates.start_check(automatic=True)
    webview.start(icon.run, gui="edgechromium")
    icon.stop()
