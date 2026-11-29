"""Sonda temporária: quantos posts do Promobit têm página de produto e o que ela traz de histórico."""
import json, re
import cacador as c

def nd(url):
    t = c.baixa(url)
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', t, re.S)
    return (json.loads(m.group(1)).get("props") or {}).get("pageProps") or {} if m else {}

ofertas = [o for o in c.promobit({"paginas": 2}) if o.preco][:30]
com_alias = 0
for i, o in enumerate(ofertas):
    pp = nd(o.url)
    so = pp.get("serverOffer") or {}
    alias = so.get("aliasUrl")
    ref = so.get("referencePrices")
    if i == 0:
        print("chaves do post:", sorted(so.keys()))
        print("chaves de pageProps:", sorted(pp.keys()))
    print(f"- {o.loja} | {c.brl(o.preco)} | alias={alias!r} | ref no post={ref} | {o.titulo[:50]}")
    if alias:
        com_alias += 1
        if com_alias <= 3:
            ap = nd(f"https://www.promobit.com.br/oferta/{alias}/")
            aso = ap.get("serverOffer") or {}
            print("    página do produto: ref =", aso.get("referencePrices"), "| último post", aso.get("offerPrice"), aso.get("offerPublished"))
            extra = {k: (v if not isinstance(v, (list, dict)) else (f"lista[{len(v)}]" if isinstance(v, list) else sorted(v)[:8]))
                     for k, v in ap.items() if re.search(r"(?i)price|hist|offer|chart|graph", k)}
            print("    pageProps relevantes:", json.dumps(extra, ensure_ascii=False)[:600])
            for k, v in ap.items():
                if isinstance(v, list) and v and isinstance(v[0], dict) and any("rice" in kk for kk in v[0]):
                    print(f"    {k}[0]:", json.dumps(v[0], ensure_ascii=False)[:300])
print(f"\n{com_alias}/{len(ofertas)} posts com página de produto")
