"""FLYWEIGHT: o que e partilhado (raio, cor) fica no EnemyType;
cada Enemy so guarda a sua posicao."""
import pygame
from collision import circle_hits_box
from settings import BLACK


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
        self.type = enemy_type  # referencia partilhada

    def collides_with(self, box):
        """box: qualquer objeto com x, y, w, h (por exemplo uma Collision)."""
        return circle_hits_box(self.x, self.y, self.type.radius, box)

    def draw(self, screen):
        pos = (int(self.x), int(self.y))
        pygame.draw.circle(screen, self.type.color, pos, self.type.radius)
        pygame.draw.circle(screen, BLACK, pos, self.type.radius, 2)