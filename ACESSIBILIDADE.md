# Acessibilidade e UX do Octopus.alg

A meta, como nos outros jogos da Code Fauna, é **avaliar a aderência à WCAG 2.2 nível AA, sem alegar conformidade antes de uma auditoria com pessoas**. Este arquivo registra o que já foi conferido, o que foi corrigido e o que ainda falta. Ele não é uma declaração de conformidade.

## Auditoria automática de 13/12/2026

**Como foi feita:** axe-core 4 no Chromium (Playwright), com as regras WCAG 2.0, 2.1 e 2.2 A/AA e as boas práticas do axe, em dois tamanhos: computador (1280 × 900) e celular emulado (iPhone 13). Além do axe, o teste confere a rolagem horizontal (reflow) e os alvos de toque menores que 24 px. O script é `testes/acessibilidade.mjs` e roda no GitHub a cada envio e a cada pull request (check `conteudo`).

**Telas auditadas (36 em cada tamanho):** início na primeira visita e com progresso (com o mapa dos 12 mundos), ajustes, janela de entrar, lição (cartão da ideia, escolha marcada, retorno de resposta errada e de resposta certa, número com pistas abertas, janela "Revisar conceito"), as oito bancadas (ordenar, rastrear, classificar, contar, crescimento, vetor, lista, busca), a previsão antes de cada bancada, fim de lição, revisão (com perguntas e vazia), caderno (com conteúdo e vazio), coleção, diagnóstico (escolha do mundo e pergunta), certificado (incompleto e completo), ementa, página de aula e página 404.

### O que foi encontrado e corrigido

| Problema | Critério | Correção |
|---|---|---|
| A tela focada da lição tinha um segundo `<main>` dentro do `<main>` do jogo | 1.3.1 (boa prática) | O palco da lição virou `<div>`; o `<main id="app">` é o único. |
| Desenho da lista encadeada, prateleira do vetor, gavetas da busca e pseudocódigo das aulas rolavam para o lado sem poder receber foco | 2.1.1 | Viraram regiões com nome (`role="region"`, `aria-label`) e `tabindex="0"`: dá para rolar com as setas. |
| "< Code Fauna" ficava com 16 px de largura no celular (só o "<") | 2.5.8 | Largura e altura mínimas de 40 a 44 px no jogo, na ementa e nas aulas. |
| No celular, a barra do topo passava 6 px da tela | 1.4.10 | Botões do topo mais compactos em telas estreitas. |
| Botão de idioma da ementa: nome "Switch to English" e texto visível "EN" | 2.5.3 | O nome passou a começar pelo texto visível: "EN, switch to English". |
| Trilha de navegação das aulas com links de 21 px de altura | 2.5.8 | Altura mínima de 24 px. |
| Retrato do Octo cortado fora do círculo | (visual) | Recorte refeito e preso ao círculo. |

**Resultado depois das correções:** 0 problemas no axe nas 36 telas, no computador e no celular; nenhuma tela com rolagem horizontal; nenhum alvo menor que 24 px fora de links no meio do texto (exceção da WCAG 2.5.8).

### Conferido à mão

- **Teclado:** tudo funciona sem mouse. Nas escolhas, as setas andam entre as alternativas e as teclas 1 a 4 escolhem direto; Enter verifica os números; nas bancadas, cartões sobem e descem com botões ↑ ↓ (arrastar é só um atalho), gavetas e ponteiros são botões. Todo elemento focado mostra um contorno de 3 px.
- **Leitor de tela:** cada tela troca o foco para o seu título; acertos, erros, previsões e passos das bancadas são anunciados numa região viva; cor nunca é o único sinal (✓, !, textos "Concluída", "Próxima", "Conclua a anterior").
- **Movimento:** o Octo, as bolhas e as transições param com "reduzir movimento" do sistema ou com o ajuste "Animações" do jogo.
- **Som:** ligado por padrão, com botão no topo e ajuste; nenhum conteúdo depende só do som.
- **Texto maior e mais contraste:** ajustes do jogo, testados nas telas novas.

