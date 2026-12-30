"""The things that move in the game, each with its image and its position."""

import random
from enum import StrEnum, auto
from functools import lru_cache

import pygame

from settings import (
    ASSETS,
    BULLET_SPEED,
    EXPLOSION_TIME,
    HEIGHT,
    INVINCIBLE_TIME,
    PLAYER_SPEED,
    POWERUP_SPEED,
    WIDTH,
)

SCREEN_RECT = pygame.Rect(0, 0, WIDTH, HEIGHT)


@lru_cache
def load_image(name: str) -> pygame.Surface:
    """Loads an image from the assets folder, keeping its transparent pixels."""
    return pygame.image.load(ASSETS / name).convert_alpha()


class Player(pygame.sprite.Sprite):
    """The ship that the player flies along the bottom of the screen."""

    def __init__(self):
        super().__init__()
        self.image = load_image("player.png")
        self.rect = self.image.get_frect(midbottom=(WIDTH / 2, HEIGHT - 20))
        self.invincible_until = 0

    @property
    def invincible(self) -> bool:
        """True for a short time after the ship is hit."""
        return pygame.time.get_ticks() < self.invincible_until

    def make_invincible(self) -> None:
        """Protects the ship from hits for a short time."""
        self.invincible_until = pygame.time.get_ticks() + INVINCIBLE_TIME

    def update(self, dt: float) -> None:
        """Moves the ship with the arrow keys, by its speed times the frame time."""
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.rect.x -= PLAYER_SPEED * dt
        if keys[pygame.K_RIGHT]:
            self.rect.x += PLAYER_SPEED * dt
        self.rect.clamp_ip(SCREEN_RECT)
        blink = self.invincible and pygame.time.get_ticks() // 100 % 2 == 0
        self.image.set_alpha(60 if blink else 255)


class Bullet(pygame.sprite.Sprite):
    """A laser shot that flies up until it leaves the screen."""

    def __init__(self, position: tuple[float, float]):
        super().__init__()
        self.image = load_image("bullet.png")
        self.rect = self.image.get_frect(midbottom=position)

    def update(self, dt: float) -> None:
        """Moves the bullet up, and removes it once it's off the screen."""
        self.rect.y -= BULLET_SPEED * dt
        if self.rect.bottom < 0:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    """An enemy ship that flies down from a random place at the top."""

    def __init__(self, speed: float):
        super().__init__()
        self.image = load_image("enemy.png")
        x = random.randint(30, WIDTH - 30)
        self.rect = self.image.get_frect(midbottom=(x, 0))
        self.speed = speed

    def update(self, dt: float) -> None:
        """Moves the enemy down, and removes it once it passes the bottom."""
        self.rect.y += self.speed * dt
        if self.rect.top > HEIGHT:
            self.kill()


class Explosion(pygame.sprite.Sprite):
    """A short flash where something was destroyed."""

    def __init__(self, position: tuple[float, float]):
        super().__init__()
        self.image = load_image("explosion.png")
        self.rect = self.image.get_frect(center=position)
        self.born = pygame.time.get_ticks()

    def update(self, dt: float) -> None:
        """Removes the explosion once its time is up."""
        if pygame.time.get_ticks() - self.born > EXPLOSION_TIME:
            self.kill()


class PowerUpKind(StrEnum):
    """The kinds of power-up that a destroyed enemy can drop."""

    SHIELD = auto()
    TRIPLE_SHOT = auto()
    EXTRA_LIFE = auto()


class PowerUp(pygame.sprite.Sprite):
    """A power-up that falls from where an enemy was destroyed."""

    def __init__(self, kind: PowerUpKind, position: tuple[float, float]):
        super().__init__()
        self.kind = kind
        self.image = load_image(f"powerup_{kind}.png")
        self.rect = self.image.get_frect(center=position)

    def update(self, dt: float) -> None:
        """Lets the power-up fall, and removes it once it passes the bottom."""
        self.rect.y += POWERUP_SPEED * dt
        if self.rect.top > HEIGHT:
            self.kill()
