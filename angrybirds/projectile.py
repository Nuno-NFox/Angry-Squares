import pygame
import collision
from settings import GRAVITY, GROUND_Y, BLUE


class Projectile:
    SIZE = 20

    def __init__(self, x, y, vx, vy):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.start_x = x
        self.landed = False
        self.collision = collision.Collision(x, y, self.SIZE, self.SIZE)

    def update(self, dt):
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        # chao: o quadrado para (nao ha colisoes com mais nada)
        if self.y + self.SIZE >= GROUND_Y:
            self.y = GROUND_Y - self.SIZE
            self.landed = True
        self.collision.update(self.x, self.y, 20, 20)

    def distance(self):
        return self.x - self.start_x

    def draw(self, screen):
        pygame.draw.rect(screen, BLUE, (int(self.x), int(self.y), self.SIZE, self.SIZE))
        pygame.draw.rect(screen, (255, 0, 0), self.collision.rect, 1)  # DEBUG
