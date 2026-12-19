"""Equilibrio vertical. As cargas sao medidas em unidades de massa:
a gravidade e igual para todas e so entra no calculo do momento."""
from settings import CONTACT_EPS


class Balance:
    def __init__(self, obstacle, contacts):
        self.contacts = contacts     # (x, y, caixa de apoio ou None para o chao)
        self.mass = obstacle.mass
        self.moment = obstacle.mass * obstacle.cx
        self.loads = []

    @property
    def x(self):
        return self.moment / self.mass

    def add(self, mass, x, y):
        self.mass += mass
        self.moment += mass * x
        self.loads.append((mass, x, y))

    def pivot(self, omega=0):
        if not self.contacts:
            return None
        left = min(self.contacts, key=lambda p: p[0])
        right = max(self.contacts, key=lambda p: p[0])
        if omega > 0 or (not omega and self.x > right[0] + CONTACT_EPS):
            return right[:2]
        if omega < 0 or (not omega and self.x < left[0] - CONTACT_EPS):
            return left[:2]
        return None

    def reactions(self):
        """Repartir entre os dois contactos que enquadram a resultante.
        Com varios apoios e uma aproximacao. Nunca se duplica o peso."""
        if not self.contacts:
            return
        xs = sorted({p[0] for p in self.contacts})
        left = max((x for x in xs if x <= self.x), default=xs[0])
        right = min((x for x in xs if x >= self.x), default=xs[-1])
        if left == right:
            shares = [(left, 1.0)]
        else:
            fraction = (self.x - left) / (right - left)
            shares = [(left, 1 - fraction), (right, fraction)]
        for x, share in shares:
            points = [p for p in self.contacts if p[0] == x]
            for _, y, support in points:
                yield support, self.mass * share / len(points), x, y


def distribute(boxes, contacts):
    """Comecar nos objetos sem cargas e descer um piso de cada vez."""
    balances = {c: Balance(c.obstacle, contacts(c)) for c in boxes}
    above = {c: set() for c in boxes}
    for c, balance in balances.items():
        for _, _, support in balance.contacts:
            if support in above:
                above[support].add(c)

    pending = {c: len(above[c]) for c in boxes}
    ready = [c for c in boxes if not pending[c]]
    order = []
    while ready:
        c = ready.pop()
        order.append(c)
        for support, mass, x, y in balances[c].reactions():
            if support in balances:
                balances[support].add(mass, x, y)
        for support in {p[2] for p in balances[c].contacts if p[2] in balances}:
            pending[support] -= 1
            if not pending[support]:
                ready.append(support)
    # Nao recircular cargas se duas caixas inclinadas se apoiarem mutuamente.
    order.extend(c for c in boxes if pending[c])
    return balances, above, order
