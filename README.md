# Shadowrocket Iran

[English](README.md) · [فارسی](README.fa.md)

[![Daily lists update](https://github.com/alircxa/shadowrocket-iran/actions/workflows/update-lists.yml/badge.svg)](https://github.com/alircxa/shadowrocket-iran/actions/workflows/update-lists.yml)

A clean [Shadowrocket](https://apps.apple.com/app/shadowrocket/id932747118) config for Iranian users:

- 🇮🇷 Iranian domains (`.ir` and non-`.ir`) and Iranian IP ranges go **direct**
- 🚫 Ads, trackers, malware, phishing and browser cryptominers are **rejected**
- 🌍 Everything else goes through **your proxy**
- 🔋 Fewer failed connections and retries, so less battery drain
- 🔄 Rule lists update themselves daily, no need to re-import the config

## Install

Import this URL into Shadowrocket as a config:

```
https://raw.githubusercontent.com/alircxa/shadowrocket-iran/main/alircxa.conf
```

The config carries its own `update-url`, so Shadowrocket can refresh it when it changes. You still need your own proxy server/subscription; this repo only provides the routing rules.

## How the lists work

Upstream lists come from [Chocolate4U/Iran-clash-rules](https://github.com/Chocolate4U/Iran-clash-rules), which publishes in Clash format (`+.domain`, plain CIDRs) that Shadowrocket cannot read. A small converter ([`scripts/convert.py`](scripts/convert.py)) runs daily in GitHub Actions, rewrites them into Shadowrocket `RULE-SET` format (`DOMAIN-SUFFIX,…`, `IP-CIDR,…`) and commits the result to [`lists/`](lists/):

| File | Content | Policy |
| --- | --- | --- |
| `lists/ir.list` | Iranian non-`.ir` domains | `DIRECT` |
| `lists/ir-ip.list` | Iranian IP ranges | `DIRECT` |
| `lists/ads.list` | Persian + foreign ads/trackers | `REJECT` |
| `lists/malware.list` | Malware domains | `REJECT` |
| `lists/phishing.list` | Phishing/scam domains | `REJECT` |
| `lists/cryptominers.list` | Browser cryptominers | `REJECT` |

If an upstream list ever comes back empty or broken, the converter refuses to overwrite the last good lists.

## FAQ

- **Why does an Iranian site not go direct?** Its domain is not in the list yet, or the site uses a different service domain. Open an issue with the domain name.
- **How do I add a domain myself?** Add a line like `DOMAIN-SUFFIX,example.com,DIRECT` in the config, before the `FINAL` line.
- **Why do ads in some app still show?** In-app ads often come from the app's own servers and cannot be blocked by domain rules.
- **How often do lists update?** Daily, automatically. The badge at the top shows the last run status.
- **Does this include a proxy server?** No. This repo only provides routing rules; you need your own server/subscription.

## Credits

- Rule data: [Chocolate4U](https://github.com/Chocolate4U) — Iran-clash-rules
- Iranian domain source: [bootmortis](https://github.com/bootmortis) — iran-hosted-domains

## License

MIT
