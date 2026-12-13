"""Replace inherited Chewing metadata in the package staging area."""
import argparse
from datetime import datetime, timezone
import gzip
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("share", type=Path)
parser.add_argument("--flatpak", action="store_true")
args = parser.parse_args()
changelog = Path(__file__).resolve().parents[1] / "debian/changelog"


def field(name):
    return subprocess.check_output(
        ["dpkg-parsechangelog", "-l", changelog, "-S", name], text=True
    ).strip()


addon = "org.fcitx.Fcitx5.Addon.Sloth"
component = ET.Element("component", type="addon")
ET.SubElement(component, "id").text = addon
ET.SubElement(component, "extends").text = "org.fcitx.Fcitx5"
ET.SubElement(component, "metadata_license").text = "CC0-1.0"
ET.SubElement(component, "name").text = "Sloth IME"
ET.SubElement(component, "name", {"xml:lang": "zh-Hant"}).text = "樹懶智慧輸入法"
ET.SubElement(component, "summary").text = "Offline Zhuyin and English input for Fcitx 5"
ET.SubElement(component, "url", type="homepage").text = "https://github.com/vieenrose/sloth-zhuyin-linux"
packaging = "https://github.com/bruce30262/sloth-zhuyin-linux"
ET.SubElement(component, "url", type="help").text = f"{packaging}/blob/downstream/downstream/README.md"
ET.SubElement(component, "url", type="vcs-browser").text = f"{packaging}/tree/downstream"
date = datetime.fromtimestamp(int(field("Timestamp")), timezone.utc).date()
ET.SubElement(ET.SubElement(component, "releases"), "release", version=field("Version"), date=str(date))
meta = args.share / "metainfo" / f"{addon}.metainfo.xml"
ET.indent(component)
ET.ElementTree(component).write(meta, encoding="utf-8", xml_declaration=True)

if args.flatpak:
    # Flatpak reads the compressed catalog when deploying a single-file bundle.
    catalog = ET.Element("components", version="1.0")
    catalog.append(component)
    ET.indent(catalog)
    xml = ET.tostring(catalog, encoding="utf-8", xml_declaration=True)
    output = args.share / "app-info/xmls" / f"{addon}.xml.gz"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(gzip.compress(xml, mtime=0))
