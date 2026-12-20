"""Fisica dos obstaculos, toda feita por nos.
NAO usa colisoes do pygame (colliderect, sprite, mask): so matematica sobre
as caixas de colisao.

O que faz:
  - PARTIR : o quadrado causa dano (velocidade * fator do tipo de quadrado e do material);
             sem vida, o obstaculo parte.
  - CAIR   : um obstaculo sem apoio cai com gravidade e assenta no que estiver por baixo.
             Se vinha inclinado, endireita-se no ar e fica plano ao aterrar.
  - EMPURRAR: se aguenta o impacto, ganha velocidade horizontal, desliza e trava com atrito;
              ao bater noutro obstaculo reparte a velocidade (conservacao do momento).
  - TOMBAR : se o centro de massa deixa de estar sobre o apoio, o obstaculo RODA a volta da
             aresta do apoio. O centro de massa conta o PESO do obstaculo e de tudo o que
             leva em cima (uma pedra pesada numa ponta faz a viga tombar mais depressa).
                 binario    = soma(peso * distancia horizontal ao ponto de apoio)
                 inercia    = soma(m * (w^2 + h^2) / 12 + m * distancia^2)
                 aceleracao = binario / inercia
             Roda ate bater no chao ou noutro obstaculo (fica inclinado, encostado). Se o
             apoio desaparece, solta-se e cai. A carga escorrega e cai a partir de um angulo.
  - ESMAGAR: um obstaculo com energia cinetica suficiente (1/2 * massa * v^2) que toca num
             inimigo mata-o: o peso conta.

Limite: a rotacao so existe ao tombar (e a endireitar no ar). O resto continua a ser caixas.
"""
import math
from collision import polygon_depth
from settings import (GRAVITY, GROUND_Y, WIDTH, DAMAGE_FACTOR, PUSH_FACTOR,
                      FRICTION, CRUSH_ENERGY,
                      FALL_SAFE_SPEED, FALL_DAMAGE_FACTOR, EPS, MOVING_THRESHOLD,
                      MIN_KEEP_SPEED, SLOPE_SLIDE_SPEED, TILT_MAX_ANGLE, RIDER_SLIP_ANGLE, LEVEL_SPEED,
                      TILT_BISECT_STEPS)

STABLE, TIPPING, FALLING = "estavel", "tomba", "cai"
QUARTER_TURN = math.pi / 2
MAX_ANGLE = math.radians(TILT_MAX_ANGLE)
SLIP_ANGLE = math.radians(RIDER_SLIP_ANGLE)


class Tilt:
    """Um obstaculo (base) a tombar a volta de um ponto de apoio (pivot), a levar
    consigo a carga (riders) que tem em cima. Roda tudo junto, como um so corpo."""

    def __init__(self, base, pivot, riders):
        self.base = base            # ObstacleCollision que tomba
        self.pivot = pivot          # (x, y) da aresta do apoio
        self.riders = riders        # caixas que vao em cima da base
        self.omega = 0.0            # velocidade angular (rad/s, + = sentido dos ponteiros)
        self.at_rest = False        # encostado a algo: ja nao roda

    def members(self):
        return [self.base] + self.riders


