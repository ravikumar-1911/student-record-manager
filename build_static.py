from pathlib import Path
import shutil

DIST = Path("dist")


def build() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    html = Path("templates/index.html").read_text(encoding="utf-8")
    html = html.replace("{{ url_for('static', filename='style.css') }}", "style.css")
    html = html.replace(
        "<script src=\"{{ url_for('static', filename='app.js') }}\"></script>",
        '<script>window.STATIC_MODE = true;</script>\n  <script src="app.js"></script>',
    )
    (DIST / "index.html").write_text(html, encoding="utf-8")

    shutil.copy2("static/style.css", DIST / "style.css")
    shutil.copy2("static/app.js", DIST / "app.js")
    print("Built static Netlify bundle in dist/")


if __name__ == "__main__":
    build()
