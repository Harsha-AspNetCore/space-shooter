"""Settings that every part of the game shares."""

from pathlib import Path

WIDTH = 480
HEIGHT = 640
FPS = 60
ASSETS = Path(__file__).parent / "assets"
PLAYER_SPEED = 300  # pixels per second
BULLET_SPEED = 600  # pixels per second
FIRE_COOLDOWN = 250  # milliseconds between shots
ENEMY_SPEED = 150  # pixels per second
SPAWN_INTERVAL = 900  # milliseconds between enemies
EXPLOSION_TIME = 300  # milliseconds that an explosion shows
POINTS_PER_ENEMY = 50
LEVEL_POINTS = 500  # points for each new level
LEVEL_SPEEDUP = 30  # pixels per second faster, at each level
MIN_SPAWN_INTERVAL = 300  # milliseconds, the most often that enemies can come
START_LIVES = 3
INVINCIBLE_TIME = 1500  # milliseconds of safety after a hit
POWERUP_CHANCE = 0.2  # one destroyed enemy in five drops a power-up
POWERUP_SPEED = 120  # pixels per second
POWERUP_TIME = 8000  # milliseconds that a shield or a triple shot lasts
MAX_LIVES = 5
