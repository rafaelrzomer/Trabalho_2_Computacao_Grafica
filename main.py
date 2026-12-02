import os
import sys

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import jogo


aspecto_janela = 1.0
largura_janela = 700
altura_janela = 700
direcao_jogador = (0, 1)
fase_completa = False
portao_aberto = False
projecao_ortografica = False
nivel_atual = 0
mapa = []
jogador = (0, 0)
pedras = set()
objetivos = set()
portao = set()

COR_FUNDO = (0.10, 0.22, 0.08)
COR_GRAMA = (0.31, 0.48, 0.18)
COR_MADEIRA = (0.53, 0.30, 0.13)
COR_OBJETIVO = (0.86, 0.68, 0.29)
COR_PEDRA = (0.40, 0.43, 0.42)
COR_JOGADOR = (0.88, 0.36, 0.10)
COR_CONTORNO = (0.24, 0.16, 0.09)
COR_PORTAO = (0.24, 0.16, 0.09)


def carregar_fase(indice):
    global mapa, jogador, pedras, objetivos, portao
    global portao_aberto, fase_completa, direcao_jogador

    mapa = jogo.mapas[indice]
    jogador = jogo.jogadores_iniciais[indice]
    pedras = set()
    objetivos = set()
    portao = set()
    portao_aberto = False
    fase_completa = False
    direcao_jogador = (0, 1)

    for linha, fila in enumerate(mapa):
        for coluna, celula in enumerate(fila):
            posicao = (linha, coluna)
            if celula == "x":
                pedras.add(posicao)
            elif celula == "@":
                objetivos.add(posicao)
            elif celula == "-":
                portao.add(posicao)


carregar_fase(nivel_atual)


def inicializar():
    glClearColor(*COR_FUNDO, 1.0)
    glClearDepth(1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_NORMALIZE)


def redimensionar(largura, altura):
    global aspecto_janela, largura_janela, altura_janela
    largura = max(largura, 1)
    altura = max(altura, 1)
    largura_janela = largura
    altura_janela = altura
    aspecto_janela = largura / altura
    glViewport(0, 0, largura, altura)


def posicionar_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    if projecao_ortografica:
        altura_mapa = len(mapa)
        largura_mapa = max(len(fila) for fila in mapa)
        meia_altura = max(altura_mapa, largura_mapa / aspecto_janela) * 0.65
        glOrtho(
            -meia_altura * aspecto_janela,
            meia_altura * aspecto_janela,
            -meia_altura,
            meia_altura,
            0.1,
            100,
        )
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        gluLookAt(0, 10, 0, 0, 0, 0, 0, 0, -1)
    else:
        gluPerspective(90, aspecto_janela, 0.1, 50)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        gluLookAt(0, 10, 5, 0, 0, 0, 0, 0, -1)


def desenhar_casa(x, y, z, tamanho, cor, contorno=True):
    glColor3f(*cor)
    glPushMatrix()
    glTranslatef(x, y, z)
    glutSolidCube(tamanho)
    if contorno:
        glDisable(GL_LIGHTING)
        glColor3f(*COR_CONTORNO)
        glutWireCube(tamanho + 0.005)
        glEnable(GL_LIGHTING)
    glPopMatrix()


def desenhar_objetivo(x, y, z, tamanho, cor):
    glColor3f(*cor)
    glPushMatrix()
    glTranslatef(x, y-0.2, z)
    glScalef(1.0,0.05,1.0)
    glutSolidCube(tamanho)
    glDisable(GL_LIGHTING)
    glColor3f(*COR_CONTORNO)
    glutWireCube(tamanho + 0.005)
    glEnable(GL_LIGHTING)
    glPopMatrix()


