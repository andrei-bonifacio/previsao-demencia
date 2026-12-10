# Revisão crítica do projeto de classificação da condição cognitiva — OASIS-2

## Base da avaliação

Arquivos examinados: `Notebook - Demência.ipynb` (29 células, 11 de código) e `Dados - Demência.csv` (373 sessões, 150 pacientes, 15 colunas). O notebook original é um esboço: contém introdução, carregamento, algumas exclusões e histogramas, mas ainda **não implementa modelos nem avaliação preditiva**. As sugestões abaixo são correções do material efetivamente enviado, complementadas por práticas metodológicas de aprendizado de máquina.

## Avaliação dos componentes originais

| Bloco/células do notebook inicial | Avaliação e deficiência | Correção implementada |
|---|---|---|
| 0–1: título, objetivo, “readme?” e fontes | É adequado apresentar o estudo, mas há ambiguidade entre *classificar o estado atual* e *prever surgimento futuro*. O link do Kaggle é uma cópia, não documentação primária. | Introdução com tarefa operacional, unidade observacional, limitações e referência à OASIS-2 original. |
| 2–3: bibliotecas | Bibliotecas de EDA suficientes, porém insuficientes para modelagem. | Imports de sklearn, métricas, pipelines, CV agrupada, intervalos e salvamento; registro de versões. |
| 4–5: leitura e inspeção | Caminho absoluto pessoal impede reproduzir em outros sistemas; exibição integral pode ser pouco informativa. | Leitura relativa ao notebook, verificação de colunas e `head()`. |
| 6: inspeção de `CDR` | Inspecionar valores possíveis é útil, mas não basta para decidir sobre o alvo. | Frequências e cruzamentos `Group × CDR`, estratificados por sessão e paciente. |
| 7–9: descrição da classe e remoção de `CDR` | Correta percepção de que `CDR` revelaria a classe, mas `Group` tem significado longitudinal e não é equivalente a `CDR` em todas as linhas. | Definição explícita de `alvo = (CDR > 0)` **na visita**, retirando `CDR` das features. |
| 10–11: interpretação de `Converted` e `dropna()` | **Erro factual**: o grupo se refere a pessoas que inicialmente não tinham demência e depois passaram a ter uma classificação positiva, não a reversão. A exclusão desperdiça pacientes; `dropna()` elimina registros com ausências resolvíveis. | Manutenção dos pacientes `Converted`, classificação temporal por sessão, imputação dentro das dobras. |
| 12–13: visitas, identificadores e `MR Delay` | Correta identificação de medidas repetidas, mas **incorreta justificativa** de que a ausência de análise causal permite tratá-las como independentes. `MR Delay` é progressivo em relação ao início do acompanhamento no arquivo. | Agrupamento obrigatório por `Subject ID`; nenhuma sessão de um mesmo paciente cruza treino/teste ou dobras. Identificadores e calendário excluídos das features básicas. |
| 14–15: EDA de idade, educação, `SES`, `M/F` e `Hand` | A função de histogramas usa o mesmo gráfico para variáveis contínuas e categorias; compara marginais sem estratificar a condição cognitiva. | Auditoria de categorias e nulos, distribuições condicionadas à classe no conjunto de treino. |
| 16–17: interpretação e retirada de `Hand` | Correto excluir `Hand`: todas as 373 linhas contêm `R`. **Incorreto** tratar `SES=5` como a condição socioeconômica “mais alta”: na codificação OASIS, 1 é posição mais alta e 5 é mais baixa. 5 é categoria rara, não necessariamente valor numérico anômalo. | Documentação da escala socioeconômica e sua codificação categórica; exclusão de `Hand` por constância. |
| 18–20: `MMSE`, `eTIV`, `nWBV` e histogramas | Boa classificação geral das variáveis, mas interpretação visual de aproximação à normal é insuficiente; `MMSE` pode se aproximar conceitualmente da avaliação de `CDR`. | Distribuições por classe, correlações, comparações com e sem `MMSE`. |
| 21–24: retirada de `ASF` e renomeação | A exclusão de `ASF` foi enunciada sem evidência: correlação com `eTIV` de cerca de **−0,989** nesta base. O dicionário de renomeação cita `ASF` após exclusão (entrada sem efeito). | Justificativa quantitativa de redundância, uso consistente dos nomes originais da base e conjuntos de preditores bem definidos. |
| 25–28: “Modelagem”, “OBS” e dummy para gênero | A modelagem ainda não foi executada. A dúvida sobre dummy/codificação categórica está correta, mas isolada. | `OneHotEncoder` em pipeline, baseline Dummy, regressão logística, Random Forest, métricas, probabilidades, limiar e avaliação de generalização. |

