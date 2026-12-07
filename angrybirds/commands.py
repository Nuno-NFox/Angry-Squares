"""COMMAND: cada acao do rato e um objeto com execute().
execute() devolve True se a acao foi mesmo feita."""


class Command:
    def execute(self, actor):
        raise NotImplementedError


class StartPullCommand(Command):
    def __init__(self, pos):
        self.pos = pos

    def execute(self, actor):
        return actor.start_pull(self.pos)


class DragCommand(Command):
    def __init__(self, pos):
        self.pos = pos

    def execute(self, actor):
        return actor.drag(self.pos)


class ReleaseCommand(Command):
    def execute(self, actor):
        return actor.release()


class UseAbilityCommand(Command):
    """Clique durante o voo: ativa a habilidade do quadrado (ex.: acelerar)."""

    def execute(self, actor):
        return actor.use_ability()
