# Octopus.alg

**Many paths. Better solutions.**
Jogo educacional gratuito e open source da [Code Fauna](https://yucavalcante.com/code-fauna/): algoritmos e estruturas de dados do zero, em português e inglês, sem precisar programar.

**Jogar:** [yucavalcante.com/octopus-alg](https://yucavalcante.com/octopus-alg/) · **Ementa:** [/ementa/](https://yucavalcante.com/octopus-alg/ementa/)

## O jogo

Um arquivo submerso perdeu as rotas de acesso. Com o polvo Octo, a lula Lia e a moreia Mora, você organiza os registros e encontra caminhos eficientes: prevê o que um algoritmo faz, conta quanto ele custa e escolhe a estrutura certa.

No ar: **os 12 mundos**, com 48 lições e 12 desafios, do recife raso (10 m) à fossa (10.900 m), e **Octópolis**, o nível avançado, com 15 missões de escrever algoritmos.

| Mundo | Tema | O que se aprende |
| --- | --- | --- |
| 01 Steps | Passos | algoritmo, sequência, condição e repetição, teste de mesa, invariantes |
| 02 Cost | Custo | contar operações, crescimento, melhor e pior caso, O grande |
| 03 Arrays | Vetores | índices, inserir e remover, vetor dinâmico, listas encadeadas |
| 04 Search | Busca | busca linear, pré-condição, busca binária, log₂ n |
| 05 Stacks | Pilhas e filas | pilha (LIFO), fila (FIFO), fila circular e deque, parênteses e desfazer |
| 06 Lookup | Consulta | função hash, colisões (encadear e sondar), conjuntos e mapas, fator de carga |
| 07 Sort | Ordenação | seleção e inserção, estabilidade, merge sort, quicksort |
| 08 Recursion | Recursão | caso base, pilha de chamadas, dividir e conquistar, memoização |
| 09 Trees | Árvores | raiz, folhas e altura, percursos, árvore binária de busca, heaps |
| 10 Graphs | Grafos | matriz e lista de adjacência, BFS, DFS e ordem topológica, Dijkstra |
| 11 Strategies | Estratégias | guloso e quando falha, programação dinâmica, backtracking |
| 12 Proof | Prova | invariante e terminação, casos de borda, trade-offs, defender uma solução |

**Como é jogar:** como no Coral.py e no Silk.web, o endereço abre o jogo. Cada lição vem em tela focada, um passo por vez: cartões com a ideia e exercícios de escolha, de número e bancadas interativas (pôr instruções em ordem, rastrear variáveis, contar operações, arrastar o tamanho da entrada, deslocar gavetas de um vetor, trocar ponteiros de uma lista, abrir gavetas na busca binária, empilhar e enfileirar, guardar etiquetas em baldes de hash, trocar barras e intercalar metades, percorrer árvores e grafos, carregar o bote da mochila). Antes de cada bancada você prevê o resultado e diz quanta certeza tem. Há pistas em três degraus, XP e níveis (do Ovo à Lenda do abismo), sequência de dias, revisão espaçada, diagnóstico "Já sei um pouco", caderno de conceitos, conquistas, sons e certificado com código de validação.

## Octópolis, o nível avançado

Em Jervis Bay, na Austrália, polvos da espécie *Octopus tetricus* vivem juntos sobre leitos de conchas, quase todas restos do que eles comem. Um desses lugares recebeu o nome de Octopolis. No jogo, ele virou uma cidade com quatro bairros e 15 construções. Cada construção é uma missão e abre quando o mundo ligado a ela termina. A ordem é livre, e nada ali muda o percentual do curso, as conquistas ou o certificado.

| Missão | Abre com | O que se escreve |
| --- | --- | --- |
| 1. Primeira e última ocorrência | Mundo 04 | Buscar a fronteira numa lista com repetidos, provar que a busca está certa e usar a mesma ideia para achar a menor resposta que serve. |
| 2. Dois ponteiros e janela | Mundo 03 | Trocar dois laços encaixados por dois índices que só andam para a frente, e saber dizer por que nenhum par bom é pulado. |
| 3. Soma de prefixos | Mundo 03 | Gastar uma passada de preparo para responder milhares de perguntas de soma com uma subtração cada. |
| 4. Conserte o programa | Mundo 04 | Receber código de outra pessoa, achar a entrada que o derruba, provar o conserto e reconhecer o defeito que se esconde na memória compartilhada. |
| 5. Heap por dentro | Mundo 09 | Escrever o sobe e desce que mantém uma fila de prioridade, montar um heap em tempo linear e achar os maiores de um fluxo sem guardar tudo. |
| 6. A árvore que se equilibra | Mundo 09 | Fazer uma árvore de busca que continua baixa mesmo quando as chaves chegam em ordem, com duas rotações e quatro casos. |
| 7. Contagem e o limite n log n | Mundo 07 | Entender por que nenhuma ordenação por comparação passa de n log n, e como ordenar mais rápido quando os valores são poucos. |
| 8. Qual estrutura aguenta? | Mundo 06 | Olhar para as operações que o caso repete, escolher a estrutura por elas e medir a diferença trocando uma linha. |
| 9. Quem está com quem | Mundo 10 | Construir a estrutura de conjuntos disjuntos e responder, quase de graça, se dois pontos já estão ligados. |
| 10. A rede mais barata | Mundo 10 | Ligar tudo gastando o mínimo, por dois caminhos diferentes, e entender por que escolher sempre o mais barato dá certo aqui. |
| 11. Quando o peso é negativo | Mundo 10 | Ver o Dijkstra errar, escrever o Bellman-Ford, detectar ciclos que rendem para sempre e usar isso para achar lucro no câmbio. |
| 12. O preço da recursão | Mundo 08 | Calcular quanto custa um algoritmo que chama a si mesmo e criar os seus próprios: potência rápida, contagem de inversões e o k-ésimo menor. |
| 13. Tabelas que lembram | Mundo 11 | Montar programação dinâmica em duas dimensões e percorrer a tabela de volta para dizer qual foi a escolha, e não só quanto ela vale. |
| 14. Quando ninguém sabe resolver rápido | Mundo 11 | Reconhecer um problema difícil de verdade, resolvê-lo exato quando é pequeno e chegar perto quando é grande, sabendo o que se perde. |
| 15. O Grande Farol: índice e rotas do recife | Mundo 12 | Projeto final: juntar índice, cruzamento de listas, menor caminho e ordenação num programa só, atacar o próprio programa e defender as escolhas. |

**Como é uma missão:** um caso real, a explicação com exemplos que rodam e de 4 a 6 etapas. Nas etapas a pessoa escreve o programa, completa um invariante, procura a entrada que derruba um programa com defeito, decide entre estruturas ou faz uma conta. O programa enfrenta casos de borda, entradas sorteadas e, em muitas etapas, listas grandes. O trabalho é medido em **operações contadas**, e não em segundos, para a nota não depender do computador. Qualquer solução certa passa. Erros comuns têm resposta própria, e o caso que falhou abre passo a passo. Há três dicas em degraus e, depois delas, uma solução para ler.

**Por que pseudocódigo:** o curso inteiro usa esse pseudocódigo, então a pessoa chega ao nível avançado sem precisar aprender a sintaxe de uma linguagem. Ele aceita português e inglês, com ou sem acento. Quem quer Python vê a tradução do próprio programa depois de passar, e o [Coral.py](https://yucavalcante.com/coral-py/) ensina a linguagem. Python de verdade no navegador pesaria vários megabytes e pediria uma política de segurança mais aberta.

O interpretador fica em `js/octopolis/lingua.js`, sem `eval`. O resumo da língua está no próprio jogo, em "A língua do arquivo":

```
função primeira(v, alvo):
  ini ← 0; fim ← tamanho(v)
  enquanto ini < fim:
    meio ← (ini + fim) div 2
    se v[meio] < alvo: ini ← meio + 1
    senão: fim ← meio
  se ini < tamanho(v) e v[ini] = alvo: devolva ini
  devolva -1
```

## Para desenvolver

```
python3 -m http.server 8765
npm i --no-save playwright axe-core
node testes/e2e.js http://localhost:8765/
node testes/jogo.mjs http://localhost:8765/
node testes/acessibilidade.mjs http://localhost:8765/
node testes/octopolis.mjs                              # soluções passam, erros conhecidos falham
python3 testes/octopolis_python.py                     # a tradução para Python dá as mesmas respostas
node testes/octopolis_tela.mjs http://localhost:8765/  # joga as 15 missões no navegador
```

Veja [CONTRIBUTING.md](CONTRIBUTING.md) para saber onde fica cada coisa e [ACESSIBILIDADE.md](ACESSIBILIDADE.md) para a auditoria.

A referência oficial do currículo é o GDD conceitual, no hub da Code Fauna: [docs/gdd/octopus-alg.md](https://github.com/YUCAVALCANTE/code-fauna/blob/main/docs/gdd/octopus-alg.md).

## Licenças

- Código: [GNU AGPL-3.0](LICENSE).
- Conteúdo, textos e arte: [CC BY-NC-SA 4.0](LICENSE-CONTEUDO).
- Fontes (Space Grotesk, Atkinson Hyperlegible, JetBrains Mono): SIL Open Font License, em `fontes/`.
- supabase-js 2.119.2 (só para a conta opcional): MIT, em `js/vendor/`.
- Nomes e logos da Code Fauna seguem a [política de marca](https://github.com/YUCAVALCANTE/code-fauna/blob/main/MARCA.md).
