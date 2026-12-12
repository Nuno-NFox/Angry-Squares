"""FINITE STATE MACHINE da fisga:

    Aiming --(rato carrega)--> Pulling --(rato larga)--> Flying
       ^                          |                         |
       |                  (puxou pouco: cancela)        (aterra)
       |                          v                         v
       +--------------------- Aiming <--(0.8s)-- Reloading

Cada estado diz o que a fisga pode fazer (flags) e o que acontece no update.
"""
from settings import RELOAD_TIME



class State:
    name = "?"
    can_pull = False   # pode-se agarrar o quadrado?
    loaded = False     # ha um quadrado na fisga?
    pulling = False    # o quadrado esta a ser puxado?
    can_use_ability = False  # um clique ativa a habilidade do quadrado?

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
    can_use_ability = True

    def update(self, slingshot, dt):
        proj = slingshot.projectile
        proj.update(dt)
        if proj.landed:
            slingshot.notify("SHOT_LANDED", proj.distance())
            slingshot.projectile_box = None
            slingshot.change_state(ReloadingState())


class ReloadingState(State):
    name = "A recarregar"

    def enter(self, slingshot):
        self.timer = RELOAD_TIME

    def update(self, slingshot, dt):
        self.timer -= dt
        if self.timer <= 0:
            slingshot.change_state(AimingState())
