# 🏫 Gestão Educacional

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Dependências](https://img.shields.io/badge/depend%C3%AAncias-nenhuma-brightgreen)
![Testes](https://img.shields.io/badge/testes-9%20passando-brightgreen)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)
![Offline](https://img.shields.io/badge/funciona-offline-orange)

**Coordenação escolar sem complicação: turmas, alunos, notas, frequência, risco de evasão e mensalidades — offline, em português simples e sem instalar nada além do Python.**

Feita para escolas e cursos técnicos onde a coordenação precisa enxergar, num olhar só, quem está faltando, quem está com nota baixa, quem está devendo — e agir antes que o aluno evada.

## O problema

Em muitas escolas e cursos técnicos, o pedagógico vive numa planilha, o financeiro em outra e a frequência num caderno. Quando a coordenação percebe que um aluno sumiu, já é tarde: ele evadiu. Sistemas completos (ERP educacional, SAP Business One etc.) resolvem, mas custam caro, exigem implantação e nem sempre falam a língua da coordenação.

A **Gestão Educacional** é o meio-termo aberto e gratuito: uma ferramenta simples que integra **pedagógico + administrativo + financeiro** num arquivo local, gera alertas de risco de evasão explicados em português e troca dados em CSV com planilhas e sistemas maiores.

## O que ela faz

- **Turmas e alunos** — cadastro simples, por turma, curso e turno.
- **Notas e frequência** — lançamento por disciplina, com média e percentual de presença calculados.
- **⚠️ Alerta de risco de evasão** — cruza nota baixa, frequência abaixo de 75% e mensalidade vencida, e explica o motivo de cada aluno, em português simples.
- **💰 Mensalidades em aberto** — quem deve, quanto e há quantos dias venceu.
- **📋 Boletim resumido** — média e frequência por disciplina, pronto para mostrar ao aluno ou responsável.
- **🏫 Resumo da coordenação** — visão geral pedagógico-administrativa em segundos.
- **CSV compatível** — exporta/importa planilhas (Excel em português) e arquivos delimitados para sistemas administrativos e ERPs como o SAP Business One.
- **100% offline e privado** — os dados ficam num arquivo JSON no seu computador. Nada vai para a nuvem.

## Instalação

Só precisa de Python 3.10 ou mais novo. Nenhuma dependência.

```bash
git clone https://github.com/jadsonalvespe/gestao-educacional.git
cd gestao-educacional
```

## Uso

Teste primeiro com os dados fictícios de exemplo:

```bash
python -m gestao_educacional --base examples/escola-exemplo.json resumo
python -m gestao_educacional --base examples/escola-exemplo.json risco
python -m gestao_educacional --base examples/escola-exemplo.json boletim 2026002
```

Saída real do relatório de risco:

```
⚠️  2 aluno(s) em risco de evasão:

🔴 João Exemplo (2026002) · turma ADM01 · risco alto
     ↳ média 4.5 em Gestão Financeira (abaixo de 6.0)
     ↳ frequência de 65% em Gestão Financeira (mínimo de 75%)
     ↳ 1 mensalidade(s) vencida(s) e não paga(s)
🟡 Ana Exemplo (2026003) · turma INF02 · risco atenção
     ↳ 1 mensalidade(s) vencida(s) e não paga(s)
```

Para a sua escola, comece uma base nova:

```bash
# Cadastros
python -m gestao_educacional turma add ADM01 "Administração 2026.1" --curso "Técnico em Administração" --turno noite
python -m gestao_educacional aluno add 2026001 "Maria Exemplo" ADM01

# Pedagógico
python -m gestao_educacional nota add 2026001 "Gestão Financeira" "Prova 1" 8.5
python -m gestao_educacional frequencia add 2026001 "Gestão Financeira" 40 2

# Financeiro
python -m gestao_educacional mensalidade add 2026001 2026-12 350.00 2026-12-10
python -m gestao_educacional mensalidade pagar 2026001 2026-12

# Relatórios
python -m gestao_educacional risco
python -m gestao_educacional mensalidades
python -m gestao_educacional boletim 2026001
python -m gestao_educacional resumo

# Planilhas e sistemas (CSV)
python -m gestao_educacional exportar planilhas/
python -m gestao_educacional importar planilhas/
```

A base padrão é `escola.json` na pasta atual; use `--base caminho.json` para outra escola ou período. Os critérios de risco são ajustáveis: `risco --nota-corte 7 --frequencia-minima 80`.

## Estrutura

```
gestao-educacional/
├── gestao_educacional/
│   ├── modelos.py         # turmas, alunos, notas, frequência, mensalidades
│   ├── armazenamento.py   # JSON local + CSV (Excel PT / ERP)
│   ├── relatorios.py      # risco de evasão, boletim, resumo da coordenação
│   └── cli.py             # interface de linha de comando
├── examples/
│   └── escola-exemplo.json  # dados fictícios, só para testar
└── tests/
    └── test_gestao_educacional.py
```

## Testes

```bash
python -m unittest discover -s tests -v
```

9 testes cobrindo risco de evasão, mensalidades, boletim, resumo, JSON, CSV (ida e volta) e o fluxo completo da CLI.

## Roadmap

- [ ] Importação de diário de classe e boletins em lote
- [ ] Alerta de risco por WhatsApp/e-mail para coordenação e responsáveis
- [ ] Relatório por turma e por disciplina (médias, evasão, inadimplência)
- [ ] Interface web simples para secretaria e coordenação
- [ ] Conectores de importação para ERPs educacionais e SAP Business One
- [ ] Histórico de intervenções da coordenação por aluno

## Como contribuir

Issues e pull requests são bem-vindos — especialmente de quem vive a coordenação escolar: professores, coordenadores, secretarias e gestores. Conte o problema real da sua escola que a ferramenta deveria resolver.

## Autor

**Jadson Alves** — administrador, com experiência em coordenação educacional e SAP Business One em escola técnica (notas e gestão financeira sob sua responsabilidade, integrando as áreas pedagógica e administrativa). Petrolina/PE.

## English summary

**Gestão Educacional** is a free, offline, zero-dependency Python tool for school and technical-course management in Brazil: classes, students, grades, attendance, dropout-risk alerts (low grades + low attendance + overdue tuition, explained in plain Portuguese), tuition tracking, report cards and a coordinator dashboard. Data lives in a local JSON file and exchanges via CSV with spreadsheets and ERPs such as SAP Business One.

## Licença

MIT — veja [LICENSE](LICENSE).
