# Puzzle de Pedras

Trabalho 2 de Computação Gráfica — PUCRS

## Integrantes

- Alice Lovato
- Lara Volpato
- Rafael Zomer

## Sobre o jogo

Este projeto é um puzzle 3D em que o jogador chuta pedras pelo cenário para encaixá-las nos objetivos. A proposta foi inspirada na mecânica de puzzles do jogo **Goof Troop**, lançado para Super Nintendo (SNES).

O jogo possui três fases. Ao colocar todas as pedras nos objetivos, o portão se abre. Entre no portão para avançar para a próxima fase. Depois de concluir a terceira fase, o jogo sinaliza o fim.

## Requisitos

- Python 3
- PyOpenGL
- GLUT / FreeGLUT

No macOS, instale o FreeGLUT com Homebrew:

```bash
brew install freeglut
```

No Windows de 64 bits, instale o [MSYS2](https://www.msys2.org/). Abra o terminal **MSYS2 MINGW64** e instale o FreeGLUT:

```bash
pacman -S mingw-w64-x86_64-freeglut
```

Depois, abra o **Prompt de Comando** na pasta do projeto. Os comandos abaixo adicionam a pasta do FreeGLUT ao caminho desta sessão, criam o ambiente virtual, instalam as bibliotecas e iniciam o jogo:

```bat
set PATH=C:\msys64\mingw64\bin;%PATH%
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install PyOpenGL PyOpenGL_accelerate
python main.py
```

Se o MSYS2 foi instalado em outra pasta, ajuste o caminho `C:\msys64\mingw64\bin` na primeira linha. O FreeGLUT para Windows também pode ser obtido pelas opções de binários indicadas no [site oficial do FreeGLUT](https://freeglut.sourceforge.net/).

## Instalação

Na pasta do projeto, crie e ative um ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instale as bibliotecas Python:

```bash
python -m pip install --upgrade pip
python -m pip install PyOpenGL PyOpenGL_accelerate
```

## Como executar

Com o ambiente virtual ativado, rode:

```bash
python main.py
```

## Controles

- **W / A / S / D**: mover o jogador
- **Espaço**: chutar a pedra à frente, na direção do último comando de movimento
- **P**: alternar entre as projeções perspectiva e ortográfica
- **R**: reiniciar a fase atual
- **Esc**: sair do jogo

Os controles e a fase atual aparecem na faixa superior da janela. O modo de projeção ativo também é mostrado na tela.

## Regras e objetivo

- O jogador se move uma casa por vez, nas quatro direções ortogonais.
- Paredes bloqueiam o jogador e as pedras.
- Ao chutar uma pedra, ela desliza na direção escolhida até encontrar uma parede, outra pedra ou o limite do mapa.
- As pedras podem passar por cima dos objetivos.
- O portão permanece fechado até que todas as pedras estejam nos objetivos.
- Depois que o portão abrir, entre nele para concluir a fase e avançar.
- Complete as três fases para terminar o jogo.

## Arquivos principais

- `main.py`: janela OpenGL, desenho do cenário, câmeras, controles e regras da partida.
- `jogo.py`: mapas e posições iniciais das fases.
