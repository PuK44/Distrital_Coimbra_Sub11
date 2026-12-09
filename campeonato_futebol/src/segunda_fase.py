"""Segunda fase do Troféu Distrital Sub-11: apuramento dinâmico para os grupos A a E.

Cada série da 1.ª fase envia as equipas para os grupos conforme a classificação final:
  1.º-2.º -> Grupo A | 3.º-4.º -> Grupo B | 5.º-6.º -> Grupo C | 7.º-8.º -> Grupo D | restantes -> Grupo E

Uma equipa só é colocada num grupo quando isso é MATEMATICAMENTE certo, ou seja, quando em
qualquer combinação possível dos jogos em falta (incluindo adiados e não realizados) ela termina
dentro dos lugares desse grupo. O cálculo é exato e não usa estimativas:

* Pior caso de uma equipa T: T perde todos os jogos em falta. Conta-se como "acima" qualquer equipa
  que possa chegar a pontos >= aos de T, exceto se T ganhou o confronto direto a essa equipa de forma
  que lhe garanta ficar à frente em qualquer empate (ver `_domina_pior`).
* Melhor caso de T: T ganha todos os jogos em falta. Conta-se como "acima" só quem fica
  forçosamente com pontos > aos de T, ou com os mesmos pontos mas com vantagem garantida no
  confronto direto (ver `_domina_melhor`).
* Os jogos entre as outras equipas são resolvidos por pesquisa exaustiva com poda, por isso dois
  adversários que ainda jogam entre si nunca somam os dois a pontuação máxima.
* Empates em que o confronto direto não chega para decidir continuam a contar contra a equipa
  (conservador): só ficam decididos quando a série fecha.
"""
from datetime import date
from itertools import combinations

DATA_INICIO = date(2027, 1, 16)

GRUPOS = [
    {"letra": "A", "de": 1, "ate": 2, "formato": "8 equipas a 2 voltas · 14 jornadas"},
    {"letra": "B", "de": 3, "ate": 4, "formato": "8 equipas a 2 voltas · 14 jornadas"},
    {"letra": "C", "de": 5, "ate": 6, "formato": "8 equipas a 2 voltas · 14 jornadas"},
    {"letra": "D", "de": 7, "ate": 8, "formato": "8 equipas a 2 voltas · 14 jornadas"},
    {"letra": "E", "de": 9, "ate": None, "formato": "14 equipas a 1 volta · 13 jornadas"},
]

LIMITE_NOS = 60000   # limite de nós por pergunta; se for excedido assume-se o caso menos favorável à certeza


class _Orcamento(Exception):
    pass


