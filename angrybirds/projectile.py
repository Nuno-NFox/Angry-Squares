import pygame
import collision
from settings import (GRAVITY, GROUND_Y, BLUE, DEBUG, PROJECTILE_MASS, BOOST_FACTOR)


class ProjectileType:
    """FLYWEIGHT: o que e igual em todos os quadrados do mesmo tipo."""

    def __init__(self, label, color, size, speed_factor, damage_mult, mass,
                 strong_vs=None, ability=None, hint=""):
        self.label = label
        self.color = color
        self.size = size
        self.speed_factor = speed_factor   # multiplica a velocidade do disparo
        self.damage_mult = damage_mult     # multiplica o dano a todos os materiais
        self.mass = mass                   # conta para o empurrao
        self.strong_vs = strong_vs or {}   # bonus extra contra certos materiais
        self.ability = ability             # None ou "boost"
        self.hint = hint

    def damage_against(self, material):
        return self.damage_mult * self.strong_vs.get(material.name, 1.0)


class ProjectileTypeFactory:
    _types = {}

    @classmethod
    def get(cls, name):
        if name not in cls._types:
            data = {
                "normal": dict(label="Normal", color=BLUE, size=20,
                               speed_factor=1.0, damage_mult=1.0,
                               mass=PROJECTILE_MASS),
                "heavy": dict(label="Pesado", color=(50, 50, 60), size=28,
                              speed_factor=0.75, damage_mult=3.0,
                              mass=3 * PROJECTILE_MASS,
                              strong_vs={"stone": 1.3},
                              hint="Pesado: parte pedra, mas e mais lento"),
                "boost": dict(label="Acelera", color=(240, 200, 40), size=20,
                              speed_factor=1.0, damage_mult=1.0,
                              mass=PROJECTILE_MASS, ability="boost",
                              hint="Clica no ecra durante o voo para acelerar"),
                "small": dict(label="Pequeno", color=(190, 80, 190), size=14,
                              speed_factor=1.0, damage_mult=0.5,
                              mass=PROJECTILE_MASS / 2,
                              strong_vs={"ice": 4.0},
                              hint="Pequeno: atravessa o gelo, fraco contra o resto"),
            }[name]
            cls._types[name] = ProjectileType(**data)
        return cls._types[name]


class Projectile:
    def __init__(self, x, y, vx, vy, ptype):
        self.type = ptype              # referencia partilhada
        self.size = ptype.size
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.start_x = x
        self.landed = False
        self.ability_used = False
        self.collision = collision.Collision(x, y, self.size, self.size)

    def activate_ability(self):
        """Devolve True se a habilidade foi usada agora."""
        if self.landed or self.ability_used:
            return False
        if self.type.ability == "boost":
            self.vx *= BOOST_FACTOR
            self.vy *= BOOST_FACTOR
            self.ability_used = True
            return True
        return False

    def update(self, dt):
        if self.landed:   # ja parou (chao ou obstaculo)
            return
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        # chao: o quadrado para
        if self.y + self.size >= GROUND_Y:
            self.y = GROUND_Y - self.size
            self.landed = True
        self.collision.update(self.x, self.y)

    def distance(self):
        return self.x - self.start_x

    def draw(self, screen):
        rect = (int(self.x), int(self.y), self.size, self.size)
        pygame.draw.rect(screen, self.type.color, rect)
        if self.ability_used:                      # brilho depois de acelerar
            pygame.draw.rect(screen, (255, 255, 255), rect, 3)
        if DEBUG:
            pygame.draw.rect(screen, (255, 0, 0), self.collision.rect, 1)
