"""Colisoes feitas por nos (matematica pura).
NAO usamos pygame.Rect.colliderect, pygame.sprite nem pygame.mask:
o pygame so desenha. Toda a deteccao e resposta esta neste projeto."""


class Collision:
    """Caixa de colisao alinhada com os eixos. x, y = canto superior esquerdo."""

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    def update(self, x, y):
        """O tamanho nunca muda, so a posicao."""
        self.x, self.y = x, y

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


def circle_hits_box(cx, cy, r, box):
    """Circulo (centro cx, cy; raio r) contra uma caixa.
    Procura o ponto da caixa mais perto do centro e ve se esta dentro do raio."""
    nearest_x = max(box.x, min(cx, box.x + box.w))
    nearest_y = max(box.y, min(cy, box.y + box.h))
    return (cx - nearest_x) ** 2 + (cy - nearest_y) ** 2 <= r * r