def desenhar_pedra(x, z):
    raio_base = 0.5
    raio_topo = 0.35
    altura = 0.5
    y_base = -0.55
    y_topo = y_base + altura
    base = [
        (x - raio_base, y_base, z - raio_base),
        (x + raio_base, y_base, z - raio_base),
        (x + raio_base, y_base, z + raio_base),
        (x - raio_base, y_base, z + raio_base),
    ]
    topo = [
        (x - raio_topo, y_topo, z - raio_topo),
        (x + raio_topo, y_topo, z - raio_topo),
        (x + raio_topo, y_topo, z + raio_topo),
        (x - raio_topo, y_topo, z + raio_topo),
    ]

    lados = [
        ((0, raio_base - raio_topo, -altura),
         (base[0], topo[0], topo[1], base[1])),
        ((altura, raio_base - raio_topo, 0),
         (base[1], topo[1], topo[2], base[2])),
        ((0, raio_base - raio_topo, altura),
         (base[2], topo[2], topo[3], base[3])),
        ((-altura, raio_base - raio_topo, 0),
         (base[3], topo[3], topo[0], base[0])),
    ]

    glColor3f(*COR_PEDRA)
    glBegin(GL_QUADS)
    for normal, vertices in lados:
        glNormal3f(*normal)
        for vertice in vertices:
            glVertex3f(*vertice)

    glNormal3f(0, 1, 0)
    for indice in (0, 3, 2, 1):
        glVertex3f(*topo[indice])
    glEnd()

    glDisable(GL_LIGHTING)
    glColor3f(*COR_CONTORNO)
    glBegin(GL_LINES)
    for indice in range(4):
        proximo = (indice + 1) % 4
        glVertex3f(*base[indice])
        glVertex3f(*base[proximo])
        glVertex3f(*topo[indice])
        glVertex3f(*topo[proximo])
        glVertex3f(*base[indice])
        glVertex3f(*topo[indice])
    glEnd()
    glEnable(GL_LIGHTING)


def desenhar_mapa():
    altura = len(mapa)
    largura = len(mapa[0])

    for linha, fila in enumerate(mapa):
        for coluna, casa in enumerate(fila):
            x = coluna - largura / 2 + 0.5
            z = linha - altura / 2 + 0.5

            desenhar_casa(x, -1.05, z, 1, COR_GRAMA, contorno=False)

            if casa == "#":
                desenhar_casa(x, -0.05, z, 1, COR_MADEIRA)
            elif casa == "@":
                desenhar_objetivo(x, -0.35, z, 1, COR_OBJETIVO)
            elif casa == "-" and not portao_aberto:
                desenhar_casa(x, -0.05, z, 1, COR_PORTAO)
            if (linha, coluna) in pedras:
                desenhar_pedra(x, z)

    linha, coluna = jogador
    x = coluna - largura / 2 + 0.5
    z = linha - altura / 2 + 0.5
    desenhar_casa(x, -0.2, z, 0.7, COR_JOGADOR)

def mover_jogador(delta_linha, delta_coluna):
    global jogador, direcao_jogador, fase_completa, nivel_atual
    if fase_completa:
        return

    direcao_jogador = (delta_linha, delta_coluna)
    linha,coluna = jogador
    nova_linha = linha + delta_linha
    nova_coluna = coluna + delta_coluna

    if not (0 <= nova_linha < len(mapa)):
        return
    if not (0 <= nova_coluna < len(mapa[nova_linha])):
        return

    if mapa[nova_linha][nova_coluna] == "#" or (nova_linha, nova_coluna) in pedras:
        return
    if (nova_linha, nova_coluna) in portao and not portao_aberto:
        return

    jogador = (nova_linha, nova_coluna)
    if jogador in portao and portao_aberto:
        if nivel_atual + 1 < len(jogo.mapas):
            nivel_atual += 1
            carregar_fase(nivel_atual)
            print(f"Fase {nivel_atual + 1} de {len(jogo.mapas)}")
        else:
            fase_completa = True
            print("Parabéns! Você completou as 3 fases.")
    glutPostRedisplay()

def chutar_pedra():
    global portao_aberto
    if fase_completa:
        return

    delta_linha, delta_coluna = direcao_jogador
    linha, coluna = jogador
    pedra = (linha + delta_linha, coluna + delta_coluna)

    if pedra not in pedras:
        return

    destino_linha, destino_coluna = pedra

    while True:
        proxima_linha = destino_linha + delta_linha
        proxima_coluna = destino_coluna + delta_coluna

        if not (0 <= proxima_linha < len(mapa)):
            break
        if not (0 <= proxima_coluna < len(mapa[proxima_linha])):
            break
        if mapa[proxima_linha][proxima_coluna] == "#":
            break
        if (proxima_linha, proxima_coluna) in portao and not portao_aberto:
            break
        if (proxima_linha, proxima_coluna) in pedras:
            break

        destino_linha = proxima_linha
        destino_coluna = proxima_coluna

    destino = (destino_linha, destino_coluna)
    if destino != pedra:
        pedras.remove(pedra)
        pedras.add(destino)
        if pedras == objetivos and not portao_aberto:
            portao_aberto = True
            print("Todas as pedras estão nos objetivos. O portão abriu!")
        glutPostRedisplay()


