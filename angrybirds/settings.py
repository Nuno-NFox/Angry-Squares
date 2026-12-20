"""TODAS as constantes do jogo, num so ficheiro, organizadas por assunto.
Para mudar um tamanho, uma cor, um tempo ou um valor de equilibrio, e aqui."""

# =====================================================================
# ECRA E MUNDO
# =====================================================================
WIDTH, HEIGHT = 900, 500
GROUND_Y = 440
MOUNT_X = 200               # largura do monte onde esta a fisga
MOUNT_Y = GROUND_Y - 100    # topo do monte
FPS = 60
MAX_DT = 1 / 30             # limite do dt por frame (evita saltos se a janela for arrastada)
LEFT_BUTTON = 1             # botao esquerdo do rato

DEBUG = True                # True: desenha os retangulos de colisao a vermelho

# --- cores ---
SKY = (170, 215, 245)
GRASS = (90, 150, 70)
WOOD = (120, 80, 40)
BLUE = (60, 90, 220)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
TEXT = (20, 20, 20)
DEBUG_COLOR = (255, 0, 0)
PREDICT_COLOR = (120, 120, 120)   # pontos da trajetoria prevista
OVERLAY_COLOR = (0, 0, 0, 160)    # escurecimento do menu / pausa / fim (R, G, B, transparencia)

# --- espessuras de linha ---
OUTLINE_WIDTH = 2           # contorno dos obstaculos, inimigos e icones
BOOST_OUTLINE_WIDTH = 3     # contorno branco do quadrado depois de acelerar
DEBUG_LINE_WIDTH = 1

# =====================================================================
# FISGA
# =====================================================================
SLINGSHOT_X = 120           # posicao horizontal da fisga
POST_HEIGHT = 130           # altura do poste: define quanto se pode puxar para baixo
POST_WIDTH = 20
ELASTIC_OFFSET = 8          # distancia horizontal do elastico ao centro do poste
ELASTIC_WIDTH = 3
MAX_PULL = 120              # distancia maxima (px) que se pode puxar o quadrado
MIN_PULL = 15               # puxar menos do que isto cancela o tiro
POWER_FACTOR = 7            # velocidade = distancia puxada * este fator
GRAB_RADIUS = 40            # raio (px) em volta do quadrado onde se pode agarrar
RELOAD_TIME = 0.8           # segundos a recarregar entre tiros

# trajetoria prevista (so visual)
PREDICT_STEPS = 25
PREDICT_DT = 0.08
PREDICT_DOT_RADIUS = 3

# =====================================================================
# QUADRADOS (PROJETEIS)
# =====================================================================
PROJECTILE_MASS = 10        # massa do quadrado normal (so conta para o empurrao)
BOOST_FACTOR = 1.8          # o quadrado 'boost' multiplica a velocidade por isto ao clicar

# ordem dos quadrados em cada nivel
SHOT_NAMES = ["normal", "heavy", "boost", "small"]
MAX_SHOTS = 5   # tiros por nivel
SHOT_CHANCES = [0.4, 0.6, 0.8, 1.0]  # probabilidade de cada tipo de quadrado na fila

# damage_mult: multiplica o dano a tudo | strong_vs: bonus extra contra um material
# mass: conta para o empurrao | ability: habilidade ao clicar durante o voo
PROJECTILE_TYPES = {
    "normal": dict(label="Normal", color=BLUE, size=20,
                   damage_mult=1.0, mass=PROJECTILE_MASS),
    "heavy": dict(label="Pesado", color=(50, 50, 60), size=28,
                  damage_mult=3.0, mass=3 * PROJECTILE_MASS,
                  strong_vs={"stone": 1.3},
                  hint="Pesado: parte pedra e empurra mais"),
    "boost": dict(label="Acelera", color=(240, 200, 40), size=20,
                  damage_mult=1.0, mass=PROJECTILE_MASS, ability="boost",
                  hint="Clica no ecra durante o voo para acelerar"),
    "small": dict(label="Pequeno", color=(190, 80, 190), size=14,
                  damage_mult=0.5, mass=PROJECTILE_MASS / 2,
                  strong_vs={"ice": 4.0},
                  hint="Pequeno: atravessa o gelo, fraco contra o resto"),
}

# =====================================================================
# MATERIAIS E INIMIGOS
# =====================================================================
# max_hp: resistencia | density: mais denso = mais pesado = mais dificil de empurrar
MATERIALS = {
    "ice":   dict(color=(120, 200, 230), max_hp=60,  density=0.6, static=False),
    "wood":  dict(color=(181, 130, 70),  max_hp=150, density=1.0, static=False),
    "stone": dict(color=(140, 140, 150), max_hp=400, density=2.0, static=False),
    "grass": dict(color=GRASS, max_hp=float("inf"),  density=1.0, static=True),
}
MASS_AREA_DIVISOR = 100     # massa de um obstaculo = densidade * largura * altura / isto
DAMAGE_SHADE_MIN = 0.5      # um obstaculo quase partido fica com 50% da cor

