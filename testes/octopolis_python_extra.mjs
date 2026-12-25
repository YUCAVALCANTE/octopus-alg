// Programas curtos que só servem para testar a tradução: cada um guarda uma diferença entre o pseudocódigo e o Python.
// [nome, código, função, listas de argumentos, trecho que precisa aparecer na tradução]
export const EXTRAS = [
  ['soma de listas não mexe na original', 'função f(v, w):\n  a ← v\n  v ← v + w\n  a ← a + [9]\n  devolva [a, v]', 'f', [[[1, 2], [3]]], 'v = v + w'],
  ['lista local somada', 'função f(v):\n  a ← copie(v); b ← a\n  a ← a + v\n  devolva [a, b]', 'f', [[[1, 2]]], 'a = a + v'],
  ['comparação em cadeia', 'função f(i, n):\n  devolva 0 ≤ i < n ≤ 9', 'f', [[3, 5], [5, 5], [1, 12], [-1, 3]], '0 <= i < n <= 9'],
  ['lista como chave de mapa', 'função f(a, b):\n  m ← mapa(); k ← [a, b]\n  m[[a, b]] ← 7; m[k] ← m[k] + 1\n  se [a, b] em m e não ([b, a] em m): devolva m[k]\n  devolva 0', 'f', [[1, 2], [2, 2]], 'm[(a, b)] = 7'],
  ['lista em conjunto', 'função f(a, b):\n  c ← conjunto(); k ← [a, b]\n  acrescente(c, [a, b]); acrescente(c, k)\n  devolva [tamanho(c), k em c, [b, a] em c]', 'f', [[1, 2], [2, 2]], 'c.add((a, b))'],
  ['memória passada como parâmetro', 'função g(i, j, memo):\n  se i = 0 ou j = 0: devolva 1\n  chave ← [i, j]\n  se chave em memo: devolva memo[chave]\n  r ← g(i - 1, j, memo) + g(i, j - 1, memo)\n  memo[chave] ← r\n  devolva r\n\nfunção f(n):\n  devolva g(n, n, mapa())', 'f', [[0], [6]], 'tuple(chave) in memo'],
  ['lista dentro de lista continua lista', 'função f(v, x):\n  devolva [[x, 1] em v, [1, x] em v]', 'f', [[[[1, 2], [3, 1]], 3]], '[x, 1] in v'],
  ['o último, o resto e o vazio', 'função f(v):\n  s ← []\n  enquanto tamanho(v) > 0:\n    acrescente(s, v[tamanho(v) - 1])\n    v ← pedaço(v, 0, tamanho(v) - 2)\n  devolva s', 'f', [[[1, 2, 3]], [[]]], 'v[-1]'],
  ['verdadeiro e nada', 'função f(a):\n  se a = verdadeiro: devolva 1\n  se a ≠ nada: devolva 2\n  devolva 3', 'f', [[true], [false], [null]], 'a is True'],
  ['ver a frente da fila e do heap', 'função f(v):\n  q ← fila(v); h ← heap()\n  para cada x em v: ponha(h, x, x)\n  devolva [q[0], h[0][0], retire_frente(q), tire_menor(h)[1]]', 'f', [[[5, 2, 8]]], 'h[0][0]'],
  ['divisão de negativos', 'função f(a, b):\n  devolva [a div b, a mod b, 0 - a, -(a + b)]', 'f', [[-7, 2], [7, -2]], '//'],
];
