"""Base de conhecimento e mecanismo de inferência (Membro 3).

Fatos guardados: células visitadas, sem poço, sem Wumpus, poços e Wumpus
confirmados, e onde houve brisa ou cheiro.
Inferência: encadeamento para frente (repete as regras até nada mudar).
"""
from itertools import product

from ambiente import vizinhos

LIMITE_ENUMERACAO = 15


class BaseConhecimento:
    def __init__(self, n, inicio):
        self.n = n
        self.inicio = inicio
        self.visitadas = set()
        self.sem_poco = {inicio}
        self.sem_wumpus = {inicio}
        self.pocos = set()
        self.wumpus = set()
        self.brisa = {}      # posição -> bool
        self.cheiro = {}     # posição -> bool
        self.wumpus_mortos = 0
        self.log = []        # conclusões, para mostrar na tela

    # ---------- entrada de fatos ----------
    def registrar(self, pos, percepcoes):
        self.visitadas.add(pos)
        self.sem_poco.add(pos)
        self.sem_wumpus.add(pos)
        self.brisa[pos] = percepcoes["brisa"]
        # um cheiro antigo pode sumir depois que o Wumpus morre
        self.cheiro[pos] = percepcoes["cheiro"]
        self.inferir()

    def registrar_tiro(self, alvo, gritou):
        """Depois do tiro o alvo não tem Wumpus (morreu ou nunca esteve lá)."""
        self.sem_wumpus.add(alvo)
        self.wumpus.discard(alvo)
        if gritou:
            self.wumpus_mortos += 1
            # cheiros antigos ao redor do alvo deixam de ser confiáveis
            for v in vizinhos(alvo, self.n):
                if self.cheiro.get(v):
                    del self.cheiro[v]
        self.inferir()

    def esquecer_wumpus(self):
        """Os Wumpus se moveram: o que se sabia sobre eles deixa de valer."""
        self.sem_wumpus = {self.inicio}
        self.wumpus = set()
        self.cheiro = {}
        self.log.append("tremor: informações sobre Wumpus descartadas")

    # ---------- inferência ----------
    def inferir(self):
        mudou = True
        while mudou:
            mudou = False
            mudou |= self._aplicar(self.brisa, self.sem_poco, self.pocos, "brisa", "poço")
            mudou |= self._aplicar(self.cheiro, self.sem_wumpus, self.wumpus, "cheiro", "Wumpus")

    def _aplicar(self, percepcao, sem_perigo, confirmados, nome, perigo):
        mudou = False
        for pos, sentiu in percepcao.items():
            adj = vizinhos(pos, self.n)
            if not sentiu:
                # Regra 1: sem percepção => nenhuma vizinha tem o perigo
                novas = set(adj) - sem_perigo
                if novas:
                    sem_perigo |= novas
                    mudou = True
            else:
                # Regra 2: com percepção e só uma candidata => o perigo está nela
                candidatas = [v for v in adj if v not in sem_perigo]
                if len(candidatas) == 1 and candidatas[0] not in confirmados:
                    confirmados.add(candidatas[0])
                    self.log.append(f"{nome} em {pos}: há {perigo} em {candidatas[0]}")
                    mudou = True
        return mudou

    # ---------- consultas (usadas pelo agente e pela interface) ----------
    def segura(self, pos):
        return pos in self.sem_poco and pos in self.sem_wumpus

    def seguras(self):
        return {(l, c) for l in range(self.n) for c in range(self.n) if self.segura((l, c))}

    def fronteira(self):
        """Células não visitadas vizinhas de alguma visitada."""
        return {v for p in self.visitadas for v in vizinhos(p, self.n)} - self.visitadas

    # ---------- probabilidade de risco ----------
    def riscos(self):
        """Probabilidade aproximada de perigo em cada célula da fronteira."""
        fronteira = self.fronteira()
        p_poco = self._probabilidades(fronteira, self.brisa, self.sem_poco, self.pocos, 0.13)
        p_wumpus = self._probabilidades(fronteira, self.cheiro, self.sem_wumpus, self.wumpus, 0.05)
        return {c: 1 - (1 - p_poco[c]) * (1 - p_wumpus[c]) for c in fronteira}

    def _probabilidades(self, fronteira, percepcao, sem_perigo, confirmados, priori):
        """Enumera as configurações compatíveis com as percepções."""
        prob = {c: (0.0 if c in sem_perigo else 1.0 if c in confirmados else priori)
                for c in fronteira}
        restricoes = []
        for pos, sentiu in percepcao.items():
            adj = vizinhos(pos, self.n)
            if sentiu and not any(v in confirmados for v in adj):
                restricoes.append({v for v in adj if v not in sem_perigo})
        incognitas = sorted({v for r in restricoes for v in r})
        if not incognitas or len(incognitas) > LIMITE_ENUMERACAO:
            for r in restricoes:
                for v in r:
                    if v in prob:
                        prob[v] = max(prob[v], 1 / len(r))
            return prob
        total, soma = 0.0, dict.fromkeys(incognitas, 0.0)
        for config in product([False, True], repeat=len(incognitas)):
            marcadas = {c for c, tem in zip(incognitas, config) if tem}
            if all(r & marcadas for r in restricoes):
                peso = priori ** len(marcadas) * (1 - priori) ** (len(incognitas) - len(marcadas))
                total += peso
                for c in marcadas:
                    soma[c] += peso
        for c in incognitas:
            if c in prob and total:
                prob[c] = soma[c] / total
        return prob
