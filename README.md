# Demanda dos pré-requisitos na previsão de demanda de turmas (UFRN)

Código, dados e resultados do artigo *Demanda dos Pré-requisitos como Atributo na Previsão de Demanda de Turmas: um Estudo com Dados Abertos da UFRN*, escrito para a disciplina de Aprendizado de Máquina do PPGI/UTFPR.

**Autor:** Lúcio da Cruz de Moraes

## Pergunta

A oferta de turmas é planejada antes do fim das matrículas. O trabalho testa a hipótese de que usar a demanda dos componentes pré-requisito como atributo faz modelos de aprendizado de máquina superarem métodos estatísticos simples na previsão de matrículas por componente, e de que esse ganho reduz o erro de dimensionamento de capacidade.

## Resultado em resumo

Avaliação em 21.815 previsões de 3.308 componentes de graduação, com validação temporal de origem expansível (12 semestres entre 2014.1 e 2019.2 e 4 semestres entre 2024.1 e 2025.2).

| Método | Atributos | MAE | WAPE (%) | Rank médio |
|---|---|---|---|---|
| Naïve | — | 12,36 | 31,3 | 7,38 |
| Média móvel (3) | — | 11,00 | 27,8 | 6,54 |
| Regressão linear (Ridge) | histórico | 10,92 | 27,6 | 6,50 |
| Regressão linear (Ridge) | + pré-requisito | 10,91 | 27,6 | 6,37 |
| Random Forest | histórico | 10,00 | 25,3 | 5,85 |
| **Random Forest** | **+ pré-requisito** | **9,20** | **23,3** | **4,72** |
| Gradient boosting | + pré-requisito | 9,25 | 23,4 | 4,75 |

- Com o atributo, o MAE do Random Forest cai 8,0% em relação ao mesmo modelo sem ele, e 16,4% em relação à média móvel.
- A regressão linear praticamente não muda com o atributo.
- Sem o atributo, o Random Forest já supera a média móvel em 9,1%. O atributo amplia essa vantagem.
- Com o mesmo total de vagas declarado pela UFRN em cada semestre, o plano baseado no Random Forest com pré-requisitos deixa 10,7% menos vagas faltantes que o plano institucional. Em compensação, tem mais componentes com estouro de capacidade (18,8% contra 14,0%).

A tabela completa (11 configurações) está em `resultados/tabela_metodos.csv`.

![Erro por método e ganho do atributo de pré-requisito](resultados/fig_resultados.png)

## Estrutura

```
artigo/        figura de resultados em PDF (o texto do artigo não está no repositório)
codigo/        scripts do experimento
dados/
  demanda/     painel de matrículas por componente e semestre, 2007.1 a 2025.2 (40 CSVs)
  catalogo/    catálogos de componentes da UFRN (não versionados; ver abaixo)
resultados/    saídas do experimento (CSV, JSON e PNG)
interface/     tela para explorar os resultados, em Python (Streamlit)
interface-web/ a mesma tela em React, para abrir no navegador
atualizar.bat  refaz os números da tela em React, testa e envia ao GitHub (Windows)
testes/        conferem se a tela mostra os números de resultados/
```

| Script | O que faz | Saída |
|---|---|---|
| `codigo/caminhos.py` | caminhos relativos à raiz do repositório | — |
| `codigo/dados.py` | lê o painel, converte as expressões de pré-requisito em árvore e calcula o fluxo de elegíveis (OU = soma, E = mínimo) | — |
| `codigo/montar.py` | monta a base supervisionada (componente, semestre) com atributos de histórico e de pré-requisito | `base_supervisionada.csv` |
| `codigo/rodar.py` | validação temporal: naïve, naïve sazonal, média móvel, RL, RF e GB, cada modelo sem e com o atributo | `previsoes.csv` |
| `codigo/rodar_bruto.py` | ablação: Random Forest com alvo e defasagens brutos | `previsoes_bruto.csv` |
| `codigo/analise.py` | métricas, Friedman e Nemenyi, Wilcoxon com Holm, ganho por quintil e dimensionamento de capacidade | `tabela_metodos.csv`, `contrastes.csv`, `mecanismo.csv`, `capacidade.csv`, `capacidade_contrastes.csv`, `resumo.json`, `dados_completos.csv` |
| `codigo/figuras.py` | figura de resultados do artigo | `fig_resultados.png`, `artigo/fig_resultados.pdf` |
| `codigo/baixar_catalogo.py` | baixa os catálogos de componentes do portal da UFRN | `dados/catalogo/*.csv` |
| `codigo/executar.py` | roda todas as etapas em ordem | todas as acima |

## Como reproduzir

Requer Python 3.13 e `curl` (para o download dos catálogos).

```bash
python -m venv .venv
source .venv/bin/activate          # no Windows: .venv\Scripts\activate
pip install -r requirements.txt

python codigo/baixar_catalogo.py   # baixa ~48 MB para dados/catalogo/
python codigo/executar.py          # cerca de 6 a 8 minutos em 2 núcleos
```

As sementes são fixas (`random_state=42`). Com as versões de `requirements.txt`, as tabelas geradas coincidem com as de `resultados/`.

### Catálogos de componentes

