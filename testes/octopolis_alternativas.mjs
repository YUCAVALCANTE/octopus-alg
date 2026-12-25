// Soluções que outra pessoa escreveria, em português: caminhos certos diferentes do oficial precisam passar, mesmo com
// constante maior; caminhos certos e lentos (ou que gastam memória demais) precisam cair no custo, e não na resposta.
// A chave é a etapa; `passa` e `cai` são listas de programas. `vale` e `fraco` são invariantes.
export const ALTERNATIVAS = {
  'a01.1': {
    passa: [`
função primeira(v, alvo):
  ini ← -1; fim ← tamanho(v)
  enquanto fim - ini > 1:
    meio ← ini + (fim - ini) div 2
    se v[meio] ≥ alvo: fim ← meio
    senão: ini ← meio
  se fim < tamanho(v) e v[fim] = alvo: devolva fim
  devolva -1`, `
função busca(v, alvo, ini, fim):
  se ini > fim: devolva -1
  meio ← (ini + fim) div 2
  se v[meio] < alvo: devolva busca(v, alvo, meio + 1, fim)
  se v[meio] > alvo: devolva busca(v, alvo, ini, meio - 1)
  antes ← busca(v, alvo, ini, meio - 1)
  se antes = -1: devolva meio
  devolva antes

função primeira(v, alvo):
  devolva busca(v, alvo, 0, tamanho(v) - 1)`],
    cai: [`
função primeira(v, alvo):
  para i de 0 até tamanho(v) - 1:
    se v[i] = alvo: devolva i
  devolva -1`],
  },
  'a01.2': {
    vale: ['(ini ≤ 0 ou v[ini - 1] < x) e (fim ≥ tamanho(v) ou x ≤ v[fim])', 'não (ini > 0 e v[ini - 1] ≥ x) e não (fim < tamanho(v) e v[fim] < x)', '(fim = tamanho(v) ou não (v[fim] < x)) e (ini = 0 ou não (v[ini - 1] ≥ x))', '0 ≤ ini ≤ fim ≤ tamanho(v) e (ini = 0 ou v[ini - 1] < x) e (fim = tamanho(v) ou v[fim] ≥ x)  # nada antes, tudo depois'],
    fraco: ['ini ≤ fim', 'verdadeiro', 'ini = 0 ou v[ini - 1] < x'],
  },
  'a01.3': {
    passa: [`
função quantos_entre(v, a, b):
  ini ← 0; fim ← tamanho(v)
  enquanto ini < fim:
    m ← (ini + fim) div 2
    se v[m] < a: ini ← m + 1
    senão: fim ← m
  de ← ini; fim ← tamanho(v)
  enquanto ini < fim:
    m ← (ini + fim) div 2
    se v[m] ≤ b: ini ← m + 1
    senão: fim ← m
  devolva ini - de`],
    cai: [`
função quantos_entre(v, a, b):
  q ← 0
  para cada x em v:
    se a ≤ x ≤ b: q ← q + 1
  devolva q`],
  },
  'a01.4': {
    passa: [`
função cabe(tanques, q, horas):
  t ← 0
  para cada x em tanques: t ← t + (x + q - 1) div q
  devolva t ≤ horas

função vazao_minima(tanques, horas):
  q ← 1
  enquanto não cabe(tanques, q, horas): q ← 2 × q
  baixo ← q div 2
  enquanto q - baixo > 1:
    m ← (q + baixo) div 2
    se cabe(tanques, m, horas): q ← m
    senão: baixo ← m
  devolva q`],
    cai: [`
função vazao_minima(tanques, horas):
  q ← 1
  repita 10000000 vezes:
    t ← 0
    para cada x em tanques: t ← t + teto(x / q)
    se t ≤ horas: devolva q
    q ← q + 1`],
  },
  'a02.1': {
    passa: [`
função par(v, alvo):
  j ← tamanho(v) - 1
  para i de 0 até tamanho(v) - 1:
    enquanto j > i e v[i] + v[j] > alvo: j ← j - 1
    se j ≤ i: devolva []
    se v[i] + v[j] = alvo: devolva [i, j]
  devolva []`],
    cai: [`
função par(v, alvo):
  onde ← mapa()
  para i de 0 até tamanho(v) - 1:
    se alvo - v[i] em onde: devolva [onde[alvo - v[i]], i]
    onde[v[i]] ← i
  devolva []`],
  },
  'a02.2': {
    passa: [`
função maior_sem_repetir(s):
  conta ← mapa(); ini ← 0; melhor ← 0; fim ← 0
  enquanto fim < tamanho(s):
    c ← s[fim]
    se não (c em conta): conta[c] ← 0
    conta[c] ← conta[c] + 1
    enquanto conta[c] > 1:
      conta[s[ini]] ← conta[s[ini]] - 1
      ini ← ini + 1
    se fim - ini + 1 > melhor: melhor ← fim - ini + 1
    fim ← fim + 1
  devolva melhor`],
  },
  'a02.3': {
    passa: [`
função menor_trecho(v, alvo):
  n ← tamanho(v); i ← 0; j ← 0; s ← 0; melhor ← n + 1
  enquanto verdadeiro:
    se s ≥ alvo:
      melhor ← mínimo(melhor, j - i)
      s ← s - v[i]; i ← i + 1
    senão se j < n:
      s ← s + v[j]; j ← j + 1
    senão: pare
  se melhor > n: devolva 0
  devolva melhor`],
    cai: [`
função menor_trecho(v, alvo):
  p ← [0]
  para cada x em v: acrescente(p, p[tamanho(p) - 1] + x)
  melhor ← 0; i ← 0
  para j de 1 até tamanho(v):
    enquanto p[j] - p[i] ≥ alvo:
      se melhor = 0 ou j - i < melhor: melhor ← j - i
      i ← i + 1
  devolva melhor`],
  },
  'a02.5': {
    passa: [`
função maior_tanque(paredes):
  i ← 0; j ← tamanho(paredes) - 1; melhor ← 0
  enquanto i < j:
    baixa ← mínimo(paredes[i], paredes[j])
    melhor ← máximo(melhor, baixa × (j - i))
    enquanto i < j e paredes[i] ≤ baixa: i ← i + 1
    enquanto i < j e paredes[j] ≤ baixa: j ← j - 1
  devolva melhor`],
  },
  'a03.1': {
    passa: [`
função prefixos(v):
  p ← lista(tamanho(v) + 1, 0)
  para i de 1 até tamanho(v):
    p[i] ← p[i - 1] + v[i - 1]
  devolva p`, `
função prefixos(v):
  p ← [0]
  para cada x em v:
    acrescente(p, p[tamanho(p) - 1] + x)
  devolva p`],
  },
  'a03.2': {
    passa: [`
função somas(v, consultas):
  ate ← []; s ← 0
  para cada x em v:
    s ← s + x
    acrescente(ate, s)
  saida ← []
  para cada c em consultas:
    a ← c[0]; b ← c[1]
    r ← ate[b]
    se a > 0: r ← r - ate[a - 1]
    acrescente(saida, r)
  devolva saida`],
  },
  'a03.3': {
    passa: [`
função visitas(n, reservas):
  muda ← mapa()
  para cada a, b, x em reservas:
    se não (a em muda): muda[a] ← 0
    se não (b + 1 em muda): muda[b + 1] ← 0
    muda[a] ← muda[a] + x
    muda[b + 1] ← muda[b + 1] - x
  dias ← []; agora ← 0
  para i de 0 até n - 1:
    se i em muda: agora ← agora + muda[i]
    acrescente(dias, agora)
  devolva dias`],
  },
  'a03.5': {
    passa: [`
função trechos_com_soma(v, alvo):
  p ← [0]
  para cada x em v: acrescente(p, p[tamanho(p) - 1] + x)
  vistos ← mapa(); q ← 0
  para cada s em p:
    falta ← s - alvo
    se falta em vistos: q ← q + vistos[falta]
    se s em vistos: vistos[s] ← vistos[s] + 1
    senão: vistos[s] ← 1
  devolva q`],
    cai: [`
função trechos_com_soma(v, alvo):
  q ← 0
  para i de 0 até tamanho(v) - 1:
    s ← 0
    para j de i até tamanho(v) - 1:
      s ← s + v[j]
      se s = alvo: q ← q + 1
  devolva q`],
  },
  'a04.2': {
    passa: [`
função segundo(v):
  dif ← conjunto(v)
  se tamanho(dif) < 2: devolva nada
  m ← máximo(v); r ← nada
  para cada x em dif:
    se x ≠ m e (r = nada ou x > r): r ← x
  devolva r`],
  },
  'a04.3': {
    passa: [`
função junte(a, b):
  fa ← fila(a); fb ← fila(b); saida ← []
  enquanto tamanho(fa) + tamanho(fb) > 0:
    se tamanho(fb) = 0 ou (tamanho(fa) > 0 e fa[0] ≤ fb[0]): acrescente(saida, retire_frente(fa))
    senão: acrescente(saida, retire_frente(fb))
  devolva saida`],
    cai: [`
função junte(a, b):
  saida ← copie(a)
  para cada x em b:
    i ← tamanho(saida)
    enquanto i > 0 e saida[i - 1] > x: i ← i - 1
    insira(saida, i, x)
  devolva saida`],
  },
  'a04.4': { vale: ['maiores(v, k, i - 1, p) e menores(v, 0, k - 1, p)', '(menores(v, 0, k - 1, p) = verdadeiro) e maiores(v, k, i - 1, p)', '0 ≤ k ≤ i e menores(v, 0, k - 1, p) e maiores(v, k, i - 1, p)'], fraco: ['menores(v, 0, k - 1, p)', 'k ≤ i'] },
  'a04.6': {
    passa: [`
função mdc(a, b):
  enquanto b ≠ 0: a, b ← b, a mod b
  devolva a

função gire(v, k):
  n ← tamanho(v)
  se n = 0: devolva v
  k ← k mod n
  repita_de ← mdc(n, k)
  para c de 0 até repita_de - 1:
    guarda ← v[c]; i ← c
    repita n div repita_de - 1 vezes:
      de ← (i - k) mod n
      v[i] ← v[de]
      i ← de
    v[i] ← guarda
  devolva v`],
    cai: [`
função gire(v, k):
  n ← tamanho(v)
  se n = 0: devolva v
  c ← copie(v)
  para i de 0 até n - 1: v[(i + k) mod n] ← c[i]
  devolva v`, `
função gire(v, k):
  se tamanho(v) = 0: devolva v
  repita k mod tamanho(v) vezes: insira(v, 0, retire(v))
  devolva v`],
  },
  'a05.1': {
    passa: [`
função suba(h, i):
  se i = 0: devolva h
  pai ← (i - 1) div 2
  se h[i] < h[pai]:
    troque(h, i, pai)
    devolva suba(h, pai)
  devolva h`, `
função suba(h, i):
  x ← h[i]
  enquanto i > 0 e h[(i - 1) div 2] > x:
    h[i] ← h[(i - 1) div 2]
    i ← (i - 1) div 2
  h[i] ← x
  devolva h`],
  },
  'a05.2': {
    passa: [`
função desca(h, i, n):
  e ← 2 × i + 1; d ← 2 × i + 2; m ← i
  se e < n e h[e] < h[m]: m ← e
  se d < n e h[d] < h[m]: m ← d
  se m = i: devolva h
  troque(h, i, m)
  devolva desca(h, m, n)`],
  },
  'a05.3': {
    passa: [`
função desca(h, i, n):
  e ← 2 × i + 1; d ← 2 × i + 2; m ← i
  se e < n e h[e] < h[m]: m ← e
  se d < n e h[d] < h[m]: m ← d
  se m ≠ i:
    troque(h, i, m)
    desca(h, m, n)
  devolva h

função monte(v):
  i ← tamanho(v) - 1
  enquanto i ≥ 0:
    desca(v, i, tamanho(v))
    i ← i - 1
  devolva v`],
    cai: [`
função monte(v):
  para k de 1 até tamanho(v) - 1:
    i ← k
    enquanto i > 0 e v[i] < v[(i - 1) div 2]:
      troque(v, i, (i - 1) div 2)
      i ← (i - 1) div 2
  devolva v`],
  },
  'a05.4': {
    passa: [`
função maiores(v, k):
  h ← heap()
  para cada x em v:
    se tamanho(h) < k: ponha(h, x, nada)
    senão se k > 0 e x > h[0][0]:
      tire_menor(h)
      ponha(h, x, nada)
  r ← []
  enquanto tamanho(h) > 0: acrescente(r, tire_menor(h)[0])
  devolva invertida(r)`, `
função maiores(v, k):
  r ← []
  para cada x em v:
    i ← tamanho(r)
    enquanto i > 0 e r[i - 1] < x: i ← i - 1
    se i < k:
      insira(r, i, x)
      se tamanho(r) > k: retire(r)
  devolva r`],
    cai: [`
função maiores(v, k):
  h ← heap(); r ← []
  para cada x em v: ponha(h, -x, x)
  enquanto tamanho(r) < k e tamanho(h) > 0: acrescente(r, tire_menor(h)[1])
  devolva r`],
  },
  'a07.1': {
    passa: [`
função ordene(v, k):
  baldes ← []
  repita k vezes: acrescente(baldes, [])
  para cada x em v: acrescente(baldes[x], x)
  saida ← []
  para cada b em baldes:
    para cada x em b: acrescente(saida, x)
  devolva saida`, `
função ordene(v, k):
  q ← mapa(); saida ← []
  para cada x em v:
    se x em q: q[x] ← q[x] + 1
    senão: q[x] ← 1
  para x de 0 até k - 1:
    se x em q:
      repita q[x] vezes: acrescente(saida, x)
  devolva saida`],
    cai: [`
função ordene(v, k):
  saida ← []
  para x de 0 até k - 1:
    para cada y em v:
      se y = x: acrescente(saida, y)
  devolva saida`],
  },
  'a07.3': {
    passa: [`
função por_prioridade(pedidos, k):
  ini ← lista(k + 1, 0)
  para cada p em pedidos: ini[p[0] + 1] ← ini[p[0] + 1] + 1
  para i de 1 até k: ini[i] ← ini[i] + ini[i - 1]
  saida ← lista(tamanho(pedidos), nada)
  para cada p em pedidos:
    saida[ini[p[0]]] ← p
    ini[p[0]] ← ini[p[0]] + 1
  devolva saida`],
  },
  'a07.5': {
    passa: [`
função ordene_codigos(v):
  peso ← 1
  repita 6 vezes:
    c ← lista(11, 0)
    para cada x em v: c[(x div peso) mod 10 + 1] ← c[(x div peso) mod 10 + 1] + 1
    para d de 1 até 10: c[d] ← c[d] + c[d - 1]
    s ← lista(tamanho(v), 0)
    para cada x em v:
      d ← (x div peso) mod 10
      s[c[d]] ← x
      c[d] ← c[d] + 1
    v ← s; peso ← peso × 10
  devolva v`, `
função ordene_codigos(v):
  se tamanho(v) ≤ 1: devolva v
  meio ← tamanho(v) div 2
  a ← ordene_codigos(pedaço(v, 0, meio - 1)); b ← ordene_codigos(pedaço(v, meio, tamanho(v) - 1))
  s ← []; i ← 0; j ← 0
  enquanto i < tamanho(a) ou j < tamanho(b):
    se j = tamanho(b) ou (i < tamanho(a) e a[i] ≤ b[j]):
      acrescente(s, a[i]); i ← i + 1
    senão:
      acrescente(s, b[j]); j ← j + 1
  devolva s`],
    cai: [`
função ordene_codigos(v):
  q ← lista(1000000, 0); s ← []
  para cada x em v: q[x] ← q[x] + 1
  para x de 0 até 999999:
    repita q[x] vezes: acrescente(s, x)
  devolva s`],
  },
  'a08.1': {
    passa: [`
função primeiro_repetido(v):
  vistos ← mapa()
  para i de 0 até tamanho(v) - 1:
    se v[i] em vistos: devolva v[i]
    vistos[v[i]] ← verdadeiro
  devolva nada`],
  },
  'a08.2': {
    passa: [`
função ultimo_da_roda(n, k):
  prox ← []
  para i de 0 até n - 1: acrescente(prox, (i + 1) mod n)
  antes ← n - 1; restam ← n
  enquanto restam > 1:
    repita k - 1 vezes: antes ← prox[antes]
    prox[antes] ← prox[prox[antes]]
    restam ← restam - 1
  devolva prox[antes]`],
  },
  'a08.4': {
    passa: [`
função mais_frequentes(avisos, k):
  conta ← mapa()
  para cada a em avisos:
    se a em conta: conta[a] ← conta[a] + 1
    senão: conta[a] ← 1
  h ← heap(); r ← []
  para cada a em chaves(conta): ponha(h, [-conta[a], a], a)
  enquanto tamanho(r) < k e tamanho(h) > 0: acrescente(r, tire_menor(h)[1])
  devolva r`, `
função mais_frequentes(avisos, k):
  v ← ordenada(avisos); pares ← []; i ← 0
  enquanto i < tamanho(v):
    j ← i
    enquanto j < tamanho(v) e v[j] = v[i]: j ← j + 1
    acrescente(pares, [i - j, v[i]])
    i ← j
  r ← []
  para cada q, a em ordenada(pares):
    se tamanho(r) < k: acrescente(r, a)
  devolva r`],
  },
  'a08.5': {
    passa: [`
função acertos(cap, pedidos):
  # fila de usos, com carimbo: o uso antigo é descartado quando chega à frente
  ultimo ← mapa(); usos ← fila(); dentro ← 0; total ← 0; t ← 0
  para cada p em pedidos:
    t ← t + 1
    se p em ultimo: total ← total + 1
    senão:
      se dentro = cap:
        saiu ← falso
        enquanto não saiu:
          x, quando ← retire_frente(usos)
          se x em ultimo e ultimo[x] = quando:
            remova(ultimo, x); saiu ← verdadeiro
      senão: dentro ← dentro + 1
    ultimo[p] ← t
    acrescente(usos, [p, t])
  devolva total`, `
função acertos(cap, pedidos):
  # lista duplamente encadeada com sentinela, em dois mapas
  prox ← mapa(); ant ← mapa(); prox["fim"] ← "fim"; ant["fim"] ← "fim"
  q ← 0; total ← 0
  para cada p em pedidos:
    se p em prox:
      total ← total + 1
      prox[ant[p]] ← prox[p]; ant[prox[p]] ← ant[p]
    senão:
      se q = cap:
        velho ← prox["fim"]
        prox["fim"] ← prox[velho]; ant[prox[velho]] ← "fim"
        remova(prox, velho); remova(ant, velho)
      senão: q ← q + 1
    u ← ant["fim"]
    prox[u] ← p; ant[p] ← u; prox[p] ← "fim"; ant["fim"] ← p
  devolva total`],
  },
  'a09.3': {
    passa: [`
função raiz_curta(pai, i):
  se pai[i] = i: devolva i
  pai[i] ← raiz_curta(pai, pai[i])
  devolva pai[i]`],
  },
  'a09.4': {
    passa: [`
função redes(n, cabos):
  viz ← []
  repita n vezes: acrescente(viz, [])
  para cada a, b em cabos:
    acrescente(viz[a], b); acrescente(viz[b], a)
  visto ← conjunto(); q ← 0
  para s de 0 até n - 1:
    se não (s em visto):
      q ← q + 1; acrescente(visto, s); f ← fila([s])
      enquanto tamanho(f) > 0:
        x ← retire_frente(f)
        para cada y em viz[x]:
          se não (y em visto): acrescente(visto, y); acrescente(f, y)
  devolva q`],
    cai: [`
função redes(n, cabos):
  g ← []
  para i de 0 até n - 1: acrescente(g, i)
  q ← n
  para cada a, b em cabos:
    x ← g[a]; y ← g[b]
    se x ≠ y:
      q ← q - 1
      para i de 0 até n - 1:
        se g[i] = x: g[i] ← y
  devolva q`],
  },
  'a09.5': {
    passa: [`
função ligadas(n, cabos, q):
  viz ← []
  repita n vezes: acrescente(viz, [])
  para i de 0 até q - 1:
    a, b ← cabos[i]
    acrescente(viz[a], b); acrescente(viz[b], a)
  visto ← lista(n, falso); visto[0] ← verdadeiro; pilha ← [0]; achadas ← 1
  enquanto tamanho(pilha) > 0:
    x ← retire(pilha)
    para cada y em viz[x]:
      se não visto[y]:
        visto[y] ← verdadeiro; achadas ← achadas + 1
        acrescente(pilha, y)
  devolva achadas = n

função quando_conecta(n, cabos):
  se não ligadas(n, cabos, tamanho(cabos)): devolva -1
  ini ← 0; fim ← tamanho(cabos)
  enquanto ini < fim:
    m ← (ini + fim) div 2
    se ligadas(n, cabos, m): fim ← m
    senão: ini ← m + 1
  devolva ini`],
  },
  'a10.2': {
    passa: [`
função rede_minima(n, arestas):
  viz ← []
  repita n vezes: acrescente(viz, [])
  para cada c, a, b em arestas:
    acrescente(viz[a], [b, c]); acrescente(viz[b], [a, c])
  dentro ← lista(n, falso); h ← heap(); ponha(h, 0, 0); total ← 0
  enquanto tamanho(h) > 0:
    c, x ← tire_menor(h)
    se não dentro[x]:
      dentro[x] ← verdadeiro; total ← total + c
      para cada y, w em viz[x]:
        se não dentro[y]: ponha(h, w, y)
  devolva total`, `
função rede_minima(n, arestas):
  g ← []; grupos ← []
  para i de 0 até n - 1:
    acrescente(g, i); acrescente(grupos, [i])
  total ← 0
  para cada c, a, b em ordenada(arestas):
    x ← g[a]; y ← g[b]
    se x ≠ y:
      total ← total + c
      se tamanho(grupos[x]) > tamanho(grupos[y]): x, y ← y, x
      para cada i em grupos[x]:
        g[i] ← y; acrescente(grupos[y], i)
  devolva total`],
  },
  'a10.5': {
    passa: [`
função com_geradores(n, arestas, k):
  viz ← []
  repita n vezes: acrescente(viz, [])
  para cada c, a, b em arestas:
    acrescente(viz[a], [b, c]); acrescente(viz[b], [a, c])
  dentro ← conjunto(); h ← heap(); ponha(h, 0, 0); usados ← []
  enquanto tamanho(h) > 0:
    c, x ← tire_menor(h)
    se não (x em dentro):
      acrescente(dentro, x)
      se x ≠ 0: acrescente(usados, c)
      para cada y, w em viz[x]: ponha(h, w, y)
  usados ← ordenada(usados); total ← 0
  para i de 0 até tamanho(usados) - k: total ← total + usados[i]
  devolva total`],
  },
  'a11.2': {
    passa: [`
função distancias(n, arestas, origem):
  dist ← lista(n, infinito); dist[origem] ← 0; mudou ← verdadeiro
  enquanto mudou:
    mudou ← falso
    para cada w, a, b em arestas:
      se dist[a] ≠ infinito e dist[a] + w < dist[b]:
        dist[b] ← dist[a] + w; mudou ← verdadeiro
  devolva dist`, `
função distancias(n, arestas, origem):
  viz ← []
  repita n vezes: acrescente(viz, [])
  para cada w, a, b em arestas: acrescente(viz[a], [b, w])
  dist ← lista(n, infinito); dist[origem] ← 0
  f ← fila([origem]); na ← lista(n, falso)
  enquanto tamanho(f) > 0:
    a ← retire_frente(f); na[a] ← falso
    para cada b, w em viz[a]:
      se dist[a] + w < dist[b]:
        dist[b] ← dist[a] + w
        se não na[b]: na[b] ← verdadeiro; acrescente(f, b)
  devolva dist`],
  },
  'a11.5': {
    cai: [`
função ha_lucro(taxas):
  n ← tamanho(taxas)
  para s de 0 até n - 1:
    tenho ← lista(n, 0); tenho[s] ← 1
    repita n vezes:
      para i de 0 até n - 1:
        para j de 0 até n - 1:
          se tenho[i] × taxas[i][j] > tenho[j] × 1.000000001: tenho[j] ← tenho[i] × taxas[i][j]
    se tenho[s] > 1.000000001: devolva verdadeiro
  devolva falso`],
    passa: [`
função ha_lucro(taxas):
  n ← tamanho(taxas); m ← []
  para cada l em taxas: acrescente(m, copie(l))
  para k de 0 até n - 1:
    para i de 0 até n - 1:
      para j de 0 até n - 1:
        se m[i][k] × m[k][j] > m[i][j]: m[i][j] ← m[i][k] × m[k][j]
    para i de 0 até n - 1:
      se m[i][i] > 1 + 1 / 1000000000: devolva verdadeiro
  devolva falso`],
  },
  'a12.3': {
    passa: [`
função potencia(b, e, m):
  se e = 0: devolva 1 mod m
  se e mod 2 = 1: devolva (b mod m) × potencia(b, e - 1, m) mod m
  devolva potencia(b × b mod m, e div 2, m)`],
  },
  'a12.4': { vale: ['elevado(b0, e0) = r × elevado(b, e)', 'elevado(b, e) × r = elevado(b0, e0)', 'elevado(b0, e0) - r × elevado(b, e) = 0', 'r = elevado(b0, e0) / elevado(b, e)', 'r × elevado(b, e) = elevado(b0, e0) e e ≥ 0'], fraco: ['r ≥ 1', 'e ≥ 0'] },
  'a12.5': {
    passa: [`
função inversoes(v):
  # árvore de Fenwick sobre a posição de cada valor na ordem
  ordem ← mapa(); q ← 0
  para cada x em ordenada(v):
    se não (x em ordem):
      q ← q + 1; ordem[x] ← q
  t ← lista(q + 1, 0); total ← 0; vistos ← 0
  para cada x em v:
    i ← ordem[x]; menores ← 0
    enquanto i > 0:
      menores ← menores + t[i]
      p ← 1
      enquanto i mod (2 × p) = 0: p ← 2 × p
      i ← i - p
    total ← total + vistos - menores
    vistos ← vistos + 1
    i ← ordem[x]
    enquanto i ≤ q:
      t[i] ← t[i] + 1
      p ← 1
      enquanto i mod (2 × p) = 0: p ← 2 × p
      i ← i + p
  devolva total`],
  },
  'a12.6': {
    passa: [`
função kesimo(v, k):
  v ← copie(v); a ← 0; b ← tamanho(v) - 1
  enquanto verdadeiro:
    p ← v[(a + b) div 2]; i ← a; m ← a; j ← b
    enquanto m ≤ j:
      se v[m] < p:
        troque(v, m, i); i ← i + 1; m ← m + 1
      senão se v[m] > p:
        troque(v, m, j); j ← j - 1
      senão: m ← m + 1
    se k < i: b ← i - 1
    senão se k > j: a ← j + 1
    senão: devolva p`],
    cai: [`
função junte(v):
  n ← tamanho(v)
  se n ≤ 1: devolva v
  a ← junte(pedaço(v, 0, n div 2 - 1)); b ← junte(pedaço(v, n div 2, n - 1))
  s ← []; i ← 0; j ← 0
  enquanto i < tamanho(a) ou j < tamanho(b):
    se j = tamanho(b) ou (i < tamanho(a) e a[i] ≤ b[j]):
      acrescente(s, a[i]); i ← i + 1
    senão:
      acrescente(s, b[j]); j ← j + 1
  devolva s

função kesimo(v, k):
  devolva junte(v)[k]`],
  },
  'a13.2': {
    passa: [`
função leve(itens, i, c, memo):
  se i = tamanho(itens): devolva 0
  se memo[i][c] ≠ nada: devolva memo[i][c]
  r ← leve(itens, i + 1, c, memo)
  se itens[i][0] ≤ c: r ← máximo(r, itens[i][1] + leve(itens, i + 1, c - itens[i][0], memo))
  memo[i][c] ← r
  devolva r

função mochila(itens, cap):
  devolva leve(itens, 0, cap, tabela(tamanho(itens), cap + 1, nada))`, `
função leve(itens, i, c, memo):
  se i = tamanho(itens): devolva 0
  chave ← [i, c]
  se chave em memo: devolva memo[chave]
  peso, valor ← itens[i]
  r ← leve(itens, i + 1, c, memo)
  se peso ≤ c:
    com ← valor + leve(itens, i + 1, c - peso, memo)
    se com > r: r ← com
  memo[chave] ← r
  devolva r

função mochila(itens, cap):
  devolva leve(itens, 0, cap, mapa())`],
  },
  'a13.4': {
    passa: [`
função resolva(a, b, i, j, memo):
  se i = tamanho(a) ou j = tamanho(b): devolva 0
  se memo[i][j] ≠ nada: devolva memo[i][j]
  se a[i] = b[j]: r ← 1 + resolva(a, b, i + 1, j + 1, memo)
  senão: r ← máximo(resolva(a, b, i + 1, j, memo), resolva(a, b, i, j + 1, memo))
  memo[i][j] ← r
  devolva r

função comum(a, b):
  devolva resolva(a, b, 0, 0, tabela(tamanho(a), tamanho(b), nada))`, `
função comum(a, b):
  antes ← lista(tamanho(b) + 1, 0)
  para cada x em a:
    agora ← [0]
    para j de 1 até tamanho(b):
      se x = b[j - 1]: acrescente(agora, antes[j - 1] + 1)
      senão: acrescente(agora, máximo(antes[j], agora[j - 1]))
    antes ← agora
  devolva antes[tamanho(b)]`],
  },
  'a14.4': {
    passa: [`
função melhor_volta(d):
  # Held-Karp: m[s][x] é o menor caminho que sai de 0, visita as grutas de s e termina em x
  n ← tamanho(d); tudo ← 1
  se n = 1: devolva 0
  repita n - 1 vezes: tudo ← 2 × tudo
  m ← tabela(tudo, n, infinito)
  bit ← [0]; b ← 1
  repita n - 1 vezes:
    acrescente(bit, b); b ← 2 × b
  para x de 1 até n - 1: m[bit[x]][x] ← d[0][x]
  para s de 1 até tudo - 1:
    para x de 1 até n - 1:
      se m[s][x] < infinito:
        para y de 1 até n - 1:
          se (s div bit[y]) mod 2 = 0:
            t ← s + bit[y]
            m[t][y] ← mínimo(m[t][y], m[s][x] + d[x][y])
  r ← infinito
  para x de 1 até n - 1: r ← mínimo(r, m[tudo - 1][x] + d[x][0])
  devolva r`],
  },
  'a15.2': {
    passa: [`
função cruze(a, b):
  tem ← conjunto(b); s ← []
  para cada x em a:
    se x em tem: acrescente(s, x)
  devolva s`],
  },
};