class ApuramentoSerie:
    def __init__(self, serie):
        self.serie = serie
        self.ids = sorted(serie.equipas)
        self.n = len(self.ids)
        self.pts = {i: 0 for i in self.ids}
        self.dir = {}                        # pontos de (a) contra (b) num jogo já realizado: dir[(a, b)]
        self.rest = []                       # jogos por jogar: (casa, fora)
        for j in serie.jogos:
            c, f = j.equipa_casa, j.equipa_fora
            if c not in self.pts or f not in self.pts:
                continue
            if j.realizado:
                if j.golo_casa > j.golo_fora:
                    self.pts[c] += 3
                    self.dir[(c, f)], self.dir[(f, c)] = 3, 0
                elif j.golo_casa < j.golo_fora:
                    self.pts[f] += 3
                    self.dir[(c, f)], self.dir[(f, c)] = 0, 3
                else:
                    self.pts[c] += 1
                    self.pts[f] += 1
                    self.dir[(c, f)], self.dir[(f, c)] = 1, 1
            else:
                self.rest.append((c, f))
        self.jogos_de = {i: [k for k, g in enumerate(self.rest) if i in g] for i in self.ids}
        self._nos = 0
        self._memo = {}

    # ------------------------------------------------------------------ utilitários
    def _op(self, k, u):
        c, f = self.rest[k]
        return f if c == u else c

    def _limite(self):
        self._nos += 1
        if self._nos > LIMITE_NOS:
            raise _Orcamento()

    # ------------------------------------------------------------------ confronto direto
    def _domina_pior(self, t, u, pmin):
        """T (a perder todos os jogos em falta, a acabar com `pmin`) fica SEMPRE à frente de U se
        empatarem em pontos? Só se T ganhou o jogo com U e, em qualquer grupo de equipas empatadas
        com T e U, a mini-classificação continuar a favorecer T."""
        if self.dir.get((t, u)) != 3:
            return False
        soma = 0
        for v in self.ids:
            if v == t or v == u:
                continue
            base, livres = self.pts[v], 0
            for k in self.jogos_de[v]:
                if t in self.rest[k]:
                    base += 3                      # T perde: V ganha este jogo
                else:
                    livres += 1
            if not (base <= pmin <= base + 3 * livres):
                continue                           # V não pode empatar com T nesses pontos
            tv = self.dir.get((t, v), 0)           # jogo por jogar: T perde
            uv = self.dir.get((u, v), 3)           # jogo por jogar: U pode ganhar
            soma += min(0, tv - uv)
        return 3 + soma > 0

    def _domina_melhor(self, u, t, pmax):
        """U fica SEMPRE à frente de T (a ganhar todos os jogos em falta, a acabar com `pmax`) se
        empatarem em pontos? Só se U ganhou o jogo com T e a mini-classificação o favorecer sempre."""
        if self.dir.get((u, t)) != 3:
            return False
        soma = 0
        for v in self.ids:
            if v == t or v == u:
                continue
            base, livres = self.pts[v], 0           # V perde com T
            for k in self.jogos_de[v]:
                if t not in self.rest[k]:
                    livres += 1
            if not (base <= pmax <= base + 3 * livres):
                continue
            uv = self.dir.get((u, v), 0)           # jogo por jogar: U pode perder
            tv = self.dir.get((t, v), 3)           # jogo por jogar: T ganha
            soma += min(0, uv - tv)
        return 3 + soma > 0

    # ------------------------------------------------------------------ pior caso
    def _viavel_necessidade(self, S, need, rem):
        """Existe resultado dos jogos entre as equipas de S em que todas chegam à pontuação exigida?"""
        conj = set(S)
        internos = set()
        e = {}
        for u in S:
            fora = 0
            for k in rem[u]:
                if self._op(k, u) in conj:
                    internos.add(k)
                else:
                    fora += 1                      # jogo contra quem não está em S: ganha (+3)
            e[u] = need[u] - 3 * fora
        pend = [u for u in S if e[u] > 0]
        if not pend:
            return True
        grau = {u: sum(1 for k in rem[u] if self._op(k, u) in conj) for u in S}
        if any(e[u] > 3 * grau[u] for u in pend):
            return False
        if sum(e[u] for u in pend) > 3 * len(internos):
            return False
        jogos = [self.rest[k] for k in sorted(internos)]
        jogos.sort(key=lambda g: -(max(e[g[0]], 0) + max(e[g[1]], 0)))
        d = dict(e)
        pot = {u: 3 * grau[u] for u in S}

        def rec(i):
            self._limite()
            if not any(v > 0 for v in d.values()):
                return True
            if i == len(jogos):
                return False
            for u, v in d.items():
                if v > pot[u]:
                    return False
            a, b = jogos[i]
            ordem = ((3, 0), (0, 3), (1, 1)) if d[a] >= d[b] else ((0, 3), (3, 0), (1, 1))
            pot[a] -= 3
            pot[b] -= 3
            try:
                for ga, gb in ordem:
                    d[a] -= ga
                    d[b] -= gb
                    ok = rec(i + 1)
                    d[a] += ga
                    d[b] += gb
                    if ok:
                        return True
                return False
            finally:
                pot[a] += 3
                pot[b] += 3

        try:
            return rec(0)
        except _Orcamento:
            return True

    def _top(self, t, b):
        """True se T termina SEMPRE nos b primeiros lugares."""
        if b >= self.n:
            return True
        pmin = self.pts[t]
        need, rem = {}, {}
        for u in self.ids:
            if u == t:
                continue
            contra_t = sum(1 for k in self.jogos_de[u] if t in self.rest[k])
            rem[u] = [k for k in self.jogos_de[u] if t not in self.rest[k]]
            vantagem = 1 if self._domina_pior(t, u, pmin) else 0   # T ganha os empates com U
            need[u] = max(0, pmin + vantagem - (self.pts[u] + 3 * contra_t))
        livres = [u for u in need if need[u] == 0]
        if len(livres) >= b:
            return False
        cand = sorted((u for u in need if 0 < need[u] <= 3 * len(rem[u])), key=lambda u: need[u])
        k0 = b - len(livres)
        if len(cand) < k0:
            return True
        self._nos = 0
        for S in combinations(cand, k0):
            if self._viavel_necessidade(S, need, rem):
                return False
        return True

    # ------------------------------------------------------------------ melhor caso
    def _viavel_teto(self, K, cap, rem):
        """Existe resultado dos jogos entre as equipas de K em que nenhuma ultrapassa o seu teto?"""
        conj = set(K)
        internos = set()
        for u in K:
            for k in rem[u]:
                if self._op(k, u) in conj:
                    internos.add(k)
        if not internos:
            return True
        jogos = [self.rest[k] for k in sorted(internos)]
        folga = {u: cap[u] for u in K}
        if sum(folga.values()) < 2 * len(jogos):
            return False

        def rec(i):
            self._limite()
            if i == len(jogos):
                return True
            if sum(folga.values()) < 2 * (len(jogos) - i):
                return False
            a, b = jogos[i]
            ordem = ((1, 1), (3, 0), (0, 3)) if folga[a] >= folga[b] else ((1, 1), (0, 3), (3, 0))
            for ga, gb in ordem:
                if folga[a] >= ga and folga[b] >= gb:
                    folga[a] -= ga
                    folga[b] -= gb
                    ok = rec(i + 1)
                    folga[a] += ga
                    folga[b] += gb
                    if ok:
                        return True
            return False

        try:
            return rec(0)
        except _Orcamento:
            return True

    def _fora_top(self, t, b):
        """True se T termina SEMPRE abaixo dos b primeiros lugares (>= b equipas ficam estritamente acima)."""
        if b >= self.n:
            return False
        pmax = self.pts[t] + 3 * len(self.jogos_de[t])
        teto = {u: pmax - self.pts[u] - (1 if self._domina_melhor(u, t, pmax) else 0)
                for u in self.ids if u != t}               # U fica acima de T se passar o teto
        forcados = [u for u in teto if teto[u] < 0]
        if len(forcados) >= b:
            return True
        nf = [u for u in teto if teto[u] >= 0]
        cap = {u: teto[u] for u in nf}
        rem = {u: [k for k in self.jogos_de[u] if t not in self.rest[k]] for u in nf}
        m = len(nf) - (b - 1 - len(forcados))          # quantas de nf têm de ficar <= pmax
        if m <= 0:
            return False
        sem_restricao = [u for u in nf if cap[u] >= 3 * len(rem[u])]
        restritas = sorted((u for u in nf if u not in sem_restricao), key=lambda u: -cap[u])
        m2 = m - len(sem_restricao)
        if m2 <= 0:
            return False
        if m2 > len(restritas):
            return True
        self._nos = 0
        for K in combinations(restritas, m2):
            if self._viavel_teto(K, cap, rem):
                return False
        return True

    # ------------------------------------------------------------------ cortes com memória
    def garantido_top(self, t, b):
        for (tt, tipo, bb), v in self._memo.items():
            if tt == t and tipo == "top" and ((v and bb <= b) or (not v and bb >= b)):
                return v
        v = self._top(t, b)
        self._memo[(t, "top", b)] = v
        return v

    def garantido_fora_top(self, t, b):
        for (tt, tipo, bb), v in self._memo.items():
            if tt == t and tipo == "fora" and ((v and bb >= b) or (not v and bb <= b)):
                return v
        v = self._fora_top(t, b)
        self._memo[(t, "fora", b)] = v
        return v

    # ------------------------------------------------------------------ resultado
    def _intervalos_final(self):
        """Série fechada: intervalo de posições de cada equipa pela classificação final."""
        res, pos = {}, 1
        for bloco in self.serie.ordenar_blocos():
            for i in bloco:
                res[i] = (pos, pos + len(bloco) - 1)
            pos += len(bloco)
        return res

    def _fim_grupo(self, g):
        return g["ate"] if g["ate"] is not None else self.n

    def resultado(self):
        """Lista (pela ordem da classificação) com o destino de cada equipa."""
        fechada = not self.rest
        intervalos = self._intervalos_final() if fechada else None
        linhas, pos = [], 1
        for bloco in self.serie.ordenar_blocos():
            for i in bloco:
                grupo, possiveis = None, []
                for g in GRUPOS:
                    de, ate = g["de"], self._fim_grupo(g)
                    if fechada:
                        lo, hi = intervalos[i]
                        dentro = de <= lo and hi <= ate
                        possivel = hi >= de and lo <= ate
                    else:
                        acima_certo = de > 1 and self.garantido_top(i, de - 1)        # sempre antes deste grupo
                        abaixo_certo = ate < self.n and self.garantido_fora_top(i, ate)  # sempre depois
                        dentro = (de == 1 or self.garantido_fora_top(i, de - 1)) and \
                                 (ate >= self.n or self.garantido_top(i, ate))
                        possivel = not acima_certo and not abaixo_certo
                    if dentro and grupo is None:
                        grupo = g["letra"]
                    if possivel:
                        possiveis.append(g["letra"])
                linhas.append({"id": i, "pos": pos, "pts": self.pts[i], "grupo": grupo, "possiveis": possiveis})
            pos += len(bloco)
        return linhas


