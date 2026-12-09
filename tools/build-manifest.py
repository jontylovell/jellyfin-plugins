#!/usr/bin/env python3
"""Package the broadcaster plugins and (re)generate the Jellyfin repository manifest.

Run from anywhere:  python tools/build-manifest.py
It expects the plugin source repos to sit next to this one (the default REPOS below),
each already built in Release (`dotnet build -c Release`). For each plugin it zips the
Release output (DLLs + deps + meta.json + thumb.png + Artwork/, excluding .pdb) into
packages/, copies the banner into images/, MD5s the zip, and writes manifest.json.

Edit OWNER / REPO / BRANCH if you fork or rename the repository.
"""
import hashlib
import json
import os
import shutil
import zipfile
from datetime import datetime, timezone

OWNER = "jontylovell"
REPO = "jellyfin-plugins"
BRANCH = "main"
RAW = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/{BRANCH}"

# (source repo folder, assembly/plugin name, short image key)
PLUGINS = [
    ("jellyfin-bbc-iplayer", "Jellyfin.Plugin.BBCiPlayer", "bbc-iplayer"),
    ("jellyfin-channel4", "Jellyfin.Plugin.Channel4", "channel4"),
    ("jellyfin-channel5", "Jellyfin.Plugin.Channel5", "channel5"),
    ("jellyfin-clipmyhorse", "Jellyfin.Plugin.ClipMyHorse", "clipmyhorse"),
    ("jellyfin-great-player", "Jellyfin.Plugin.GreatPlayer", "great-player"),
    ("jellyfin-itvx", "Jellyfin.Plugin.ITVX", "itvx"),
    ("jellyfin-u", "Jellyfin.Plugin.U", "u"),
]
TFM = "net10.0"

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # jellyfin-plugins/
SRC_ROOT = os.path.dirname(REPO_ROOT)  # repos/Jellyfin/
PACKAGES = os.path.join(REPO_ROOT, "packages")
IMAGES = os.path.join(REPO_ROOT, "images")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def zip_plugin(bin_dir, meta, out_zip):
    """Zip Release output at the archive root; keep Artwork/ nested; drop .pdb."""
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(bin_dir)):
            full = os.path.join(bin_dir, name)
            if os.path.isfile(full) and not name.endswith(".pdb"):
                z.write(full, name)
        art = os.path.join(bin_dir, "Artwork")
        if os.path.isdir(art):
            for root, _, files in os.walk(art):
                for f in sorted(files):
                    full = os.path.join(root, f)
                    arc = os.path.relpath(full, bin_dir).replace(os.sep, "/")
                    z.write(full, arc)


def main():
    os.makedirs(PACKAGES, exist_ok=True)
    os.makedirs(IMAGES, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.0000000Z")
    manifest = []

    for repo_dir, assembly, key in PLUGINS:
        bin_dir = os.path.join(SRC_ROOT, repo_dir, "src", assembly, "bin", "Release", TFM)
        meta_path = os.path.join(bin_dir, "meta.json")
        if not os.path.isfile(meta_path):
            raise SystemExit(f"missing build output: {meta_path} (run dotnet build -c Release)")
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)

        version = meta["version"]
        out_zip = os.path.join(PACKAGES, f"{assembly}_{version}.zip")
        zip_plugin(bin_dir, meta, out_zip)
        checksum = md5(out_zip)

        thumb = os.path.join(bin_dir, meta.get("imagePath", "thumb.png"))
        image_url = None
        if os.path.isfile(thumb):
            shutil.copyfile(thumb, os.path.join(IMAGES, f"{key}.png"))
            image_url = f"{RAW}/images/{key}.png"

        desc = meta.get("description") or meta.get("overview") or meta["name"]
        manifest.append({
            "guid": meta["guid"],
            "name": meta["name"],
            "description": desc,
            "overview": meta.get("overview") or desc,
            "owner": meta.get("owner", OWNER),
            "category": meta.get("category", "Channels"),
            "imageUrl": image_url,
            "versions": [{
                "version": version,
                "changelog": meta.get("changelog") or f"{meta['name']} {version}.",
                "targetAbi": meta["targetAbi"],
                "sourceUrl": f"{RAW}/packages/{assembly}_{version}.zip",
                "checksum": checksum,
                "timestamp": stamp,
            }],
        })
        print(f"packaged {meta['name']:<16} {version}  {checksum}  {os.path.getsize(out_zip)//1024} KiB")

    with open(os.path.join(REPO_ROOT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    print(f"\nwrote manifest.json with {len(manifest)} plugins -> {RAW}/manifest.json")


if __name__ == "__main__":
    main()
