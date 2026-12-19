"""Fisica dos obstaculos. Deslizam, tombam sobre um apoio e caem.
As colisoes usam os mesmos quatro cantos que o desenho.
"""
import math
from balance import distribute
from collision import circle_hits_box, intersects
from settings import (GRAVITY, GROUND_Y, WIDTH, DAMAGE_FACTOR, PUSH_FACTOR,
                      FRICTION, MAX_OMEGA, CONTACT_EPS, CONTACT_STEPS, CRUSH_SPEED,
                      FALL_SAFE_SPEED, FALL_DAMAGE_FACTOR, MOVING_THRESHOLD,
                      MIN_KEEP_SPEED)


def height_at(points, x, bottom):
    """Altura da face de cima ou de baixo na vertical de x."""
    ys = []
    for i, (x1, y1) in enumerate(points):
        x2, y2 = points[i-1]
        if min(x1, x2) <= x <= max(x1, x2) and abs(x2-x1) > 1e-8:
            ys.append(y1 + (y2-y1) * (x-x1) / (x2-x1))
    if ys:
        return max(ys) if bottom else min(ys)



class World:
    def __init__(self, colliders, enemies):
        # as mesmas listas do Game: alteramos no sitio
        # cada collider (ObstacleCollision) contem o seu obstaculo em collider.obstacle
        self.colliders = colliders
        self.enemies = enemies
        self.geometry = None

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
            push = share * PUSH_FACTOR
            balance = self.balances()[collider]
            pivot = balance.pivot(proj.vx)
            if pivot and proj.vx:
                # Impulso em torno do apoio. Um tiro alto tem maior braco.
                x, y = pivot
                px = proj.x + (proj.size if proj.vx > 0 else 0)
                py = proj.y + proj.size / 2
                impulse = (px-x)*proj.vy - (py-y)*proj.vx
                spin = impulse * push * obstacle.mass / self._inertia(obstacle, balance, pivot)
                if spin * proj.vx > 0:
                    obstacle.omega += spin
                    push *= 0.5
            obstacle.vx += proj.vx * push
            proj.landed = True

    # ------------------------------------------------------------
    # um passo de simulacao; devolve os inimigos esmagados
    # ------------------------------------------------------------
    def _distribution(self):
        movable = [c for c in self.colliders if not c.obstacle.static and c.obstacle.alive]
        self.geometry = {c: c.corners() for c in self.colliders}
        result = distribute(movable, self._supports)
        self.geometry = None
        return result

    def balances(self):
        return self._distribution()[0]

    def step(self, dt):
        crushed = []
        balances, self.above, order = self._distribution()
        self.moved = set()
        # As cargas descem da cobertura para a base. O movimento faz o inverso.
        for c in reversed(order):
            if c.obstacle.alive:
                self._step_obstacle(c, dt, crushed, balances[c])
        self.colliders[:] = [c for c in self.colliders if c.obstacle.alive]
        return crushed

    def is_moving(self):
        return any(not c.obstacle.static
                   and (abs(c.obstacle.vx) > MOVING_THRESHOLD or abs(c.obstacle.vy) > MOVING_THRESHOLD
                        or abs(c.obstacle.omega) > 0)
                   for c in self.colliders)

    # ------------------------------------------------------------
    # c = a caixa (ObstacleCollision); o = o obstaculo que ela contem
    # ------------------------------------------------------------
    def _step_obstacle(self, c, dt, crushed, balance):
        o = c.obstacle
        speed = math.hypot(o.vx, o.vy)
        contacts = self._supports(c) if self.moved else balance.contacts
        if contacts:
            o.vy = 0.0
            self._apply_friction(o, dt)
        if o.vx:
            old_x = o.cx
            self._slide(c, dt)
            balance.moment += o.mass * (o.cx - old_x)
            contacts = self._supports(c)

        balance.contacts = contacts
        if not contacts:
            o.omega = 0.0
            o.vy += GRAVITY * dt
            speed = max(speed, o.vy)
            if self._move(c, 0, o.vy * dt):
                self._impact(o, o.vy)
                o.vy = 0.0
        else:
            pivot = balance.pivot(o.omega)
            if pivot:
                speed = max(speed, self._tip(c, balance, pivot, dt))
            else:
                o.omega = 0.0

        if speed > CRUSH_SPEED:
            for e in self.enemies:
                if e not in crushed and circle_hits_box(e.x, e.y, e.type.radius, c):
                    crushed.append(e)

    def _supports(self, c):
        """Os extremos do contacto podem ser cantos da viga ou do apoio."""
        points = self.geometry[c] if self.geometry else c.corners()
        contacts = [(x, y, None) for x, y in points if y >= GROUND_Y - CONTACT_EPS]
        left, right = min(points)[0], max(points)[0]
        bottom = max(y for x, y in points)
        for s in self.colliders:
            if s is c or not s.obstacle.alive:
                continue
            other = self.geometry[s] if self.geometry else s.corners()
            if min(y for x, y in other) > bottom + CONTACT_EPS:
                continue
            if min(right, max(other)[0]) - max(left, min(other)[0]) <= CONTACT_EPS:
                continue
            for x in sorted({p[0] for p in points + other}):
                y = height_at(points, x, True)
                top = height_at(other, x, False)
                if y is not None and top is not None and abs(y-top) <= CONTACT_EPS:
                    contacts.append((x, y, s))
        return contacts

    def _inertia(self, o, balance, pivot):
        x, y = pivot
        inertia = o.mass * ((o.w**2 + o.h**2)/12 + (o.cx-x)**2 + (o.cy-y)**2)
        return inertia + sum(m*((px-x)**2 + (py-y)**2) for m, px, py in balance.loads)

    def _tip(self, c, balance, pivot, dt):
        """O peso total pode acelerar a rotacao ou contrariar um impacto."""
        o = c.obstacle
        x, y = pivot
        dx, dy = o.cx - x, o.cy - y
        torque = GRAVITY * balance.mass * (balance.x - x)
        o.omega += torque / self._inertia(o, balance, pivot) * dt
        o.omega = max(-MAX_OMEGA, min(o.omega, MAX_OMEGA))
        angle = o.angle
        turn = o.omega * dt
        speed = abs(o.omega) * max(math.dist(pivot, pt) for pt in c.corners())

        # Uma ponta que sobe pode levantar os objetos que estavam sobre ela.
        lifted = {}
        todo = list(self.above.get(c, ()))
        while todo:
            top = todo.pop()
            if top is not c and top not in lifted:
                lifted[top] = top.obstacle.y
                todo.extend(self.above[top])

        def rotate(fraction):
            a = turn * fraction
            o.angle = angle + a
            o.move_to(x + dx*math.cos(a) - dy*math.sin(a) - o.w/2,
                      y + dx*math.sin(a) + dy*math.cos(a) - o.h/2)

            for top, old_y in lifted.items():
                top.obstacle.y = old_y
            if lifted:
                rise = 0.0
                corners = c.corners()
                for top in self.above[c]:
                    upper = top.corners()
                    for px, _ in corners + upper:
                        base = height_at(upper, px, True)
                        roof = height_at(corners, px, False)
                        if base is not None and roof is not None:
                            rise = max(rise, base-roof)
                for top, old_y in lifted.items():
                    top.obstacle.y = old_y - rise

        if self._advance(c, rotate, lifted):
            self._impact(o, speed)
            o.omega = 0.0
        return speed

    def _impact(self, o, speed):
        if speed > FALL_SAFE_SPEED:
            o.take_damage((speed - FALL_SAFE_SPEED) * FALL_DAMAGE_FACTOR)

    def _blocked(self, c):
        points = c.corners()
        if any(x < -1e-7 or x > WIDTH + 1e-7 or y > GROUND_Y + 1e-7 for x, y in points):
            return True
        return any(s is not c and s.obstacle.alive and intersects(points, s.corners(), 1e-7)
                   for s in self.colliders)

    def _advance(self, c, place, lifted=()):
        """Se bateu, procurar o ultimo ponto livre do movimento."""
        self.moved.add(c)
        def blocked():
            return self._blocked(c) or any(self._blocked(top) for top in lifted)

        place(1.0)
        if not blocked():
            return False
        low, high = 0.0, 1.0
        for _ in range(CONTACT_STEPS):
            mid = (low + high) / 2
            place(mid)
            if blocked():
                high = mid
            else:
                low = mid
        place(low)
        return True

    def _move(self, c, dx, dy):
        o = c.obstacle
        x, y = o.x, o.y
        return self._advance(c, lambda t: o.move_to(x + dx*t, y + dy*t))

    def _apply_friction(self, o, dt):
        decel = FRICTION * dt
        if abs(o.vx) <= decel:
            o.vx = 0.0
        else:
            o.vx -= math.copysign(decel, o.vx)

    def _slide(self, c, dt):
        o = c.obstacle
        if not self._move(c, o.vx * dt, 0):
            return
        points = c.corners()
        for s in self.colliders:
            other = s.obstacle
            if s is c or not other.alive or (other.cx - o.cx) * o.vx <= 0:
                continue
            ahead = [(x + math.copysign(CONTACT_EPS, o.vx), y) for x, y in points]
            if intersects(ahead, s.corners(), 1e-6) and not other.static:
                common = (o.mass * o.vx + other.mass * other.vx) / (o.mass + other.mass)
                o.vx = other.vx = common
                return
        o.vx = 0.0