# Memória partilhada entre sessões: só se recalcula quando os resultados mudam
_CACHE = {}


def _assinatura(serie):
    return (
        serie.nome,
        tuple(sorted(serie.equipas)),
        tuple((j.equipa_casa, j.equipa_fora, bool(j.realizado), j.golo_casa, j.golo_fora) for j in serie.jogos),
    )


def apuramento_serie(serie):
    chave = _assinatura(serie)
    if chave not in _CACHE:
        if len(_CACHE) >= 64:
            _CACHE.pop(next(iter(_CACHE)))
        _CACHE[chave] = ApuramentoSerie(serie).resultado()
    return _CACHE[chave]


def _ordinal(a, b):
    return f"{a}.º" if a == b else f"{a}.º–{b}.º"


def montar_grupos(campeonato):
    """Para cada grupo, as linhas da tabela (equipas apuradas e lugares 'a definir')."""
    series = list(campeonato.series.items())
    destinos = {nome: apuramento_serie(s) for nome, s in series}
    grupos = []
    for g in GRUPOS:
        linhas, n_apuradas = [], 0
        for nome, serie in series:
            n = len(serie.equipas)
            ate = g["ate"] if g["ate"] is not None else n
            lugares = max(0, ate - g["de"] + 1)
            origem = f"{nome.title()} · {_ordinal(g['de'], ate)}"
            apuradas = [d for d in destinos[nome] if d["grupo"] == g["letra"]]
            for k in range(lugares):
                if k < len(apuradas):
                    linhas.append({"Origem": origem, "Equipa": serie.equipas[apuradas[k]["id"]].nome})
                    n_apuradas += 1
                else:
                    linhas.append({"Origem": origem, "Equipa": "Equipa a definir"})
        grupos.append({**g, "linhas": linhas, "apuradas": n_apuradas, "total": len(linhas)})
    return grupos, destinos
