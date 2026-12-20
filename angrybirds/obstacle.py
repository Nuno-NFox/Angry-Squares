"""FLYWEIGHT (outra vez): o que e partilhado por muitos obstaculos fica no Material
(cor, resistencia, densidade). Cada Obstacle guarda so o que e seu:
posicao, tamanho, vida atual, velocidade e rotacao."""
import math
import pygame
from settings import (BLACK, OUTLINE_WIDTH, MATERIALS, MASS_AREA_DIVISOR,
                      DAMAGE_SHADE_MIN, GRAVITY)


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
    """Retangulo (x, y = canto superior esquerdo do retangulo SEM rotacao). Um quadrado e so w == h.

    Pode estar rodado: `angle` (radianos, positivo = sentido dos ponteiros do relogio) e a
    rotacao a volta do CENTRO do retangulo. x, y, w, h nao mudam com ela: o centro e o mesmo
    com ou sem rotacao. Para tombar a volta de uma aresta, o centro e o angulo mudam juntos
    (ver rotate_about)."""

    def __init__(self, x, y, w, h, material):
        self.x, self.y = x, y
        self.w, self.h = w, h
        self.material = material  # referencia partilhada
        self.hp = material.max_hp
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0          # rotacao (radianos); 0 = direito
        self.alive = True
        self.mass = material.density * w * h / MASS_AREA_DIVISOR

    # --- propriedades uteis ---
    @property
    def static(self):
        return self.material.static

    @property
    def weight(self):
        """PESO = massa * gravidade. E o peso (e onde ele atua) que faz tombar."""
        return self.mass * GRAVITY

    @property
    def inertia(self):
        """Momento de inercia a volta do centro: m * (w^2 + h^2) / 12 (retangulo)."""
        return self.mass * (self.w ** 2 + self.h ** 2) / 12

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    @property
    def bottom(self):
        return self.y + self.h

    # --- geometria (com rotacao) ---
    def corners(self):
        """Os 4 cantos no mundo (ja com a rotacao)."""
        hw, hh = self.w / 2, self.h / 2
        cx, cy = self.cx, self.cy
        if self.angle == 0:
            return [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)]
        c, s = math.cos(self.angle), math.sin(self.angle)
        return [(cx + dx * c - dy * s, cy + dx * s + dy * c)
                for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]

    def bounds(self):
        """Caixa alinhada com os eixos (x, y, w, h) que contem o retangulo rodado."""
        if self.angle == 0:
            return self.x, self.y, self.w, self.h
        c, s = abs(math.cos(self.angle)), abs(math.sin(self.angle))
        bw = self.w * c + self.h * s
        bh = self.w * s + self.h * c
        return self.cx - bw / 2, self.cy - bh / 2, bw, bh

    # --- acoes ---
    def move_to(self, x, y):
        self.x, self.y = x, y

    def set_center(self, cx, cy):
        self.x, self.y = cx - self.w / 2, cy - self.h / 2

    def rotate_about(self, px, py, dtheta):
        """Roda o obstaculo dtheta (radianos) a volta de um ponto do mundo (px, py)."""
        rx, ry = self.cx - px, self.cy - py
        c, s = math.cos(dtheta), math.sin(dtheta)
        self.set_center(px + rx * c - ry * s, py + rx * s + ry * c)
        self.angle += dtheta

    def flat_quarter(self):
        """Quantos quartos de volta (90 graus) tem a posicao plana para onde ele se endireita.
        Normalmente a mais proxima; se estiver muito inclinado (mais de 20 graus da mais
        proxima) deita-se na posicao mais baixa, a que tem menos altura."""
        turns = self.angle / (math.pi / 2)
        nearest = round(turns)
        if abs(turns - nearest) * 90 <= 20:
            return nearest
        low, high = math.floor(turns), math.ceil(turns)
        def height(q):
            return self.w if q % 2 else self.h
        return low if height(low) <= height(high) else high

    def make_flat(self):
        """Poe o obstaculo direito: o angulo passa para a posicao plana (ver flat_quarter);
        a 90/270 graus trocam-se w e h. O centro fica onde estava."""
        quarter = self.flat_quarter()
        cx, cy = self.cx, self.cy
        if quarter % 2:
            self.w, self.h = self.h, self.w
        self.angle = 0.0
        self.set_center(cx, cy)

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
        color = self.material.color
        if not self.static:
            # escurece conforme perde vida
            shade = DAMAGE_SHADE_MIN + (1 - DAMAGE_SHADE_MIN) * (self.hp / self.material.max_hp)
            color = tuple(int(c * shade) for c in color)
        if self.angle == 0:
            rect = (int(self.x), int(self.y), int(self.w), int(self.h))
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, BLACK, rect, OUTLINE_WIDTH)
        else:
            points = self.corners()
            pygame.draw.polygon(screen, color, points)
            pygame.draw.polygon(screen, BLACK, points, OUTLINE_WIDTH)
