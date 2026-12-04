"""Agente baseado em conhecimento (Membro 2). Nunca acessa o mapa, só percepções."""
from ambiente import vizinhos
from busca import caminho
from conhecimento import BaseConhecimento

RISCO_MAXIMO = 0.5


class Agente:
    def __init__(self, n, inicio):
        self.n = n
        self.pos = inicio
        self.inicio = inicio
        self.kb = BaseConhecimento(n, inicio)
        self.tem_ouro = False
        self.flechas = 1
        self.ultimo_tiro = None
        self.motivo = ""
        self.turnos = 0

    def decidir(self, percepcoes):
        if self.ultimo_tiro:
            self.kb.registrar_tiro(self.ultimo_tiro, percepcoes["grito"])
            self.ultimo_tiro = None
        if percepcoes.get("tremor"):
            self.kb.esquecer_wumpus()
        self.kb.registrar(self.pos, percepcoes)
        self.turnos += 1
        seguras = self.kb.seguras()

        if percepcoes["brilho"]:
            self.tem_ouro = True
            return self._acao(("pegar",), "Brilho: pegar o ouro e vencer")
        if self.tem_ouro:
            return self._voltar("Com o ouro: voltando ao início")

        if self.turnos > 5 * self.n * self.n:
            return self._voltar("Limite de turnos: voltando")

        novas = seguras - self.kb.visitadas
        rota = caminho(self.pos, novas, seguras, self.n)
        if rota:
            return self._mover(rota[0], "Explorando célula segura")

        tiro = self._planejar_tiro(seguras)
        if tiro:
            return tiro

        riscos = self.kb.riscos()
        if riscos:
            alvo = min(sorted(riscos), key=riscos.get)
            if riscos[alvo] <= RISCO_MAXIMO:
                rota = caminho(self.pos, {alvo}, seguras | self.kb.visitadas, self.n)
                if rota:
                    return self._mover(rota[0], f"Sem opção segura: risco {riscos[alvo]:.0%} em {alvo}")
        return self._voltar("Risco alto demais: desistindo")

    def _planejar_tiro(self, seguras):
        if not self.flechas or not self.kb.wumpus:
            return None
        alvo = sorted(self.kb.wumpus)[0]
        postos = set(vizinhos(alvo, self.n)) & seguras
        if self.pos in postos:
            self.flechas -= 1
            self.ultimo_tiro = alvo
            return self._acao(("atirar", alvo), f"Wumpus em {alvo}: atirando")
        rota = caminho(self.pos, postos, seguras, self.n)
        if rota:
            return self._mover(rota[0], "Indo atirar no Wumpus")
        return None

    def _voltar(self, motivo):
        if self.pos == self.inicio:
            return self._acao(("sair",), "No início: fim da missão")
        # prefere o caminho 100% seguro; se não houver, usa células já visitadas
        rota = (caminho(self.pos, {self.inicio}, self.kb.seguras(), self.n)
                or caminho(self.pos, {self.inicio}, self.kb.seguras() | self.kb.visitadas, self.n))
        return self._mover(rota[0], motivo)

    def _mover(self, destino, motivo):
        self.pos = destino
        return self._acao(("mover", destino), motivo)

    def _acao(self, acao, motivo):
        self.motivo = motivo
        return acao
