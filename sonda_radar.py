"""Sonda temporária: mesma oferta com e sem a faixa de preço do Promobit, nas três IAs."""
import time
from datetime import datetime
import cacador as c

agora = datetime.now(c.BRT)
ofertas = [o for o in c.promobit({"paginas": 2}) if o.preco and (o.desconto or 0) >= 30]
alvos = []
for o in ofertas:
    c.contexto_promobit(o)
    if o.faixa_promobit:
        alvos.append(o)
    if len(alvos) == 3:
        break
estado = {}
for o in alvos:
    o.motivos = [f"{o.desconto}% de desconto"]
    print(f"\n### {o.titulo[:70]} — {c.brl(o.preco)} ({o.desconto}% off, {o.loja}) | faixa Promobit {o.faixa_promobit}")
    faixa = o.faixa_promobit
    for rotulo, f in (("SEM faixa", None), ("COM faixa", faixa)):
        o.faixa_promobit = f
        t0 = time.time()
        a = c.analisa(o, estado, agora, teste=True)  # teste: sem contraprova, para comparar só a 1ª análise
        linha = [f"Gemini {a['veredito']} {a['nota']} ({a['_uso']['buscas']} busca(s), {c.reais(a['_custo_total'])})"]
        for n, r in (a.get("_sombras") or {}).items():
            linha.append(f"{n} {r.get('veredito', r.get('erro'))} {r.get('nota', '')} "
                         f"({(r.get('_uso') or {}).get('buscas', '?')} busca(s), {c.reais(r.get('_custo_total', 0))})")
        print(f"  {rotulo} [{time.time()-t0:.0f}s]: " + " | ".join(linha))
        print(f"      normal: Gemini ~{c.brl(a.get('preco_normal'))} | " + " | ".join(
            f"{n} ~{c.brl(r.get('preco_normal'))}" for n, r in (a.get('_sombras') or {}).items()))
