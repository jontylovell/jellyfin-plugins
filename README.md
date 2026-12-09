# Jellyfin Broadcaster Plugins

A personal [Jellyfin](https://jellyfin.org) plugin repository hosting UK broadcaster channel
plugins. Add the manifest URL once and install/update them all from the Jellyfin dashboard.

## Add this repository to Jellyfin

1. **Dashboard → Plugins → Repositories → `+`**
2. **Repository Name:** `Jonty's Broadcaster Plugins` (anything you like)
3. **Repository URL:**
   ```
   https://raw.githubusercontent.com/jontylovell/jellyfin-plugins/main/manifest.json
   ```
4. Save, then go to **Catalogue** — the plugins appear under **Channels**. Install, then restart
   Jellyfin when prompted.

> Built against Jellyfin ABI **12.4.0.0**. A server older than that will hide these plugins in the
> catalogue (the manifest's `targetAbi` must be ≤ the server version).

## Plugins

| Plugin | Notes |
|---|---|
| BBC iPlayer | Live channels + on demand |
| Channel 4 | On demand (your Channel 4 sign-in) |
| Channel 5 | On demand (My5 sign-in + Cassie client certificate) |
| ClipMyHorse.TV | Live + on demand |
| Great! Player | On demand (anonymous; HDCP-capable display required) |
| ITVX | Live channels + on demand (password or TV-code sign-in) |
| U | Live channels + on demand (U sign-in) |

Each plugin's own repository holds its source, `AUTH.md` and `DRM.md`.

## Updating the repository

The `packages/*.zip`, `images/*.png` and `manifest.json` here are generated from the plugin source
repos (which must sit next to this one) after a Release build:

```powershell
# from repos\Jellyfin — rebuild every plugin, then regenerate the packages + manifest
.\redeploy.ps1 -Force          # (or: dotnet build each plugin -c Release)
python jellyfin-plugins\tools\build-manifest.py
cd jellyfin-plugins
git add -A
git commit -m "Update packages"
git push
```

Bump a plugin's `version` in its `src/<assembly>/meta.json` before building so Jellyfin offers the
update. `tools/build-manifest.py` recomputes every zip's MD5 checksum and rewrites `manifest.json`.
