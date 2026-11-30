import pygame
from settings import WIDTH, HEIGHT, GROUND_Y, MOUNT_X, MOUNT_Y, FPS, SKY, GRASS, MAX_SHOTS
from observer import Observer
from slingshot import Slingshot
from level import create_level
from input_handler import InputHandler
from hud import HUD
from game_states import MenuState, GameOverState


class Game(Observer):
    """Liga tudo. E tambem um Observer da fisga: conta os tiros e
    manda para GameOver quando o ultimo tiro aterra."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Angry Squares")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 26)
        self.mid_font = pygame.font.SysFont(None, 36)
        self.big_font = pygame.font.SysFont(None, 80)

        self.slingshot = Slingshot(120, MOUNT_Y)
        self.input = InputHandler()
        self.running = True
        self.state = None
        self.new_game()
        self.change_state(MenuState())

    # --- FSM do jogo ---
    def change_state(self, new_state):
        if self.state:
            self.state.exit(self)
        self.state = new_state
        self.state.enter(self)

    # --- (re)comecar um nivel ---
    def new_game(self):
        self.slingshot = Slingshot(120, MOUNT_Y)
        self.hud = HUD(self.font)
        self.slingshot.add_observer(self.hud)
        self.slingshot.add_observer(self)
        self.shots_left = MAX_SHOTS
        self.enemies, self.obstacles = create_level()

    # --- Observer ---
    def on_notify(self, event, data=None):
        if event == "SHOT_FIRED":
            self.shots_left -= 1
        elif event == "SHOT_LANDED" and self.shots_left == 0:
            self.change_state(GameOverState())

    # --- desenho ---
    def draw_scene(self):
        self.screen.fill(SKY)
        pygame.draw.rect(self.screen, GRASS, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        pygame.draw.rect(self.screen, GRASS, (0, MOUNT_Y, MOUNT_X, 100))
        for obstacle in self.obstacles:
            obstacle.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        self.slingshot.draw(self.screen)
        self.hud.draw(self.screen, self.slingshot, self.shots_left)

    def draw_text(self, text, font, y, color=(255, 255, 255)):
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=(WIDTH // 2, y)))

    def draw_overlay(self, title, lines):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))
        self.draw_text(title, self.big_font, 140)
        for i, line in enumerate(lines):
            self.draw_text(line, self.mid_font, 240 + i * 38)

    # --- ciclo principal ---
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.state.handle_event(self, event)
            self.state.update(self, dt)
            self.state.draw(self)
            pygame.display.flip()
            # for obstacle in self.obstacles:
            #     if self.slingshot.projectile and obstacle.collision.check_collision(self.slingshot.projectile.collision):
            #         self.slingshot.projectile.landed = True
        pygame.quit()
