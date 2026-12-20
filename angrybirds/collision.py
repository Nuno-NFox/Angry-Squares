"""Colisoes feitas por nos (matematica pura).
NAO usamos pygame.Rect.colliderect, pygame.sprite nem pygame.mask:
o pygame so desenha. Toda a deteccao e resposta esta neste projeto."""
import math
from collections import namedtuple
from obstacle import Obstacle
from projectile import Projectile

Box = namedtuple("Box", "x y w h")


class Collision:
    """Caixa de colisao alinhada com os eixos.

    O objeto (obstaculo ou quadrado) e criado DENTRO da caixa (ver ObstacleCollision e
    ProjectileCollision), por isso o Obstacle e o Projectile nao sabem que existem
    colisoes. A caixa segue o dono sozinha: le x, y do dono sempre que e usada.

    Um obstaculo pode estar rodado (tombar). Nesse caso x, y, w, h sao os da caixa alinhada
    com os eixos que o contem (serve de teste rapido) e o teste exato usa os 4 cantos."""

    def __init__(self, owner, w, h):
        self.owner = owner
        self._w, self._h = w, h

    @property
    def x(self):
        return self.owner.x   # canto superior esquerdo

    @property
    def y(self):
        return self.owner.y

    @property
    def w(self):
        return self._w

    @property
    def h(self):
        return self._h

    @property
    def rect(self):
        return (self.x, self.y, self.w, self.h)

    @property
    def is_rotated(self):
        return False

    def corners(self):
        x, y, w, h = self.x, self.y, self.w, self.h
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]

    def top_y(self, left, right):
        """Altura da superficie de cima (menor y) entre as colunas left e right."""
        return self.y

    def overlap(self, other):
        """Quanto as duas caixas se sobrepoem em x e em y.
        Valor <= 0 num dos eixos: nao se sobrepoem nesse eixo."""
        ox = min(self.x + self.w, other.x + other.w) - max(self.x, other.x)
        oy = min(self.y + self.h, other.y + other.h) - max(self.y, other.y)
        return ox, oy

    def check_collision(self, other):
        """AABB: ha colisao se houver sobreposicao nos dois eixos.
        Se alguma das caixas esta rodada, confirma com o teste exato (SAT)."""
        ox, oy = self.overlap(other)
        if ox <= 0 or oy <= 0:
            return False
        if self.is_rotated or other.is_rotated:
            return _polygons_overlap(self.corners(), other.corners())
        return True

    def hit_circle(self, cx, cy, r):
        """O circulo (centro cx, cy; raio r) toca nesta caixa?"""
        return circle_hits_box(cx, cy, r, self)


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

    # a caixa acompanha o obstaculo, tambem quando ele roda ou troca w e h
    @property
    def x(self):
        o = self.owner
        return o.x if o.angle == 0 else o.bounds()[0]

    @property
    def y(self):
        o = self.owner
        return o.y if o.angle == 0 else o.bounds()[1]

    @property
    def w(self):
        o = self.owner
        return o.w if o.angle == 0 else o.bounds()[2]

    @property
    def h(self):
        o = self.owner
        return o.h if o.angle == 0 else o.bounds()[3]

    @property
    def is_rotated(self):
        return self.owner.angle != 0

    def corners(self):
        return self.owner.corners()

    def top_y(self, left, right):
        """Superficie de cima entre left e right (None se o obstaculo nao esta por baixo).
        Num obstaculo inclinado a superficie e uma rampa: devolve o ponto mais alto."""
        if not self.is_rotated:
            return self.y
        poly = self.corners()
        xs = [left, right] + [px for px, _ in poly if left < px < right]
        best = None
        for x in xs:
            y = _top_at(poly, x)
            if y is not None and (best is None or y < best):
                best = y
        return best

    def hit_circle(self, cx, cy, r):
        o = self.owner
        if o.angle == 0:
            return circle_hits_box(cx, cy, r, self)
        # leva o circulo para o referencial do retangulo (onde nao ha rotacao)
        dx, dy = cx - o.cx, cy - o.cy
        c, s = math.cos(-o.angle), math.sin(-o.angle)
        local = Box(-o.w / 2, -o.h / 2, o.w, o.h)
        return circle_hits_box(dx * c - dy * s, dx * s + dy * c, r, local)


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
    nearest_x = max(box.x, min(cx, box.x + box.w))
    nearest_y = max(box.y, min(cy, box.y + box.h))
    return (cx - nearest_x) ** 2 + (cy - nearest_y) ** 2 <= r * r


def _project(poly, ax, ay):
    values = [x * ax + y * ay for x, y in poly]
    return min(values), max(values)


def _polygons_overlap(a, b):
    """SAT (eixo separador): dois poligonos convexos so nao se tocam se houver
    um eixo (normal de uma aresta) onde as sombras nao se sobrepoem."""
    for poly in (a, b):
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            ax, ay = y1 - y2, x2 - x1            # normal da aresta
            min_a, max_a = _project(a, ax, ay)
            min_b, max_b = _project(b, ax, ay)
            if max_a <= min_b or max_b <= min_a:
                return False
    return True


def _top_at(poly, x):
    """Menor y do poligono convexo na vertical x (None se x esta fora)."""
    best = None
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if x1 == x2 or not (min(x1, x2) <= x <= max(x1, x2)):
            continue
        y = y1 + (x - x1) / (x2 - x1) * (y2 - y1)
        if best is None or y < best:
            best = y
    return best


def polygon_depth(a, b):
    """Profundidade minima de sobreposicao de dois poligonos convexos (<= 0: nao se tocam)."""
    best = None
    for poly in (a, b):
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            ax, ay = y1 - y2, x2 - x1
            length = math.hypot(ax, ay)
            if length == 0:
                continue
            ax, ay = ax / length, ay / length
            min_a, max_a = _project(a, ax, ay)
            min_b, max_b = _project(b, ax, ay)
            depth = min(max_a, max_b) - max(min_a, min_b)
            if best is None or depth < best:
                best = depth
    return best if best is not None else 0.0