## Achados confirmados na base

- `Group`: 190 sessões Nondemented, 146 Demented e 37 Converted; respectivamente 72, 64 e 14 pacientes.
- `CDR`: 206 sessões com valor 0, 123 com 0,5, 41 com 1 e 3 com 2.
- `SES`: 19 registros ausentes (5,1%); `MMSE`: 2 registros ausentes (0,5%).
- `Hand`: apenas `R` nas 373 linhas; informação incapaz de separar classes nessa amostra.
- `ASF × eTIV`: correlação de Pearson de aproximadamente −0,989.
- `Group` e `CDR` não coincidem perfeitamente ao nível da sessão: há duas linhas `Nondemented` com `CDR=0,5`, e o grupo Converted contém sessões com `CDR=0` e `CDR=0,5`.
- A amostra consiste em sessões repetidas; o total independente disponível para divisão por paciente é 150, não 373.

## Definição metodológica adotada — diferença importante do projeto inicial

O projeto original se propunha a prever `Group ∈ {Demented, Nondemented}`, descartando `Converted`. Essa formulação poderia ser executada como estudo secundário, **desde que o resultado fosse interpretado como classificação do grupo longitudinal**, e não como condição na visita. Para atender melhor à pergunta “ocorrência na visita”, a versão ampliada define `CDR>0` como classe positiva e inclui todos os participantes. `CDR` é **somente fonte da variável-alvo**, jamais variável explicativa. Essa decisão aumenta o aproveitamento da base, mas também muda o estimando e deve ser declarada — como fizemos.

O `CDR=0,5` pode corresponder a grau muito leve de comprometimento na classificação original. A expressão “previsão da ocorrência de demência” deve, portanto, ser entendida como **discriminação contemporânea da classe operacional**, sem transformar esse resultado em diagnóstico de demência ou projeção de risco futuro. A presença de `MMSE` permite classificar parte do mesmo fenômeno cognitivo avaliado pelo `CDR`; não é vazamento literal do rótulo, mas exige uma análise sem `MMSE` e uma interpretação cautelosa.

## Experimento reproduzido

- Desenvolvimento: 120 pacientes e 301 sessões; teste: 30 pacientes e 72 sessões; **nenhum participante em ambos**.
- Especificações: completo, sem `MMSE`, apenas `eTIV` + `nWBV`; regressão logística e Random Forest; baseline Dummy.
- Validação cruzada `StratifiedGroupKFold` de quatro dobras e seleção via acurácia balanceada.
- Melhor combinação média: **regressão logística com conjunto completo**, acurácia balanceada média de **0,779** em CV; modelos sem MMSE tiveram desempenho inferior nessa partição.
- Ajuste de regularização dentro do treino; escolha do limiar 0,34 a partir de probabilidades out-of-fold, sem consultar o teste.
- No teste independente, com limiar 0,34: **acurácia balanceada 0,803; sensibilidade 0,906; especificidade 0,700; ROC-AUC 0,887**; 29 TP, 12 FP, 3 FN e 28 TN.
- Bootstrap por participante (1.000 reamostragens) para acurácia balanceada: intervalo percentil de 95% aproximadamente **[0,673; 0,916]**. O intervalo é largo e não capta todas as fontes de incerteza.

Esses resultados não demonstram aplicação clínica: não há validação externa, estimativa de risco futuro nem avaliação diagnóstica independente do CDR.

## Fontes metodológicas

- Marcus et al. (2010), *Open Access Series of Imaging Studies: Longitudinal MRI Data in Nondemented and Demented Older Adults*: https://pubmed.ncbi.nlm.nih.gov/19929323/
- OASIS-2, Universidade Washington: https://sites.wustl.edu/oasisbrains/home/oasis-2/
- Scikit-learn, validação cruzada com grupos: https://scikit-learn.org/stable/modules/cross_validation.html
- Scikit-learn, prevenção de vazamento: https://scikit-learn.org/stable/common_pitfalls.html
