Mundo de Wumpus

Trabalho Prático de Inteligência Artificial (UFVJM). Agente baseado em conhecimento, em Python 3 com Pygame, que explora uma caverna sem ver o mapa. O agente vence ao pegar o ouro e depois tenta voltar ao início.

O que foi feito
Mapa NxN (4x4 a 10x10) gerado aleatoriamente, sempre com caminho seguro até o ouro
Percepções de brisa, cheiro e brilho
Base de conhecimento e inferência por encadeamento para frente
Busca em largura (BFS) e probabilidade de risco
Extras: flecha, vários Wumpus, Wumpus móvel, histórico e contadores
Interface gráfica com imagens próprias
Como rodar
py -m pip install pygame-ce
py main.py

Opções: py main.py --tamanho 8 --seed 10 --movel. Testes: py testes.py.

Teclas: ESPAÇO automático/pausa, N passo, R novo mapa, M mostra/esconde o mapa, W Wumpus móvel, setas cima/baixo tamanho, +/- velocidade.

Quem cuida de cada parte
Pessoa	Arquivos	Branch
Juliana	ambiente.py	juliana-ambiente
Diego	agente.py	diego-agente
Natalia	conhecimento.py	natalia-conhecimento
Débora	busca.py, testes.py	debora-busca
Cristiane	interface.py, main.py, imagens/	cristiane-interface
Regras do repositório: NUNCA trabalhe direto na main

Primeira vez:

git clone https://github.com/nataliardcunha/Wumpus.git
cd Wumpus
git checkout -b SUA-BRANCH

Toda vez que for trabalhar:

git branch                  (confira se está na sua branch)
git pull origin main        (traz as novidades)

Quando terminar:

py testes.py
git add .
git commit -m "o que mudou"
git push -u origin SUA-BRANCH

Depois abra um Pull Request no GitHub e peça para outra pessoa revisar antes do merge. Avise o grupo antes de mudar arquivo de outra pessoa.

Referências e apoio
Enunciado e errata da disciplina
Ideias vistas no projeto de outra pessoa: intervalo de 8 turnos do Wumpus, descartar o cheiro quando ele anda e mudar o tamanho do mapa no jogo
Apoio de IA (Claude) na escrita do código, das imagens e deste texto