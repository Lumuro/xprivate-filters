# xprivate-filters

Filter lists used by the XPrivate iOS app, mirrored weekly from their upstream sources and validated before release.

- `manifest.json` — current release: `version`, and per list `url` (tag-pinned jsDelivr), `sha256`, `size`, `entries`.
- `lists/<id>.txt` — the list contents, unmodified.
- Every release is tagged `v<version>`; tag URLs never change.

## Rolling back a bad release

The app ignores a manifest whose `version` is lower than the one it already applied, so putting an older manifest back as it was does nothing for anyone who has the bad release. Publish the older lists again under a new version:

```sh
good=<version to go back to, without the "v">

gh workflow disable update.yml
git switch main && git pull --ff-only --tags
git checkout "v${good}" -- lists manifest.json
version=$(date -u +%Y%m%d%H%M)
python3 - "$version" <<'EOF'
import json, sys
manifest = json.load(open("manifest.json"))
manifest["version"] = int(sys.argv[1])
with open("manifest.json", "w") as f:
    json.dump(manifest, f, indent=2)
    f.write("\n")
EOF
git add lists manifest.json
git commit -m "Lists v${version}: back to v${good}"
git tag "v${version}"
git push --atomic origin HEAD:main "v${version}"
```

The list URLs keep pointing at `v$good`, which is right: they match its checksums. The app checks once a day, so allow a day or more for it to reach everyone.

The weekly run is switched off first because it would mirror the bad list again. Once the upstream list is fixed, run `gh workflow enable update.yml`.

## Sources and licenses

The lists are redistributed unmodified under their own licenses:

| id | List | Upstream | License |
|---|---|---|---|
| 2 | AdGuard Base filter | [AdguardTeam/AdguardFilters](https://github.com/AdguardTeam/AdguardFilters) | [GPL-3.0](LICENSES/GPL-3.0.txt) |
| 11 | AdGuard Mobile Ads filter | [AdguardTeam/AdguardFilters](https://github.com/AdguardTeam/AdguardFilters) | [GPL-3.0](LICENSES/GPL-3.0.txt) |
| 255 | Phishing URL Blocklist (via AdGuard) | [malware-filter/phishing-filter](https://gitlab.com/malware-filter/phishing-filter) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 10004 | oisd nsfw_small | [sjhgvr/oisd](https://github.com/sjhgvr/oisd) | [GPL-3.0](LICENSES/GPL-3.0.txt) |

The mirroring script in `scripts/` and the workflow are MIT licensed.
