"""FLYWEIGHT (outra vez): o que e partilhado por muitos obstaculos fica no Material
(cor, resistencia, densidade). Cada Obstacle guarda so o que e seu:
posicao, tamanho, vida atual e velocidade."""
import pygame
from settings import BLACK, OUTLINE_WIDTH, MATERIALS, MASS_AREA_DIVISOR, DAMAGE_SHADE_MIN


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
            cls._materials[name] = Material(name, **MATERIALS[name])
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
        self.angle = 0.0       # radianos, positivo no sentido dos ponteiros
        self.omega = 0.0       # velocidade angular
        self.alive = True
        self.mass = material.density * w * h / MASS_AREA_DIVISOR

    # --- propriedades uteis ---
    @property
    def static(self):
        return self.material.static

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    @property
    def bottom(self):
        return self.y + self.h

    # --- acoes ---
    def move_to(self, x, y):
        self.x, self.y = x, y

    def take_damage(self, amount):
        """Devolve True se o obstaculo se partiu."""
        if self.static:
            return False
        self.hp -= amount
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def draw(self, screen, corners):
        color = self.material.color
        if not self.static:
            # escurece conforme perde vida
            shade = DAMAGE_SHADE_MIN + (1 - DAMAGE_SHADE_MIN) * (self.hp / self.material.max_hp)
            color = tuple(int(c * shade) for c in color)
        pygame.draw.polygon(screen, color, corners)
        pygame.draw.polygon(screen, BLACK, corners, OUTLINE_WIDTH)
