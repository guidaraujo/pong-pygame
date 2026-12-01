"""Regras de Pong. Cada passo representa 10 ms, com 16 unidades por pixel."""
from dataclasses import dataclass
from random import choice, randint

import pygame

TOP, BOTTOM = 27, 177
PADDLE_X = (12, 300)
POWERS = ("speed", "grow", "shrink", "freeze", "invert")
DURATION = dict(speed=600, grow=800, shrink=800, freeze=200, invert=500)


@dataclass
class Paddle:
    y: int = 82 * 16
    score: int = 0
    grow: int = 0
    shrink: int = 0
    freeze: int = 0
    invert: int = 0
    icon: str = ""
    icon_time: int = 0

    @property
    def height(self):
        if self.grow and not self.shrink:
            return 60
        if self.shrink and not self.grow:
            return 24
        return 40

    def clamp(self):
        self.y = max(TOP * 16, min(self.y, (BOTTOM - self.height) * 16))

    def recenter(self, old_height):
        self.y += (old_height - self.height) * 8
        self.clamp()

    def move(self, direction, speed):
        if not self.freeze:
            self.y += direction * speed * (-1 if self.invert else 1)
            self.clamp()

    def tick(self):
        old_height = self.height
        for attr in ("grow", "shrink", "freeze", "invert", "icon_time"):
            setattr(self, attr, max(0, getattr(self, attr) - 1))
        if self.height != old_height:
            self.recenter(old_height)


class Game:
    def __init__(self, sound):
        self.sound = sound
        self.ticks = 0
        self.title()

    def title(self):
        self.state = "title"
        self.x, self.y = 40 * 16, 30 * 16
        self.vx, self.vy = 14, 9
        self.sound("titulo")

    def action(self):
        if self.state == "victory" and self.age > 150:
            self.title()
        elif self.state == "title":
            self.players = [Paddle(), Paddle()]
            self.human = False
            self.fast = self.power_delay = 0
            self.box = self.impact = self.collect = None
            self.box_wait = 450
            self.serve(choice((-1, 1)))
            self.sound("start")

    def serve(self, direction):
        self.state, self.age = "serve", 0
        self.x, self.y = 156 * 16, 98 * 16
        self.speed = 15
        self.vx, self.vy = direction * self.speed, randint(-7, 7)

    def power(self, owner, name):
        if name == "speed":
            self.fast = DURATION[name]
        else:
            target = self.players[owner if name == "grow" else 1 - owner]
            height = target.height
            setattr(target, name, DURATION[name])
            target.recenter(height)
        paddle = self.players[owner]
        paddle.icon, paddle.icon_time = name, DURATION[name]
        self.power_delay = 23

    def ball_step(self):
        self.x += self.vx + (self.vx // 2 if self.fast else 0)
        self.y += self.vy + (self.vy // 2 if self.fast else 0)
        if self.y < TOP * 16 or self.y > (BOTTOM - 8) * 16:
            wall = TOP if self.y < TOP * 16 else BOTTOM
            self.y = (TOP if wall == TOP else BOTTOM - 8) * 16
            self.vy = -self.vy
            self.impact = (self.x // 16 - 4, wall - 8, self.ticks)
            self.sound("wall")

        ball = pygame.Rect(self.x // 16, self.y // 16, 8, 8)
        side = int(self.vx > 0)
        paddle = self.players[side]
        bat = pygame.Rect(PADDLE_X[side], paddle.y // 16, 8, paddle.height)
        if ball.colliderect(bat):
            self.speed = min(self.speed + 1, 28)
            self.vx = -self.speed if side else self.speed
            self.vy = int((ball.centery - bat.centery) * 20 / (bat.height // 2 + 4))
            if self.vy == 0:
                self.vy = choice((-1, 1))
            edge = bat.left if side else bat.right
            self.x = (edge - 8 if side else edge) * 16
            self.impact = (edge - 8, ball.centery - 8, self.ticks)
            self.sound(f"paddle_{side}")

        if self.box and ball.colliderect(self.box):
            self.collect = (self.box.x - 4, self.box.y - 4, self.ticks)
            self.box, self.box_wait = None, 450
            self.sound("collect")
            self.power(int(self.vx < 0), choice(POWERS))

        if ball.x < -5 or ball.x > 317:
            self.winner = int(ball.x < -5)
            self.players[self.winner].score += 1
            self.fast = self.age = 0
            self.state = "victory" if self.players[self.winner].score == 5 else "point"
            self.sound("victory" if self.state == "victory" else "score")

    def tick(self, p1=0, p2=0, join=False):
        self.ticks += 1
        if self.state == "title":
            self.x += self.vx
            self.y += self.vy
            if not 4 * 16 <= self.x <= 308 * 16:
                self.vx = -self.vx
            if not 4 * 16 <= self.y <= 168 * 16:
                self.vy = -self.vy
            return

        self.age += 1
        if self.state == "victory":
            return
        if self.state != "point":
            self.players[0].move(p1, 26)
            self.human |= join
            right = self.players[1]
            if self.human:
                right.move(p2, 26)
            else:
                target = self.y + 64 if self.vx > 0 else 102 * 16
                delta = target - right.y - right.height * 8
                right.move(int(delta > 96) - int(delta < -96), 17)

        for paddle in self.players:
            paddle.tick()
        self.fast = max(0, self.fast - 1)
        if self.power_delay:
            self.power_delay -= 1
            if not self.power_delay:
                self.sound("power")

        if self.state == "point" and self.age >= 100:
            self.serve(1 if self.winner == 0 else -1)
        elif self.state == "serve" and self.age >= 60:
            self.state = "play"
        if self.state == "play":
            if self.box is None:
                self.box_wait -= 1
                if self.box_wait == 0:
                    self.box = pygame.Rect(randint(120, 183), randint(37, 150), 16, 16)
            self.ball_step()
