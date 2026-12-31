# restricted-domains

[English](README.md)

فهرستی مشارکتی از دامنه‌هایی که برای کاربران داخل ایران محدود شده‌اند. خروجی‌های این فهرست به‌صورت قانون routing برای کلاینت‌های proxy و سرویس‌های DNS ضدتحریم منتشر می‌شود.

دو دسته وجود دارد:

| دسته | معنی |
| --- | --- |
| `blocked` | از داخل ایران فیلتر شده است. |
| `sanctioned` | خود سایت کاربران ایران را مسدود کرده است. |
| `all` | هر دو دسته با هم. |

منبع اصلی داده فایل [`domains.json`](domains.json) است و CI همه‌ی فایل‌های خروجی را از روی آن می‌سازد.

## قالب داده

`domains.json` یک آرایه است و هر دامنه فقط یک رکورد دارد:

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

| فیلد | اجباری | توضیح |
| --- | --- | --- |
| `domain` | بله | نام دامنه‌ی معتبر با حروف کوچک، بدون scheme، مسیر یا پورت. نام‌های بین‌المللی به‌صورت punycode (`xn--`) نوشته می‌شوند. |
| `category` | بله | آرایه‌ای غیرخالی از `blocked` و/یا `sanctioned`. |
| `match` | خیر | مقدار `suffix` (پیش‌فرض) خود دامنه و همه‌ی زیردامنه‌هایش را می‌گیرد. مقدار `full` فقط خود همان دامنه را می‌گیرد. |
| `added` | بله | تاریخ اضافه‌شدن رکورد، به شکل `YYYY-MM-DD`. |
| `note` | خیر | یادداشت کوتاه یا لینک منبع. |

تطبیق با keyword یا regex پشتیبانی نمی‌شود. schema در [`schema/domains.schema.json`](schema/domains.schema.json) قرار دارد.

## دانلود

فایل‌های ساخته‌شده در دو جا منتشر می‌شوند:

