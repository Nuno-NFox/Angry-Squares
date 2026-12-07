"""FLYWEIGHT: o que e partilhado (raio, cor) fica no EnemyType;
cada Enemy so guarda a sua posicao."""
import pygame
from collision import circle_hits_box
from settings import BLACK, OUTLINE_WIDTH, ENEMY_TYPES


class EnemyType:
    def __init__(self, radius, color):
        self.radius = radius
        self.color = color


class EnemyTypeFactory:
    _types = {}

    @classmethod
    def get(cls, name):
        if name not in cls._types:
            cls._types[name] = EnemyType(**ENEMY_TYPES[name])
        return cls._types[name]


class Enemy:
    def __init__(self, x, y, enemy_type):
        self.x = x
        self.y = y
        self.type = enemy_type  # referencia partilhada

    def collides_with(self, box):
        """box: qualquer objeto com x, y, w, h (por exemplo uma Collision)."""
        return circle_hits_box(self.x, self.y, self.type.radius, box)

    def draw(self, screen):
        pos = (int(self.x), int(self.y))
        pygame.draw.circle(screen, self.type.color, pos, self.type.radius)
        pygame.draw.circle(screen, BLACK, pos, self.type.radius, OUTLINE_WIDTH)