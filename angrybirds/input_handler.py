import pygame
from commands import StartPullCommand, DragCommand, ReleaseCommand


class InputHandler:

    def create_command(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return StartPullCommand(event.pos)
        if event.type == pygame.MOUSEMOTION:
            return DragCommand(event.pos)
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            return ReleaseCommand()
        return None

    def handle_event(self, event, actor):
        command = self.create_command(event)
        if command:
            command.execute(actor)