ENEMY_TYPES = {
    "small":  dict(radius=14, color=(230, 80, 80)),
    "medium": dict(radius=20, color=(90, 200, 90)),
    "big":    dict(radius=28, color=(240, 200, 60)),
}
ENEMY_POINTS = 100          # pontos por inimigo

# =====================================================================
# NIVEL
# =====================================================================
LEVEL_MATERIALS = ["wood", "stone", "ice"]          # materiais sorteados nos obstaculos
LEVEL_ENEMY_TYPES = ["small", "medium", "big"]      # tipos sorteados nos inimigos

# --- abrigos dos inimigos ---
SHELTER_START = 480         # onde comeca a zona dos abrigos
SLOT_WIDTH = 104            # largura reservada a cada abrigo
NUM_SHELTERS = 4            # numero de inimigos / abrigos
PILLAR_W = 14               # largura dos pilares
PILLAR_GAP = 3              # folga lateral entre o inimigo e cada pilar
PILLAR_MARGIN = 14          # quanto o pilar passa acima do inimigo (altura = 2 * raio + isto)
BEAM_H = 12                 # espessura da viga
BEAM_OVERHANG = 4           # quanto a viga passa de cada lado dos pilares
SQUARE_CHANCE = 0.35        # probabilidade de um quadrado em cima do abrigo
SHELTER_SQUARE_SIZE = (18, 26)

# --- colunas que bloqueiam a mira ---
BLOCKER_BASES = [310, 375, 440]
BLOCKER_WIDTH = (16, 22)
BLOCKER_HEIGHT = (70, 200)
BLOCKER_JITTER = (-10, 10)  # desvio aleatorio da posicao
BLOCKER_SQUARE_CHANCE = 0.3
BLOCKER_SQUARE_SIZE = (18, 24)

# =====================================================================
# FISICA (tudo calculado por nos, sem colisoes do pygame)
# =====================================================================
GRAVITY = 900               # pixels / s^2
PHYSICS_STEPS = 3           # sub-passos por frame (evita atravessar obstaculos finos)
EPS = 0.5                   # tolerancia (px) para "encostado"
MOVING_THRESHOLD = 0.5      # abaixo desta velocidade (px/s) um obstaculo conta como parado

DAMAGE_FACTOR = 0.35        # dano = velocidade do quadrado * este fator
MIN_KEEP_SPEED = 0.2        # fracao minima da velocidade que o quadrado guarda ao partir algo
PUSH_FACTOR = 0.4           # quanto o quadrado empurra o obstaculo que aguenta
FRICTION = 400              # travagem de um obstaculo a deslizar (px/s^2)
CRUSH_ENERGY = 18000        # energia cinetica minima (1/2 * massa * velocidade^2) para esmagar um inimigo
FALL_SAFE_SPEED = 150       # abaixo desta velocidade uma queda nao faz dano
FALL_DAMAGE_FACTOR = 0.2    # dano da queda = (velocidade - segura) * este fator
SETTLE_TIMEOUT = 4.0        # segundos maximos a esperar que tudo assente no fim

# --- tombar: rotacao dos obstaculos que perdem o apoio ---
TILT_MAX_ANGLE = 90         # graus: passado isto o obstaculo deixa de rodar e cai
RIDER_SLIP_ANGLE = 30       # graus: a partir daqui a carga que leva em cima escorrega e cai
SLOPE_SLIDE_SPEED = 60      # px/s: velocidade com que algo escorrega por um obstaculo inclinado
LEVEL_SPEED = 8.0           # rad/s: velocidade com que um obstaculo a cair se endireita
TILT_BISECT_STEPS = 12      # precisao do ponto de contacto quando um obstaculo que tomba bate em algo

# =====================================================================
# HUD E MENUS
# =====================================================================
FONT_SIZE_HUD = 26
FONT_SIZE_MENU = 36
FONT_SIZE_TITLE = 80

HUD_MARGIN = 10             # margem do texto do HUD
HUD_LINE_HEIGHT = 24
HUD_QUEUE_RIGHT_MARGIN = 20 # fila de quadrados, canto superior direito
HUD_QUEUE_SPACING = 28
HUD_QUEUE_BASELINE = 40
HUD_QUEUE_SIZE_NEXT = 22    # o proximo quadrado e um pouco maior
HUD_QUEUE_SIZE = 16

OVERLAY_TITLE_Y = 140       # menu / pausa / fim de jogo
OVERLAY_LINES_Y = 240
OVERLAY_LINE_HEIGHT = 38

# =====================================================================
# JSON LEVEL BYTECODE
# =====================================================================

# Tipos de objectos no bytecode
OBSTACLE_CODE = "OBSTACLE"
ENEMY_CODE = "ENEMY"
SHOT_QUEUE_CODE = "SHOT_QUEUE"