"""Sonda temporária: novo fluxo (DeepSeek principal, prompt rígido, 2ª opinião) em ofertas reais."""
import time
from datetime import datetime
import cacador as c

print("saldo do DeepSeek: US$", c.saldo_deepseek())
agora = datetime.now(c.BRT)
cands = [o for o in c.promobit({"paginas": 2}) if o.preco and (o.desconto or 0) >= 40][:8]
estado, posta, t_total = {}, 0, time.time()
for o in cands:
    c.contexto_promobit(o)
    o.motivos = [f"{o.desconto}% de desconto"]
    print(f"\n### {o.titulo[:75]} — {c.brl(o.preco)} ({o.desconto}% off, {o.loja}) | faixa {o.faixa_promobit}")
    t0 = time.time()
    try:
        a = c.analisa(o, estado, agora)
    except c.SemIA as e:
        print("   SEM IA:", e); continue
    vai = c.bom_para_postar(a)
    posta += vai
    print(f"   => {'VAI PRO GRUPO' if vai else 'não vai'}: {a['veredito']} {a['nota']}/10 ({a['_ia']}, {time.time()-t0:.0f}s, "
          f"{c.reais(a['_custo_total'])}) | {a.get('resumo','')[:230]}")
print(f"\n{posta}/{len(cands)} iriam para o grupo | {time.time()-t_total:.0f}s | IA hoje {estado.get('ia_dia')}")
print("saldo depois: US$", c.saldo_deepseek())
