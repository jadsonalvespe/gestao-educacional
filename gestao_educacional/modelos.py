"""Modelos de dados: turmas, alunos, notas, frequência e mensalidades."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Turma:
    codigo: str
    nome: str
    curso: str = ""
    turno: str = ""
    coordenador: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Aluno:
    matricula: str
    nome: str
    turma: str
    email: str = ""
    telefone: str = ""
    ativo: bool = True

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Nota:
    matricula: str
    disciplina: str
    avaliacao: str
    valor: float  # 0 a 10

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Frequencia:
    matricula: str
    disciplina: str
    aulas_dadas: int
    faltas: int

    @property
    def percentual_presenca(self) -> float:
        if self.aulas_dadas <= 0:
            return 100.0
        return max(0.0, (self.aulas_dadas - self.faltas) / self.aulas_dadas * 100)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Mensalidade:
    matricula: str
    referencia: str  # ex.: "2026-12"
    valor: float
    vencimento: str  # ISO: AAAA-MM-DD
    paga: bool = False
    data_pagamento: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Base:
    """Base local completa da escola (serializável em JSON)."""

    turmas: list[Turma] = field(default_factory=list)
    alunos: list[Aluno] = field(default_factory=list)
    notas: list[Nota] = field(default_factory=list)
    frequencias: list[Frequencia] = field(default_factory=list)
    mensalidades: list[Mensalidade] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "turmas": [t.to_dict() for t in self.turmas],
            "alunos": [a.to_dict() for a in self.alunos],
            "notas": [n.to_dict() for n in self.notas],
            "frequencias": [f.to_dict() for f in self.frequencias],
            "mensalidades": [m.to_dict() for m in self.mensalidades],
        }

    @classmethod
    def from_dict(cls, dados: dict) -> "Base":
        return cls(
            turmas=[Turma(**t) for t in dados.get("turmas", [])],
            alunos=[Aluno(**a) for a in dados.get("alunos", [])],
            notas=[Nota(**n) for n in dados.get("notas", [])],
            frequencias=[Frequencia(**f) for f in dados.get("frequencias", [])],
            mensalidades=[Mensalidade(**m) for m in dados.get("mensalidades", [])],
        )

    # --- consultas simples -------------------------------------------------
    def turma(self, codigo: str) -> Turma | None:
        return next((t for t in self.turmas if t.codigo == codigo), None)

    def aluno(self, matricula: str) -> Aluno | None:
        return next((a for a in self.alunos if a.matricula == matricula), None)

    def alunos_da_turma(self, codigo: str) -> list[Aluno]:
        return [a for a in self.alunos if a.turma == codigo and a.ativo]