## Revisão de UI/UX (heurísticas de Nielsen e consistência com Coral.py e Silk.web)

| Heurística | Como o jogo atende |
|---|---|
| Visibilidade do estado | Barra de progresso e "Passo k/N" no topo da lição; XP, nível e dias seguidos no topo; anel de progresso de cada mundo na cena; botão principal diz o que falta ("Cumpra a meta da bancada"). |
| Correspondência com o mundo real | Arquivo submerso, gavetas, prateleiras, correntes e comportas: cada estrutura de dados tem um objeto concreto. |
| Controle e liberdade | ✕ sai a qualquer momento e o progresso fica salvo; "Recomeçar" no rastreio, "Desfazer tudo" na lista, "Revisar conceito" sem sair do exercício. |
| Consistência | Mesmo formato do Coral.py e do Silk.web: raiz abre o jogo, "Começar a jornada", mapa com todos os mundos, lição focada com botão fixo embaixo, "Já sei um pouco", caderno, coleção, "< Code Fauna" no topo e privacidade e termos no rodapé. |
| Prevenção de erros | Lições liberadas em ordem; "Verificar" só acende depois de escolher; a busca binária avisa quando a gaveta já foi descartada. |
| Reconhecer em vez de lembrar | Caderno de conceitos com as palavras e regras de cada lição; "Revisar conceito" na própria pergunta. |
| Flexibilidade | Diagnóstico para pular mundos; atalhos de teclado; revisão espaçada e treino livre. |
| Estética e minimalismo | Uma ideia por cartão, um exercício por tela. |
| Recuperação de erros | Toda alternativa errada explica o porquê e mostra a resposta; números aceitam uma segunda tentativa; a pergunta errada volta no fim da lição; falha ao carregar mostra "Tentar de novo". |
| Ajuda | Pistas em três degraus (pergunta, onde olhar, exemplo resolvido). |

**Estados vazios cobertos:** caderno sem lições, revisão sem perguntas, coleção sem conquistas, certificado incompleto, erro ao carregar.

**Textos PT/EN:** toda a interface e todo o conteúdo existem nos dois idiomas; o teste de ponta a ponta confere a versão em inglês do mapa.

## Fundo do mar (redesenho de 13/12/2026)

O jogo passou a acontecer embaixo d'água: tema escuro de água profunda (css/mar.css), cena do Arquivo submerso na tela inicial, mapa como descida de 12 zonas (do recife a 10 m até a fossa a 10.900 m), plâncton e bolhas ao fundo (js/jogo/mar.js) e um Octo novo, com tentáculos de verdade e ventosas.

