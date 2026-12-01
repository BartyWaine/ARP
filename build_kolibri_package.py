"""Build a self-contained HTML5 learning-home package for Kolibri Studio."""

from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent
HOME_SOURCE = ROOT / "dashboard" / "learning-home.html"
HOME_PACKAGE_SOURCE = ROOT / "artifacts" / "kolibri-home-index.html"
PACKAGE = ROOT / "artifacts" / "stem-myanmar-kolibri-home.zip"


def main():
    home = HOME_SOURCE.read_text(encoding="utf-8")
    replacements = {
        'href="/" aria-label="STEM Myanmar home"': 'href="#top" aria-label="STEM Myanmar home"',
        "/tools/water-calculator": "calculator.html",
        "/resources/water-smart-module-draft": "teacher-guide.html",
        "/research": "teacher-guide.html",
    }
    for old, new in replacements.items():
        home = home.replace(old, new)
    home = home.replace(
        'data-en="Research dashboard" data-my="သုတေသနဒက်ရှ်ဘုတ်">Research dashboard</a>',
        'data-en="Teacher guide" data-my="ဆရာ၊ဆရာမ လမ်းညွှန်">Teacher guide</a>',
    )
    home = re.sub(
        r' · <a href="/downloads/stem-myanmar-kolibri-home\.zip"[^>]*>.*?</a>',
        "",
        home,
    )
    HOME_PACKAGE_SOURCE.write_text(home, encoding="utf-8")

    resources = [
        (HOME_PACKAGE_SOURCE, "index.html"),
        (ROOT / "artifacts" / "offline-water-calculator.html", "calculator.html"),
        (ROOT / "artifacts" / "kolibri-teacher-guide.html", "teacher-guide.html"),
    ]
    with ZipFile(PACKAGE, "w", compression=ZIP_DEFLATED) as archive:
        for source, archive_name in resources:
            archive.write(source, archive_name)
    print(f"Built {PACKAGE}")
    print("Included: " + ", ".join(name for _, name in resources))


if __name__ == "__main__":
    main()
