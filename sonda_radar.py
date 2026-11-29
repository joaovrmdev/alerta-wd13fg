"""Sonda temporária: link real das ofertas do Promobit e, se houver chave, a comparação Gemini x DeepSeek."""
import os, time
from datetime import datetime
import cacador as c

ofertas = c.promobit({"paginas": 2})
print(f"{len(ofertas)} ofertas do Promobit")
lojas = set()
for o in ofertas:
    if o.loja in lojas or len(lojas) >= 12:
        continue
    lojas.add(o.loja)
    t0 = time.time()
    try:
        link = c.link_da_loja(o)
    except Exception as e:
        link = f"ERRO {e}"
    print(f"- {o.loja}: {link or '(sem link direto)'} | cupom={o.cupom!r} | {time.time()-t0:.1f}s")

print("\nDEEPSEEK_API_KEY presente:", bool(os.getenv("DEEPSEEK_API_KEY")), "| GEMINI:", bool(os.getenv("GEMINI_API_KEY")))
if os.getenv("DEEPSEEK_API_KEY"):
    agora = datetime.now(c.BRT)
    alvos = sorted((o for o in ofertas if o.preco and o.desconto), key=lambda o: -(o.desconto or 0))[:2]
    estado = {}
    for o in alvos:
        o.motivos = [f"{o.desconto}% de desconto"]
        print(f"\n### {o.titulo[:80]} — {c.brl(o.preco)} ({o.desconto}% off, {o.loja})")
        t0 = time.time()
        a = c.analisa(o, estado, agora)
        print(f"   tempo total {time.time()-t0:.0f}s | Gemini {a['veredito']} {a['nota']} custo {c.reais(a['_custo_total'])}")
        for n, r in (a.get("_sombras") or {}).items():
            print(f"   {n}: {r.get('veredito', r.get('erro'))} {r.get('nota', '')} custo {c.reais(r.get('_custo_total', 0))} | {str(r.get('resumo',''))[:140]}")
    print()
    print(c.re.sub(r"<[^>]+>", "", c.relatorio_comparacao(estado.get("comparacao", []), "teste")))
