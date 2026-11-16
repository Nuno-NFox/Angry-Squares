class State:
    name = "?"
    can_pull = False   
    loaded = False     
    pulling = False    

    def enter(self, slingshot):
        pass

    def update(self, slingshot, dt):
        pass

    def exit(self, slingshot):
        pass


class AimingState(State):
    name = "A mirar"
    can_pull = True
    loaded = True

    def enter(self, slingshot):
        slingshot.reset_pull()


class PullingState(State):
    name = "A puxar"
    loaded = True
    pulling = True


class FlyingState(State):
    name = "No ar"

    def update(self, slingshot, dt):
        proj = slingshot.projectile
        proj.update(dt)
        if proj.landed:
            slingshot.notify("SHOT_LANDED", proj.distance())
            slingshot.projectile = None
            slingshot.change_state(ReloadingState())


class ReloadingState(State):
    name = "A recarregar"
    RELOAD_TIME = 0.8

    def enter(self, slingshot):
        self.timer = self.RELOAD_TIME

    def update(self, slingshot, dt):
        self.timer -= dt
        if self.timer <= 0:
            slingshot.change_state(AimingState())