"""Armazenamento local em JSON e importação/exportação CSV.

O CSV usa ``;`` como separador e codificação UTF-8 com BOM na exportação,
para abrir direto no Excel em português e ser importado por sistemas
administrativos (inclusive ERPs como o SAP Business One, via importação
de arquivos delimitados).
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from .modelos import Aluno, Base, Frequencia, Mensalidade, Nota, Turma

SEPARADOR = ";"


def carregar(caminho: str | Path) -> Base:
    caminho = Path(caminho)
    if not caminho.exists():
        return Base()
    with caminho.open(encoding="utf-8") as f:
        return Base.from_dict(json.load(f))


def salvar(base: Base, caminho: str | Path) -> Path:
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", encoding="utf-8") as f:
        json.dump(base.to_dict(), f, ensure_ascii=False, indent=2)
    return caminho


def _escrever_csv(caminho: Path, cabecalho: list[str], linhas: list[list]) -> Path:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    # utf-8-sig: o Excel reconhece os acentos sem configuração manual.
    with caminho.open("w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.writer(f, delimiter=SEPARADOR)
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)
    return caminho


def exportar_csv(base: Base, pasta: str | Path) -> list[Path]:
    """Exporta cada tabela para um CSV separado. Retorna os caminhos."""
    pasta = Path(pasta)
    arquivos = [
        _escrever_csv(
            pasta / "turmas.csv",
            ["codigo", "nome", "curso", "turno", "coordenador"],
            [[t.codigo, t.nome, t.curso, t.turno, t.coordenador] for t in base.turmas],
        ),
        _escrever_csv(
            pasta / "alunos.csv",
            ["matricula", "nome", "turma", "email", "telefone", "ativo"],
            [
                [a.matricula, a.nome, a.turma, a.email, a.telefone, "sim" if a.ativo else "nao"]
                for a in base.alunos
            ],
        ),
        _escrever_csv(
            pasta / "notas.csv",
            ["matricula", "disciplina", "avaliacao", "valor"],
            [[n.matricula, n.disciplina, n.avaliacao, f"{n.valor:.2f}".replace(".", ",")] for n in base.notas],
        ),
        _escrever_csv(
            pasta / "frequencias.csv",
            ["matricula", "disciplina", "aulas_dadas", "faltas"],
            [[f.matricula, f.disciplina, f.aulas_dadas, f.faltas] for f in base.frequencias],
        ),
        _escrever_csv(
            pasta / "mensalidades.csv",
            ["matricula", "referencia", "valor", "vencimento", "paga", "data_pagamento"],
            [
                [
                    m.matricula,
                    m.referencia,
                    f"{m.valor:.2f}".replace(".", ","),
                    m.vencimento,
                    "sim" if m.paga else "nao",
                    m.data_pagamento,
                ]
                for m in base.mensalidades
            ],
        ),
    ]
    return arquivos


def _ler_csv(caminho: Path) -> list[dict]:
    if not caminho.exists():
        return []
    with caminho.open(encoding="utf-8-sig", newline="") as f:
        # Aceita ; (Excel PT) ou , (sistemas internacionais).
        amostra = f.read(2048)
        f.seek(0)
        separador = SEPARADOR if SEPARADOR in amostra.splitlines()[0] else ","
        return list(csv.DictReader(f, delimiter=separador))


def _numero(texto: str) -> float:
    return float(str(texto).strip().replace(".", "").replace(",", ".")
                 if "," in str(texto) else str(texto).strip())


def _sim(texto: str) -> bool:
    return str(texto).strip().lower() in {"sim", "s", "true", "1", "yes"}


def importar_csv(pasta: str | Path) -> Base:
    """Importa os CSVs exportados (ou vindos de planilha/ERP) para uma Base."""
    pasta = Path(pasta)
    base = Base()
    for linha in _ler_csv(pasta / "turmas.csv"):
        base.turmas.append(Turma(
            codigo=linha["codigo"].strip(), nome=linha["nome"].strip(),
            curso=linha.get("curso", "").strip(), turno=linha.get("turno", "").strip(),
            coordenador=linha.get("coordenador", "").strip(),
        ))
    for linha in _ler_csv(pasta / "alunos.csv"):
        base.alunos.append(Aluno(
            matricula=linha["matricula"].strip(), nome=linha["nome"].strip(),
            turma=linha["turma"].strip(), email=linha.get("email", "").strip(),
            telefone=linha.get("telefone", "").strip(),
            ativo=_sim(linha.get("ativo", "sim")),
        ))
    for linha in _ler_csv(pasta / "notas.csv"):
        base.notas.append(Nota(
            matricula=linha["matricula"].strip(),
            disciplina=linha["disciplina"].strip(),
            avaliacao=linha["avaliacao"].strip(),
            valor=_numero(linha["valor"]),
        ))
    for linha in _ler_csv(pasta / "frequencias.csv"):
        base.frequencias.append(Frequencia(
            matricula=linha["matricula"].strip(),
            disciplina=linha["disciplina"].strip(),
            aulas_dadas=int(linha["aulas_dadas"]), faltas=int(linha["faltas"]),
        ))
    for linha in _ler_csv(pasta / "mensalidades.csv"):
        base.mensalidades.append(Mensalidade(
            matricula=linha["matricula"].strip(),
            referencia=linha["referencia"].strip(),
            valor=_numero(linha["valor"]),
            vencimento=linha["vencimento"].strip(),
            paga=_sim(linha.get("paga", "nao")),
            data_pagamento=linha.get("data_pagamento", "").strip(),
        ))
    return base
