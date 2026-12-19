import pygame
from observer import Observer
from projectile import ProjectileTypeFactory
from settings import (TEXT, BLACK, WIDTH, MAX_PULL, MAX_SHOTS, OUTLINE_WIDTH,
                      HUD_MARGIN, HUD_LINE_HEIGHT, HUD_QUEUE_RIGHT_MARGIN,
                      HUD_QUEUE_SPACING, HUD_QUEUE_BASELINE, HUD_QUEUE_SIZE_NEXT,
                      HUD_QUEUE_SIZE)


class HUD(Observer):
    """Observer: atualiza-se com os eventos da fisga e desenha o texto."""

    def __init__(self, font):
        self.font = font
        self.last_distance = None
        self.state_name = "A mirar"

    def on_notify(self, event, data=None):
        if event == "SHOT_LANDED":
            self.last_distance = int(data)
        elif event == "STATE_CHANGED":
            self.state_name = data

    def draw(self, screen, slingshot, shots_left, score, queue):
        ptype = slingshot.projectile.type if slingshot.projectile else slingshot.loaded_type
        label = ptype.label if ptype else "-"
        if slingshot.pull_distance() > 0:
            force = f"{int(slingshot.pull_distance() / MAX_PULL * 100)}%"
            angle = f"{int(slingshot.angle())}"
        else:
            force = angle = "-"
        dist = str(self.last_distance) if self.last_distance is not None else "-"
        lines = [
            f"Quadrado: {label}   Forca: {force}   Angulo: {angle}",
            f"Tiros restantes: {shots_left}/{MAX_SHOTS}   Estado: {self.state_name}",
            f"Pontos: {score}   Distancia do ultimo tiro: {dist}",
            "ESC: pausa | R: reiniciar nivel | F3: fisica",
        ]
        if ptype and ptype.hint:
            lines.append(ptype.hint)
        for i, text in enumerate(lines):
            screen.blit(self.font.render(text, True, TEXT),
                        (HUD_MARGIN, HUD_MARGIN + i * HUD_LINE_HEIGHT))

        # fila dos quadrados que faltam (o da esquerda e o proximo)
        x = WIDTH - HUD_QUEUE_RIGHT_MARGIN - HUD_QUEUE_SPACING * len(queue)
        for i, name in enumerate(queue):
            t = ProjectileTypeFactory.get(name)
            size = HUD_QUEUE_SIZE_NEXT if i == 0 else HUD_QUEUE_SIZE
            rect = (x + i * HUD_QUEUE_SPACING, HUD_QUEUE_BASELINE - size, size, size)
            pygame.draw.rect(screen, t.color, rect)
            pygame.draw.rect(screen, BLACK, rect, OUTLINE_WIDTH)

