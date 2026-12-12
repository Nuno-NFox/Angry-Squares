"""Colisoes feitas por nos (matematica pura).
NAO usamos pygame.Rect.colliderect, pygame.sprite nem pygame.mask:
o pygame so desenha. Toda a deteccao e resposta esta neste projeto."""
from obstacle import Obstacle
from projectile import Projectile


class Collision:
    """Caixa de colisao alinhada com os eixos.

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
        return (self.x, self.y, self.w, self.h)  # usado no desenho de debug

    def overlap(self, other):
        """Quanto as duas caixas se sobrepoem em x e em y.
        Valor <= 0 num dos eixos: nao se sobrepoem nesse eixo."""
        ox = min(self.x + self.w, other.x + other.w) - max(self.x, other.x)
        oy = min(self.y + self.h, other.y + other.h) - max(self.y, other.y)
        return ox, oy

    def check_collision(self, other):
        """AABB: ha colisao se houver sobreposicao nos dois eixos."""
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
    nearest_x = max(box.x, min(cx, box.x + box.w))
    nearest_y = max(box.y, min(cy, box.y + box.h))
    return (cx - nearest_x) ** 2 + (cy - nearest_y) ** 2 <= r * r
