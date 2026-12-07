WIDTH, HEIGHT = 900, 500
GROUND_Y = 440
MOUNT_X = 200
MOUNT_Y = GROUND_Y - 100
GRAVITY = 900  # pixels / s^2
FPS = 60

SKY = (170, 215, 245)
GRASS = (90, 150, 70)
WOOD = (120, 80, 40)
BLUE = (60, 90, 220)
BLACK = (0, 0, 0)
TEXT = (20, 20, 20)

MAX_PULL = 120      # distancia maxima (px) que se pode puxar o quadrado
MIN_PULL = 15       # puxar menos do que isto cancela o tiro
POWER_FACTOR = 7    # velocidade = distancia puxada * este fator
GRAB_RADIUS = 40    # raio (px) em volta do quadrado onde se pode agarrar

# --- regras do jogo ---
# ordem dos quadrados em cada nivel: normal, heavy (pesado), boost (acelera), small (pequeno)
SHOT_QUEUE = ["normal", "heavy", "boost", "small", "normal"]
MAX_SHOTS = len(SHOT_QUEUE)   # tiros por nivel
ENEMY_POINTS = 100  # pontos por inimigo
PHYSICS_STEPS = 3   # sub-passos por frame (evita atravessar obstaculos finos)

DEBUG = True        # True: desenha os retangulos de colisao a vermelho

# --- fisica dos obstaculos (tudo calculado por nos, sem colisoes do pygame) ---
DAMAGE_FACTOR = 0.35        # dano = velocidade do quadrado * este fator
PUSH_FACTOR = 0.4           # quanto o quadrado empurra o obstaculo que aguenta
PROJECTILE_MASS = 10        # massa do quadrado (so conta para o empurrao)
FRICTION = 400              # travagem de um obstaculo a deslizar (px/s^2)
TIP_SPEED = 60              # velocidade com que um obstaculo escorrega de um apoio
CRUSH_SPEED = 80            # velocidade minima de um obstaculo para esmagar um inimigo
FALL_SAFE_SPEED = 150       # abaixo desta velocidade uma queda nao faz dano
FALL_DAMAGE_FACTOR = 0.2    # dano da queda = (velocidade - segura) * este fator
SETTLE_TIMEOUT = 4.0        # segundos maximos a esperar que tudo assente no fim
POST_HEIGHT = 130

BOOST_FACTOR = 1.8          # o quadrado 'boost' multiplica a velocidade por isto ao clicar
