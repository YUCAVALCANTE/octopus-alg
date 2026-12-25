# Como contribuir

1. Abra uma issue contando o que quer mudar (erro de conteúdo, tradução, acessibilidade, ideia de lição).
2. Faça um fork, crie uma branch com nome descritivo e mande um pull request para a `main`.
3. Onde fica cada coisa:
   - lições e desafios: `ferramentas/gerar_conteudo.py` (rode `python3 ferramentas/gerar_conteudo.py` para regravar `conteudo/`);
   - textos da ementa: `ferramentas/conteudo.py`, e o HTML do jogo e da ementa: `ferramentas/gerar_pagina.py` (rode `python3 ferramentas/gerar_pagina.py`);
   - páginas de aula: `python3 ferramentas/gerar_aulas.py`;
   - missões de Octópolis (nível avançado): um arquivo por missão em `ferramentas/octopolis/`; rode `python3 ferramentas/gerar_avancado.py` e depois `python3 ferramentas/gerar_pagina.py`. A tela, o interpretador e as provas ficam em `js/octopolis/` e `css/octopolis.css`;
   - o jogo: `js/jogo/` e `css/jogo.css`.
4. Sirva a pasta (`python3 -m http.server 8765`), instale `npm i --no-save playwright axe-core` e rode `node testes/e2e.js`, `node testes/jogo.mjs` e `node testes/acessibilidade.mjs`. Se mexeu em Octópolis, rode também `node testes/octopolis.mjs`, `python3 testes/octopolis_python.py` e `node testes/octopolis_tela.mjs`. Os checks `conteudo` e `octopolis` do CI precisam passar.

Regras de conteúdo: todo texto em português e inglês; começar fácil e subir aos poucos; três pistas por exercício (pergunta, onde olhar, exemplo resolvido); toda bancada com previsão antes de mexer quando fizer sentido; cor nunca como único sinal; tudo jogável só com teclado; linguagem simples, sem exigir programação. Em Octópolis, toda etapa traz solução, erros típicos com resposta própria e ao menos uma prova que os reprove. O currículo segue o GDD do Octopus.alg no hub da Code Fauna: mudanças de currículo começam lá.

Ao contribuir, você concorda em licenciar o código sob AGPL-3.0 e o conteúdo sob CC BY-NC-SA 4.0.
