"""FLYWEIGHT (outra vez): o que e partilhado por muitos obstaculos fica no Material
(cor, resistencia, densidade). Cada Obstacle guarda so o que e seu:
posicao, tamanho, vida atual e velocidade."""
import pygame
import collision
from settings import BLACK, GRASS, DEBUG


class Material:
    def __init__(self, name, color, max_hp, density, static=False):
        self.name = name          # "ice", "wood", "stone"... (os projeteis usam-no)
        self.color = color
        self.max_hp = max_hp      # resistencia
        self.density = density    # mais denso = mais pesado = mais dificil de empurrar
        self.static = static      # True: nao parte, nao cai, nao se mexe


class MaterialFactory:
    _materials = {}

    @classmethod
    def get(cls, name):
        if name not in cls._materials:
            data = {
                #         cor               hp     densidade  estatico
                "ice":   ((120, 200, 230),  60,    0.6,       False),
                "wood":  ((181, 130, 70),   150,   1.0,       False),
                "stone": ((140, 140, 150),  400,   2.0,       False),
                "grass": (GRASS, float("inf"),     1.0,       True),
            }[name]
            cls._materials[name] = Material(name, *data)
        return cls._materials[name]


class Obstacle:
    """Retangulo (x, y = canto superior esquerdo). Um quadrado e so w == h."""

    def __init__(self, x, y, w, h, material):
        self.x, self.y = x, y
        self.w, self.h = w, h
        self.material = material  # referencia partilhada
        self.hp = material.max_hp
        self.vx = 0.0
        self.vy = 0.0
        self.alive = True
        self.mass = material.density * w * h / 100
        self.collision = collision.Collision(x, y, w, h)

    # --- propriedades uteis ---
    @property
    def static(self):
        return self.material.static

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def bottom(self):
        return self.y + self.h

    # --- acoes ---
    def move_to(self, x, y):
        self.x, self.y = x, y
        self.collision.update(x, y)

    def take_damage(self, amount):
        """Devolve True se o obstaculo se partiu."""
        if self.static:
            return False
        self.hp -= amount
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def draw(self, screen):
        rect = (int(self.x), int(self.y), int(self.w), int(self.h))
        color = self.material.color
        if not self.static:
            # escurece conforme perde vida (50% a 100% da cor)
            shade = 0.5 + 0.5 * (self.hp / self.material.max_hp)
            color = tuple(int(c * shade) for c in color)
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, BLACK, rect, 2)
        if DEBUG:
            pygame.draw.rect(screen, (255, 0, 0), self.collision.rect, 1)
