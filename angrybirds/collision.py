from settings import WIDTH, HEIGHT
import pygame

class Collision:
    def __init__(self, x, y, width, height):
        self.rect = [x, y, width, height]  # [left, top, right, bottom]
        self.coords = [x + y, x + y + width + height]  # (bottom left, top right)

    def update(self, x, y, width, height):
        self.rect[0] = x
        self.rect[1] = y
        self.rect[2] = width
        self.rect[3] = height
        self.coords[0] = x + y 
        self.coords[1] = x + y + width + height

    def check_collision(self, other):
       # Check if two shapes overlap
       pass
