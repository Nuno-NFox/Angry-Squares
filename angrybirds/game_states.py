"""FINITE STATE MACHINE do jogo (ao nivel do programa):

    Menu --(ENTER/clique)--> Playing <--(ESC/P)--> Paused
      ^                        |   |                  |
      |        (sem tiros e tudo parado) (sem inimigos e tudo parado)
      |                        v   v                  |
      +---------(M)------ GameOver / Victory <--(M)---+

Cada estado trata dos seus eventos, do seu update e do seu desenho.
"""
import os
import pygame
from level_loader import list_levels
from settings import MAX_SHOTS, PHYSICS_STEPS, LEFT_BUTTON


class GameState:
    def enter(self, game):
        pass

    def exit(self, game):
        pass

    def handle_event(self, game, event):
        pass

    def update(self, game, dt):
        pass

    def draw(self, game):
        pass


class MenuState(GameState):
    def enter(self, game):
        self.levels = list_levels()
        if game.level_path not in self.levels:
            game.level_path = None

    def cycle_level(self, game):
        choices = [None] + self.levels          # None = aleatorio
        i = choices.index(game.level_path)
        game.level_path = choices[(i + 1) % len(choices)]

    def start(self, game):
        game.new_game()
        game.change_state(PlayingState())

    def handle_event(self, game, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.start(game)
            elif event.key == pygame.K_l:
                self.cycle_level(game)
            elif event.key == pygame.K_ESCAPE:
                game.running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == LEFT_BUTTON:
            self.start(game)

    def draw(self, game):
        name = os.path.basename(game.level_path) if game.level_path else "aleatorio"
        game.draw_scene()
        game.draw_overlay("Angry Squares", [
            "Arrasta o quadrado para tras e larga para disparar",
            f"Tens {MAX_SHOTS} tiros por nivel: acerta em todos os inimigos!",
            "",
            f"Nivel: {name}",
            "L: mudar o nivel", 
            "ENTER ou clique: jogar",
            "ESC: sair",
        ])


class PlayingState(GameState):
    def exit(self, game):
        # se o jogador estava a puxar, cancela (o rato pode ser largado em pausa)
        game.slingshot.cancel_pull()

    def handle_event(self, game, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_p):
                game.change_state(PausedState())
                return
            if event.key == pygame.K_r:
                game.restart_level()
                return
        game.input.handle_event(event, game.slingshot)

    def update(self, game, dt):
        # sub-passos: tudo anda menos por passo e nao atravessa obstaculos finos
        step = dt / PHYSICS_STEPS
        for _ in range(PHYSICS_STEPS):
            game.slingshot.update(step)
            game.check_collisions()
            game.update_physics(step)
        game.check_end(dt)

    def draw(self, game):
        game.draw_scene()


class PausedState(GameState):
    def handle_event(self, game, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_p):
                game.change_state(PlayingState())
            elif event.key == pygame.K_m:
                game.change_state(MenuState())

    def draw(self, game):
        game.draw_scene()
        game.draw_overlay("Pausa", ["ESC ou P: continuar", "M: menu"])


class EndState(GameState):
    """Base dos ecras finais (vitoria e derrota)."""

    def handle_event(self, game, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                if event.key == pygame.K_r:
                    game.restart_level()
                else:
                    game.new_game()
                game.change_state(PlayingState())
            elif event.key == pygame.K_m:
                game.change_state(MenuState())


class GameOverState(EndState):
    def draw(self, game):
        game.draw_scene()
        game.draw_overlay("Fim de jogo", [
            "Ficaste sem tiros!",
            f"Pontos: {game.score}",
            "",
            "R: repetir | ENTER: jogar outra vez",
            "M: menu",
        ])


class VictoryState(EndState):
    def draw(self, game):
        used = MAX_SHOTS - game.shots_left
        game.draw_scene()
        game.draw_overlay("Vitoria!", [
            "Acertaste em todos os inimigos!",
            f"Pontos: {game.score}   Tiros usados: {used}/{MAX_SHOTS}",
            "",
            "R: repetir | ENTER: jogar outra vez",
            "M: menu",
        ])