def reiniciar_fase():
    carregar_fase(nivel_atual)
    print(f"Fase {nivel_atual + 1} reiniciada.")
    glutPostRedisplay()


def DefineLuz():
    # Define cores para um objeto dourado
    LuzAmbiente = [0.25, 0.25, 0.22]
    LuzDifusa   = [0.7, 0.7, 0.7]
    LuzEspecular = [0.1, 0.1, 0.1]
    PosicaoLuz0  = [0, 0, 0.0, 1.0]  # Posição da Luz
    Especularidade = [0.1, 0.1, 0.1]

    # ****************  Fonte de Luz 0


    #Habilita o uso de iluminação
    glEnable(GL_LIGHTING)

    #Ativa o uso da luz ambiente
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, LuzAmbiente)
    # Define os parametros da luz numero Zero
    glLightfv(GL_LIGHT0, GL_AMBIENT, LuzAmbiente)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, LuzDifusa  )
    glLightfv(GL_LIGHT0, GL_SPECULAR, LuzEspecular  )
    glLightfv(GL_LIGHT0, GL_POSITION, PosicaoLuz0 )
    glEnable(GL_LIGHT0)

    # Ativa o "Color Tracking"
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

    # Define a reflectancia do material
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, Especularidade)

    # Define a concentração do brilho.
    # Quanto maior o valor do Segundo parametro, mais
    # concentrado será o brilho. (Valores válidos: de 0 a 128)
    glMateriali(GL_FRONT_AND_BACK, GL_SHININESS, 16)

    


ESCAPE = b'\x1b'
def keyboard(key, x, y):
    global projecao_ortografica

    if key == ESCAPE:
        os._exit(0)
    if key == b'w':
        mover_jogador(-1, 0)
    if key == b'a':
        mover_jogador(0, -1)
    if key == b's':
        mover_jogador(1, 0)
    if key == b'd':
        mover_jogador(0, 1)
    if key == b' ':
        chutar_pedra()
    if key in (b'p', b'P'):
        projecao_ortografica = not projecao_ortografica
        modo = "ortográfica" if projecao_ortografica else "perspectiva"
        print(f"Projeção: {modo}")
        glutPostRedisplay()
    if key in (b'r', b'R'):
        reiniciar_fase()





def desenhar_hud():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, largura_janela, 0, altura_janela)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)

    glColor3f(0.08, 0.16, 0.06)
    glBegin(GL_QUADS)
    glVertex2f(0, altura_janela - 32)
    glVertex2f(largura_janela, altura_janela - 32)
    glVertex2f(largura_janela, altura_janela)
    glVertex2f(0, altura_janela)
    glEnd()

    estado = " | FASE COMPLETA" if fase_completa else ""
    camera = "ortografica" if projecao_ortografica else "perspectiva"
    texto = (
        f"WASD mover   SPACE chutar   P camera: {camera}   R reiniciar   "
        f"Fase {nivel_atual + 1}/{len(jogo.mapas)}{estado}"
    )
    glColor3f(1.0, 0.95, 0.78)
    glRasterPos2f(10, altura_janela - 21)
    for caractere in texto:
        glutBitmapCharacter(GLUT_BITMAP_8_BY_13, ord(caractere))

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def desenhar():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    posicionar_camera()
    desenhar_mapa()
    desenhar_hud()
    glutSwapBuffers()


def main():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_RGBA | GLUT_DEPTH | GLUT_DOUBLE)
    glutInitWindowSize(700, 700)
    glutCreateWindow(b"Mapa do Puzzle")

    inicializar()
    glutDisplayFunc(desenhar)
    DefineLuz()
    glutReshapeFunc(redimensionar)
    glutKeyboardFunc(keyboard)
    glutMainLoop()


if __name__ == "__main__":
    main()
