from enum import Enum, auto

import pygame

from scores import load_high_score, save_high_score
from settings import (
    ASSETS,
    ENEMY_SPEED,
    FIRE_COOLDOWN,
    FPS,
    HEIGHT,
    LEVEL_POINTS,
    LEVEL_SPEEDUP,
    MIN_SPAWN_INTERVAL,
    POINTS_PER_ENEMY,
    SPAWN_INTERVAL,
    START_LIVES,
    WIDTH,
)
from sprites import Bullet, Enemy, Explosion, Player

SPAWN_ENEMY = pygame.event.custom_type()


class GameState(Enum):
    """The screens that the game can show."""

    TITLE = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


class Game:
    """The Space Shooter game: its window and its game loop."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.background = pygame.image.load(ASSETS / "background.png").convert()
        self.font = pygame.font.Font(None, 28)
        self.big_font = pygame.font.Font(None, 56)
        self.high_score = load_high_score()
        self.laser_sound = pygame.mixer.Sound(ASSETS / "laser.wav")
        self.laser_sound.set_volume(0.3)
        self.explosion_sound = pygame.mixer.Sound(ASSETS / "explosion.wav")
        self.explosion_sound.set_volume(0.5)
        pygame.mixer.music.load(ASSETS / "music.wav")
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)
        self.state = GameState.TITLE
        self.running = True
        self.reset()

    def reset(self) -> None:
        """Starts a new game: a fresh ship, no enemies and no score."""
        self.player = Player()
        self.all_sprites = pygame.sprite.Group(self.player)
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.last_shot = 0
        self.score = 0
        self.lives = START_LIVES
        self.level = 1
        pygame.time.set_timer(SPAWN_ENEMY, SPAWN_INTERVAL)

    def handle_events(self) -> None:
        """Reads what the player did since the last frame."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)
            elif event.type == SPAWN_ENEMY and self.state == GameState.PLAYING:
                self.spawn_enemy()

    def handle_key(self, key: int) -> None:
        """Reacts to a key press, depending on the screen that's showing."""
        match self.state:
            case GameState.TITLE | GameState.GAME_OVER:
                if key == pygame.K_RETURN:
                    self.reset()
                    self.state = GameState.PLAYING
            case GameState.PLAYING:
                if key == pygame.K_p:
                    self.state = GameState.PAUSED
            case GameState.PAUSED:
                if key == pygame.K_p:
                    self.state = GameState.PLAYING

    def update(self, dt: float) -> None:
        """Moves the game world forward by dt seconds."""
        fps = self.clock.get_fps()
        pygame.display.set_caption(f"Space Shooter - {fps:.0f} FPS")
        if self.state != GameState.PLAYING:
            return
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            self.shoot()
        self.all_sprites.update(dt)
        self.check_collisions()
        self.update_level()

    def shoot(self) -> None:
        """Fires a bullet from the ship's nose, unless the last shot was too recent."""
        now = pygame.time.get_ticks()
        if now - self.last_shot < FIRE_COOLDOWN:
            return
        self.last_shot = now
        bullet = Bullet(self.player.rect.midtop)
        self.all_sprites.add(bullet)
        self.bullets.add(bullet)
        self.laser_sound.play()

    def spawn_enemy(self) -> None:
        """Sends a new enemy down from the top of the screen."""
        speed = ENEMY_SPEED + LEVEL_SPEEDUP * (self.level - 1)
        enemy = Enemy(speed)
        self.all_sprites.add(enemy)
        self.enemies.add(enemy)

    def check_collisions(self) -> None:
        """Destroys the enemies that bullets hit, and notices when the ship is hit."""
        hits = pygame.sprite.groupcollide(self.enemies, self.bullets, True, True)
        for enemy in hits:
            self.explode(enemy.rect.center)
            self.score += POINTS_PER_ENEMY
        crashed = pygame.sprite.spritecollide(self.player, self.enemies, True)
        for enemy in crashed:
            self.explode(enemy.rect.center)
        if crashed and not self.player.invincible:
            self.lose_life()

    def explode(self, position: tuple[float, float]) -> None:
        """Shows an explosion at the given position."""
        self.all_sprites.add(Explosion(position))
        self.explosion_sound.play()

    def lose_life(self) -> None:
        """Takes a life after a hit, and ends the game when none are left."""
        self.lives -= 1
        if self.lives > 0:
            self.player.make_invincible()
        else:
            self.game_over()

    def game_over(self) -> None:
        """Ends the game, saving the score if it's a new high score."""
        if self.score > self.high_score:
            self.high_score = self.score
            save_high_score(self.score)
        self.state = GameState.GAME_OVER

    def update_level(self) -> None:
        """Moves up a level every LEVEL_POINTS points, and sends enemies more often."""
        level = self.score // LEVEL_POINTS + 1
        if level > self.level:
            self.level = level
            interval = round(SPAWN_INTERVAL * 0.9 ** (level - 1))
            pygame.time.set_timer(SPAWN_ENEMY, max(MIN_SPAWN_INTERVAL, interval))

    def draw(self) -> None:
        """Draws one frame of the screen that's showing, and shows it."""
        self.screen.blit(self.background, (0, 0))
        match self.state:
            case GameState.TITLE:
                self.draw_panel(40, 195, WIDTH - 80, 220)
                self.draw_centered("SPACE SHOOTER", self.big_font, 250, "deepskyblue")
                self.draw_centered("Press Enter to start", self.font, 330)
                self.draw_centered(f"High score: {self.high_score}", self.font, 370)
            case GameState.PLAYING:
                self.draw_world()
            case GameState.PAUSED:
                self.draw_world()
                self.draw_panel(120, 260, WIDTH - 240, 80)
                self.draw_centered("PAUSED", self.big_font, 300)
            case GameState.GAME_OVER:
                self.draw_panel(40, 195, WIDTH - 80, 220)
                self.draw_centered("GAME OVER", self.big_font, 250, "deepskyblue")
                self.draw_centered(f"Score: {self.score}", self.font, 330)
                self.draw_centered("Press Enter to play again", self.font, 370)
        pygame.display.flip()

    def draw_world(self) -> None:
        """Draws the sprites and the heads-up display."""
        self.all_sprites.draw(self.screen)
        self.draw_hud()

    def draw_hud(self) -> None:
        """Draws the score, the level, the lives and the high score."""
        self.draw_panel(8, 8, 150, 64)
        self.draw_panel(WIDTH - 158, 8, 150, 64)
        self.draw_text(f"Score: {self.score}", 20, 18)
        self.draw_text(f"Level: {self.level}", 20, 44)
        self.draw_text(f"Lives: {self.lives}", WIDTH - 146, 18)
        self.draw_text(f"High: {self.high_score}", WIDTH - 146, 44)

    def draw_panel(self, x: int, y: int, width: int, height: int) -> None:
        """Draws a rounded, see-through panel for text to sit on."""
        panel = pygame.Surface((width, height), pygame.SRCALPHA)
        rect = panel.get_rect()
        pygame.draw.rect(panel, (15, 23, 42, 180), rect, border_radius=12)
        pygame.draw.rect(panel, (0, 191, 255, 110), rect, 1, border_radius=12)
        self.screen.blit(panel, (x, y))

    def draw_text(self, text: str, x: int, y: int) -> None:
        """Draws a line of white text with its top-left corner at x and y."""
        image = self.font.render(text, True, "white")
        self.screen.blit(image, (x, y))

    def draw_centered(
        self, text: str, font: pygame.font.Font, y: int, color: str = "white"
    ) -> None:
        """Draws a line of text, centered across the window at height y."""
        image = font.render(text, True, color)
        self.screen.blit(image, image.get_rect(center=(WIDTH / 2, y)))

    def run(self) -> None:
        """Runs the game loop until the window is closed."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()


def main():
    Game().run()


if __name__ == "__main__":
    main()
