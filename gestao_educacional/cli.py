"""Interface de linha de comando da Gestão Educacional.

Exemplos:
    python -m gestao_educacional --base escola.json turma add ADM01 "Administração 2026.1" --curso "Técnico em Administração" --turno noite
    python -m gestao_educacional --base escola.json aluno add 2026001 "Maria Exemplo" ADM01
    python -m gestao_educacional --base escola.json nota add 2026001 "Gestão Financeira" "Prova 1" 7.5
    python -m gestao_educacional --base escola.json frequencia add 2026001 "Gestão Financeira" 40 3
    python -m gestao_educacional --base escola.json mensalidade add 2026001 2026-12 350.00 2026-12-10
    python -m gestao_educacional --base escola.json risco
    python -m gestao_educacional --base escola.json mensalidades
    python -m gestao_educacional --base escola.json boletim 2026001
    python -m gestao_educacional --base escola.json resumo
    python -m gestao_educacional --base escola.json exportar planilhas/
    python -m gestao_educacional --base escola.json importar planilhas/
"""

from __future__ import annotations

import argparse
import sys
from datetime import date

from . import armazenamento, relatorios
from .modelos import Aluno, Frequencia, Mensalidade, Nota, Turma


def _reais(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _erro(mensagem: str) -> int:
    print(f"Erro: {mensagem}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="gestao-educacional",
        description="Gestão e coordenação educacional simples, offline e em português.",
    )
    parser.add_argument("--base", default="escola.json",
                        help="arquivo JSON da base local (padrão: escola.json)")
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("turma", help="gerenciar turmas")
    psub = p.add_subparsers(dest="acao", required=True)
    pa = psub.add_parser("add", help="cadastrar turma")
    pa.add_argument("codigo"); pa.add_argument("nome")
    pa.add_argument("--curso", default=""); pa.add_argument("--turno", default="")
    pa.add_argument("--coordenador", default="")
    psub.add_parser("listar", help="listar turmas")

    p = sub.add_parser("aluno", help="gerenciar alunos")
    psub = p.add_subparsers(dest="acao", required=True)
    pa = psub.add_parser("add", help="cadastrar aluno")
    pa.add_argument("matricula"); pa.add_argument("nome"); pa.add_argument("turma")
    pa.add_argument("--email", default=""); pa.add_argument("--telefone", default="")
    pa = psub.add_parser("listar", help="listar alunos")
    pa.add_argument("--turma", default="")

    p = sub.add_parser("nota", help="lançar nota (0 a 10)")
    psub = p.add_subparsers(dest="acao", required=True)
    pa = psub.add_parser("add")
    pa.add_argument("matricula"); pa.add_argument("disciplina")
    pa.add_argument("avaliacao"); pa.add_argument("valor", type=float)

    p = sub.add_parser("frequencia", help="lançar frequência")
    psub = p.add_subparsers(dest="acao", required=True)
    pa = psub.add_parser("add")
    pa.add_argument("matricula"); pa.add_argument("disciplina")
    pa.add_argument("aulas_dadas", type=int); pa.add_argument("faltas", type=int)

    p = sub.add_parser("mensalidade", help="gerenciar mensalidades")
    psub = p.add_subparsers(dest="acao", required=True)
    pa = psub.add_parser("add", help="lançar mensalidade")
    pa.add_argument("matricula"); pa.add_argument("referencia", help="ex.: 2026-12")
    pa.add_argument("valor", type=float); pa.add_argument("vencimento", help="AAAA-MM-DD")
    pa = psub.add_parser("pagar", help="marcar mensalidade como paga")
    pa.add_argument("matricula"); pa.add_argument("referencia")
    pa.add_argument("--data", default=date.today().isoformat())

    p = sub.add_parser("risco", help="relatório de risco de evasão")
    p.add_argument("--nota-corte", type=float, default=relatorios.NOTA_CORTE_PADRAO)
    p.add_argument("--frequencia-minima", type=float,
                   default=relatorios.FREQUENCIA_MINIMA_PADRAO)

    sub.add_parser("mensalidades", help="mensalidades em aberto")
    p = sub.add_parser("boletim", help="boletim resumido do aluno")
    p.add_argument("matricula")
    sub.add_parser("resumo", help="resumo para a coordenação")
    p = sub.add_parser("exportar", help="exportar CSVs (planilha/ERP)")
    p.add_argument("pasta")
    p = sub.add_parser("importar", help="importar CSVs de uma pasta")
    p.add_argument("pasta")

    args = parser.parse_args(argv)
    base = armazenamento.carregar(args.base)

    def salvar_e_confirmar(mensagem: str) -> int:
        armazenamento.salvar(base, args.base)
        print(mensagem)
        return 0

    if args.comando == "turma":
        if args.acao == "add":
            if base.turma(args.codigo):
                return _erro(f"já existe turma com código {args.codigo}")
            base.turmas.append(Turma(args.codigo, args.nome, args.curso,
                                     args.turno, args.coordenador))
            return salvar_e_confirmar(f"Turma {args.codigo} — {args.nome} cadastrada.")
        for turma in base.turmas:
            qtd = len(base.alunos_da_turma(turma.codigo))
            print(f"{turma.codigo} — {turma.nome} ({turma.curso}, {turma.turno}) "
                  f"· {qtd} aluno(s) ativo(s)")
        return 0

    if args.comando == "aluno":
        if args.acao == "add":
            if base.aluno(args.matricula):
                return _erro(f"já existe aluno com matrícula {args.matricula}")
            if not base.turma(args.turma):
                return _erro(f"turma {args.turma} não encontrada; cadastre a turma antes")
            base.alunos.append(Aluno(args.matricula, args.nome, args.turma,
                                     args.email, args.telefone))
            return salvar_e_confirmar(f"Aluno {args.nome} ({args.matricula}) cadastrado "
                                      f"na turma {args.turma}.")
        for aluno in base.alunos:
            if args.turma and aluno.turma != args.turma:
                continue
            situacao = "ativo" if aluno.ativo else "inativo"
            print(f"{aluno.matricula} — {aluno.nome} · turma {aluno.turma} · {situacao}")
        return 0

    if args.comando in {"nota", "frequencia", "mensalidade"}:
        if not base.aluno(args.matricula):
            return _erro(f"aluno {args.matricula} não encontrado")
        if args.comando == "nota":
            if not 0 <= args.valor <= 10:
                return _erro("nota deve estar entre 0 e 10")
            base.notas.append(Nota(args.matricula, args.disciplina,
                                   args.avaliacao, args.valor))
            return salvar_e_confirmar(
                f"Nota {args.valor:.1f} lançada para {args.matricula} "
                f"em {args.disciplina} ({args.avaliacao}).")
        if args.comando == "frequencia":
            if args.faltas < 0 or args.faltas > args.aulas_dadas:
                return _erro("faltas devem estar entre 0 e o total de aulas dadas")
            base.frequencias = [
                f for f in base.frequencias
                if not (f.matricula == args.matricula and f.disciplina == args.disciplina)
            ]
            base.frequencias.append(Frequencia(args.matricula, args.disciplina,
                                               args.aulas_dadas, args.faltas))
            presenca = (args.aulas_dadas - args.faltas) / args.aulas_dadas * 100 \
                if args.aulas_dadas else 100.0
            return salvar_e_confirmar(
                f"Frequência de {args.matricula} em {args.disciplina}: "
                f"{presenca:.0f}% de presença ({args.faltas} falta(s) em "
                f"{args.aulas_dadas} aulas).")
        # mensalidade
        if args.acao == "add":
            try:
                date.fromisoformat(args.vencimento)
            except ValueError:
                return _erro("vencimento deve ser uma data AAAA-MM-DD válida")
            base.mensalidades.append(Mensalidade(args.matricula, args.referencia,
                                                 args.valor, args.vencimento))
            return salvar_e_confirmar(
                f"Mensalidade {args.referencia} de {_reais(args.valor)} lançada "
                f"para {args.matricula}, vencimento {args.vencimento}.")
        for m in base.mensalidades:
            if m.matricula == args.matricula and m.referencia == args.referencia and not m.paga:
                m.paga = True
                m.data_pagamento = args.data
                return salvar_e_confirmar(
                    f"Mensalidade {args.referencia} de {args.matricula} marcada "
                    f"como paga em {args.data}.")
        return _erro("mensalidade em aberto não encontrada para essa referência")

    if args.comando == "risco":
        relatorio = relatorios.risco_de_evasao(
            base, nota_corte=args.nota_corte,
            frequencia_minima=args.frequencia_minima)
        if not relatorio:
            print("Nenhum aluno em risco de evasão pelos critérios atuais. 🎉")
            return 0
        print(f"⚠️  {len(relatorio)} aluno(s) em risco de evasão:\n")
        for item in relatorio:
            icone = "🔴" if item["nivel"] == "alto" else "🟡"
            print(f"{icone} {item['aluno']} ({item['matricula']}) · turma {item['turma']} "
                  f"· risco {item['nivel']}")
            for motivo in item["motivos"]:
                print(f"     ↳ {motivo}")
        return 0

    if args.comando == "mensalidades":
        abertas = relatorios.mensalidades_em_aberto(base)
        if not abertas:
            print("Nenhuma mensalidade em aberto. 🎉")
            return 0
        total = sum(a["valor"] for a in abertas)
        print(f"💰 {len(abertas)} mensalidade(s) em aberto · total {_reais(total)}\n")
        for a in abertas:
            if a["dias_atraso"] > 0:
                situacao = f"vencida há {a['dias_atraso']} dia(s)"
            elif a["dias_atraso"] == 0:
                situacao = "vence hoje"
            else:
                situacao = f"vence em {-a['dias_atraso']} dia(s)"
            print(f"• {a['aluno']} ({a['matricula']}) · turma {a['turma']} · "
                  f"{a['referencia']} · {_reais(a['valor'])} · {situacao}")
        return 0

    if args.comando == "boletim":
        boletim = relatorios.boletim(base, args.matricula)
        if boletim is None:
            return _erro(f"aluno {args.matricula} não encontrado")
        print(f"📋 Boletim de {boletim['aluno']} ({boletim['matricula']}) "
              f"· turma {boletim['turma']}\n")
        for d in boletim["disciplinas"]:
            media = f"{d['media']:.1f}" if d["media"] is not None else "—"
            freq = f"{d['frequencia']:.0f}%" if d["frequencia"] is not None else "—"
            print(f"• {d['disciplina']}: média {media} · frequência {freq}")
        if boletim["media_geral"] is not None:
            print(f"\nMédia geral: {boletim['media_geral']:.1f}")
        return 0

    if args.comando == "resumo":
        r = relatorios.resumo_coordenacao(base)
        print("🏫 Resumo para a coordenação\n")
        print(f"• Turmas: {r['turmas']}")
        print(f"• Alunos ativos: {r['alunos_ativos']}")
        print(f"• Alunos em risco de evasão: {r['alunos_em_risco']}")
        print(f"• Mensalidades em aberto: {r['mensalidades_em_aberto']} "
              f"({_reais(r['valor_em_aberto'])})")
        print(f"• Mensalidades vencidas: {r['mensalidades_vencidas']} "
              f"({_reais(r['valor_vencido'])})")
        return 0

    if args.comando == "exportar":
        arquivos = armazenamento.exportar_csv(base, args.pasta)
        for arquivo in arquivos:
            print(f"Exportado: {arquivo}")
        return 0

    if args.comando == "importar":
        base = armazenamento.importar_csv(args.pasta)
        armazenamento.salvar(base, args.base)
        print(f"Importado de {args.pasta}: {len(base.turmas)} turma(s), "
              f"{len(base.alunos)} aluno(s), {len(base.notas)} nota(s), "
              f"{len(base.frequencias)} frequência(s), "
              f"{len(base.mensalidades)} mensalidade(s).")
        return 0

    return _erro("comando desconhecido")


if __name__ == "__main__":
    raise SystemExit(main())
