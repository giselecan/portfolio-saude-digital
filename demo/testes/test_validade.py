"""Cada classe cobre uma história de usuário."""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import validade as v

HOJE = date(2026, 12, 22)


def lote(codigo, unidade, validade, saldo):
    return {"lote": codigo, "unidade": unidade, "item": "Item", "validade": validade, "saldo": str(saldo)}


def consumo(unidade, diario):
    return {"unidade": unidade, "item": "Item", "consumo_diario": str(diario)}


class Historia1Risco(unittest.TestCase):
    def test_sobra_em_ate_90_dias_e_alto(self):
        r = v.classificar([lote("L1", "A", "2027-01-01", 100)], [consumo("A", 5)], HOJE)[0]
        self.assertEqual((r["risco"], r["sobra"]), ("alto", 50))

    def test_consumo_atende_primeiro_o_lote_que_vence_antes(self):
        dados = [lote("L2", "A", "2027-01-11", 100), lote("L1", "A", "2027-01-01", 50)]
        r = {x["lote"]: x for x in v.classificar(dados, [consumo("A", 5)], HOJE)}
        self.assertEqual((r["L1"]["sobra"], r["L2"]["sobra"]), (0, 50))

    def test_sem_consumo_nao_vira_risco_baixo(self):
        r = v.classificar([lote("L1", "A", "2027-01-01", 10)], [], HOJE)[0]
        self.assertEqual((r["risco"], r["sobra"]), ("sem consumo", None))


class Historia2Remanejamento(unittest.TestCase):
    def test_respeita_o_que_o_destino_consegue_usar(self):
        dados = [lote("L1", "A", "2027-01-01", 100), lote("L2", "B", "2027-12-01", 10)]
        consumos = [consumo("A", 0), consumo("B", 10)]
        s = v.sugerir_remanejamento(v.classificar(dados, consumos, HOJE), consumos)
        self.assertEqual([(x["lote"], x["destino"], x["quantidade"]) for x in s], [("L1", "B", 20)])

    def test_sem_destino_nao_inventa_sugestao(self):
        consumos = [consumo("A", 0)]
        r = v.classificar([lote("L1", "A", "2027-01-01", 100)], consumos, HOJE)
        self.assertEqual(v.sugerir_remanejamento(r, consumos), [])

    def test_vencido_nunca_e_remanejado(self):
        consumos = [consumo("A", 1), consumo("B", 50)]
        r = v.classificar([lote("L1", "A", "2026-12-21", 10)], consumos, HOJE)
        self.assertEqual((r[0]["risco"], v.sugerir_remanejamento(r, consumos)), ("vencido", []))


class Historia3BaseDoDia(unittest.TestCase):
    def test_base_antiga_cancela_e_diz_o_que_fazer(self):
        with self.assertRaisesRegex(ValueError, "21/12/2026.*Atualize a base"):
            v.conferir_data(date(2026, 12, 21), HOJE)

    def test_base_do_dia_segue(self):
        self.assertIsNone(v.conferir_data(HOJE, HOJE))


class Historia4Decisao(unittest.TestCase):
    def test_nova_decisao_preserva_a_anterior(self):
        um = v.registrar_decisao([], "L1", "remanejar", "Ana", "Sobra", HOJE)
        dois = v.registrar_decisao(um, "L1", "priorizar uso", "Bia", "Destino recusou", HOJE)
        self.assertEqual([d["decisao"] for d in dois], ["remanejar", "priorizar uso"])

    def test_exige_motivo(self):
        with self.assertRaises(ValueError):
            v.registrar_decisao([], "L1", "remanejar", "Ana", " ", HOJE)


class Historia5Indicador(unittest.TestCase):
    def test_percentual_conta_cada_lote_uma_vez(self):
        lotes = [{"lote": "L1", "risco": "alto"}, {"lote": "L2", "risco": "alto"}, {"lote": "L3", "risco": "baixo"}]
        self.assertEqual(v.percentual_tratado(lotes, [{"lote": "L1"}, {"lote": "L1"}, {"lote": "L3"}]), 50)

    def test_sem_risco_alto_nao_mostra_zero(self):
        self.assertIsNone(v.percentual_tratado([{"lote": "L1", "risco": "baixo"}], []))


if __name__ == "__main__":
    unittest.main()
