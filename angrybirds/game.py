import pygame
from settings import (WIDTH, HEIGHT, GROUND_Y, MOUNT_Y, FPS, MAX_DT, SKY, GRASS, WHITE,
                      SHOT_QUEUE, ENEMY_POINTS, SETTLE_TIMEOUT, SLINGSHOT_X,
                      FONT_SIZE_HUD, FONT_SIZE_MENU, FONT_SIZE_TITLE, OVERLAY_COLOR,
                      OVERLAY_TITLE_Y, OVERLAY_LINES_Y, OVERLAY_LINE_HEIGHT)
from observer import Observer
from slingshot import Slingshot
from level import create_level
from physics import World
from projectile import ProjectileTypeFactory
from input_handler import InputHandler
from hud import HUD
from game_states import MenuState, GameOverState, VictoryState


class Game(Observer):
    """Liga tudo. E tambem um Observer da fisga: quando um tiro sai,
    gasta-o da fila e carrega o proximo tipo de quadrado."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Angry Squares")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, FONT_SIZE_HUD)
        self.mid_font = pygame.font.SysFont(None, FONT_SIZE_MENU)
        self.big_font = pygame.font.SysFont(None, FONT_SIZE_TITLE)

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
        self.slingshot = Slingshot(SLINGSHOT_X, MOUNT_Y)
        self.hud = HUD(self.font)
        self.slingshot.add_observer(self.hud)
        self.slingshot.add_observer(self)
        self.shot_queue = list(SHOT_QUEUE)
        self.load_next()
        self.score = 0
        self.enemies, self.obstacles = create_level()
        self.physics = World(self.obstacles, self.enemies)
        self.settle_timer = 0.0

    # --- fila de quadrados ---
    @property
    def shots_left(self):
        return len(self.shot_queue)

    def load_next(self):
        """Poe o proximo tipo da fila na fisga (None se acabaram)."""
        name = self.shot_queue[0] if self.shot_queue else None
        self.slingshot.loaded_type = ProjectileTypeFactory.get(name) if name else None

    # --- Observer ---
    def on_notify(self, event, data=None):
        if event == "SHOT_FIRED":
            self.shot_queue.pop(0)
            self.load_next()

    # --- inimigos ---
    def kill_enemy(self, enemy):
        if enemy in self.enemies:
            self.enemies.remove(enemy)
            self.score += ENEMY_POINTS

    # --- colisoes do quadrado ---
    def check_collisions(self):
        proj = self.slingshot.projectile
        if proj is None or proj.landed:
            return
        # inimigos: morrem e o quadrado continua
        for enemy in [e for e in self.enemies if e.collides_with(proj.collision)]:
            self.kill_enemy(enemy)
        # obstaculos: a fisica decide (partir, empurrar ou parar o quadrado)
        for obstacle in self.obstacles:
            if proj.collision.check_collision(obstacle.collision):
                self.physics.hit_by_projectile(obstacle, proj)
                break

    # --- fisica dos obstaculos ---
    def update_physics(self, dt):
        for enemy in self.physics.step(dt):   # inimigos esmagados
            self.kill_enemy(enemy)

    # --- fim de nivel ---
    def check_end(self, dt):
        """So decide quando o quadrado ja parou e os obstaculos assentaram
        (ou passou o tempo limite), para dar tempo aos desabamentos."""
        if self.slingshot.projectile is not None:
            self.settle_timer = 0.0
            return
        if self.physics.is_moving() and self.settle_timer < SETTLE_TIMEOUT:
            self.settle_timer += dt
            return
        if not self.enemies:
            self.change_state(VictoryState())
        elif self.shots_left == 0:
            self.change_state(GameOverState())

    # --- desenho ---
    def draw_scene(self):
        self.screen.fill(SKY)
        pygame.draw.rect(self.screen, GRASS, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        for obstacle in self.obstacles:   # inclui o monte da fisga
            obstacle.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        self.slingshot.draw(self.screen)
        self.hud.draw(self.screen, self.slingshot, self.shots_left, self.score,
                      self.shot_queue)

    def draw_text(self, text, font, y, color=WHITE):
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=(WIDTH // 2, y)))

    def draw_overlay(self, title, lines):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(OVERLAY_COLOR)
        self.screen.blit(overlay, (0, 0))
        self.draw_text(title, self.big_font, OVERLAY_TITLE_Y)
        for i, line in enumerate(lines):
            self.draw_text(line, self.mid_font, OVERLAY_LINES_Y + i * OVERLAY_LINE_HEIGHT)

    # --- ciclo principal ---
    def run(self):
        while self.running:
            # limita o dt: se a janela for arrastada o salto nao atravessa obstaculos
            dt = min(self.clock.tick(FPS) / 1000, MAX_DT)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.state.handle_event(self, event)
            self.state.update(self, dt)
            self.state.draw(self)
            pygame.display.flip()
        pygame.quit()