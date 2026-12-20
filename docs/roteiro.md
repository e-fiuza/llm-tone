# Roteiro de construção

O Eduardo decide e escreve o código. O Claude explica, aponta o que ficou de fora e revisa.

Em cada etapa: entender o objetivo, decidir, escrever, revisar juntos e só então passar para a próxima. O desenho do experimento está na [especificação](superpowers/specs/2026-12-19-tom-nos-prompts-design.md).

## 1. Preparar o projeto

**Objetivo:** um ambiente que outra pessoa consiga recriar.

- **Decidir:** `uv` ou `conda`; versão do Python; nome do repositório.
- **Atenção:**
  - Há dois Pythons na máquina: 3.14.0 e o 3.13.5 do Anaconda. Saiba sempre qual está rodando.
  - Fixe a versão exata do `claude-agent-sdk`. Ele traz o próprio Claude Code embutido, que pode ser diferente do instalado na máquina.
  - Todo commit público mostra o e-mail configurado no git. O GitHub oferece um endereço `noreply` para isso.
  - O PDF do artigo fica fora do repositório.
- **Pronto quando:** importar o SDK funciona dentro do ambiente e o primeiro commit existe.

## 2. Uma chamada isolada

**Objetivo:** fazer uma pergunta a um modelo pelo SDK e provar que nada do seu Claude Code vazou para ela. É o maior risco técnico, por isso vem cedo.

- **Decidir:** quais campos da resposta guardar.
- **Atenção:**
  - Por padrão, o SDK carrega as suas configurações e o `CLAUDE.md`. É preciso desligar de forma explícita.
  - `tools` e `allowed_tools` são coisas diferentes. Uma define quais ferramentas existem; a outra, quais dispensam aprovação.
  - Se existir a variável `ANTHROPIC_API_KEY`, a cobrança pode sair da assinatura e ir para créditos. Hoje ela não está definida.
  - O modelo vê o caminho da pasta. Uma pasta chamada `LLM-tone-influence` entregaria o experimento.
- **Pronto quando:** os três modelos respondem, e um teste com um `CLAUDE.md` de isca mostra que ele não é lido.

## 3. Frases e montagem do prompt

**Objetivo:** escolher 10 frases por tom e montar o texto que o modelo recebe.

- **Decidir:** formato do arquivo final; lista de termos proibidos.
- **Atenção:** entre dois tons, só a primeira linha pode mudar. Isso merece um teste automático.
- **Pronto quando:** há 50 frases finais e o teste passa.

## 4. Leitor de respostas

**Objetivo:** extrair a letra de um texto livre.

- **Decidir:** o que conta como resposta válida.
- **Atenção:**
  - Escreva os testes antes do código. Casos: duas respostas no mesmo texto, negrito, letra fora das opções, resposta ausente, "a" solto no meio da frase.
  - Um erro aqui pode criar um efeito de tom que não existe, se um tom mudar o jeito de o modelo escrever.
- **Pronto quando:** todos os casos passam.

## 5. Programa de execução

**Objetivo:** rodar milhares de chamadas, parar e retomar sem perder nem repetir nada.

- **Decidir:** quantas chamadas ao mesmo tempo; como identificar cada uma; o que fazer ao bater no limite.
- **Atenção:**
  - Recusa do modelo, erro de rede e limite da assinatura são três coisas diferentes. Só a recusa é resultado.
  - Se o programa cair no meio de uma gravação, a última linha do arquivo pode ficar pela metade.
  - A ordem embaralhada precisa ser a mesma ao retomar.
- **Pronto quando:** você interrompe de propósito, retoma, e o total fecha sem repetição.

## 6. Perguntas e triagem

**Objetivo:** chegar a 200 perguntas, 50 por área, nem fáceis nem impossíveis.

- **Decidir:** a semente do sorteio; o que fazer com perguntas repetidas ou que citam uma figura ausente.
- **Atenção:**
  - Confira se a letra do gabarito aponta mesmo para o texto da resposta certa.
  - As respostas da triagem não entram no teste.
- **Pronto quando:** as perguntas estão salvas, com o registro do motivo de cada descarte.

## 7. Piloto

**Objetivo:** medir o consumo com 300 chamadas.

- **Decidir:** 3 ou 2 repetições, pela regra já escrita na especificação.
- **Atenção:** não olhe o acerto por tom. Ver o resultado antes da hora influencia as decisões seguintes.
- **Pronto quando:** há uma projeção de consumo para as 9.000 chamadas.

## 8. Análise, antes dos dados

**Objetivo:** escrever a análise inteira usando dados inventados.

- **Decidir:** o gráfico principal do post.
- **Atenção:**
  - Invente dados com um efeito conhecido e veja se a análise o encontra. Depois, dados sem efeito, e veja se ela não encontra nada.
  - São 200 perguntas, não 9.000 observações independentes. Errar isso cria certeza falsa.
- **Pronto quando:** os dois testes funcionam e o plano está em um commit, antes da coleta.

## 9. Coleta

**Objetivo:** rodar as 9.000 chamadas sem mudar mais nada.

- **Atenção:** nada de atualizar SDK, frases ou perguntas no meio. Se algo quebrar, registre.
- **Pronto quando:** não falta nenhuma chamada.

## 10. Resultado e publicação

**Objetivo:** rodar a análise uma vez, fazer o gráfico, o README e o post.

- **Decidir:** o texto do post, dentro do que a especificação permite afirmar.
- **Atenção:** procure e-mail, caminhos da máquina e identificadores de sessão nos arquivos antes de publicar.
- **Pronto quando:** alguém de fora consegue refazer a análise só com o repositório.
