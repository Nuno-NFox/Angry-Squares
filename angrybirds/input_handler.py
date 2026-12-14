import pygame
from settings import LEFT_BUTTON
from commands import (StartPullCommand, DragCommand, ReleaseCommand,
                      UseAbilityCommand)


class InputHandler:
    """Traduz eventos do rato em comandos. O estado da fisga decide o que um clique faz."""

    def create_command(self, event, actor):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == LEFT_BUTTON:
            if actor.state.can_pull: # Pegar num projétil
                return StartPullCommand(event.pos)
            if actor.state.can_use_ability: # Utilizar a abilidade do projétil
                return UseAbilityCommand()
        elif event.type == pygame.MOUSEMOTION: # Puxar a fisga
            return DragCommand(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == LEFT_BUTTON: # Largar a fisga
            return ReleaseCommand()
        return None

    def handle_event(self, event, actor):
        command = self.create_command(event, actor)
        if command:
            command.execute(actor)
