"""Demonstração de controle de validade. Cenário fictício e dados sintéticos.

Uso: python validade.py            (gera painel.html)
Só usa a biblioteca padrão do Python.
"""
import csv
import html
from collections import defaultdict
from datetime import date
from pathlib import Path

PASTA = Path(__file__).parent
PRAZO_ALTO = 90      # dias: sobra prevista dentro deste prazo é risco alto
MARGEM_DESTINO = 7   # dias de folga para o destino usar o lote antes de vencer
DECISOES = {"remanejar", "priorizar uso", "manter e acompanhar"}
ORDEM = {"vencido": 0, "alto": 1, "médio": 2, "sem consumo": 3, "baixo": 4}


def ler(nome):
    with open(PASTA / "dados" / nome, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def conferir_data(data_base, hoje):
    """História 3: base que não é do dia não gera análise."""
    if data_base != hoje:
        raise ValueError(
            f"Análise cancelada: a base é de {data_base:%d/%m/%Y} e hoje é {hoje:%d/%m/%Y}. "
            "Atualize a base e tente de novo."
        )


def classificar(lotes, consumos, hoje):
    """História 1: calcula a sobra de cada lote pela ordem de vencimento (FEFO)."""
    consumo = {(c["unidade"], c["item"]): float(c["consumo_diario"]) for c in consumos}
    grupos = defaultdict(list)
    for lote in lotes:
        dias = (date.fromisoformat(lote["validade"]) - hoje).days
        grupos[lote["unidade"], lote["item"]].append({**lote, "saldo": int(lote["saldo"]), "dias": dias})

    resultado = []
    for chave, itens in grupos.items():
        diario = consumo.get(chave)
        ja_usado = 0
        for lote in sorted(itens, key=lambda x: x["dias"]):
            if lote["dias"] < 0:
                lote.update(risco="vencido", sobra=lote["saldo"])
            elif diario is None:
                lote.update(risco="sem consumo", sobra=None)
            else:
                # O consumo atende primeiro os lotes que vencem antes.
                disponivel = max(0, int(diario * lote["dias"]) - ja_usado)
                usado = min(lote["saldo"], disponivel)
                ja_usado += usado
                sobra = lote["saldo"] - usado
                risco = "baixo" if sobra == 0 else "alto" if lote["dias"] <= PRAZO_ALTO else "médio"
                lote.update(risco=risco, sobra=sobra)
            resultado.append(lote)
    return sorted(resultado, key=lambda x: (ORDEM[x["risco"]], x["dias"]))


def sugerir_remanejamento(classificados, consumos):
    """História 2: sugere só o que o destino consegue usar além do próprio estoque."""
    estoque = defaultdict(int)
    for lote in classificados:
        if lote["risco"] != "vencido":
            estoque[lote["unidade"], lote["item"]] += lote["saldo"]

    sugestoes = []
    for lote in classificados:
        if lote["risco"] not in ("alto", "médio"):
            continue
        falta = lote["sobra"]
        destinos = []
        for c in consumos:
            if c["item"] == lote["item"] and c["unidade"] != lote["unidade"]:
                dias_uteis = max(0, lote["dias"] - MARGEM_DESTINO)
                espaco = int(float(c["consumo_diario"]) * dias_uteis) - estoque[c["unidade"], c["item"]]
                destinos.append((espaco, c["unidade"]))
        for espaco, unidade in sorted(destinos, reverse=True):
            quantidade = min(falta, espaco)
            if quantidade > 0:
                sugestoes.append({"lote": lote["lote"], "item": lote["item"], "origem": lote["unidade"],
                                  "destino": unidade, "quantidade": quantidade})
                estoque[unidade, lote["item"]] += quantidade
                falta -= quantidade
    return sugestoes


def registrar_decisao(historico, lote, decisao, responsavel, motivo, data):
    """História 4: acrescenta uma decisão completa e preserva as anteriores."""
    if decisao not in DECISOES:
        raise ValueError(f"Decisão inválida: {decisao}")
    if not responsavel.strip() or not motivo.strip():
        raise ValueError("Informe o responsável e o motivo.")
    nova = {"data": data.isoformat(), "lote": lote, "decisao": decisao,
            "responsavel": responsavel.strip(), "motivo": motivo.strip()}
    return [*historico, nova]


def percentual_tratado(classificados, decisoes):
    """História 5: lotes de risco alto com decisão. Sem lote alto, não há percentual."""
    altos = {lote["lote"] for lote in classificados if lote["risco"] == "alto"}
    if not altos:
        return None
    return round(100 * len(altos & {d["lote"] for d in decisoes}) / len(altos))


def montar_painel(classificados, sugestoes, decisoes, hoje):
    e = html.escape
    ultima = {d["lote"]: d for d in decisoes}
    destino = defaultdict(list)
    for s in sugestoes:
        destino[s["lote"]].append(f'{s["quantidade"]} para {s["destino"]}')

    linhas = []
    for x in classificados:
        classe = {"vencido": "vencido", "alto": "alto", "médio": "medio", "baixo": "baixo"}.get(x["risco"], "sem")
        if x["risco"] == "vencido":
            acao = "Separar e seguir a rotina de descarte"
        elif x["risco"] == "sem consumo":
            acao = "Conferir o cadastro de consumo"
        elif x["risco"] == "baixo":
            acao = "Usar na ordem de vencimento"
        else:
            enviado = sum(s["quantidade"] for s in sugestoes if s["lote"] == x["lote"])
            resto = x["sobra"] - enviado
            acao = "Enviar " + " e ".join(destino[x["lote"]]) if enviado else "Sem destino: decidir com a equipe"
            if enviado and resto:
                acao += f". Restam {resto} sem destino"
        decisao = ultima[x["lote"]]["decisao"].capitalize() if x["lote"] in ultima else (
            "Pendente" if x["risco"] == "alto" else "Não exigida")
        sobra = "Sem cálculo" if x["sobra"] is None else x["sobra"]
        linhas.append(
            f'<tr><td><span class="risco {classe}">{e(x["risco"].capitalize())}</span></td>'
            f'<td><strong>{e(x["item"])}</strong><small>{e(x["lote"])}, {e(x["unidade"])}</small></td>'
            f'<td class="n">{date.fromisoformat(x["validade"]):%d/%m/%Y}</td><td class="n">{x["saldo"]}</td>'
            f'<td class="n">{sobra}</td><td>{e(acao)}</td><td>{e(decisao)}</td></tr>')

    altos = [x for x in classificados if x["risco"] == "alto"]
    tratado = percentual_tratado(classificados, decisoes)
    texto_tratado = "Não se aplica" if tratado is None else f"{tratado}%"
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Controle de validade: demonstração</title><style>
:root{{--tinta:#17302f;--suave:#526866;--linha:#d5dfdd;--acao:#0b6b66}}
*{{box-sizing:border-box}}body{{margin:0;background:#f4f7f6;color:var(--tinta);font:16px/1.45 "Segoe UI",system-ui,sans-serif}}
main{{max-width:1160px;margin:auto;padding:32px 24px}}h1{{font-size:30px;line-height:1.2;margin:0 0 6px}}p{{margin:0;color:var(--suave)}}
dl{{display:flex;flex-wrap:wrap;gap:12px 48px;margin:26px 0;padding:18px 0;border-block:1px solid var(--linha)}}
dt{{color:var(--suave);font-size:14px}}dd{{margin:0;font-size:28px;font-weight:650;font-variant-numeric:tabular-nums}}
.tabela{{overflow-x:auto;background:#fff;border:1px solid var(--linha);border-radius:10px}}table{{border-collapse:collapse;width:100%;min-width:900px;font-size:15px}}
th,td{{text-align:left;padding:10px 14px;border-bottom:1px solid var(--linha);vertical-align:top}}tr:last-child td{{border-bottom:0}}
th{{font-size:13px;color:var(--suave);font-weight:600}}.n{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
small{{display:block;color:var(--suave);font-size:13px}}.risco{{display:inline-block;padding:2px 10px;border-radius:6px;font-size:13px;font-weight:650;white-space:nowrap}}
.vencido{{background:#4a1d1d;color:#fff}}.alto{{background:#fbdcd6;color:#7c2114}}.medio{{background:#fcebc5;color:#664300}}.baixo{{background:#d9efe6;color:#14523d}}.sem{{background:#e4e8ec;color:#37444f}}
footer{{margin-top:18px;font-size:14px;color:var(--suave)}}</style></head><body><main>
<h1>Quais lotes precisam de decisão hoje</h1><p>Cenário fictício e dados sintéticos. Base de {hoje:%d/%m/%Y}.</p>
<dl><div><dt>Lotes com risco alto</dt><dd>{len(altos)}</dd></div><div><dt>Unidades com sobra prevista (risco alto)</dt><dd>{sum(x["sobra"] for x in altos)}</dd></div>
<div><dt>Risco alto com decisão registrada</dt><dd>{texto_tratado}</dd></div></dl>
<div class="tabela"><table><thead><tr><th>Risco</th><th>Medicamento</th><th class="n">Validade</th><th class="n">Saldo</th><th class="n">Sobra prevista</th><th>Sugestão</th><th>Decisão</th></tr></thead>
<tbody>{"".join(linhas)}</tbody></table></div>
<footer>A sugestão apoia a decisão. Quem decide é a equipe de farmácia.</footer></main></body></html>"""


if __name__ == "__main__":
    # Data fixa para a demonstração dar sempre o mesmo resultado.
    hoje = date(2026, 12, 22)
    conferir_data(date(2026, 12, 22), hoje)
    consumos, decisoes = ler("consumo.csv"), ler("decisoes.csv")
    lotes = classificar(ler("lotes.csv"), consumos, hoje)
    sugestoes = sugerir_remanejamento(lotes, consumos)
    (PASTA / "painel.html").write_text(montar_painel(lotes, sugestoes, decisoes, hoje), encoding="utf-8")
    print(f"painel.html gerado: {len(lotes)} lotes, {len(sugestoes)} sugestões de remanejamento.")
