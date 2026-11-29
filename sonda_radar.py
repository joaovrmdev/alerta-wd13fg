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
    if o.get("store_name") in vistos or len(vistos) >= 7:
        continue
    vistos.add(o.get("store_name"))
    print("\n#", o.get("offer_id"), o.get("store_name"), o.get("store_domain"), "|", str(o.get("offer_title"))[:50])
    for l in segue(f"https://www.promobit.com.br/Redirect/to/{o.get('offer_id')}/"):
        print("      ", l)

print("\n=== Gatry")
sopa = c.BeautifulSoup(c.baixa("https://gatry.com/"), "html.parser")
for o in c.gatry_lista(sopa)[:2]:
    p = c.baixa(o.url)
    sp = c.BeautifulSoup(p, "html.parser")
    for a in sp.select("a[href]"):
        t = " ".join(a.get_text(" ").split())
        if re.search(r"(?i)ir para|pegar|comprar|loja|ver oferta|acessar", t) or re.search(r"(?i)redirect|/ir/|/go/|/out", a["href"]):
            print("   ", repr(t[:40]), a["href"][:160])
    for m in re.finditer(r'"(https?://[^"]*(?:amazon|magazineluiza|mercadolivre|kabum|americanas|shopee|aliexpress)[^"]*)"', p):
        print("    json:", m.group(1)[:160]); break