Os três arquivos ficam fora do repositório por tamanho (45 MB só o presencial). O script `baixar_catalogo.py` tenta obtê-los pela API CKAN do portal (conjunto `componentes-curriculares`). Se o portal mudar o identificador ou o nome dos recursos, baixe-os manualmente em <https://dados.ufrn.br> e salve em `dados/catalogo/` com estes nomes:

- `componentes-curriculares-presenciais.csv`
- `componentes-curriculares-semi-presenciais.csv`
- `componentes-curriculares-ead.csv`

Deles o experimento usa apenas as colunas `id_componente`, `codigo`, `nome`, `unidade_responsavel` e `pre_requisito`.

## Interface

Abra no navegador: <https://luciocruzmoraes.github.io/previsao-demanda-prerequisitos/>

A tela tem duas versões, com os mesmos números: em React (`interface-web/`), publicada no endereço acima, e em Streamlit (`interface/`), para rodar no computador. Nenhuma precisa dos catálogos nem de refazer o experimento.

Em Streamlit:

```bash
pip install -r interface/requirements.txt
streamlit run interface/app.py
python -m pytest testes
```

Em React, com o Node.js 24:

```bash
cd interface-web
npm ci
npm run dev
```

As contas são feitas uma vez só, em `interface/calculos.py`. O `interface-web/preparar_dados.py` grava o resultado para a tela em React, e um teste falha se os dois ficarem diferentes. A cada envio ao GitHub, a tela publicada é refeita com os resultados atuais. No Windows, o `atualizar.bat` faz tudo: refaz os números, testa, compila, mostra o que vai ser enviado e só envia depois da confirmação.

As abas:

- **Visão geral:** erro dos 11 métodos, por período de teste.
- **Por disciplina:** matrículas reais e previstas em cada semestre, com busca por código ou nome.
- **Efeito do pré-requisito:** redução do erro conforme a mudança nos pré-requisitos.
- **Vagas:** simulação da divisão das vagas pela previsão, comparada com o plano da UFRN.

A tela mostra previsões já calculadas; não treina modelos nem prevê semestres futuros. Os testes comparam os números dela com os arquivos de `resultados/`. O arquivo `interface/nomes.csv` traz o nome das 3.308 disciplinas e foi gerado dos catálogos com `interface/gerar_nomes.py`.

## Sobre os dados

- **Fonte:** portal de dados abertos da UFRN (<https://dados.ufrn.br>), conjuntos de turmas, matrículas em componentes e componentes curriculares.
- **Painel:** cada arquivo `dados/demanda/demanda-<semestre>.csv` tem uma linha por componente ofertado, com `matriculas`, `turmas_ofertadas`, `solicitacoes`, `capacidade` (soma das vagas declaradas das turmas), nível de ensino e marcadores do semestre.
- **Semestres tratados como ausentes:** em 2008.1, 2020.2, 2020.5, 2021.1, 2021.2, 2022.1 e 2022.2 o painel tem matrícula zero em todos os componentes, por falha na junção entre turmas e matrículas durante a coleta. O semestre 2020.1 está truncado pela suspensão das aulas. Esses oito semestres são descartados em `codigo/dados.py` (constante `INVALIDOS`), e por isso não há semestres de teste entre 2020 e 2023.
- **Vagas não informadas:** em 145 das 21.815 previsões (2014.1 a 2015.2), o painel traz capacidade zero com alunos matriculados. Tratamos como dado ausente: elas contam no erro de previsão, mas ficam fora da simulação de vagas, que usa 21.670. Até 29/12/2026, esses casos contavam como falta de vaga da UFRN, e a redução publicada era de 13,3%.
- **Recorte:** apenas graduação. Um semestre sem oferta é tratado como dado ausente, e o zero fica reservado para turma ofertada sem matrículas.

## Escolhas do experimento

- **Alvo:** variação relativa `ln(1+y_t) − ln(1+y_última oferta)`. Prever zero equivale ao naïve, e um único modelo global pode ser treinado sobre componentes de escalas muito diferentes.
- **Validação:** origem expansível. Para cada semestre de teste, os modelos são treinados apenas com semestres anteriores e todos os métodos preveem os mesmos pontos, o que torna a comparação pareada.
- **Hiperparâmetros:** fixados antes do experimento e sem busca, para que a diferença entre configurações dependa só dos atributos.
  - RL: Ridge com α = 1
  - RF: 300 árvores, folha mínima 5, 50% dos atributos por divisão
  - GB: até 300 iterações, taxa 0,05, folha mínima 20. Com mais de 10 mil linhas de treino, o scikit-learn ativa a parada antecipada: em 14 dos 16 semestres de teste, o modelo parou antes das 300
- **Estatística:**
  - Friedman com diferença crítica de Nemenyi entre as 11 configurações
  - Wilcoxon pareado por componente com correção de Holm nos contrastes planejados
  - correlação rank-bisserial como tamanho de efeito

## Limitações

- A matrícula realizada é limitada pela capacidade declarada, o que favorece o plano institucional na contagem de estouros.
- As expressões de pré-requisito são as do catálogo atual e podem não valer para semestres antigos.
- O fluxo usa matrículas nos pré-requisitos como substituto da aprovação, que não está no painel agregado.

## Versões usadas

Python 3.13.16, numpy 2.5.3, pandas 3.0.5, scipy 1.18.1, scikit-learn 1.9.1, matplotlib 3.11.2.
