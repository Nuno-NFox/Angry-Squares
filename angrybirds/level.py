"""Gera o nivel: monte da fisga + obstaculos que bloqueiam a mira + abrigos."""
import random
from settings import (GROUND_Y, MOUNT_X, MOUNT_Y, LEVEL_MATERIALS, LEVEL_ENEMY_TYPES,
                      SHELTER_START, SLOT_WIDTH, NUM_SHELTERS, PILLAR_W, PILLAR_GAP,
                      PILLAR_MARGIN, BEAM_H, BEAM_OVERHANG, SQUARE_CHANCE,
                      SHELTER_SQUARE_SIZE, BLOCKER_BASES, BLOCKER_WIDTH, BLOCKER_HEIGHT,
                      BLOCKER_JITTER, BLOCKER_SQUARE_CHANCE, BLOCKER_SQUARE_SIZE)
from enemy import Enemy, EnemyTypeFactory
from obstacle import MaterialFactory
from collision import ObstacleCollision

def random_material():
    return MaterialFactory.get(random.choice(LEVEL_MATERIALS))


def build_mound():
    """O monte onde esta a fisga e um obstaculo como os outros."""
    return ObstacleCollision(0, MOUNT_Y, MOUNT_X, GROUND_Y - MOUNT_Y, MaterialFactory.get("grass"))


def build_blockers():
    """Colunas altas a meio do caminho: obrigam a mirar mais alto e com menos forca."""
    blockers = []
    for base in BLOCKER_BASES:
        w = random.randint(*BLOCKER_WIDTH)
        h = random.randint(*BLOCKER_HEIGHT)
        x = base + random.randint(*BLOCKER_JITTER)
        blockers.append(ObstacleCollision(x, GROUND_Y - h, w, h, random_material()))
        if random.random() < BLOCKER_SQUARE_CHANCE:  # de vez em quando um quadrado em cima
            size = random.randint(*BLOCKER_SQUARE_SIZE)
            blockers.append(ObstacleCollision(x + (w - size) / 2, GROUND_Y - h - size,
                                     size, size, random_material()))
    return blockers


def build_shelter(cx, enemy_type):
    """Dois pilares + uma viga por cima a proteger o inimigo."""
    r = enemy_type.radius
    pillar_h = 2 * r + PILLAR_MARGIN
    left_x = cx - r - PILLAR_GAP - PILLAR_W
    right_x = cx + r + PILLAR_GAP

    parts = [
        ObstacleCollision(left_x, GROUND_Y - pillar_h, PILLAR_W, pillar_h, random_material()),
        ObstacleCollision(right_x, GROUND_Y - pillar_h, PILLAR_W, pillar_h, random_material()),
    ]
    beam_x = left_x - BEAM_OVERHANG
    beam_w = (right_x + PILLAR_W) - left_x + 2 * BEAM_OVERHANG
    beam_y = GROUND_Y - pillar_h - BEAM_H
    parts.append(ObstacleCollision(beam_x, beam_y, beam_w, BEAM_H, random_material()))

    if random.random() < SQUARE_CHANCE:
        size = random.randint(*SHELTER_SQUARE_SIZE)
        parts.append(ObstacleCollision(cx - size / 2, beam_y - size, size, size, random_material()))

    enemy = Enemy(cx, GROUND_Y - r, enemy_type)
    return enemy, parts


def create_level():
    """Devolve (inimigos, colliders): cada collider contem o seu obstaculo."""
    enemies = []
    obstacles = [build_mound()] + build_blockers()
    for i in range(NUM_SHELTERS):
        cx = SHELTER_START + SLOT_WIDTH * i + SLOT_WIDTH // 2
        enemy_type = EnemyTypeFactory.get(random.choice(LEVEL_ENEMY_TYPES))
        enemy, parts = build_shelter(cx, enemy_type)
        enemies.append(enemy)
        obstacles.extend(parts)
    return enemies, obstacles
