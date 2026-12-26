import asyncio
import math
import random

import pygame

WIDTH, HEIGHT = 800, 600
FPS = 60

# Color palette
BG_TOP = (12, 18, 38)
BG_BOTTOM = (26, 36, 68)
WHITE = (245, 248, 255)
MUTED = (160, 175, 210)
GOLD = (255, 212, 71)
GOLD_GLOW = (255, 240, 160)
CYAN = (72, 219, 251)
ORANGE = (255, 140, 30)
CORAL = (255, 95, 109)
HEART_RED = (255, 75, 100)


def draw_star(
    surface: pygame.Surface, cx: float, cy: float, outer_r: float, inner_r: float, color: tuple, angle: float = 0.0
) -> None:
    points = []
    for i in range(10):
        r = outer_r if i % 2 == 0 else inner_r
        a = angle + i * math.pi / 5 - math.pi / 2
        points.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    pygame.draw.polygon(surface, color, points)


def draw_ship(surface: pygame.Surface, rect: pygame.Rect) -> None:
    cx = rect.centerx
    top_y = rect.top
    bottom_y = rect.bottom
    hull = [
        (cx, top_y - 8),
        (rect.right - 6, top_y + 6),
        (rect.right, bottom_y),
        (rect.left, bottom_y),
        (rect.left + 6, top_y + 6),
    ]
    pygame.draw.polygon(surface, ORANGE, hull)
    pygame.draw.polygon(surface, WHITE, hull, 2)
    # Cockpit
    pygame.draw.ellipse(surface, (18, 42, 74), (cx - 12, top_y + 2, 24, 10))


def create_background() -> pygame.Surface:
    bg = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        pygame.draw.line(bg, (r, g, b), (0, y), (WIDTH, y))
    return bg


