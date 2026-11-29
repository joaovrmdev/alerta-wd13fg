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
ofs = d.get("offers") or []
print("campos da API:", sorted(ofs[0].keys()))
for o in ofs[:4]:
    links = {k: v for k, v in o.items() if re.search(r"(?i)link|url|redirect|href", k)}
    print("\n#", o.get("offer_id"), o.get("store_name"), "|", str(o.get("offer_title"))[:60])
    print("   ", json.dumps(links, ensure_ascii=False)[:600])
    pagina = c.baixa(f"https://www.promobit.com.br/oferta/{o.get('offer_slug')}/")
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', pagina, re.S)
    so = (json.loads(m.group(1))["props"]["pageProps"].get("serverOffer") or {}) if m else {}
    print("    página:", json.dumps({k: v for k, v in so.items() if re.search(r"(?i)link|url|redirect", k)}, ensure_ascii=False)[:600])
    hrefs = sorted(set(re.findall(r'href="([^"]*(?:redirect|/r/|go/|out)[^"]*)"', pagina, re.I)))[:5]
    print("    hrefs de saída:", hrefs)
    alvo = next((v for k, v in {**o, **so}.items() if isinstance(v, str) and re.search(r"(?i)link|redirect", k) and v.startswith("http")), None)
    if alvo:
        for l in segue(alvo):
            print("      ", l)

print("\n=== Gatry")
sopa = c.BeautifulSoup(c.baixa("https://gatry.com/"), "html.parser")
g = c.gatry_lista(sopa)[:2]
for o in g:
    p = c.baixa(o.url)
    hrefs = sorted(set(h for h in re.findall(r'href="([^"]+)"', p) if not re.search(r"gatry\.com|^/|^#|facebook|twitter|whatsapp|t\.me|instagram", h)))[:6]
    saida = sorted(set(re.findall(r'href="(/[^"]*(?:ir|redirect|out|go)[^"]*)"', p)))[:4]
    print(o.titulo[:60], "| externos:", hrefs, "| saída:", saida)
    for h in (saida[:1] or hrefs[:1]):
        for l in segue(c.urljoin("https://gatry.com", h)):
            print("      ", l)

print("\n=== Telegram @pelandobr")
for o in c.telegram({"canais": ["pelandobr"]})[:3]:
    links = re.findall(r"https?://\S+", o.texto.split("Links:")[-1]) if "Links:" in o.texto else []
    print(o.titulo[:60], "| links:", links[:3])
    for h in links[:1]:
        for l in segue(h):
            print("      ", l)
