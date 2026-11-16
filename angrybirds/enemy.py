import random
import pygame
from settings import GROUND_Y, BLACK


class EnemyType:
    def __init__(self, radius, color):
        self.radius = radius
        self.color = color


class EnemyTypeFactory:
    _types = {}

    @classmethod
    def get(cls, name):
        if name not in cls._types:
            data = {
                "small": (14, (230, 80, 80)),
                "medium": (20, (90, 200, 90)),
                "big": (28, (240, 200, 60)),
            }[name]
            cls._types[name] = EnemyType(*data)
        return cls._types[name]


class Enemy:
    def __init__(self, x, y, enemy_type):
        self.x = x
        self.y = y
        self.type = enemy_type  

    def draw(self, screen):
        pos = (int(self.x), int(self.y))
        pygame.draw.circle(screen, self.type.color, pos, self.type.radius)
        pygame.draw.circle(screen, BLACK, pos, self.type.radius, 2)


def create_enemies(amount=3):
    enemies = []
    for _ in range(amount):
        enemy_type = EnemyTypeFactory.get(random.choice(["small", "medium", "big"]))
        x = random.randint(550, 850)
        y = GROUND_Y - enemy_type.radius
        enemies.append(Enemy(x, y, enemy_type))
    return enemies
