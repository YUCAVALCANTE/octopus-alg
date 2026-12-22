# Octopus.alg

**Many paths. Better solutions.**
Jogo educacional gratuito e open source da [Code Fauna](https://yucavalcante.com/code-fauna/): algoritmos e estruturas de dados do zero, em português e inglês, sem precisar programar.

**Jogar:** [yucavalcante.com/octopus-alg](https://yucavalcante.com/octopus-alg/) · **Ementa:** [/ementa/](https://yucavalcante.com/octopus-alg/ementa/)

## O jogo

Um arquivo submerso perdeu as rotas de acesso. Com o polvo Octo, a lula Lia e a moreia Mora, você organiza os registros e encontra caminhos eficientes: prevê o que um algoritmo faz, conta quanto ele custa e escolhe a estrutura certa.

No ar: **os 12 mundos**, com 48 lições e 12 desafios, do recife raso (10 m) à fossa (10.900 m).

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

## Para desenvolver

```
python3 -m http.server 8765
npm i --no-save playwright axe-core
node testes/e2e.js http://localhost:8765/
node testes/jogo.mjs http://localhost:8765/
node testes/acessibilidade.mjs http://localhost:8765/
```

Veja [CONTRIBUTING.md](CONTRIBUTING.md) para saber onde fica cada coisa e [ACESSIBILIDADE.md](ACESSIBILIDADE.md) para a auditoria.

A referência oficial do currículo é o GDD conceitual, no hub da Code Fauna: [docs/gdd/octopus-alg.md](https://github.com/YUCAVALCANTE/code-fauna/blob/main/docs/gdd/octopus-alg.md).

## Licenças

- Código: [GNU AGPL-3.0](LICENSE).
- Conteúdo, textos e arte: [CC BY-NC-SA 4.0](LICENSE-CONTEUDO).
- Fontes (Space Grotesk, Atkinson Hyperlegible, JetBrains Mono): SIL Open Font License, em `fontes/`.
- supabase-js 2.119.2 (só para a conta opcional): MIT, em `js/vendor/`.
- Nomes e logos da Code Fauna seguem a [política de marca](https://github.com/YUCAVALCANTE/code-fauna/blob/main/MARCA.md).
