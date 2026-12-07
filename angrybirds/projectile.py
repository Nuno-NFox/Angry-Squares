import pygame
import collision
from settings import (GRAVITY, GROUND_Y, DEBUG, DEBUG_COLOR, DEBUG_LINE_WIDTH, WHITE,
                      BOOST_OUTLINE_WIDTH, BOOST_FACTOR, PROJECTILE_TYPES)


class ProjectileType:
    """FLYWEIGHT: o que e igual em todos os quadrados do mesmo tipo."""

    def __init__(self, label, color, size, damage_mult, mass,
                 strong_vs=None, ability=None, hint=""):
        self.label = label
        self.color = color
        self.size = size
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
            cls._types[name] = ProjectileType(**PROJECTILE_TYPES[name])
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
            pygame.draw.rect(screen, WHITE, rect, BOOST_OUTLINE_WIDTH)
        if DEBUG:
            pygame.draw.rect(screen, DEBUG_COLOR, self.collision.rect, DEBUG_LINE_WIDTH)