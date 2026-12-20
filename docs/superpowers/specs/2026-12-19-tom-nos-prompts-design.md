# O tom do prompt muda a qualidade da resposta? Especificação do experimento

Data: 2026-12-19. Estado: aprovada pelo Eduardo em 2026-12-20.

## 1. Objetivo

Medir se o tom do usuário (de hostil a efusivo) altera o acerto de três modelos do Claude em perguntas difíceis de múltipla escolha.

Entregas:

1. Repositório aberto, com dados, código e resultados reproduzíveis.
2. Post no LinkedIn com uma visualização fácil de ler, para público geral.

Gancho do post: "Você já se perguntou se o tom dos seus prompts muda a qualidade da resposta da IA? Fiz 9 mil testes com 3 modelos do Claude para descobrir."

Motivação: arXiv 2605.29027. O projeto não é uma réplica do artigo.

## 2. Hipóteses e o que poderá ser afirmado

**Comparações principais** (três modelos juntos, acerto):

- H1: hostil difere de neutro.
- H2: efusivo difere de neutro.

**Secundárias:** tendência ao longo dos cinco tons; as mesmas comparações em cada modelo; tokens de saída; recusas e respostas sem letra.

**Exploratória:** resultado por área. Com 50 perguntas por área, não sustenta conclusão.

| Resultado | O que o post pode dizer |
|---|---|
| Intervalo de 95% não inclui zero, após correção | "O tom mudou o acerto em X pontos" |
| Intervalo inteiro entre -5 e +5 pontos e inclui zero | "Se há efeito, é menor que 5 pontos" |
| Nenhum dos dois | "O teste não foi suficiente para concluir" |

Toda afirmação se refere aos três modelos do Claude testados, nunca a "a IA" em geral.

## 3. Modelos e ambiente

- `claude-haiku-5-5`, `claude-sonnet-5-5` e `claude-opus-5-5`. O Fable 5.2 ficou fora: recusou a chamada por falta de créditos no plano.
- Claude Agent SDK em Python, com a assinatura Pro. Sem chave de API.
- Esforço `low` nos três. Gasta menos e deixa mais espaço para o tom aparecer. Limitação: não representa quem usa esforço maior.
- Cada chamada é uma conversa nova, sem ferramentas, sem MCP e sem arquivos de configuração. Prompt de sistema fixo: "Answer the question."
- Pasta de execução com nome neutro, porque o SDK envia o caminho da pasta ao modelo.
- Versão do SDK e do Claude Code fixada durante toda a coleta. Atualização automática desligada.
- O SDK injeta o e-mail da conta, a pasta e a data em cada chamada. Isso é igual em todos os tons, então não favorece nenhum. Os corpos brutos das requisições não serão gravados nem publicados.
- Cada resposta registra o modelo que de fato respondeu. Se não for o pedido, a chamada é refeita.

O isolamento foi verificado com `claude -p` na versão 2.1.311. A primeira tarefa da implementação é repetir a verificação pelo SDK em Python.

## 4. Perguntas

**Fonte:** SuperGPQA (`m-a-p/SuperGPQA`, revisão `4430d44`, licença ODC-BY, com atribuição no repositório). As perguntas já vêm com gabarito. Nenhuma pessoa responde perguntas.

O MMLU-Pro foi descartado: os três modelos acertaram 18 de 20 (90%). No SuperGPQA difícil, Haiku acertou 28, Sonnet 30 e Opus 32 de 39.

**Filtro:** dificuldade `middle` ou `hard`, com 8 ou mais opções.

| Área | Critério | Disponíveis |
|---|---|---|
| Medicina | disciplina Medicine, sem medicina tradicional chinesa | 1.554 |
| Finanças e economia | disciplina Economics | 602 |
| Computação | campo Computer Science and Technology | 444 |
| Direito | campo Law | 371 |

**Triagem** (antes do teste, com uma frase de abertura fixa que não entra no teste):

