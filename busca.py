"""Busca em largura (BFS) por células permitidas (Membro 4)."""
from collections import deque

from ambiente import vizinhos


def caminho(origem, destinos, permitidas, n):
    """Menor caminho até o destino mais próximo (sem a origem), ou None.

    Só passa por células permitidas; o destino final pode estar fora delas.
    """
    fila = deque([(origem, [])])
    vistos = {origem}
    while fila:
        atual, rota = fila.popleft()
        if atual in destinos:
            return rota
        for v in vizinhos(atual, n):
            if v not in vistos and (v in permitidas or v in destinos):
                vistos.add(v)
                fila.append((v, rota + [v]))
    return None
