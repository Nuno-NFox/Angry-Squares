"""Gera o nivel: monte da fisga + obstaculos que bloqueiam a mira + abrigos."""
import random
from settings import GROUND_Y, MOUNT_X, MOUNT_Y
from enemy import Enemy, EnemyTypeFactory
from obstacle import Obstacle, MaterialFactory

# --- zona dos abrigos (inimigos) ---
SHELTER_START = 480
SLOT_WIDTH = 104
NUM_SHELTERS = 4
PILLAR_W = 14
BEAM_H = 12
SQUARE_CHANCE = 0.35   # probabilidade de um quadrado em cima do abrigo

# --- zona dos bloqueios (entre a fisga e os inimigos) ---
BLOCKER_BASES = [310, 375, 440]


def random_material():
    return MaterialFactory.get(random.choice(["wood", "stone", "ice"]))


def build_mound():
    """O monte onde esta a fisga e um obstaculo como os outros."""
    return Obstacle(0, MOUNT_Y, MOUNT_X, GROUND_Y - MOUNT_Y, MaterialFactory.get("grass"))


def build_blockers():
    """Colunas altas a meio do caminho: obrigam a mirar mais alto e com menos forca."""
    blockers = []
    for base in BLOCKER_BASES:
        w = random.randint(16, 22)
        h = random.randint(70, 200)
        x = base + random.randint(-10, 10)
        blockers.append(Obstacle(x, GROUND_Y - h, w, h, random_material()))
        if random.random() < 0.3:  # de vez em quando um quadrado em cima
            size = random.randint(18, 24)
            blockers.append(Obstacle(x + (w - size) / 2, GROUND_Y - h - size,
                                     size, size, random_material()))
    return blockers


def build_shelter(cx, enemy_type):
    """Dois pilares + uma viga por cima a proteger o inimigo."""
    r = enemy_type.radius
    gap = 3
    pillar_h = 2 * r + 14
    left_x = cx - r - gap - PILLAR_W
    right_x = cx + r + gap

    parts = [
        Obstacle(left_x, GROUND_Y - pillar_h, PILLAR_W, pillar_h, random_material()),
        Obstacle(right_x, GROUND_Y - pillar_h, PILLAR_W, pillar_h, random_material()),
    ]
    beam_x = left_x - 4
    beam_w = (right_x + PILLAR_W) - left_x + 8
    beam_y = GROUND_Y - pillar_h - BEAM_H
    parts.append(Obstacle(beam_x, beam_y, beam_w, BEAM_H, random_material()))

    if random.random() < SQUARE_CHANCE:
        size = random.randint(18, 26)
        parts.append(Obstacle(cx - size / 2, beam_y - size, size, size, random_material()))

    enemy = Enemy(cx, GROUND_Y - r, enemy_type)
    return enemy, parts


def create_level():
    enemies = []
    obstacles = [build_mound()] + build_blockers()
    for i in range(NUM_SHELTERS):
        cx = SHELTER_START + SLOT_WIDTH * i + SLOT_WIDTH // 2
        enemy_type = EnemyTypeFactory.get(random.choice(["small", "medium", "big"]))
        enemy, parts = build_shelter(cx, enemy_type)
        enemies.append(enemy)
        obstacles.extend(parts)
    return enemies, obstacles