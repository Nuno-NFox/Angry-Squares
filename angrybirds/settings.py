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
MAX_SHOTS = 5       # tiros por nivel
