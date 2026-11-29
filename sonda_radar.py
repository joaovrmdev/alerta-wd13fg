"""Sonda temporária: de onde tirar o link real da loja (Promobit, Gatry, canal do Pelando)."""
import json, re
import cacador as c

def segue(url, n=8):
    """Segue os redirecionamentos um a um (sem executar JavaScript) e mostra a cadeia."""
    cadeia = []
    for _ in range(n):
        r = c.navegador.get(url, allow_redirects=False, timeout=30, **c.IMITAR,
                            headers={"Accept": "text/html,*/*", "Accept-Language": "pt-BR"})
        loc = r.headers.get("location")
        cadeia.append(f"{r.status_code} {url[:140]}")
        if not loc:
            corpo = r.text[:3000]
            m = re.search(r'(?:window\.location(?:\.href)?\s*=\s*|http-equiv="refresh"[^>]*url=)["\']?([^"\'>\s]+)', corpo, re.I)
            if m:
                cadeia.append(f"   (redireciona por JS/meta para {m.group(1)[:140]})")
            break
        url = c.urljoin(url, loc)
    return cadeia

d = c.baixa("https://api.promobit.com.br/offers", json_=True,
            headers={"Origin": "https://www.promobit.com.br", "Referer": "https://www.promobit.com.br/"})
ofs = [o for o in (d.get("offers") or []) if o.get("store_param") != "promobit"]
vistos = set()
for o in ofs:
    if o.get("store_name") in vistos or len(vistos) >= 4:
        continue
    vistos.add(o.get("store_name"))
    dom = o.get("store_domain") or ""
    print("\n#", o.get("offer_id"), o.get("store_name"), dom, "|", str(o.get("offer_title"))[:50])
    r = c.navegador.get(f"https://www.promobit.com.br/Redirect/to/{o.get('offer_id')}/", timeout=30, **c.IMITAR)
    t = r.text
    print("    tamanho", len(t), "| title:", (re.search(r"<title>(.*?)</title>", t, re.S) or [None, ""])[1][:80])
    urls = sorted(set(u for u in re.findall(r'https?:(?:\\\\)?/(?:\\\\)?/[^"\'<>\s]+', t) if dom.split(".")[0] in u or "redir" in u.lower() or "go" in u.lower()))
    print("    urls:", [u[:200] for u in urls[:6]])
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', t, re.S)
    if m:
        pp = json.loads(m.group(1)).get("props", {}).get("pageProps", {})
        print("    pageProps:", json.dumps(pp, ensure_ascii=False)[:700])
    else:
        i = t.find(dom.split(".")[0]) if dom else -1
        print("    trecho:", t[max(0, i - 300): i + 300].replace("\n", " ") if i >= 0 else t[:600].replace("\n", " "))

print("\n=== Gatry")
sopa = c.BeautifulSoup(c.baixa("https://gatry.com/"), "html.parser")
for o in c.gatry_lista(sopa)[:2]:
    p = c.baixa(o.url)
    print(o.url, len(p))
    for m in re.finditer(r'(?i)(href|data-[a-z-]+|"url"|"link")\s*[=:]\s*"([^"]{8,220})"', p):
        v = m.group(2)
        if not re.search(r"(?i)\.(css|js|png|svg|jpg|webp|ico)|fonts|gatry\.com/(?!.*(?:ir|go|out|redirect))|^/(?!.*(?:ir|go|out|redirect))|^#", v):
            print("    ", m.group(1), v[:200])