class World:
    def __init__(self, colliders, enemies):
        # as mesmas listas do Game: alteramos no sitio
        # cada collider (ObstacleCollision) contem o seu obstaculo em collider.obstacle
        self.colliders = colliders
        self.enemies = enemies
        self.tilts = []             # os grupos que estao a tombar (ou encostados)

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
            if not self._in_tilt(collider):      # o que esta a tombar nao desliza
                share = proj.type.mass / (proj.type.mass + obstacle.mass)
                obstacle.vx += proj.vx * share * PUSH_FACTOR
            proj.landed = True

    # ------------------------------------------------------------
    # um passo de simulacao; devolve os inimigos esmagados
    # ------------------------------------------------------------
    def step(self, dt):
        crushed = []
        for tilt in list(self.tilts):
            self._step_tilt(tilt, dt, crushed)
        movable = [c for c in self.colliders if not c.obstacle.static]
        # de baixo para cima: o que esta por baixo assenta primeiro
        for c in sorted(movable, key=lambda c: c.y + c.h, reverse=True):
            if c.obstacle.alive and not self._in_tilt(c):
                self._step_obstacle(c, dt, crushed)
        self.colliders[:] = [c for c in self.colliders if c.obstacle.alive]
        return crushed

    def is_moving(self):
        if any(not t.at_rest for t in self.tilts):
            return True
        return any(not c.obstacle.static
                   and (abs(c.obstacle.vx) > MOVING_THRESHOLD or abs(c.obstacle.vy) > MOVING_THRESHOLD)
                   for c in self.colliders)

    # ------------------------------------------------------------
    # c = a caixa (ObstacleCollision); o = o obstaculo que ela contem
    # ------------------------------------------------------------
    def _step_obstacle(self, c, dt, crushed):
        o = c.obstacle
        speed_before = math.hypot(o.vx, o.vy)
        state, info = self._classify(c)

        if state == TIPPING:
            self._start_tilt(c, *info)       # a partir do proximo passo, roda
            return
        if state == STABLE:
            if o.angle:                      # estava inclinado e assentou: fica plano
                self._flatten(c)
            o.vy = 0.0
            self._apply_friction(o, dt)
        else:  # FALLING
            o.vy += GRAVITY * dt
            self._level(o, dt)

        if o.vx:
            self._slide(c, dt)
        if state == FALLING:
            self._fall(c, dt)

        self._crush(c, max(speed_before, math.hypot(o.vx, o.vy)), crushed)

    def _crush(self, c, speed, crushed):
        """Um obstaculo com energia cinetica suficiente mata os inimigos em que toca."""
        if 0.5 * c.obstacle.mass * speed * speed <= CRUSH_ENERGY:
            return
        for e in self.enemies:
            if e not in crushed and c.hit_circle(e.x, e.y, e.type.radius):
                crushed.append(e)

    # ------------------------------------------------------------
    # apoio, carga e centro de massa
    # ------------------------------------------------------------
    def _classify(self, c):
        """Esta apoiado, a tombar de um apoio, ou a cair?
        Devolve (estado, info); em TIPPING, info = (direcao, x da aresta do apoio)."""
        bottom = c.y + c.h
        if bottom >= GROUND_Y - EPS:
            return STABLE, None
        left_edge, right_edge = c.x, c.x + c.w
        under = []
        for s in self.colliders:
            if s is c or not s.obstacle.alive or s.is_rotated:
                continue                    # numa rampa nao se fica parado: escorrega
            if abs(s.y - bottom) <= EPS and c.overlap(s)[0] > EPS:
                under.append(s)
        if not under:
            return FALLING, None
        left = min(s.x for s in under)
        right = max(s.x + s.w for s in under)
        gx = self._stack_center_x(c)
        if gx < left:
            return TIPPING, (-1, left)
        if gx > right:
            return TIPPING, (+1, right)
        return STABLE, None

    def _riders(self, c):
        """A carga de c: o que assenta em c, o que assenta nisso, etc."""
        found = []
        todo = [c]
        while todo:
            base = todo.pop()
            base_top = base.y
            for s in self.colliders:
                if (s is base or s is c or s in found
                        or s.obstacle.static or not s.obstacle.alive):
                    continue
                if abs((s.y + s.h) - base_top) <= EPS and s.overlap(base)[0] > EPS \
                        and not self._in_tilt(s):
                    found.append(s)
                    todo.append(s)
        return found

    def _stack_center_x(self, c):
        """Centro de massa horizontal de c e da carga que leva, pesado pelo peso de cada um."""
        members = [c] + self._riders(c)
        weight = sum(m.obstacle.weight for m in members)
        return sum(m.obstacle.weight * m.obstacle.cx for m in members) / weight

    def _in_tilt(self, c):
        return any(c is t.base or c in t.riders for t in self.tilts)

    # ------------------------------------------------------------
    # tombar
    # ------------------------------------------------------------
    def _start_tilt(self, c, direction, pivot_x):
        o = c.obstacle
        pivot = (pivot_x, o.bottom)
        riders = self._riders(c)
        tilt = Tilt(c, pivot, riders)
        # se vinha a deslizar para fora do apoio, essa velocidade passa a rotacao
        if o.vx * direction > 0:
            momentum_arm = pivot[1] - o.cy                      # altura do centro acima do apoio
            tilt.omega = o.mass * o.vx * momentum_arm / self._inertia_about(tilt.members(), pivot)
        for m in tilt.members():
            m.obstacle.vx = m.obstacle.vy = 0.0
        self.tilts.append(tilt)

    @staticmethod
    def _inertia_about(members, pivot):
        px, py = pivot
        return sum(m.obstacle.inertia
                   + m.obstacle.mass * ((m.obstacle.cx - px) ** 2 + (m.obstacle.cy - py) ** 2)
                   for m in members)

    def _step_tilt(self, tilt, dt, crushed):
        base = tilt.base
        o = base.obstacle
        if not o.alive:                      # a base partiu-se: a carga cai
            self._release(tilt)
            return
        tilt.riders = [r for r in tilt.riders if r.obstacle.alive]
        if not self._has_support(tilt):      # o apoio desapareceu: solta-se e cai
            self._release(tilt)
            return

        px, py = tilt.pivot
        members = tilt.members()
        torque = sum(m.obstacle.weight * (m.obstacle.cx - px) for m in members)
        inertia = self._inertia_about(members, tilt.pivot)
        tilt.omega += torque / inertia * dt
        dtheta = tilt.omega * dt

        # quanto pode rodar neste passo sem entrar no chao ou noutro obstaculo?
        others = [(s.x, s.y, s.x + s.w, s.y + s.h, s.corners())
                  for s in self.colliders
                  if s.obstacle.alive and s is not base and s not in tilt.riders]
        fraction = self._free_fraction(o, tilt.pivot, dtheta, others)
        for m in members:
            m.obstacle.rotate_about(px, py, dtheta * fraction)

        omega_before = tilt.omega
        tilt.at_rest = fraction < 1.0
        if tilt.at_rest:                     # bateu: pancada e fica encostado
            self._hit_surface(o, tilt.pivot, omega_before)
            tilt.omega = 0.0

        for m in members:                    # esmaga o que apanhar pelo caminho
            reach = math.hypot(m.obstacle.cx - px, m.obstacle.cy - py)
            self._crush(m, abs(omega_before) * reach, crushed)

        if abs(o.angle) >= MAX_ANGLE:        # rodou demais: solta-se e cai
            self._release(tilt)
        elif tilt.riders and abs(o.angle) > SLIP_ANGLE:
            self._release(tilt, riders_only=True)   # a carga escorrega

    def _free_fraction(self, o, pivot, dtheta, boxes):
        """Fracao de dtheta que se pode rodar antes do primeiro contacto (1 = sem contacto)."""
        if dtheta == 0 or not self._blocked(self._corners_after(o, pivot, dtheta), boxes):
            return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(TILT_BISECT_STEPS):
            mid = (lo + hi) / 2
            if self._blocked(self._corners_after(o, pivot, dtheta * mid), boxes):
                hi = mid
            else:
                lo = mid
        return lo

    @staticmethod
    def _corners_after(o, pivot, angle):
        """Cantos do obstaculo se rodasse `angle` a volta do pivot (sem o mexer)."""
        px, py = pivot
        c, s = math.cos(angle), math.sin(angle)
        return [(px + (x - px) * c - (y - py) * s, py + (x - px) * s + (y - py) * c)
                for x, y in o.corners()]

    @staticmethod
    def _blocked(points, boxes):
        """O poligono (os cantos do obstaculo a rodar) entrou no chao ou noutro obstaculo?
        Teste exato (SAT): so a ponta de um canto dentro da outra caixa nao chega, tambem
        conta uma aresta a atravessar um canto do outro. Tocar (ate EPS) nao conta."""
        min_x = min(x for x, _ in points)
        max_x = max(x for x, _ in points)
        min_y = min(y for _, y in points)
        max_y = max(y for _, y in points)
        if max_y > GROUND_Y:
            return True
        for x0, y0, x1, y1, corners in boxes:
            if max_x <= x0 or min_x >= x1 or max_y <= y0 or min_y >= y1:
                continue
            if polygon_depth(points, corners) > EPS:
                return True
        return False

    def _hit_surface(self, o, pivot, omega):
        """Pancada ao encostar: o ponto mais afastado do apoio chega com esta velocidade."""
        px, py = pivot
        speed = abs(omega) * max(math.hypot(x - px, y - py) for x, y in o.corners())
        if speed > FALL_SAFE_SPEED:
            o.take_damage((speed - FALL_SAFE_SPEED) * FALL_DAMAGE_FACTOR)

    def _has_support(self, tilt):
        """Ainda existe algo por baixo do ponto de apoio?"""
        px, py = tilt.pivot
        members = tilt.members()
        for s in self.colliders:
            if s in members or not s.obstacle.alive:
                continue
            if s.x - EPS <= px <= s.x + s.w + EPS and abs(s.y - py) <= 2 * EPS:
                return True
        return False

    def _release(self, tilt, riders_only=False):
        """Solta (a carga e/ou a base): passam a corpos livres com a velocidade do ponto
        onde estavam a rodar (v = omega x r)."""
        px, py = tilt.pivot
        members = tilt.riders if riders_only else tilt.members()
        for m in members:
            o = m.obstacle
            o.vx = -tilt.omega * (o.cy - py)
            o.vy = tilt.omega * (o.cx - px)
            if riders_only or tilt.at_rest:
                # estava encostado a algo (a carga, a escorregar pela rampa; a base, apoiada
                # noutro obstaculo): endireita ja, senao atravessava-o ao cair
                self._flatten(m)
        if riders_only:
            tilt.riders = []
        else:
            self.tilts.remove(tilt)

    # ------------------------------------------------------------
    # atrito, deslizar, cair
    # ------------------------------------------------------------
    def _apply_friction(self, o, dt):
        decel = FRICTION * dt
        if abs(o.vx) <= decel:
            o.vx = 0.0
        else:
            o.vx -= math.copysign(decel, o.vx)

    def _level(self, o, dt):
        """Um obstaculo inclinado a cair vai-se endireitando ate ao plano mais proximo."""
        if not o.angle:
            return
        target = o.flat_quarter() * QUARTER_TURN
        step = LEVEL_SPEED * dt
        diff = target - o.angle
        o.angle = target if abs(diff) <= step else o.angle + math.copysign(step, diff)

    def _flatten(self, c):
        """Poe o obstaculo plano mantendo a base onde estava."""
        o = c.obstacle
        bottom = c.y + c.h
        o.make_flat()
        o.move_to(o.x, bottom - o.h)
        self._lift_out(c)

    def _lift_out(self, c):
        """Depois de endireitar, a caixa muda de forma: se ficou dentro de algo, sai pelo caminho mais curto
        (para cima ou para o lado)."""
        o = c.obstacle
        for _ in range(4):
            lifted = False
            for s in self.colliders:
                if s is c or not s.obstacle.alive:
                    continue
                ox, oy = c.overlap(s)
                if ox > EPS and oy > EPS and c.check_collision(s):
                    top = s.top_y(c.x, c.x + c.w)
                    if top is None:
                        continue
                    up = (c.y + c.h) - top
                    if up <= 0:
                        continue
                    if ox < up:
                        # mais perto de sair para o lado do que de subir: nao salta para cima
                        side = 1 if c.x + c.w / 2 >= s.x + s.w / 2 else -1
                        o.move_to(o.x + side * ox, o.y)
                    else:
                        o.move_to(o.x, o.y - up)
                    lifted = True
            if not lifted:
                break

    def _slide(self, c, dt):
        o = c.obstacle
        old_x = o.x
        o.move_to(o.x + o.vx * dt, o.y)
        # limites do ecra
        if c.x < 0:
            o.move_to(o.x - c.x, o.y)
            o.vx = 0.0
        elif c.x + c.w > WIDTH:
            o.move_to(o.x - (c.x + c.w - WIDTH), o.y)
            o.vx = 0.0
        # bater noutro obstaculo: encosta e reparte a velocidade
        for s in self.colliders:
            if s is c or not s.obstacle.alive:
                continue
            ox, oy = c.overlap(s)
            if ox > EPS and oy > EPS:
                if c.is_rotated or s.is_rotated:
                    # a caixa de um obstaculo inclinado e maior do que ele: so conta se tocar
                    # mesmo (teste exato) e, nesse caso, para onde estava (sem saltos)
                    if c.check_collision(s):
                        o.move_to(old_x, o.y)
                        o.vx = 0.0
                    continue
                if o.vx > 0:
                    o.move_to(o.x + (s.x - (c.x + c.w)), o.y)
                else:
                    o.move_to(o.x + ((s.x + s.w) - c.x), o.y)
                other = s.obstacle
                if other.static:
                    o.vx = 0.0
                else:
                    common = (o.mass * o.vx + other.mass * other.vx) / (o.mass + other.mass)
                    o.vx = other.vx = common

    def _fall(self, c, dt):
        o = c.obstacle
        old_bottom = c.y + c.h
        o.move_to(o.x, o.y + o.vy * dt)
        bottom = c.y + c.h
        left, right = c.x, c.x + c.w
        land_y = GROUND_Y if bottom >= GROUND_Y else None
        slope = None                        # rampa onde aterrou (escorrega por ela)
        for s in self.colliders:
            if s is c or not s.obstacle.alive:
                continue
            if c.overlap(s)[0] > EPS:
                top = s.top_y(left, right)
                if top is not None and old_bottom <= top + EPS and bottom >= top:
                    if land_y is None or top < land_y:
                        land_y = top        # a primeira superficie que apanha
                        slope = s if s.is_rotated else None
        if land_y is not None:
            impact = o.vy
            was_rotated = bool(o.angle)
            if was_rotated:
                o.make_flat()               # aterrou: fica plano
            o.move_to(o.x, land_y - o.h)
            if was_rotated:
                self._lift_out(c)
            o.vy = 0.0
            if slope is not None and not o.vx:
                # aterrou numa rampa: escorrega para o lado em que ela desce
                o.vx = math.copysign(SLOPE_SLIDE_SPEED, slope.obstacle.angle)
            if impact > FALL_SAFE_SPEED:
                o.take_damage((impact - FALL_SAFE_SPEED) * FALL_DAMAGE_FACTOR)
