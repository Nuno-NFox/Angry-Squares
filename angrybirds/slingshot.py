import math
import pygame
from observer import Subject
from collision import ProjectileCollision
from states import AimingState, PullingState, FlyingState
from settings import (GRAVITY, GROUND_Y, MOUNT_Y, WOOD, BLACK, PREDICT_COLOR,
                      POST_HEIGHT, POST_WIDTH, ELASTIC_OFFSET, ELASTIC_WIDTH,
                      MAX_PULL, MIN_PULL, POWER_FACTOR, GRAB_RADIUS,
                      PREDICT_STEPS, PREDICT_DT, PREDICT_DOT_RADIUS)
# import dis

class Slingshot(Subject):
    def __init__(self, x, y):
        super().__init__()
        self.x, self.y = x, y
        self.anchor = (x, y - POST_HEIGHT)  # topo do poste: posicao de repouso
        self.pull_pos = self.anchor    # onde esta o centro do quadrado
        self.loaded_type = None        # tipo do quadrado na fisga (o Game carrega-o)
        self.projectile_box = None     # caixa de colisao que contem o quadrado em voo
        self.state = None
        self.change_state(AimingState())

        # dis.dis(self.change_state)  # Debug: show bytecode of change_state method

    # --- FSM ---
    def change_state(self, new_state):
        if self.state:
            self.state.exit(self)
        self.state = new_state
        self.state.enter(self)
        self.notify("STATE_CHANGED", new_state.name)

    def update(self, dt):
        self.state.update(self, dt)

    # --- puxar com o rato ---
    def reset_pull(self):
        self.pull_pos = self.anchor

    def start_pull(self, pos):
        """Rato carregou: agarra o quadrado se estiver perto dele."""
        if not self.state.can_pull or self.loaded_type is None:
            return False
        if math.dist(pos, self.anchor) > GRAB_RADIUS:
            return False
        self.change_state(PullingState())
        self.drag(pos)
        return True

    def drag(self, pos):
        """Rato mexeu: o quadrado segue o rato, com limites."""
        if not self.state.pulling:
            return False
        ax, ay = self.anchor
        px = min(pos[0], ax)                              # so se puxa para tras
        py = min(pos[1], MOUNT_Y - self.loaded_type.size // 2)  # nao entra no monte
        dx, dy = px - ax, py - ay
        dist = math.hypot(dx, dy)
        if dist > MAX_PULL:                               # limite do elastico
            px = ax + dx / dist * MAX_PULL
            py = ay + dy / dist * MAX_PULL
        self.pull_pos = (px, py)
        return True

    def release(self):
        """Rato largou: dispara (ou cancela se puxou pouco)."""
        if not self.state.pulling:
            return False
        if self.pull_distance() < MIN_PULL:
            self.change_state(AimingState())
            return False
        self._launch()
        return True

    def cancel_pull(self):
        """Cancela um puxao em curso (por exemplo ao pausar o jogo)."""
        if self.state.pulling:
            self.change_state(AimingState())

    def use_ability(self):
        """Clique durante o voo: devolve True se a habilidade foi ativada."""
        if self.projectile is None or not self.state.can_use_ability:
            return False
        return self.projectile.activate_ability()

    def _launch(self):
        ptype = self.loaded_type
        vx, vy = self.launch_velocity()
        px, py = self.pull_pos
        half = ptype.size / 2
        self.projectile_box = ProjectileCollision(px - half, py - half, vx, vy, ptype)
        self.notify("SHOT_FIRED")   # o Game gasta o tiro e carrega o proximo tipo
        self.change_state(FlyingState())

    @property
    def projectile(self):
        """O quadrado em voo (ou None). Vive dentro de projectile_box."""
        return self.projectile_box.projectile if self.projectile_box else None

    # --- calculos ---
    def pull_distance(self):
        return math.dist(self.pull_pos, self.anchor)

    def launch_velocity(self):
        """A velocidade aponta do quadrado para o ponto de repouso.
        Igual para todos os tipos: o peso nao muda a trajetoria do tiro."""
        ax, ay = self.anchor
        px, py = self.pull_pos
        return (ax - px) * POWER_FACTOR, (ay - py) * POWER_FACTOR

    def angle(self):
        vx, vy = self.launch_velocity()
        return math.degrees(math.atan2(-vy, vx))

    def predict_points(self, steps=PREDICT_STEPS, step_dt=PREDICT_DT):
        """Pontos da trajetoria prevista (so visual)."""
        vx, vy = self.launch_velocity()
        x, y = self.pull_pos
        pts = []
        for i in range(1, steps + 1):
            t = i * step_dt
            py = y + vy * t + 0.5 * GRAVITY * t * t
            if py > GROUND_Y:
                break
            pts.append((int(x + vx * t), int(py)))
        return pts

    # --- desenho ---
    def draw(self, screen):
        ax, ay = self.anchor
        px, py = self.pull_pos
        pygame.draw.rect(screen, WOOD, (self.x - POST_WIDTH // 2, self.y - POST_HEIGHT,
                                        POST_WIDTH, POST_HEIGHT))
        if self.state.loaded and self.loaded_type:
            if self.state.pulling:
                pygame.draw.line(screen, BLACK, (ax - ELASTIC_OFFSET, ay), (px, py), ELASTIC_WIDTH)
                pygame.draw.line(screen, BLACK, (ax + ELASTIC_OFFSET, ay), (px, py), ELASTIC_WIDTH)
                for p in self.predict_points():
                    pygame.draw.circle(screen, PREDICT_COLOR, p, PREDICT_DOT_RADIUS)
            size = self.loaded_type.size
            half = size // 2
            pygame.draw.rect(screen, self.loaded_type.color,
                             (int(px) - half, int(py) - half, size, size))
        if self.projectile:
            self.projectile.draw(screen)