- Contraste: todas as cores de texto foram refeitas para fundo escuro (texto #F6EAF1 e #D4C2DE, rosa #F9AFC9, turquesa #8BE3DB, âmbar #F7CD82). O axe (WCAG 2.2 AA) passou com 0 problemas nas 36 telas, computador e celular.
- Reduzir movimento: com a preferência do sistema ou o ajuste do jogo, o plâncton vira um quadro parado, as animações SMIL dos tentáculos são retiradas do SVG e as animações de CSS (peixes, raios de luz, algas, transição de mergulho) ficam desligadas.
- A cena e as silhuetas de cada zona são decorativas (aria-hidden); o estado real (quantas câmaras acesas, profundidade, lições abertas) está em texto na legenda e no mapa.
- Cadeados viraram ícones SVG em vez de emoji, para ficarem iguais em todo sistema; o estado "Conclua a anterior para abrir" continua escrito.
- Profundidade de cada zona aparece no cabo de descida e também em texto oculto para leitor de tela dentro do título do mundo.
- Alto contraste: o ajuste continua valendo no tema escuro (tinta secundária vira a principal, bordas mais claras).

## Mundos 05 a 12 (22/12/2026)

Seis bancadas novas, todas operáveis só com teclado e com texto equivalente para leitor de tela:

- **Pilha e fila**: botões “Empilhar/Enfileirar X” e “Desempilhar/Atender X” dizem exatamente o que vai acontecer; a ordem de saída e a meta ficam escritas; erro explica e oferece recomeçar.
- **Hash**: cada balde é um botão com o conteúdo no nome acessível (“Balde 3, já tem CORAL”); a corrente aparece em texto.
- **Barras**: cada barra é um botão com posição e valor; a marcada usa `aria-pressed`, além da cor; o resultado de cada troca é anunciado.
- **Intercalar**: um botão “Pegar X” por metade; erro explica qual frente é menor.
- **Percurso (árvores e grafos)**: os nós são botões HTML sobre o desenho (o SVG das ligações é decorativo); “Ligações em texto” lista os vizinhos de cada nó, com pesos; a ordem já tocada fica escrita.
- **Mochila**: caixas de seleção nativas; peso e valor somados em texto, com aviso quando passa da capacidade.

O axe (WCAG 2.2 AA) passou com 0 problemas também nessas bancadas, em computador e celular (testes/acessibilidade.mjs agora abre uma lição de cada tipo). O teste de ponta a ponta (testes/jogo.mjs) joga todas as lições e desafios até o fim (61 desde a missão das quatro rotas).

## Octópolis, o nível avançado (25/12/2026)

Telas novas: a cidade, a missão (planta, etapas, resultado), a missão fechada, "A língua do arquivo" e a rua das construções na Coleção. O teste `testes/octopolis_tela.mjs` abre todas elas em computador, celular emulado e 320 px de largura, com respostas certas e erradas, e passa o axe em cada uma. Resultado: 0 problemas, nenhuma rolagem lateral da página e nenhum botão menor que 24 px.

- **Editor:** é um campo de texto nativo com as cores desenhadas por baixo. Tab recua a linha. Para sair pelo teclado, Esc e depois Tab, como diz o aviso ligado ao campo. Ctrl + Enter confere.
- **Passo a passo:** os botões têm nome, e o cursor é um controle nativo que diz "passo 4 de 23". A linha, as variáveis e a pilha de chamadas ficam em texto. Listas e tabelas são listas e tabelas de verdade, e os desenhos de árvore e grafo têm descrição.
- **Resultado:** aparece numa região viva. Cada prova traz sinal e texto (passou, não passou, não chegou a rodar), além da cor.
- **Medida do trabalho:** as barras repetem números que estão escritos ao lado.
- **Reduzir movimento:** a construção acende sem animação. O botão Tocar continua disponível, porque só anda quando a pessoa pede.
- **Tela estreita:** abaixo de 410 px, a etiqueta de XP sai da barra do topo, que passava da tela. O número continua no cartão da jornada.

## O que ainda falta

1. **Leitor de tela de verdade:** testar com NVDA, VoiceOver e TalkBack, principalmente as bancadas de rastreio e de lista encadeada e o editor de Octópolis.
2. **Teste com pessoas**, incluindo quem usa só teclado, ampliação de tela ou leitor de tela.
3. **Celular real**, com teclado virtual e zoom do navegador (o teste foi emulado).
4. **Modo escuro:** o jogo usa só o tema claro.

## Como rodar

```
python3 -m http.server 8765
npm i --no-save playwright axe-core
node testes/acessibilidade.mjs http://localhost:8765/
```

## Missão das quatro rotas (bancada da grade, 01/01/2027)

- Cada gaveta é um botão com nome completo (“Gaveta linha 1, coluna 2, a 6ª aberta”); as setas andam pela parede (Home e End vão ao começo e ao fim da linha) e Enter ou Espaço abre.
- A ordem aparece em número na gaveta e em texto embaixo, não só na luz; a linha do pseudocódigo em destaque tem `aria-current`.
- Depois de dois toques errados, a dica diz em texto qual é a próxima gaveta, além de acendê-la.
- “Rever a rota” não tira o foco do botão e, com movimento reduzido, mostra a rota inteira de uma vez.