async def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Star Catcher")
    clock = pygame.time.Clock()

    title_font = pygame.font.Font(None, 72)
    hud_font = pygame.font.Font(None, 36)
    sub_font = pygame.font.Font(None, 28)

    background = create_background()
    bg_stars = [
        [random.uniform(0, WIDTH), random.uniform(0, HEIGHT), random.uniform(0.5, 1.8), random.randint(1, 2)]
        for _ in range(55)
    ]

    state = "menu"  # menu | playing | gameover
    best_score = 0

    player = pygame.Rect(WIDTH // 2 - 42, HEIGHT - 62, 84, 24)
    player_speed = 460.0

    score = 0
    lives = 3
    spawn_timer = 0.0
    items: list[dict] = []
    particles: list[dict] = []
    hit_flash = 0.0

    def reset_game() -> None:
        nonlocal score, lives, spawn_timer, hit_flash
        player.centerx = WIDTH // 2
        score = 0
        lives = 3
        spawn_timer = 0.0
        hit_flash = 0.0
        items.clear()
        particles.clear()

    def burst(x: float, y: float, color: tuple, count: int = 12) -> None:
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(60, 220)
            particles.append(
                {
                    "x": x,
                    "y": y,
                    "vx": math.cos(ang) * spd,
                    "vy": math.sin(ang) * spd,
                    "life": random.uniform(0.25, 0.55),
                    "color": color,
                    "r": random.uniform(2, 4.5),
                }
            )

    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif state in ("menu", "gameover") and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    reset_game()
                    state = "playing"
            elif event.type == pygame.MOUSEBUTTONDOWN and state in ("menu", "gameover"):
                reset_game()
                state = "playing"

        # Animate background stars
        for s in bg_stars:
            s[1] += s[2] * 30 * dt
            if s[1] > HEIGHT:
                s[0] = random.uniform(0, WIDTH)
                s[1] = -4

        if state == "playing":
            keys = pygame.key.get_pressed()
            move = 0.0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                move -= 1.0
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                move += 1.0

            if move != 0.0:
                player.x += int(move * player_speed * dt)
            elif pygame.mouse.get_pressed()[0]:
                mx = pygame.mouse.get_pos()[0]
                diff = mx - player.centerx
                step = max(-player_speed * dt, min(player_speed * dt, diff))
                player.x += int(step)

            player.clamp_ip(pygame.Rect(10, 0, WIDTH - 20, HEIGHT))

            difficulty = 1.0 + score / 250.0
            spawn_interval = max(0.32, 0.85 - score * 0.002)
            spawn_timer += dt
            if spawn_timer >= spawn_interval:
                spawn_timer = 0.0
                is_meteor = random.random() < min(0.45, 0.24 + score * 0.0008)
                items.append(
                    {
                        "kind": "meteor" if is_meteor else "star",
                        "x": random.uniform(32, WIDTH - 32),
                        "y": -24.0,
                        "vy": random.uniform(190, 290) * difficulty,
                        "r": 16 if is_meteor else 15,
                        "angle": random.uniform(0, math.tau),
                        "spin": random.uniform(-3.0, 3.0),
                    }
                )

            next_items = []
            for item in items:
                item["y"] += item["vy"] * dt
                item["angle"] += item["spin"] * dt
                item_rect = pygame.Rect(
                    int(item["x"] - item["r"]),
                    int(item["y"] - item["r"]),
                    item["r"] * 2,
                    item["r"] * 2,
                )

                if item_rect.colliderect(player):
                    if item["kind"] == "star":
                        score += 10
                        if score > best_score:
                            best_score = score
                        burst(item["x"], item["y"], GOLD, 14)
                    else:
                        lives -= 1
                        hit_flash = 0.25
                        burst(item["x"], item["y"], CORAL, 18)
                        if lives <= 0:
                            state = "gameover"
                    continue

                if item["y"] < HEIGHT + 30:
                    next_items.append(item)
            items = next_items

            if hit_flash > 0:
                hit_flash = max(0.0, hit_flash - dt)

        # Update particles
        next_particles = []
        for p in particles:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["life"] -= dt
            if p["life"] > 0:
                next_particles.append(p)
        particles = next_particles

        # Render
        screen.blit(background, (0, 0))
        for s in bg_stars:
            pygame.draw.circle(screen, (185, 200, 235), (int(s[0]), int(s[1])), s[3])

        for item in items:
            if item["kind"] == "star":
                draw_star(screen, item["x"], item["y"], item["r"] + 3, item["r"] * 0.48, GOLD_GLOW, item["angle"])
                draw_star(screen, item["x"], item["y"], item["r"], item["r"] * 0.45, GOLD, item["angle"])
            else:
                pygame.draw.circle(screen, CORAL, (int(item["x"]), int(item["y"])), item["r"])
                pygame.draw.circle(screen, (150, 35, 50), (int(item["x"] - 4), int(item["y"] - 3)), 5)
                pygame.draw.circle(screen, (150, 35, 50), (int(item["x"] + 5), int(item["y"] + 4)), 3)

        for p in particles:
            pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), max(1, int(p["r"])))

        if state == "playing":
            draw_ship(screen, player)

            score_surf = hud_font.render(f"SCORE: {score}", True, WHITE)
            best_surf = sub_font.render(f"BEST: {best_score}", True, MUTED)
            screen.blit(score_surf, (20, 16))
            screen.blit(best_surf, (20, 50))

            for i in range(lives):
                hx = WIDTH - 32 - i * 32
                pygame.draw.circle(screen, HEART_RED, (hx, 30), 10)
                pygame.draw.circle(screen, WHITE, (hx - 3, 27), 3)

            if hit_flash > 0:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((255, 60, 80, int(120 * (hit_flash / 0.25))))
                screen.blit(overlay, (0, 0))

        elif state == "menu":
            title = title_font.render("STAR CATCHER", True, GOLD)
            hint1 = sub_font.render("Move: Arrow Keys / A-D / Drag Mouse", True, WHITE)
            hint2 = sub_font.render("Catch Gold Stars (+10)  |  Avoid Red Meteors", True, MUTED)
            start = hud_font.render("Press SPACE or Click to Start", True, CYAN)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 70)))
            screen.blit(hint1, hint1.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            screen.blit(hint2, hint2.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 36)))
            screen.blit(start, start.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 100)))

        elif state == "gameover":
            over = title_font.render("GAME OVER", True, CORAL)
            final_s = hud_font.render(f"Score: {score}   Best: {best_score}", True, WHITE)
            retry = hud_font.render("Press SPACE or Click to Play Again", True, CYAN)
            screen.blit(over, over.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))
            screen.blit(final_s, final_s.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10)))
            screen.blit(retry, retry.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 75)))

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
