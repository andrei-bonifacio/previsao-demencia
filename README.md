# Classificação da condição cognitiva — OASIS-2

Projeto de ciência de dados com dados longitudinais de ressonância magnética e informações clínicas. O objetivo operacional é **classificar `CDR > 0` vs. `CDR = 0` na visita**. Isso **não** equivale a prever a incidência futura de demência nem a realizar diagnóstico médico.

## Como executar

1. Instale Python 3.10+ e escolha um ambiente virtual (Anaconda, `venv` ou similar).
2. Na raiz do repositório, execute `python -m pip install -r requirements.txt`.
3. Abra [`Previsao_Demencia_OASIS2.ipynb`](Previsao_Demencia_OASIS2.ipynb) em Jupyter, VS Code ou JupyterLab, com a pasta de trabalho definida como a raiz do repositório.
4. Execute todas as células, na ordem. O notebook lê `Dados Demência.csv` e cria a pasta `resultados_demencia/`.

Em execução automatizada: `python scripts/validar_notebook.py`. O GitHub Actions também executa esse teste e publica o **notebook executado** como artefato da execução.

## Dados e correção do CSV

O CSV que estava originalmente no repositório continha apenas 10 colunas e valores `nWBV`/`ASF` sem separador decimal em várias linhas (por exemplo, `696` no lugar de `0.696`), além de omitir os identificadores de pacientes e a ordenação longitudinal. Ele foi substituído pelo arquivo íntegro de **373 sessões, 150 pacientes e 15 colunas** fornecido para a análise.

Dicionário resumido: `Subject ID` identifica cada pessoa; `MRI ID` identifica a sessão; `Visit` e `MR Delay` indicam ordem/intervalo das visitas; `CDR` é a escala de classificação clínica global; `MMSE` é um teste cognitivo; `eTIV`, `nWBV` e `ASF` são medidas derivadas de neuroimagem. `Group` expressa uma classificação longitudinal e não deve ser usado diretamente para prever o estado contemporâneo definido pelo `CDR`.

**Licença dos dados:** a licença MIT do repositório abrange o código do projeto; não altera os termos aplicáveis à base OASIS. Confira as condições e atribuição da fonte original antes de redistribuir os dados fora deste projeto.

## Principais problemas e soluções

| Problema | Solução adotada |
| --- | --- |
| Mistura entre predição futura e classificação da sessão | Tarefa definida como `CDR > 0` contemporâneo, incluindo indivíduos `Converted` e esclarecendo os limites de interpretação. |
| Dependência entre sessões do mesmo indivíduo | Separação treino/teste por `Subject ID`, seguida de `StratifiedGroupKFold` no desenvolvimento. |
| Exclusão completa de linhas com ausências | Imputação ajustada no treinamento dentro dos `Pipeline`s, inclusive nas dobras da CV. |
| Informação não disponível para previsão e redundância | Exclusão de `Group`, `CDR`, identificadores, `Hand` constante, `ASF` redundante e variáveis temporais na especificação básica. |
| Variáveis numéricas/categóricas misturadas | Imputação, `StandardScaler` e `OneHotEncoder` integrados via `ColumnTransformer`. |
| Ausência de comparação e de validação | Baseline `Dummy`, regressão logística e Random Forest; cenários completo, sem `MMSE` e somente medidas de RM; seleção via validação cruzada agrupada. |
| Limiar arbitrário e incerteza ignorada | Limiar escolhido em probabilidades *out-of-fold* no treinamento; avaliação única no teste; bootstrap reamostrando pacientes. |

## Organização

- [`Previsao_Demencia_OASIS2.ipynb`](Previsao_Demencia_OASIS2.ipynb): **44 células**, alternando Markdown detalhado com código Python executável.
- [`Dados Demência.csv`](Dados%20Dem%C3%AAncia.csv): base corrigida completa.
- [`Revisao_critica.md`](Revisao_critica.md): avaliação célula a célula do esboço anterior.
- [`resultados_demencia/`](resultados_demencia/): métricas, comparação de especificações e manifesto da execução anterior. O notebook também gera um `.joblib` local (intencionalmente fora do Git).
- [`scripts/validar_notebook.py`](scripts/validar_notebook.py): verificações da base e execução integral em ambiente limpo.
- [`.github/workflows/validar-projeto.yml`](.github/workflows/validar-projeto.yml): teste automatizado e disponibilização do notebook executado como artefato.

## Resultados ilustrativos

Na partição com semente 42, 120 pacientes (301 sessões) ficaram no desenvolvimento e 30 (72 sessões) no teste. O melhor desempenho médio da validação cruzada foi obtido pela regressão logística no conjunto completo. No teste, com limiar ajustado no treinamento (0,34), foram observadas acurácia balanceada de aproximadamente 0,803 e ROC-AUC de 0,887. **Esses números não constituem validação clínica**, podem mudar com versões/partições e têm incerteza elevada devido à amostra pequena.

A avaliação de `MMSE` é especialmente importante: sua contribuição pode refletir sobreposição conceitual com a classificação de CDR, e não capacidade de inferir o estado cognitivo apenas por imagens.

## Limitações e próximos passos

Trata-se de uma amostra pequena e não independente por linha. Há decisões metodológicas passíveis de refinamento: calibrar probabilidades apenas no treinamento, testar especificações e limiares em validação aninhada, avaliar o desempenho em novas coortes e, para estudar *incidência futura*, construir outro desfecho longitudinal com horizonte explícito, elegibilidade definida na linha de base e prevenção de vazamento temporal. O presente projeto não faz isso.

## Referências

- Marcus et al. (2010), *Open Access Series of Imaging Studies: Longitudinal MRI Data in Nondemented and Demented Older Adults*: https://pubmed.ncbi.nlm.nih.gov/19929323/
- OASIS-2 (Washington University): https://sites.wustl.edu/oasisbrains/home/oasis-2/
- Scikit-learn — CV com grupos: https://scikit-learn.org/stable/modules/cross_validation.html
- Scikit-learn — vazamento de informação: https://scikit-learn.org/stable/common_pitfalls.html
