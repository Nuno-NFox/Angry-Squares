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