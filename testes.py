"""Roda muitas partidas sem interface e mostra estatísticas. Uso: python testes.py"""
from agente import Agente
from ambiente import Mundo


def jogar(n, seed, movel=False):
    mundo = Mundo(n, seed=seed, movel=movel)
    agente = Agente(n, mundo.inicio)
    for _ in range(20 * n * n):
        if mundo.fim:
            break
        mundo.executar(agente.decidir(mundo.perceber()))
        if movel:
            continue  # com Wumpus móvel o conhecimento pode ficar desatualizado
        # a inferência nunca pode afirmar algo falso sobre o mapa
        assert not (agente.kb.sem_poco & mundo.pocos) or not mundo.vivo
        assert agente.kb.pocos <= mundo.pocos
        assert agente.kb.wumpus - {agente.ultimo_tiro} <= mundo.wumpus  # tiro ainda não processado
        assert not (agente.kb.seguras() & mundo.wumpus) or not mundo.vivo
    assert mundo.fim, f"partida não terminou: n={n} seed={seed}"
    return mundo


if __name__ == "__main__":
    total = 1000
    for movel in (False, True):
        print("Wumpus móvel" if movel else "Wumpus parado")
        for n in (4, 6, 8, 10):
            res = [jogar(n, s, movel) for s in range(total)]
            venceu = sum(m.venceu for m in res)
            voltou = sum(m.venceu and m.vivo for m in res)
            morreu = sum(not m.vivo for m in res)
            passos = sum(m.passos for m in res) / total
            print(f"  {n}x{n}: achou o ouro {venceu / total:.1%} | voltou vivo com ouro {voltou / total:.1%} "
                  f"| mortes {morreu / total:.1%} | passos médios {passos:.1f}")
