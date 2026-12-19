"""Colisoes feitas por nos (matematica pura).
NAO usamos pygame.Rect.colliderect, pygame.sprite nem pygame.mask:
o pygame so desenha. Toda a deteccao e resposta esta neste projeto."""
import math
from obstacle import Obstacle
from projectile import Projectile


class Collision:
    """Caixa de colisao que acompanha a posicao e o angulo do dono.

    O objeto (obstaculo ou quadrado) e criado DENTRO da caixa (ver ObstacleCollision e
    ProjectileCollision), por isso o Obstacle e o Projectile nao sabem que existem
    colisoes. A caixa segue o dono sozinha: le x, y do dono sempre que e usada,
    so o tamanho (w, h) e fixo."""

    def __init__(self, owner, w, h):
        self.owner = owner
        self.w, self.h = w, h

    @property
    def x(self):
        return self.owner.x   # canto superior esquerdo

    @property
    def y(self):
        return self.owner.y

    @property
    def rect(self):
        return (self.x, self.y, self.w, self.h)

    def overlap(self, other):
        """Quanto as duas caixas se sobrepoem em x e em y.
        Valor <= 0 num dos eixos: nao se sobrepoem nesse eixo."""
        ox = min(self.x + self.w, other.x + other.w) - max(self.x, other.x)
        oy = min(self.y + self.h, other.y + other.h) - max(self.y, other.y)
        return ox, oy

    def axes(self):
        angle = getattr(self.owner, "angle", 0.0)
        a, b = math.cos(angle), math.sin(angle)
        return (a, b), (-b, a)

    def corners(self):
        (a, b), _ = self.axes()
        cx, cy = self.x + self.w / 2, self.y + self.h / 2
        return [(cx + u*a - v*b, cy + u*b + v*a)
                for u, v in [(-self.w/2, -self.h/2), (self.w/2, -self.h/2),
                             (self.w/2, self.h/2), (-self.w/2, self.h/2)]]

    def check_collision(self, other):
        # AABB no caso normal. Para caixas inclinadas usamos os eixos de ambas.
        if getattr(self.owner, "angle", 0) or getattr(other.owner, "angle", 0):
            return intersects(self.corners(), other.corners())
        ox, oy = self.overlap(other)
        return ox > 0 and oy > 0


class ObstacleCollision(Collision):
    """Caixa de colisao que CRIA o obstaculo dentro de si (`self.obstacle`).

    O Obstacle nao tem referencia nenhuma para a caixa e nao sabe que existem
    colisoes: a ligacao vai so num sentido, da caixa para o obstaculo.
    O jogo guarda estas caixas; para chegar ao obstaculo usa-se `caixa.obstacle`."""

    def __init__(self, x, y, w, h, material):
        super().__init__(Obstacle(x, y, w, h, material), w, h)

    @property
    def obstacle(self):
        return self.owner


class ProjectileCollision(Collision):
    """Igual, para o quadrado: cria o Projectile dentro de si (`self.projectile`)."""

    def __init__(self, x, y, vx, vy, ptype):
        super().__init__(Projectile(x, y, vx, vy, ptype), ptype.size, ptype.size)

    @property
    def projectile(self):
        return self.owner


def circle_hits_box(cx, cy, r, box):
    """Circulo (centro cx, cy; raio r) contra uma caixa.
    Procura o ponto da caixa mais perto do centro e ve se esta dentro do raio."""
    if getattr(box.owner, "angle", 0):
        # Levar o centro do circulo para os eixos locais da caixa.
        (a, b), _ = box.axes()
        dx, dy = cx - box.owner.cx, cy - box.owner.cy
        cx = box.owner.cx + dx*a + dy*b
        cy = box.owner.cy - dx*b + dy*a
    nearest_x = max(box.x, min(cx, box.x + box.w))
    nearest_y = max(box.y, min(cy, box.y + box.h))
    return (cx - nearest_x) ** 2 + (cy - nearest_y) ** 2 <= r * r


def intersects(first, second, tolerance=0.0):
    """SAT: basta um eixo com projecoes separadas para nao haver colisao."""
    for points in (first, second):
        for i in (0, 1):
            x, y = points[i]
            dx, dy = points[i+1][0] - x, points[i+1][1] - y
            a = [px*dx + py*dy for px, py in first]
            b = [px*dx + py*dy for px, py in second]
            if min(max(a), max(b)) - max(min(a), min(b)) <= tolerance * math.hypot(dx, dy):
                return False
    return True
