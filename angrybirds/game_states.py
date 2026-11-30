"""FINITE STATE MACHINE do jogo (ao nivel do programa):

    Menu --(ENTER/clique)--> Playing <--(ESC/P)--> Paused
      ^                        |                      |
      |                  (sem tiros)                  |
      |                        v                      |
      +---------(M)------- GameOver  <------(M)-------+

Cada estado trata dos seus eventos, do seu update e do seu desenho.
"""
import pygame
from settings import MAX_SHOTS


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
    def start(self, game):
        game.new_game()
        game.change_state(PlayingState())

    def handle_event(self, game, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.start(game)
            elif event.key == pygame.K_ESCAPE:
                game.running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.start(game)

    def draw(self, game):
        game.draw_scene()
        game.draw_overlay("Angry Squares", [
            "Arrasta o quadrado para tras e larga para disparar",
            f"Tens {MAX_SHOTS} tiros por nivel",
            "",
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
                game.new_game()  # reinicia o nivel com todos os tiros
                return
        game.input.handle_event(event, game.slingshot)

    def update(self, game, dt):
        game.slingshot.update(dt)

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


class GameOverState(GameState):
    def handle_event(self, game, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                game.new_game()
                game.change_state(PlayingState())
            elif event.key == pygame.K_m:
                game.change_state(MenuState())

    def draw(self, game):
        dist = game.hud.last_distance
        game.draw_scene()
        game.draw_overlay("Fim de jogo", [
            "Ficaste sem tiros!",
            f"Distancia do ultimo tiro: {dist if dist is not None else '-'}",
            "",
            "ENTER: jogar outra vez",
            "M: menu",
        ])
