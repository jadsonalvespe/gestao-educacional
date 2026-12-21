"""Testes da Gestão Educacional (unittest, biblioteca padrão)."""

import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gestao_educacional import armazenamento, relatorios
from gestao_educacional.cli import main
from gestao_educacional.modelos import Aluno, Base, Frequencia, Mensalidade, Nota, Turma

HOJE = date(2026, 12, 21)


def base_exemplo() -> Base:
    base = Base()
    base.turmas.append(Turma("ADM01", "Administração 2026.1",
                             "Técnico em Administração", "noite"))
    base.alunos.append(Aluno("2026001", "Maria Exemplo", "ADM01"))
    base.alunos.append(Aluno("2026002", "João Exemplo", "ADM01"))
    base.notas += [
        Nota("2026001", "Gestão Financeira", "Prova 1", 8.5),
        Nota("2026002", "Gestão Financeira", "Prova 1", 4.0),
    ]
    base.frequencias += [
        Frequencia("2026001", "Gestão Financeira", 40, 2),   # 95%
        Frequencia("2026002", "Gestão Financeira", 40, 14),  # 65%
    ]
    base.mensalidades += [
        Mensalidade("2026001", "2026-11", 350.0, "2026-11-10", paga=True),
        Mensalidade("2026002", "2026-11", 350.0, "2026-11-10"),
    ]
    return base


class TestRelatorios(unittest.TestCase):
    def test_risco_detecta_nota_frequencia_e_mensalidade(self):
        risco = relatorios.risco_de_evasao(base_exemplo(), hoje=HOJE)
        self.assertEqual(len(risco), 1)
        self.assertEqual(risco[0]["aluno"], "João Exemplo")
        self.assertEqual(risco[0]["nivel"], "alto")
        motivos = " ".join(risco[0]["motivos"])
        self.assertIn("média 4.0", motivos)
        self.assertIn("frequência de 65%", motivos)
        self.assertIn("mensalidade", motivos)

    def test_aluna_sem_problemas_nao_aparece_no_risco(self):
        risco = relatorios.risco_de_evasao(base_exemplo(), hoje=HOJE)
        self.assertNotIn("Maria Exemplo", [r["aluno"] for r in risco])

    def test_mensalidades_em_aberto_com_atraso(self):
        abertas = relatorios.mensalidades_em_aberto(base_exemplo(), hoje=HOJE)
        self.assertEqual(len(abertas), 1)
        self.assertEqual(abertas[0]["dias_atraso"], 41)
        self.assertEqual(abertas[0]["valor"], 350.0)

    def test_boletim(self):
        boletim = relatorios.boletim(base_exemplo(), "2026001")
        self.assertEqual(boletim["media_geral"], 8.5)
        self.assertEqual(boletim["disciplinas"][0]["frequencia"], 95.0)
        self.assertIsNone(relatorios.boletim(base_exemplo(), "9999999"))

    def test_resumo_coordenacao(self):
        resumo = relatorios.resumo_coordenacao(base_exemplo(), hoje=HOJE)
        self.assertEqual(resumo["turmas"], 1)
        self.assertEqual(resumo["alunos_ativos"], 2)
        self.assertEqual(resumo["alunos_em_risco"], 1)
        self.assertEqual(resumo["valor_vencido"], 350.0)


class TestArmazenamento(unittest.TestCase):
    def test_salvar_e_carregar_json(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "escola.json"
            armazenamento.salvar(base_exemplo(), caminho)
            carregada = armazenamento.carregar(caminho)
            self.assertEqual(len(carregada.alunos), 2)
            self.assertEqual(carregada.alunos[0].nome, "Maria Exemplo")

    def test_exportar_e_importar_csv(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivos = armazenamento.exportar_csv(base_exemplo(), pasta)
            self.assertEqual(len(arquivos), 5)
            importada = armazenamento.importar_csv(pasta)
            self.assertEqual(len(importada.turmas), 1)
            self.assertEqual(len(importada.alunos), 2)
            self.assertEqual(importada.notas[0].valor, 8.5)
            self.assertTrue(importada.mensalidades[0].paga)
            self.assertFalse(importada.mensalidades[1].paga)


class TestCli(unittest.TestCase):
    def test_fluxo_completo(self):
        with tempfile.TemporaryDirectory() as pasta:
            base = str(Path(pasta) / "escola.json")
            self.assertEqual(main(["--base", base, "turma", "add", "ADM01",
                                   "Administração 2026.1"]), 0)
            self.assertEqual(main(["--base", base, "aluno", "add", "2026001",
                                   "Maria Exemplo", "ADM01"]), 0)
            self.assertEqual(main(["--base", base, "nota", "add", "2026001",
                                   "Gestão Financeira", "Prova 1", "8.5"]), 0)
            self.assertEqual(main(["--base", base, "frequencia", "add", "2026001",
                                   "Gestão Financeira", "40", "2"]), 0)
            self.assertEqual(main(["--base", base, "mensalidade", "add", "2026001",
                                   "2026-12", "350.00", "2026-12-10"]), 0)
            self.assertEqual(main(["--base", base, "mensalidade", "pagar",
                                   "2026001", "2026-12"]), 0)
            self.assertEqual(main(["--base", base, "boletim", "2026001"]), 0)
            self.assertEqual(main(["--base", base, "risco"]), 0)
            self.assertEqual(main(["--base", base, "resumo"]), 0)

    def test_erros(self):
        with tempfile.TemporaryDirectory() as pasta:
            base = str(Path(pasta) / "escola.json")
            # Aluno em turma inexistente
            self.assertEqual(main(["--base", base, "aluno", "add", "1",
                                   "Aluno", "XXX"]), 1)
            # Nota para aluno inexistente
            self.assertEqual(main(["--base", base, "nota", "add", "1",
                                   "Disciplina", "Prova", "7"]), 1)


if __name__ == "__main__":
    unittest.main()
