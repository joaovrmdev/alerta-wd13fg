"""Sonda temporária: DeepSeek pensando em 6 ofertas reais, para ver quantas vêm sem JSON e se repetir resolve."""
from datetime import datetime
import cacador as c
agora = datetime.now(c.BRT)
alvos = [o for o in c.promobit({"paginas": 2}) if o.preco and (o.desconto or 0) >= 40][:6]
ok = 0
for o in alvos:
    c.contexto_promobit(o)
    o.motivos = [f"{o.desconto}% de desconto"]
    try:
        r = c.deepseek(o, agora, "", {"modelo": "deepseek-flash", "pensar": True})
        ok += 1
        print(f"- ok: {r['veredito']} {r['nota']} | {o.titulo[:60]} | {c.reais(r['_custo'])}")
    except Exception as e:
        print(f"- ERRO: {str(e)[:220]} | {o.titulo[:60]}")
print(f"{ok}/{len(alvos)} com JSON")
