# xprivate-filters

Filter lists used by the XPrivate iOS app, mirrored weekly from their upstream sources and validated before release.

- `manifest.json` — current release: `version`, and per list `url` (tag-pinned jsDelivr), `sha256`, `size`, `entries`.
- `lists/<id>.txt` — the list contents, unmodified.
- Every release is tagged `v<version>`; tag URLs never change, so rolling back means pointing at an older tag's manifest.

## Sources and licenses

The lists are redistributed unmodified under their own licenses:

| id | List | Upstream | License |
|---|---|---|---|
| 2 | AdGuard Base filter | [AdguardTeam/AdguardFilters](https://github.com/AdguardTeam/AdguardFilters) | [GPL-3.0](LICENSES/GPL-3.0.txt) |
| 11 | AdGuard Mobile Ads filter | [AdguardTeam/AdguardFilters](https://github.com/AdguardTeam/AdguardFilters) | [GPL-3.0](LICENSES/GPL-3.0.txt) |
| 255 | Phishing URL Blocklist (via AdGuard) | [malware-filter/phishing-filter](https://gitlab.com/malware-filter/phishing-filter) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 10004 | oisd nsfw_small | [sjhgvr/oisd](https://github.com/sjhgvr/oisd) | [GPL-3.0](LICENSES/GPL-3.0.txt) |

The mirroring script in `scripts/` and the workflow are MIT licensed.
