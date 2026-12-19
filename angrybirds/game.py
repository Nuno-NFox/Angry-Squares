import pygame
import random
from settings import (WIDTH, HEIGHT, GROUND_Y, MOUNT_Y, FPS, MAX_DT, SKY, GRASS, WHITE,
                      DEBUG, DEBUG_COLOR, DEBUG_LINE_WIDTH,
                      CENTER_COLOR, LOAD_COLOR, CONTACT_COLOR, PIVOT_COLOR,
                      SHOT_NAMES, ENEMY_POINTS, SETTLE_TIMEOUT, SLINGSHOT_X, MAX_SHOTS, SHOT_CHANCES,
                      FONT_SIZE_HUD, FONT_SIZE_MENU, FONT_SIZE_TITLE, OVERLAY_COLOR,
                      OVERLAY_TITLE_Y, OVERLAY_LINES_Y, OVERLAY_LINE_HEIGHT)
from observer import Observer
from collision import circle_hits_box
from slingshot import Slingshot
from level import create_level
from level_recorder import save_level, level_to_bytecode
from level_loader import load_level, build_level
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
        self.level_path = None   # None = nivel aleatorio; senao, ficheiro JSON a carregar
        self.debug = DEBUG
        self.running = True
        self.state = None
        self.new_game(record=False)   # O nível por trás do overlay de menu não é guardado
        self.change_state(MenuState())

    # --- FSM do jogo ---
    def change_state(self, new_state):
        if self.state:
            self.state.exit(self)
        self.state = new_state
        self.state.enter(self)

    # --- (re)comecar um nivel ---
    def new_game(self, record=True):
        if self.level_path:
            try:
                self.enemies, self.colliders, self.shot_queue = load_level(self.level_path)
            except (OSError, ValueError, KeyError) as err:
                print(f"Nao foi possivel carregar {self.level_path}: {err}")
                self.level_path = None          # volta ao modo aleatorio
        if not self.level_path:
            self.shot_queue = self.create_queue()
            self.enemies, self.colliders = create_level()   # cada collider contem um obstaculo
            if record:
                save_level(self.enemies, self.colliders, self.shot_queue)

        self.initial_level = level_to_bytecode(self.enemies, self.colliders, self.shot_queue)
        self.start_round()

    def restart_level(self):
        """Repete a disposicao e os tiros iniciais sem gravar outro ficheiro."""
        self.enemies, self.colliders, self.shot_queue = build_level(self.initial_level)
        self.start_round()

    def start_round(self):
        self.slingshot = Slingshot(SLINGSHOT_X, MOUNT_Y)
        self.hud = HUD(self.font)
        self.slingshot.add_observer(self.hud)
        self.slingshot.add_observer(self)

        self.load_next()
        self.score = 0
        self.physics = World(self.colliders, self.enemies)
        self.settle_timer = 0.0

    def create_queue(self):
        """Cria a fila de quadrados para o nivel."""
        queue = []
        for x in range(MAX_SHOTS):
            r = random.random()
            if r < SHOT_CHANCES[0]:
                queue.append(SHOT_NAMES[0])
            elif r < SHOT_CHANCES[1]:
                queue.append(SHOT_NAMES[1])
            elif r < SHOT_CHANCES[2]:
                queue.append(SHOT_NAMES[2])
            elif r < SHOT_CHANCES[3]:
                queue.append(SHOT_NAMES[3])
        return list(queue) 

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
        box = self.slingshot.projectile_box      # a caixa que contem o quadrado
        if box is None or box.projectile.landed:
            return
        proj = box.projectile
        # inimigos: morrem e o quadrado continua
        for enemy in [e for e in self.enemies
                       if circle_hits_box(e.x, e.y, e.type.radius, box)]:
            self.kill_enemy(enemy)
        # obstaculos: a fisica decide (partir, empurrar ou parar o quadrado)
        for collider in self.colliders:
            if box.check_collision(collider):
                self.physics.hit_by_projectile(collider, proj)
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
        for collider in self.colliders:   # inclui o monte da fisga
            collider.obstacle.draw(self.screen, collider.corners())
        for enemy in self.enemies:
            enemy.draw(self.screen)
        self.slingshot.draw(self.screen)
        if self.debug:
            self.draw_debug()
        self.hud.draw(self.screen, self.slingshot, self.shots_left, self.score,
                      self.shot_queue)

    def draw_debug(self):
        """F3: caixas, centros de massa, cargas, contactos e eixos de rotacao."""
        boxes = list(self.colliders)
        if self.slingshot.projectile:
            boxes.append(self.slingshot.projectile_box)
        for box in boxes:
            pygame.draw.polygon(self.screen, DEBUG_COLOR, box.corners(), DEBUG_LINE_WIDTH)

        for c, balance in self.physics.balances().items():
            o = c.obstacle
            x, y = round(balance.x), round(o.cy)
            end = max((round(py) for _, py, _ in balance.contacts), default=y+12)
            for py in range(y, end, 6):
                pygame.draw.line(self.screen, LOAD_COLOR, (x, py), (x, py+3), 2)
            pygame.draw.circle(self.screen, LOAD_COLOR, (x, y), 5, 2)
            pygame.draw.circle(self.screen, CENTER_COLOR, (round(o.cx), y), 3)
            for px, py, _ in balance.contacts:
                pygame.draw.circle(self.screen, CONTACT_COLOR, (round(px), round(py)), 3)
            pivot = balance.pivot(o.omega)
            if pivot:
                point = (round(pivot[0]), round(pivot[1]))
                pygame.draw.circle(self.screen, PIVOT_COLOR, point, 6, 2)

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
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
                    self.debug = not self.debug
                else:
                    self.state.handle_event(self, event)
            self.state.update(self, dt)
            self.state.draw(self)
            pygame.display.flip()
        pygame.quit()
