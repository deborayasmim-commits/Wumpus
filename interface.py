"""Interface gráfica em Pygame (Membro 5)."""
import pygame

LADO = 600   # 600 px de altura
PAINEL = 380
FUNDO = (248, 245, 252)
TEXTO = (45, 30, 65)
ROXO = (124, 77, 175)


class Interface:
    def __init__(self):
        pygame.init()
        self.tela = pygame.display.set_mode((LADO + PAINEL, LADO))
        pygame.display.set_caption("Mundo de Wumpus")
        self.fonte = pygame.font.SysFont("arial", 16)
        self.grande = pygame.font.SysFont("arial", 22, bold=True)

    def _texto(self, texto, x, y, cor=TEXTO, fonte=None):
        self.tela.blit((fonte or self.fonte).render(texto, True, cor), (x, y))

    def desenhar(self, mundo, agente, percepcoes, historico, revelar, placar):
        self.tela.fill(FUNDO)
        t = LADO // mundo.n
        kb = agente.kb
        riscos = {} if mundo.fim else kb.riscos()
        for l in range(mundo.n):
            for c in range(mundo.n):
                p = (l, c)
                r = pygame.Rect(c * t, l * t, t, t)
                if p in kb.pocos or p in kb.wumpus:
                    cor = (240, 160, 160)   # perigo confirmado
                elif p in kb.visitadas:
                    cor = (205, 185, 235)   # visitada
                elif kb.segura(p):
                    cor = (190, 230, 190)   # segura
                else:
                    cor = (225, 222, 230)   # desconhecida
                pygame.draw.rect(self.tela, cor, r)
                pygame.draw.rect(self.tela, ROXO, r, 1)
                if p == mundo.inicio:
                    self._texto("início", r.x + 4, r.y + 2)
                if p in riscos and not kb.segura(p):
                    self._texto(f"{riscos[p]:.0%}", r.x + 4, r.bottom - 20)
                if p in kb.visitadas:
                    marcas = ("brisa " if kb.brisa.get(p) else "") + ("cheiro" if kb.cheiro.get(p) else "")
                    self._texto(marcas, r.x + 4, r.bottom - 20)
                if revelar:
                    if p in mundo.pocos:
                        pygame.draw.circle(self.tela, (40, 40, 40), r.center, t // 4)
                    if p in mundo.wumpus:
                        pygame.draw.polygon(self.tela, (190, 50, 50), [(r.centerx, r.y + t // 4), (r.x + t // 4, r.bottom - t // 4), (r.right - t // 4, r.bottom - t // 4)])
                    if p == mundo.ouro and not mundo.tem_ouro:
                        pygame.draw.circle(self.tela, (225, 175, 20), r.center, t // 6)
        l, c = mundo.agente
        centro = (c * t + t // 2, l * t + t // 2)
        pygame.draw.circle(self.tela, ROXO, centro, t // 5)
        if mundo.tem_ouro:
            pygame.draw.circle(self.tela, (225, 175, 20), centro, t // 10)

        x, y = LADO + 14, 12
        if not mundo.vivo:
            estado = "Morreu" + (" (já tinha o ouro)" if mundo.venceu else "")
        elif mundo.venceu:
            estado = "VENCEU! Achou o ouro"
        else:
            estado = "Terminou sem o ouro" if mundo.fim else "Explorando"
        self._texto(estado, x, y, ROXO, self.grande)
        ativas = [k for k, v in percepcoes.items() if v] or ["nenhuma"]
        linhas = [
            f"Percepções: {', '.join(ativas)}",
            f"Passos: {mundo.passos}   Flechas: {mundo.flechas}",
            f"Visitadas: {len(kb.visitadas)}   Seguras: {len(kb.seguras())}",
            f"Partidas: {placar['partidas']}   Vitórias: {placar['vitorias']}   Mortes: {placar.get('mortes', 0)}",
            f"Mapa {mundo.n}x{mundo.n}   Wumpus móvel: {'sim' if mundo.movel else 'não'}",
            "", "Últimas decisões:", *historico[-5:],
            "", "Conclusões da inferência:", *kb.log[-3:],
            "", "ESPAÇO pausa | N passo | R novo mapa", "M revela mapa | +/- velocidade",
            "W Wumpus móvel | setas cima/baixo: tamanho",
        ]
        for i, linha in enumerate(linhas):
            self._texto(linha, x, y + 36 + i * 20)
        pygame.display.flip()
