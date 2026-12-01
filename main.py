from pathlib import Path

import pygame
from pygame._sdl2 import controller

from game import Game, PADDLE_X

ASSETS = Path(__file__).resolve().parent / "assets"
SIZE = (320, 180)


class Audio:
    def __init__(self):
        self.enabled = bool(pygame.mixer.get_init())
        self.pending = False
        if self.enabled:
            self.sounds = {p.stem: pygame.mixer.Sound(p) for p in (ASSETS / "audio").glob("*.wav")}
            self.music = pygame.mixer.Channel(0)
            self.effects = pygame.mixer.Channel(1)

    def play(self, name):
        if not self.enabled:
            return
        if name in ("titulo", "victory", "score", "start"):
            self.pending = name in ("score", "start")
            self.effects.stop()
            self.music.play(self.sounds[name], loops=-1 if name == "titulo" else 0)
        else:
            self.effects.play(self.sounds[name])

    def update(self):
        if self.enabled and self.pending and not self.music.get_busy():
            self.music.play(self.sounds["partida"], loops=-1)
            self.pending = False


class View:
    def __init__(self):
        self.canvas = pygame.Surface(SIZE)
        self.images = {p.stem: pygame.image.load(p).convert_alpha()
                       for p in (ASSETS / "sprites").rglob("*.png")}
        for i in range(2):
            self.images[f"trail_left_{i}"] = pygame.transform.flip(self.images[f"trail_{i}"], True, False)
        self.font = pygame.font.Font(None, 14)

    def sprite(self, name, x, y):
        self.canvas.blit(self.images[name], (x, y))

    def hint(self, text, y):
        label = self.font.render(text, False, (225, 238, 252), (12, 15, 31))
        self.canvas.blit(label, label.get_rect(center=(160, y)))

    def render(self, g):
        draw = self.sprite
        t = g.ticks
        self.canvas.fill((0, 0, 0))
        if g.state == "title":
            draw("bg_space", 0, 0)
            draw("ball", g.x // 16, g.y // 16)
            draw("logo", 100, 50)
            draw(f"mystery_{t // 8 % 4}", 152, 104)
            if t & 32:
                draw("lights_0", 128, 128)
                draw("lights_1", 176, 128)
            self.hint("Enter para jogar", 155)
            return self.canvas

        draw("arena", 0, 0)
        for side, paddle in enumerate(g.players):
            x = (4, 252)[side]
            draw(f"score_p{side + 1}", x, 0)
            draw(f"digit_{paddle.score}", x + 44, 6)
            if paddle.icon_time and (paddle.icon_time > 100 or t & 16):
                draw(f"pw_{paddle.icon}", (76, 228)[side], 4)
        for i, x in enumerate((112, 136, 168, 192)):
            draw(f"lights_{(t // 32 + i // 2) % 2}", x, 8)

        if g.state == "victory":
            draw("trophy", 144, 64)
            draw(f"score_p{g.winner + 1}", 128, 104)
            draw("digit_5", 172, 110)
            draw(f"collect_{t // 8 % 3}", (100, 196)[g.winner], 70)
            draw(f"impact_{t // 8 % 3}", (200, 104)[g.winner], 74)
            if g.age > 150:
                self.hint("Enter para voltar", 155)
            return self.canvas

        if g.box:
            draw(f"mystery_{t // 8 % 4}", g.box.x, g.box.y)
        for name, effect, delay in (("collect", g.collect, 8), ("impact", g.impact, 5)):
            if effect:
                x, y, start = effect
                frame = (t - start) // delay
                if frame < 3:
                    draw(f"{name}_{frame}", x, y)
        for side, paddle in enumerate(g.players):
            suffix = {60: "_big", 24: "_small", 40: ""}[paddle.height]
            x, y = PADDLE_X[side], paddle.y // 16
            draw(f"paddle_p{side + 1}{suffix}", x, y)
            if paddle.freeze:
                draw("frozen", x - 2, y + paddle.height // 2 - 22)
        if g.state != "point":
            x, y = g.x // 16, g.y // 16
            if g.fast:
                trail = "trail" if g.vx > 0 else "trail_left"
                draw(f"{trail}_{t // 4 % 2}", x - 12 if g.vx > 0 else x + 4, y)
            draw("ball_fast" if g.fast else "ball", x, y)
        return self.canvas


def main():
    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    try:
        screen = pygame.display.set_mode((960, 540))
        pygame.display.set_caption("Riscplay Pong")
        audio, view = Audio(), View()
        game = Game(audio.play)
        controller.init()
        pad = None
        clock = pygame.time.Clock()
        elapsed = 0
        while True:
            elapsed += min(clock.tick(60), 50)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                        game.action()
                if event.type == pygame.CONTROLLERDEVICEADDED and pad is None:
                    pad = controller.Controller(event.device_index)
                if event.type == pygame.CONTROLLERDEVICEREMOVED and pad and not pad.attached():
                    pad = None
                if event.type == pygame.CONTROLLERBUTTONDOWN and event.button == pygame.CONTROLLER_BUTTON_A:
                    game.action()

            keys = pygame.key.get_pressed()
            def pressed(button):
                return bool(pad and pad.get_button(button))

            up = keys[pygame.K_w] or pressed(pygame.CONTROLLER_BUTTON_DPAD_UP)
            down = keys[pygame.K_s] or pressed(pygame.CONTROLLER_BUTTON_DPAD_DOWN)
            join = keys[pygame.K_UP] or pressed(pygame.CONTROLLER_BUTTON_Y)
            lower = keys[pygame.K_DOWN] or pressed(pygame.CONTROLLER_BUTTON_A)
            while elapsed >= 10:
                game.tick(-1 if up else int(down), -1 if join else int(lower), bool(join))
                elapsed -= 10
            audio.update()
            pygame.transform.scale(view.render(game), screen.get_size(), screen)
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
