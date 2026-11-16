"""OBSERVER: quem quer saber dos eventos regista-se no Subject."""


class Observer:
    def on_notify(self, event, data=None):
        raise NotImplementedError


class Subject:
    def __init__(self):
        self.observers = []

    def add_observer(self, observer):
        self.observers.append(observer)

    def notify(self, event, data=None):
        for obs in self.observers:
            obs.on_notify(event, data)
