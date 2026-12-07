from observer import Observer
from settings import TEXT, MAX_PULL, MAX_SHOTS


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

    def draw(self, screen, slingshot, shots_left, score):
        if slingshot.pull_distance() > 0:
            force = f"{int(slingshot.pull_distance() / MAX_PULL * 100)}%"
            angle = f"{int(slingshot.angle())}"
        else:
            force = angle = "-"
        dist = str(self.last_distance) if self.last_distance is not None else "-"
        lines = [
            f"Forca: {force}   Angulo: {angle}",
            f"Tiros restantes: {shots_left}/{MAX_SHOTS}   Estado: {self.state_name}",
            f"Pontos: {score}   Distancia do ultimo tiro: {dist}",
            "ESC: pausa | R: reiniciar nivel",
        ]
        for i, text in enumerate(lines):
            screen.blit(self.font.render(text, True, TEXT), (10, 10 + i * 24))