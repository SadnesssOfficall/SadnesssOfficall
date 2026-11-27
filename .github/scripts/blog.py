"""Writes the latest Sorvia blog posts into README.md between the JOURNAL markers.

sorvia.net has no RSS feed, so posts come from the sitemap (Turkish /blog/<slug> URLs,
in sitemap order) and each page's <title>. On any network error the README is left as is.
"""
import html
import re
import sys
import urllib.request

SITEMAP = "https://sorvia.net/sitemap.xml"
LIMIT = 5
UA = {"User-Agent": "Mozilla/5.0 (profile-readme-updater)"}
START, END = "<!-- JOURNAL:START -->", "<!-- JOURNAL:END -->"


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "replace")


def main():
    try:
        xml = get(SITEMAP)
    except Exception as e:  # noqa: BLE001
        print("sitemap unavailable:", e)
        return 0
    seen, urls = set(), []
    for block in re.findall(r"<url>(.*?)</url>", xml, re.S):
        m = re.search(r"<loc>(https://sorvia\.net/blog/[^<]+)</loc>", block)
        if m and m.group(1) not in seen:
            seen.add(m.group(1))
            lm = re.search(r"<lastmod>([^<]+)</lastmod>", block)
            urls.append((m.group(1), lm.group(1)[:10] if lm else ""))
    rows = []
    for url, _ in urls[:40]:
        try:
            page = get(url)
        except Exception as e:  # noqa: BLE001
            print("skip", url, e)
            continue
        t = re.search(r"<title>(.*?)</title>", page, re.S)
        title = html.unescape(t.group(1)).split(" — ")[0].split(" | ")[0].strip() if t else url.rsplit("/", 1)[-1]
        d = re.search(r'"datePublished"\s*:\s*"([^"]+)"', page)
        stamp = d.group(1) if d else ""
        day = stamp[:10]
        rows.append(((stamp, url), f"- [{title}]({url})" + (f" <sub>· {day}</sub>" if day else "")))
    if not rows:
        print("no posts")
        return 0
    rows = [r for _, r in sorted(rows, key=lambda r: r[0], reverse=True)[:LIMIT]]
    body = "\n".join(rows) + "\n\n<sub>→ [All posts on sorvia.net/blog](https://sorvia.net/blog)</sub>"
    readme = open("README.md", encoding="utf-8").read()
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), f"{START}\n{body}\n{END}", readme, flags=re.S)
    if new != readme:
        open("README.md", "w", encoding="utf-8", newline="\n").write(new)
        print("README updated")
    else:
        print("no change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