- [branch به نام `release`](https://github.com/MatinGhanbari/restricted-domains/tree/release) که با هر تغییر `domains.json` به‌روز می‌شود. لینک‌های ثابت از همین branch هستند.
- [GitHub Releases](https://github.com/MatinGhanbari/restricted-domains/releases) با tag تاریخ، مثل `2026.12.31`. اگر در یک روز چند بار منتشر شود، شماره‌ای مثل `2026.12.31.2` اضافه می‌شود.

الگوی لینک ثابت، که در آن `<list>` یکی از `blocked`، `sanctioned` یا `all` است:

```
https://raw.githubusercontent.com/MatinGhanbari/restricted-domains/release/<file>
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/<file>
```

اگر یکی از این دو در دسترس نبود، دیگری را امتحان کنید.

## فایل‌های خروجی

برای هر فهرست `<list>` (یعنی `blocked`، `sanctioned` یا `all`):

| فایل | قالب |
| --- | --- |
| `<list>.txt` | متن ساده، هر خط یک دامنه، شامل همه‌ی رکوردها. نوع تطبیق در این فایل مشخص نیست. |
| `<list>-suffix.txt` | متن ساده، فقط رکوردهای suffix (دامنه و زیردامنه‌ها). |
| `<list>-full.txt` | متن ساده، فقط رکوردهای full (دامنه‌ی دقیق). |
| `geosite.dat` | فایل geosite برای v2ray/xray با فهرست‌های `IR-BLOCKED`، `IR-SANCTIONED` و `IR-RESTRICTED`. |
| `<list>.sing-box.json` | منبع rule-set برای sing-box (نسخه‌ی 2). |
| `<list>.srs` | rule-set کامپایل‌شده‌ی sing-box. |
| `<list>.clash.yaml` | rule-provider برای Clash/mihomo با `behavior: domain`. |
| `<list>.mrs` | rule-set باینری mihomo با `behavior: domain` و `format: mrs`. |
| `<list>.dnsmasq.conf` | خطوط `server=/domain/DNS_IP` برای dnsmasq. |
| `<list>.adguard.txt` | خطوط `[/domain/]UPSTREAM` برای AdGuard Home. |
| `<list>.shadowrocket.list` | قانون‌های Shadowrocket به شکل `DOMAIN-SUFFIX` و `DOMAIN`. |
| `source.sha256` | مقدار SHA-256 فایل `domains.json` که خروجی‌ها از آن ساخته شده‌اند. |

فایل‌های خالی، مثلاً فهرست full وقتی هیچ رکورد full وجود ندارد، روی branch به نام release و داخل فایل `restricted-domains.zip` در GitHub Releases قرار دارند. GitHub فایل خالی را به‌عنوان فایل جداگانهٔ Release نمی‌پذیرد.

در `geosite.dat` رکوردهای suffix با نوع root domain و رکوردهای full با نوع full ذخیره می‌شوند.

## نحوه‌ی استفاده

### متن ساده

اگر ابزار شما بین تطبیق suffix و تطبیق دقیق فرق می‌گذارد، از `<list>-suffix.txt` و `<list>-full.txt` استفاده کنید. فایل `<list>.txt` هر دو را دارد و نوعشان را مشخص نمی‌کند.

```
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/blocked-suffix.txt
```

### v2ray / xray

فایل `geosite.dat` را دانلود کنید و در پوشه‌ی asset مربوط به v2ray یا xray بگذارید. اگر جای فایل فعلی را بگیرد، فهرست‌های geosite دیگر در دسترس نخواهند بود. برای نگه‌داشتن آن‌ها، فایل را با نام دیگری ذخیره کنید و با `ext:restricted-domains.dat:ir-blocked` به آن ارجاع دهید.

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

نام فهرست‌ها به بزرگی و کوچکی حروف حساس نیست. `geosite:ir-restricted` هر دو دسته را انتخاب می‌کند.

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

هر خط به شکل `server=/example.com/DNS_IP` است. به‌جای `DNS_IP` آدرس سرور DNS را بگذارید که باید به این دامنه‌ها جواب دهد، بعد فایل را از تنظیمات dnsmasq فراخوانی کنید.

```
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/sanctioned.dnsmasq.conf
```

```
sed 's/DNS_IP/10.0.0.1/' sanctioned.dnsmasq.conf > /etc/dnsmasq.d/sanctioned.conf
```

در dnsmasq، دستور `server=/domain/` همیشه روی خود دامنه و زیردامنه‌هایش اعمال می‌شود. رکوردهای full هم به همین شکل نوشته می‌شوند، پس برای آن‌ها قانون زیردامنه‌ها را هم می‌گیرد.

### AdGuard Home

هر خط به شکل `[/example.com/]UPSTREAM` است. به‌جای `UPSTREAM` سرور DNS بالادستی این دامنه‌ها را بگذارید و خط‌ها را به تنظیمات upstream اضافه کنید.

```
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/sanctioned.adguard.txt
```

مثل dnsmasq، این قالب روی خود دامنه و زیردامنه‌هایش اعمال می‌شود و این شامل رکوردهای full هم هست.

### Shadowrocket

فهرست را به‌عنوان rule set وارد کنید یا خط‌هایش را به تنظیمات خود اضافه کنید. رکوردهای suffix به شکل `DOMAIN-SUFFIX,example.com` و رکوردهای full به شکل `DOMAIN,example.com` نوشته می‌شوند.

```
https://cdn.jsdelivr.net/gh/MatinGhanbari/restricted-domains@release/all.shadowrocket.list
```

## مشارکت

دامنه‌ها فقط دستی اضافه یا حذف می‌شوند، با pull request یا [فرم گزارش دامنه](https://github.com/MatinGhanbari/restricted-domains/issues/new?template=report-domain.yml).

برای اضافه‌کردن یک دامنه:

1. فایل `domains.json` را ویرایش کنید و برای دامنه یک رکورد اضافه کنید.
2. formatter و validator را اجرا کنید:

   ```
   python -m pip install -r requirements.txt
   python scripts/format.py
   python scripts/validate.py
   ```

3. یک pull request باز کنید و بنویسید چرا این دامنه باید در فهرست باشد، همراه با منبع.

برای حذف دامنه‌ای که دیگر فیلتر نیست یا دیگر ایران را مسدود نمی‌کند، یک pull request باز کنید که رکورد آن را حذف کند و دلیلش را بنویسید. تاریخچه در git باقی می‌ماند.

CI هر pull request را با schema بررسی می‌کند، دامنه‌ی تکراری را رد می‌کند و رکورد اضافی را هم رد می‌کند. رکوردی اضافی است که دامنه‌ی والدش از قبل با تطبیق suffix و در دسته‌ی مشترک در فهرست باشد. جزئیات در [CONTRIBUTING.md](CONTRIBUTING.md) آمده است.

## لایسنس

[MIT](LICENSE)
