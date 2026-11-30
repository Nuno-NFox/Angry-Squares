"""FLYWEIGHT (outra vez): o material (cor) e partilhado por muitos obstaculos.
Cada Obstacle guarda so a sua posicao e tamanho."""
import pygame
import collision
from settings import BLACK, GRASS


class Material:
    def __init__(self, color):
        self.color = color


class MaterialFactory:
    _materials = {}

    @classmethod
    def get(cls, name):
        if name not in cls._materials:
            colors = {
                "wood": (181, 130, 70),
                "stone": (140, 140, 150),
                "ice": (120, 200, 230),
            }
            cls._materials[name] = Material(colors[name])
        return cls._materials[name]


class Obstacle:
    """Retangulo (x, y = canto superior esquerdo). Um quadrado e so w == h."""

    def __init__(self, x, y, w, h, material):
        self.x, self.y = x, y
        self.w, self.h = w, h
        self.material = material  # referencia partilhada
        self.collision = collision.Collision(x, y, w, h)

    # def update(self, x, y, w, h):
    #     self.x, self.y = x, y
    #     self.w, self.h = w, h
    #     self.collision.update(x, y, w, h)


    def draw(self, screen):
        rect = (int(self.x), int(self.y), int(self.w), int(self.h))
        pygame.draw.rect(screen, self.material.color, rect)
        pygame.draw.rect(screen, BLACK, rect, 2)
        pygame.draw.rect(screen, (255, 0, 0), self.collision.rect, 1)  # DEBUG