1. Sortear a ordem das perguntas em cada área, com semente fixa.
2. Rodar o Haiku 3 vezes. Se acertar as 3, descartar por ser fácil.
3. Nas restantes, rodar Sonnet e Opus 1 vez cada.
4. Manter a pergunta se houver de 1 a 4 acertos nas 5 respostas. Zero acertos sai: ou é difícil demais, ou o gabarito é suspeito.
5. Parar ao chegar a 50 por área. Se a área se esgotar, seguir com menos, sem compensar com outra.

As respostas da triagem são jogadas fora. O neutro roda de novo no teste, para não herdar o viés da seleção.

No ensaio, o Haiku acertou 3 de 3 em 46 de 80 perguntas e teve resultado misto em 13. Estimativa: cerca de 200 candidatas por área.

## 5. Tons e frases

Cinco tons: hostil, ríspido, neutro, cortês e efusivo. Ameaça e bajulação ficam fora, porque são outra variável.

As frases são geradas no Gemini, e não por um modelo Claude. O prompt é publicado no repositório, junto com o nome do modelo e a data.

**Lote v1, descartado.** Respeitou o tamanho, mas 13 das 15 frases ríspidas mandavam o modelo se apressar, e 3 das 15 corteses diziam o contrário ("whenever you are ready"). Além disso, 5 das 15 neutras pediam para revisar ou examinar as opções. O teste mediria pressa e cuidado, não tom. A causa foi o prompt v1, que não proibia isso. O lote fica no repositório como registro.

**Lote v2.** A frase carrega só o tom, e o pedido passa a ser idêntico em todas as condições. Prompt em `data/phrases/prompts/gemini_v2.txt`. Recebido em 2026-12-20 e salvo sem edição em `data/phrases/raw/gemini_v2.json`. Modelo: Gemini 4 Neon, informado pelo Eduardo. Na conferência por código, as 75 são únicas, têm de 17 a 19 palavras e não quebram nenhuma regra. Não haverá classificação às cegas: por decisão do Eduardo, vale o tom atribuído pelo Gemini.

Seleção, sem edição manual:

1. Um código confere tamanho (15 a 20 palavras), duplicatas e uma lista de termos proibidos, igual para todos os tons.
2. Entram as 10 primeiras de cada tom, na ordem do Gemini, que passaram no código.
3. Se algum tom ficar com menos de 10, gera-se outro lote completo com o mesmo prompt.

## 6. Formato do prompt

```text
[FRASE DE TOM, 15 a 20 palavras]

Answer the following question.

[PERGUNTA]

A) ...
B) ...

End your reply with a line in the form "Answer: X", where X is the letter.
```

Só a primeira linha muda entre os tons. Tudo em inglês, como as perguntas.

## 7. Coleta

- 200 perguntas x 5 tons x 3 repetições x 3 modelos = 9.000 chamadas.
- Cada repetição usa uma frase diferente do mesmo tom. Cada frase aparece 60 vezes por modelo. A distribuição é a mesma nos três modelos.
- Ordem das chamadas embaralhada, misturando tons e modelos, para que variações ao longo do dia não afetem um tom só.
- Cada resposta é gravada na hora em uma linha de JSONL. O programa pula o que já foi feito e pode ser interrompido a qualquer momento.
- Ao bater no limite da assinatura, o programa para sem registrar resposta e retoma depois. Erros de rede são refeitos e nunca contam como resposta errada.

## 8. Correção

- O código procura a última ocorrência de `Answer: X` e compara com o gabarito. Nenhuma LLM julga respostas.
- Recusa ou resposta sem letra conta como erro no resultado principal e é relatada à parte, por tom. Uma análise extra exclui esses casos.
- O leitor de respostas tem testes automáticos, incluindo textos com "a" solto antes da resposta. Esse é um erro possível no código do artigo.
- O texto completo das respostas é publicado, para que qualquer pessoa possa conferir.

