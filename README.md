# Classificação da condição cognitiva — OASIS-2

Projeto de ciência de dados para classificar a condição cognitiva registrada em cada visita da base longitudinal **OASIS-2**, usando dados demográficos, teste cognitivo e medidas anatômicas de ressonância magnética.

O alvo binário distingue sessões com **`CDR > 0`** das sessões com **`CDR = 0`**. Trata-se de uma classificação contemporânea, **não** de um diagnóstico médico de demência nem de previsão da ocorrência futura. A pontuação `CDR = 0,5` integra a classe positiva no critério adotado, mas pode corresponder a comprometimento muito leve.

## Base de dados

[`Dados Demência.csv`](Dados%20Dem%C3%AAncia.csv) contém **373 sessões de 150 participantes, em 15 colunas**. `Subject ID` identifica a pessoa e `MRI ID` a sessão. `Visit` e `MR Delay` descrevem a sequência das visitas.

Entre as variáveis constam `Age` (idade), `EDUC` (escolaridade), `SES` (posição socioeconômica; 1 corresponde à mais elevada e 5 à mais baixa), `M/F`, `MMSE` (teste cognitivo) e as medidas anatômicas `eTIV`, `nWBV` e `ASF`. `Group` descreve uma categoria longitudinal (`Nondemented`, `Demented` ou `Converted`) e não é usado para prever o rótulo contemporâneo.

A licença MIT do repositório aplica-se ao código; a base OASIS-2 mantém suas próprias condições de uso e atribuição.

## Metodologia

| Etapa | Procedimento |
| --- | --- |
| Desfecho | `CDR > 0` versus `CDR = 0` na visita, retirando `CDR` e `Group` do conjunto de preditores. |
| Partição | Treinamento e teste separados por `Subject ID` (80% e 20% dos participantes). |
| Exploração | Tipos, categorias, duplicatas, faltantes, correlações e distribuições condicionadas à classe; exploração dirigida somente no treinamento. |
| Seleção de características | Retirada de identificadores, calendário das visitas, `Hand` (constante) e `ASF` (fortemente redundante com `eTIV`). |
| Preparação | Imputação, padronização e codificação categórica em `ColumnTransformer` e `Pipeline`, ajustados apenas nos dados de treinamento de cada dobra. |
| Modelos | `DummyClassifier`, regressão logística e Random Forest, nos cenários completo, sem `MMSE` e apenas `eTIV`/`nWBV`. |
| Validação e escolha | `StratifiedGroupKFold` com quatro dobras; escolha de hiperparâmetros e limiar apenas no desenvolvimento. |
| Teste e incerteza | Avaliação final em pacientes reservados e intervalos por bootstrap agrupado por paciente. |

A comparação dos cenários com e sem `MMSE` permite investigar a dependência de uma medida cognitiva conceitualmente próxima ao desfecho.

## Arquivos

- [`Previsao_Demencia_OASIS2.ipynb`](Previsao_Demencia_OASIS2.ipynb): notebook principal com **22 células Markdown e 22 células de código**, alternadas.
- [`Dados Demência.csv`](Dados%20Dem%C3%AAncia.csv): base longitudinal.
- [`requirements.txt`](requirements.txt): dependências Python.
- [`resultados_demencia/`](resultados_demencia/): comparação de modelos, métricas, intervalos e manifesto.
- [`scripts/validar_notebook.py`](scripts/validar_notebook.py): auditoria e execução integral do notebook.
- [`.github/workflows/validar-projeto.yml`](.github/workflows/validar-projeto.yml): execução automática no GitHub Actions; o notebook executado é disponibilizado como artefato.

## Execução

1. Instale Python 3.10+ e abra um ambiente Jupyter, JupyterLab ou VS Code.
2. Na raiz do repositório, execute `python -m pip install -r requirements.txt`.
3. Abra `Previsao_Demencia_OASIS2.ipynb` e execute todas as células em ordem, com a pasta de trabalho definida como a raiz do projeto.
4. Para validação automatizada local, instale `nbclient` e `nbformat` e execute `python scripts/validar_notebook.py`. O GitHub Actions realiza o mesmo processo.

O notebook utiliza caminhos relativos e produz arquivos de saída em `resultados_demencia/`. O modelo `.joblib` é salvo localmente e não é versionado.

## Resultados e limites

Na partição reproduzida com semente 42, **120 participantes (301 sessões)** integraram o desenvolvimento, enquanto **30 (72 sessões)** ficaram reservados para teste. A regressão logística com todas as variáveis apresentou o melhor desempenho médio de validação cruzada. No teste obteve acurácia balanceada de aproximadamente **0,803** e ROC-AUC de **0,887**, com limiar definido exclusivamente no treinamento.

Esses resultados são exploratórios e dependem de uma amostra pequena, com sessões repetidas. Não há validação externa ou prospectiva; portanto, o modelo não pode ser interpretado como ferramenta clínica validada. Para estudar demência futura, seria necessário estabelecer outro desfecho longitudinal, horizonte explícito e tratamento adequado da censura.

## Referências

- Marcus et al. (2010), *Open Access Series of Imaging Studies: Longitudinal MRI Data in Nondemented and Demented Older Adults*: https://pubmed.ncbi.nlm.nih.gov/19929323/
- OASIS-2 — Washington University: https://sites.wustl.edu/oasisbrains/home/oasis-2/
- Scikit-learn — CV com grupos: https://scikit-learn.org/stable/modules/cross_validation.html
- Scikit-learn — vazamento de informações: https://scikit-learn.org/stable/common_pitfalls.html
