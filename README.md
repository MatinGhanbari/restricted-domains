# restricted-domains

[فارسی](README.fa.md)

A community list of domains that are restricted for users in Iran, published as routing rules for proxy clients and anti-sanction DNS services.

Two categories:

| Category | Meaning |
| --- | --- |
| `blocked` | Filtered from inside Iran. |
| `sanctioned` | The site itself blocks users in Iran. |
| `all` | Both categories combined. |

The source of truth is [`domains.json`](domains.json). Every output file is generated from it by CI.

## Data format

`domains.json` is an array with one record per domain:

```json
[
  {
    "domain": "example.com",
    "category": ["blocked"],
    "added": "2026-12-31"
  },
  {
    "domain": "login.example.org",
    "category": ["blocked", "sanctioned"],
    "match": "full",
    "added": "2026-12-31",
    "note": "https://example.org/notice"
  }
]
```

| Field | Required | Description |
| --- | --- | --- |
| `domain` | yes | Lowercase hostname, without scheme, path or port. Internationalized names are written in punycode (`xn--`). |
| `category` | yes | Non-empty array of `blocked` and/or `sanctioned`. |
| `match` | no | `suffix` (default) matches the domain and all of its subdomains. `full` matches only the exact domain. |
| `added` | yes | Date the record was added, `YYYY-MM-DD`. |
| `note` | no | Short note or source URL. |

Keyword and regex matching are not used. The schema is in [`schema/domains.schema.json`](schema/domains.schema.json).

## Downloads

Built files are published in two places:

- The [`release` branch](https://github.com/MatinGhanbari/restricted-domains/tree/release), updated on every change to `domains.json`. These are the stable URLs.
- [GitHub Releases](https://github.com/MatinGhanbari/restricted-domains/releases), tagged with the date (`2026.12.31`, or `2026.12.31.2` for a second release on the same day).

Stable URL patterns, where `<list>` is `blocked`, `sanctioned` or `all`:

```
https://raw.githubusercontent.com/MatinGhanbari/restricted-domains/release/<file>
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/<file>
```

If one host is not reachable, try the other.

## Output files

For each list `<list>` (`blocked`, `sanctioned`, `all`):

| File | Format |
| --- | --- |
| `<list>.txt` | Plain text, one domain per line, all entries. The match type is not recorded in this file. |
| `<list>-suffix.txt` | Plain text, only suffix entries (domain and subdomains). |
| `<list>-full.txt` | Plain text, only full entries (exact domain). |
| `geosite.dat` | v2ray/xray geosite file with the lists `IR-BLOCKED`, `IR-SANCTIONED` and `IR-RESTRICTED`. |
| `<list>.sing-box.json` | sing-box rule-set source (version 2). |
| `<list>.srs` | Compiled sing-box rule-set. |
| `<list>.clash.yaml` | Clash/mihomo rule-provider, `behavior: domain`. |
| `<list>.mrs` | mihomo binary rule-set, `behavior: domain`, `format: mrs`. |
| `<list>.dnsmasq.conf` | dnsmasq `server=/domain/DNS_IP` lines. |
| `<list>.adguard.txt` | AdGuard Home `[/domain/]UPSTREAM` lines. |
| `<list>.shadowrocket.list` | Shadowrocket rules, `DOMAIN-SUFFIX` and `DOMAIN`. |
| `source.sha256` | SHA-256 of the `domains.json` the files were built from. |

Empty files, such as a full-match list when there are no full entries, are available on the release branch and inside `restricted-domains.zip` on GitHub Releases. GitHub does not accept empty files as separate release assets.

In `geosite.dat`, suffix entries use the root domain type and full entries use the full type.

## Usage

### Plain text

Use `<list>-suffix.txt` and `<list>-full.txt` when your tool distinguishes suffix and exact matches. `<list>.txt` contains both, without marking which is which.

```
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/blocked-suffix.txt
```

### v2ray / xray

Download `geosite.dat` and put it in the asset directory of v2ray or xray, next to or instead of the existing file. If you replace the file, other geosite lists are no longer available. To keep them, use a separate file name and refer to it as `ext:restricted-domains.dat:ir-blocked`.

```
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/geosite.dat
```

```json
{
  "routing": {
    "rules": [
      {
        "type": "field",
        "domain": ["geosite:ir-blocked"],
        "outboundTag": "proxy"
      },
      {
        "type": "field",
        "domain": ["geosite:ir-sanctioned"],
        "outboundTag": "proxy"
      }
    ]
  }
}
```

List names are case-insensitive: `geosite:ir-restricted` selects both categories.

### sing-box

```json
{
  "route": {
    "rule_set": [
      {
        "type": "remote",
        "tag": "ir-blocked",
        "format": "binary",
        "url": "https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/blocked.srs"
      },
      {
        "type": "remote",
        "tag": "ir-sanctioned",
        "format": "source",
        "url": "https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/sanctioned.sing-box.json"
      }
    ],
    "rules": [
      {
        "rule_set": ["ir-blocked", "ir-sanctioned"],
        "outbound": "proxy"
      }
    ]
  }
}
```

### Clash / mihomo

```yaml
rule-providers:
  ir-blocked:
    type: http
    behavior: domain
    format: yaml
    url: "https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/blocked.clash.yaml"
    path: ./ruleset/ir-blocked.yaml
    interval: 86400
  ir-sanctioned:
    type: http
    behavior: domain
    format: mrs
    url: "https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/sanctioned.mrs"
    path: ./ruleset/ir-sanctioned.mrs
    interval: 86400

rules:
  - RULE-SET,ir-blocked,PROXY
  - RULE-SET,ir-sanctioned,PROXY
```

### dnsmasq

Each line is `server=/example.com/DNS_IP`. Replace `DNS_IP` with the address of the DNS server that should answer for these domains, then include the file from the dnsmasq configuration.

```
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/sanctioned.dnsmasq.conf
```

```
sed 's/DNS_IP/10.0.0.1/' sanctioned.dnsmasq.conf > /etc/dnsmasq.d/sanctioned.conf
```

dnsmasq `server=/domain/` always applies to the domain and its subdomains. Full entries are written the same way, so for those the rule also covers subdomains.

### AdGuard Home

Each line is `[/example.com/]UPSTREAM`. Replace `UPSTREAM` with the upstream DNS server for these domains and add the lines to the upstream configuration.

```
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/sanctioned.adguard.txt
```

Like dnsmasq, this syntax applies to the domain and its subdomains, including for full entries.

### Shadowrocket

Import the list as a rule set, or add its lines to your configuration. Suffix entries are `DOMAIN-SUFFIX,example.com` and full entries are `DOMAIN,example.com`.

```
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/all.shadowrocket.list
```

## Contributing

Domains are added and removed by hand, through pull requests or the [domain report form](https://github.com/MatinGhanbari/restricted-domains/issues/new?template=report-domain.yml).

To add a domain:

1. Edit `domains.json` and add one record for the domain.
2. Run the formatter and the validator:

   ```
   python -m pip install -r requirements.txt
   python scripts/format.py
   python scripts/validate.py
   ```

3. Open a pull request and state why the domain belongs in the list, with a source.

To remove a domain that is no longer filtered or no longer blocks Iran, open a pull request that deletes its record and give the reason. The history stays in git.

CI checks every pull request against the schema, rejects duplicate domains and rejects redundant entries. An entry is redundant when a parent domain is already listed with suffix match in an overlapping category. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