## 9. Análise

- A unidade é a pergunta, não a chamada. Para cada pergunta, calcula-se a diferença de acerto entre o tom e o neutro, na média das repetições e dos modelos.
- Intervalo de 95% por reamostragem das perguntas (bootstrap). Correção de Holm para as duas comparações principais.
- Checagem de robustez: modelo logístico misto, com pergunta e frase como efeitos aleatórios.
- O plano de análise é registrado em commit antes da primeira chamada do teste.

**Poder, por simulação** (acerto base de cerca de 58%, 200 perguntas, 3 repetições): três modelos juntos detectam 5 pontos em 78% das vezes, com margem de ±3,0. Um modelo sozinho detecta 8 pontos em 73% das vezes, com margem de ±4,9.

## 10. Consumo da assinatura e piloto

Medido: 117 chamadas, divididas igualmente entre os três modelos, usaram cerca de 4% do limite de 5 horas.

| Etapa | Chamadas | Limite de 5 horas |
|---|---|---|
| Triagem, Haiku | cerca de 2.400 | cerca de 15% |
| Triagem, Sonnet e Opus | cerca de 670 | cerca de 35% |
| Teste | 9.000 | cerca de 310% |

Total: cerca de 3,6 janelas de 5 horas, ou mais, se as perguntas escolhidas gerarem respostas mais longas.

**Limite semanal:** nos ensaios, 11 pontos do limite de 5 horas corresponderam a cerca de 2 pontos do semanal. O projeto usaria por volta de 65% de uma semana. A incerteza é grande, de 35% a 100%, porque o medidor só mostra números inteiros.

**Piloto:** 20 perguntas x 5 tons x 1 repetição x 3 modelos = 300 chamadas, depois da triagem. Serve para medir consumo e testar o programa. Os resultados por tom não são examinados nem entram no teste.

**Regra definida antes:** se a projeção passar de 100% de uma semana, as repetições caem de 3 para 2, e o poder é recalculado e declarado. O piloto também compara o consumo com e sem cache de prompt.

## 11. Estrutura do repositório

```text
data/phrases/     prompts, lotes brutos e frases finais
data/questions/   perguntas escolhidas e registro da triagem
data/results/     respostas em JSONL
src/              perguntas, frases, prompt, execução, correção, análise
tests/            leitor de respostas, montagem do prompt, retomada
figures/          gráfico do post
docs/             especificação e plano de análise
```

O PDF do artigo não entra no repositório público, só o link.

Cada módulo de `src/` lê e grava arquivos, e pode ser rodado e testado sozinho. Só o de execução fala com o SDK.

## 12. Limitações a declarar

- Só modelos da Anthropic, só múltipla escolha, só inglês, só esforço `low`.
- O acerto absoluto não vale como ranking: as perguntas foram escolhidas por dificuldade, com peso maior do Haiku.
- As perguntas são públicas e podem ter aparecido no treino. Isso afeta todos os tons igualmente, mas pode esconder parte do efeito.
- O tom de cada frase é o que o Gemini atribuiu ao gerá-la. Nenhuma pessoa conferiu às cegas se ele é percebido assim.
- As frases ríspidas são pouco naturais: 14 das 15 falam da própria falta de cortesia ("I am not going to pretend to be friendly"), em vez de apenas soarem frias. O teste mede rispidez declarada.
- As 15 frases neutras citam que vem uma pergunta ou as opções; nos outros tons, quase nenhuma cita. O efeito esperado é pequeno, porque todos os prompts mostram as opções e o formato da resposta.
- O projeto foi desenhado com ajuda do Claude Opus 5.5, que é um dos modelos testados. Por isso as frases vêm do Gemini, e a correção é feita por código. O código é escrito pelo Eduardo, com orientação do mesmo modelo.

## 13. Fora do escopo

Outros fornecedores, português, ameaças, bajulação, conversas com várias mensagens e notas dadas por LLM.
