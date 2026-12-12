"""Fisica dos obstaculos, toda feita por nos.
NAO usa colisoes do pygame (colliderect, sprite, mask): so matematica sobre
as caixas de colisao (AABB).

O que faz:
  - PARTIR : o quadrado causa dano (velocidade * fator do tipo de quadrado e do material);
             sem vida, o obstaculo parte.
  - CAIR   : um obstaculo sem apoio cai com gravidade e assenta no que estiver por baixo.
  - EMPURRAR: se aguenta o impacto, ganha velocidade horizontal, desliza e trava com atrito;
              ao bater noutro obstaculo reparte a velocidade (conservacao do momento).
  - ESCORREGAR: se o centro de massa deixa de estar sobre o apoio, escorrega para fora e cai.
  - ESMAGAR: um obstaculo rapido que toca num inimigo mata-o.

Limite: SEM ROTACAO. Nada tomba nem roda; os obstaculos so deslizam e caem na vertical.
"""
import math
from collision import circle_hits_box
from settings import (GRAVITY, GROUND_Y, WIDTH, DAMAGE_FACTOR, PUSH_FACTOR,
                      FRICTION, TIP_SPEED, CRUSH_SPEED,
                      FALL_SAFE_SPEED, FALL_DAMAGE_FACTOR, EPS, MOVING_THRESHOLD,
                      MIN_KEEP_SPEED)

STABLE, TIPPING, FALLING = "estavel", "escorrega", "cai"


class World:
    def __init__(self, colliders, enemies):
        # as mesmas listas do Game: alteramos no sitio
        # cada collider (ObstacleCollision) contem o seu obstaculo em collider.obstacle
        self.colliders = colliders
        self.enemies = enemies

    # ------------------------------------------------------------
    # o quadrado acerta num obstaculo
    # ------------------------------------------------------------
    def hit_by_projectile(self, collider, proj):
        obstacle = collider.obstacle
        if obstacle.static:
            proj.landed = True
            return
        speed = math.hypot(proj.vx, proj.vy)
        damage = speed * DAMAGE_FACTOR * proj.type.damage_against(obstacle.material)
        hp_before = obstacle.hp
        if obstacle.take_damage(damage):
            # partiu: sai do jogo e o quadrado continua, mais lento
            self.colliders.remove(collider)
            keep = max(MIN_KEEP_SPEED, (damage - hp_before) / damage) if damage > 0 else 0.0
            proj.vx *= keep
            proj.vy *= keep
        else:
            # aguentou: e empurrado (colisao inelastica) e o quadrado para
            share = proj.type.mass / (proj.type.mass + obstacle.mass)
            obstacle.vx += proj.vx * share * PUSH_FACTOR
            proj.landed = True

    # ------------------------------------------------------------
    # um passo de simulacao; devolve os inimigos esmagados
    # ------------------------------------------------------------
    def step(self, dt):
        crushed = []
        movable = [c for c in self.colliders if not c.obstacle.static]
        # de baixo para cima: o que esta por baixo assenta primeiro
        for c in sorted(movable, key=lambda c: c.obstacle.bottom, reverse=True):
            if c.obstacle.alive:
                self._step_obstacle(c, dt, crushed)
        self.colliders[:] = [c for c in self.colliders if c.obstacle.alive]
        return crushed

    def is_moving(self):
        return any(not c.obstacle.static
                   and (abs(c.obstacle.vx) > MOVING_THRESHOLD or abs(c.obstacle.vy) > MOVING_THRESHOLD)
                   for c in self.colliders)

    # ------------------------------------------------------------
    # c = a caixa (ObstacleCollision); o = o obstaculo que ela contem
    # ------------------------------------------------------------
    def _step_obstacle(self, c, dt, crushed):
        o = c.obstacle
        speed_before = math.hypot(o.vx, o.vy)
        state, direction = self._classify(c)

        if state == STABLE:
            o.vy = 0.0
            self._apply_friction(o, dt)
        elif state == TIPPING:
            o.vy = 0.0
            o.vx = direction * TIP_SPEED       # escorrega do apoio
        else:  # FALLING
            o.vy += GRAVITY * dt

        if o.vx:
            self._slide(c, dt)
        if state == FALLING:
            self._fall(c, dt)

        speed = max(speed_before, math.hypot(o.vx, o.vy))
        if speed > CRUSH_SPEED:
            for e in self.enemies:
                if e not in crushed and circle_hits_box(e.x, e.y, e.type.radius, c):
                    crushed.append(e)

    def _classify(self, c):
        """Esta apoiado, a escorregar de um apoio, ou a cair?"""
        o = c.obstacle
        if o.bottom >= GROUND_Y - EPS:
            return STABLE, 0
        under = [s for s in self.colliders
                 if s is not c and s.obstacle.alive
                 and abs(s.y - o.bottom) <= EPS
                 and c.overlap(s)[0] > EPS]
        if not under:
            return FALLING, 0
        left = min(s.x for s in under)
        right = max(s.x + s.w for s in under)
        if o.cx < left:
            return TIPPING, -1
        if o.cx > right:
            return TIPPING, +1
        return STABLE, 0

    def _apply_friction(self, o, dt):
        decel = FRICTION * dt
        if abs(o.vx) <= decel:
            o.vx = 0.0
        else:
            o.vx -= math.copysign(decel, o.vx)

    def _slide(self, c, dt):
        o = c.obstacle
        o.move_to(o.x + o.vx * dt, o.y)
        # limites do ecra
        if o.x < 0:
            o.move_to(0, o.y)
            o.vx = 0.0
        elif o.x + o.w > WIDTH:
            o.move_to(WIDTH - o.w, o.y)
            o.vx = 0.0
        # bater noutro obstaculo: encosta e reparte a velocidade
        for s in self.colliders:
            if s is c or not s.obstacle.alive:
                continue
            ox, oy = c.overlap(s)
            if ox > EPS and oy > EPS:
                if o.vx > 0:
                    o.move_to(s.x - o.w, o.y)
                else:
                    o.move_to(s.x + s.w, o.y)
                other = s.obstacle
                if other.static:
                    o.vx = 0.0
                else:
                    common = (o.mass * o.vx + other.mass * other.vx) / (o.mass + other.mass)
                    o.vx = other.vx = common

    def _fall(self, c, dt):
        o = c.obstacle
        old_bottom = o.bottom
        o.move_to(o.x, o.y + o.vy * dt)
        land_y = GROUND_Y if o.bottom >= GROUND_Y else None
        for s in self.colliders:
            if s is c or not s.obstacle.alive:
                continue
            if (c.overlap(s)[0] > EPS
                    and old_bottom <= s.y + EPS and o.bottom >= s.y):
                if land_y is None or s.y < land_y:
                    land_y = s.y        # a primeira superficie que apanha
        if land_y is not None:
            impact = o.vy
            o.move_to(o.x, land_y - o.h)
            o.vy = 0.0
            if impact > FALL_SAFE_SPEED:
                o.take_damage((impact - FALL_SAFE_SPEED) * FALL_DAMAGE_FACTOR)
