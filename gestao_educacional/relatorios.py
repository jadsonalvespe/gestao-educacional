"""Relatórios para a coordenação, em português simples.

Regras de risco de evasão (ajustáveis):
- frequência abaixo de 75% em alguma disciplina → risco alto;
- média abaixo da nota de corte (padrão 6,0) → risco;
- mensalidade vencida e não paga → sinal financeiro de risco.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date

from .modelos import Base

NOTA_CORTE_PADRAO = 6.0
FREQUENCIA_MINIMA_PADRAO = 75.0


def _media(valores: list[float]) -> float | None:
    return sum(valores) / len(valores) if valores else None


def medias_por_disciplina(base: Base, matricula: str) -> dict[str, float]:
    notas: dict[str, list[float]] = defaultdict(list)
    for nota in base.notas:
        if nota.matricula == matricula:
            notas[nota.disciplina].append(nota.valor)
    return {disc: round(_media(vals), 2) for disc, vals in sorted(notas.items())}


def frequencias_do_aluno(base: Base, matricula: str) -> dict[str, float]:
    return {
        f.disciplina: round(f.percentual_presenca, 1)
        for f in base.frequencias
        if f.matricula == matricula
    }


def mensalidades_em_aberto(base: Base, hoje: date | None = None) -> list[dict]:
    """Mensalidades não pagas, com dias de atraso (negativo = ainda vai vencer)."""
    hoje = hoje or date.today()
    abertas = []
    for m in base.mensalidades:
        if m.paga:
            continue
        aluno = base.aluno(m.matricula)
        vencimento = date.fromisoformat(m.vencimento)
        abertas.append({
            "matricula": m.matricula,
            "aluno": aluno.nome if aluno else "(aluno não encontrado)",
            "turma": aluno.turma if aluno else "",
            "referencia": m.referencia,
            "valor": m.valor,
            "vencimento": m.vencimento,
            "dias_atraso": (hoje - vencimento).days,
        })
    return sorted(abertas, key=lambda item: -item["dias_atraso"])


def risco_de_evasao(
    base: Base,
    nota_corte: float = NOTA_CORTE_PADRAO,
    frequencia_minima: float = FREQUENCIA_MINIMA_PADRAO,
    hoje: date | None = None,
) -> list[dict]:
    """Alunos em risco, com os motivos explicados em português simples."""
    hoje = hoje or date.today()
    vencidas: dict[str, int] = defaultdict(int)
    for item in mensalidades_em_aberto(base, hoje):
        if item["dias_atraso"] > 0:
            vencidas[item["matricula"]] += 1

    relatorio = []
    for aluno in base.alunos:
        if not aluno.ativo:
            continue
        motivos: list[str] = []
        nivel = 0  # 1 = atenção, 2 = alto

        for disciplina, media in medias_por_disciplina(base, aluno.matricula).items():
            if media < nota_corte:
                motivos.append(
                    f"média {media:.1f} em {disciplina} (abaixo de {nota_corte:.1f})"
                )
                nivel = max(nivel, 1)

        for disciplina, presenca in frequencias_do_aluno(base, aluno.matricula).items():
            if presenca < frequencia_minima:
                motivos.append(
                    f"frequência de {presenca:.0f}% em {disciplina} "
                    f"(mínimo de {frequencia_minima:.0f}%)"
                )
                nivel = 2

        if vencidas[aluno.matricula]:
            qtd = vencidas[aluno.matricula]
            motivos.append(
                f"{qtd} mensalidade(s) vencida(s) e não paga(s)"
            )
            nivel = max(nivel, 1)

        if motivos:
            relatorio.append({
                "matricula": aluno.matricula,
                "aluno": aluno.nome,
                "turma": aluno.turma,
                "nivel": "alto" if nivel == 2 else "atenção",
                "motivos": motivos,
            })
    # Risco alto primeiro, depois por nome.
    return sorted(relatorio, key=lambda r: (r["nivel"] != "alto", r["aluno"]))


def boletim(base: Base, matricula: str) -> dict | None:
    aluno = base.aluno(matricula)
    if aluno is None:
        return None
    medias = medias_por_disciplina(base, matricula)
    frequencias = frequencias_do_aluno(base, matricula)
    disciplinas = sorted(set(medias) | set(frequencias))
    return {
        "matricula": aluno.matricula,
        "aluno": aluno.nome,
        "turma": aluno.turma,
        "disciplinas": [
            {
                "disciplina": d,
                "media": medias.get(d),
                "frequencia": frequencias.get(d),
            }
            for d in disciplinas
        ],
        "media_geral": round(_media(list(medias.values())), 2) if medias else None,
    }


def resumo_coordenacao(base: Base, hoje: date | None = None) -> dict:
    """Visão geral pedagógico-administrativa para a coordenação."""
    hoje = hoje or date.today()
    abertas = mensalidades_em_aberto(base, hoje)
    vencidas = [a for a in abertas if a["dias_atraso"] > 0]
    return {
        "turmas": len(base.turmas),
        "alunos_ativos": sum(1 for a in base.alunos if a.ativo),
        "alunos_em_risco": len(risco_de_evasao(base, hoje=hoje)),
        "mensalidades_em_aberto": len(abertas),
        "valor_em_aberto": round(sum(a["valor"] for a in abertas), 2),
        "mensalidades_vencidas": len(vencidas),
        "valor_vencido": round(sum(a["valor"] for a in vencidas), 2),
    }
