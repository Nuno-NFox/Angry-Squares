import pygame
from settings import WIDTH, HEIGHT, GROUND_Y, FPS, SKY, GRASS
from slingshot import Slingshot
from enemy import create_enemies
from input_handler import InputHandler


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Angry Squares")
        self.clock = pygame.time.Clock()

        self.slingshot = Slingshot(120, GROUND_Y)
        self.input = InputHandler()
        self.enemies = create_enemies()
        self.running = True

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.enemies = create_enemies()
            else:
                self.input.handle_event(event, self.slingshot)

    def update(self, dt):
        self.slingshot.update(dt)

    def draw(self):
        self.screen.fill(SKY)
        pygame.draw.rect(self.screen, GRASS, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        for enemy in self.enemies:
            enemy.draw(self.screen)
        self.slingshot.draw(self.screen)
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()