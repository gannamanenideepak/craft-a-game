"""Pre-built, pygbag-ready Pygame implementations for the 7 sample presets (0 LLM calls)."""

BRICK_BREAKER_PY = '''import asyncio
import random
import pygame

pygame.init()
W, H = 640, 480
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Brick Breaker")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 30)

COLORS = [(239, 68, 68), (249, 115, 22), (250, 204, 21), (34, 197, 94), (56, 189, 248)]


def make_bricks():
    bricks = []
    for row in range(5):
        for col in range(9):
            rect = pygame.Rect(28 + col * 66, 56 + row * 28, 58, 20)
            bricks.append([rect, COLORS[row]])
    return bricks


async def main():
    paddle = pygame.Rect(W // 2 - 55, H - 34, 110, 14)
    balls = [[float(W // 2), float(H - 60), 4.0, -4.0]]
    bricks = make_bricks()
    powerups = []
    score = 0
    lives = 3
    wide_timer = 0
    game_over = False
    won = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.MOUSEMOTION and not game_over:
                paddle.centerx = max(paddle.width // 2, min(W - paddle.width // 2, event.pos[0]))
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and (game_over or won):
                paddle.width = 110
                balls = [[float(W // 2), float(H - 60), 4.0, -4.0]]
                bricks = make_bricks()
                powerups = []
                score = 0
                lives = 3
                wide_timer = 0
                game_over = False
                won = False
            if event.type == pygame.MOUSEBUTTONDOWN and (game_over or won):
                paddle.width = 110
                balls = [[float(W // 2), float(H - 60), 4.0, -4.0]]
                bricks = make_bricks()
                powerups = []
                score = 0
                lives = 3
                wide_timer = 0
                game_over = False
                won = False

        keys = pygame.key.get_pressed()
        if not game_over and not won:
            if keys[pygame.K_LEFT]:
                paddle.x -= 7
            if keys[pygame.K_RIGHT]:
                paddle.x += 7
            paddle.x = max(0, min(W - paddle.width, paddle.x))

            if wide_timer > 0:
                wide_timer -= 1
                if wide_timer == 0:
                    cx = paddle.centerx
                    paddle.width = 110
                    paddle.centerx = max(55, min(W - 55, cx))

            for b in balls[:]:
                b[0] += b[2]
                b[1] += b[3]
                if b[0] <= 8:
                    b[0] = 8
                    b[2] = abs(b[2])
                elif b[0] >= W - 8:
                    b[0] = W - 8
                    b[2] = -abs(b[2])
                if b[1] <= 8:
                    b[1] = 8
                    b[3] = abs(b[3])

                brect = pygame.Rect(int(b[0]) - 7, int(b[1]) - 7, 14, 14)
                if b[3] > 0 and brect.colliderect(paddle):
                    b[1] = paddle.top - 8
                    offset = (b[0] - paddle.centerx) / (paddle.width / 2)
                    b[2] = max(-6.0, min(6.0, offset * 5.2))
                    b[3] = -abs(b[3])

                for br in bricks[:]:
                    if brect.colliderect(br[0]):
                        bricks.remove(br)
                        b[3] = -b[3]
                        score += 10
                        if random.random() < 0.22:
                            kind = random.choice(["multi", "wide"])
                            powerups.append([br[0].centerx, br[0].centery, kind])
                        break

                if b[1] > H + 12:
                    balls.remove(b)

            if not balls:
                lives -= 1
                if lives <= 0:
                    game_over = True
                else:
                    balls.append([float(paddle.centerx), float(paddle.top - 12), 4.0, -4.0])

            for p in powerups[:]:
                p[1] += 3
                prect = pygame.Rect(p[0] - 10, p[1] - 10, 20, 20)
                if prect.colliderect(paddle):
                    if p[2] == "multi" and len(balls) < 4:
                        balls.append([float(paddle.centerx), float(paddle.top - 12), -4.0, -4.5])
                    elif p[2] == "wide":
                        cx = paddle.centerx
                        paddle.width = 160
                        paddle.centerx = max(80, min(W - 80, cx))
                        wide_timer = 420
                    powerups.remove(p)
                elif p[1] > H + 20:
                    powerups.remove(p)

            if not bricks:
                won = True

        screen.fill((15, 23, 42))
        for br in bricks:
            pygame.draw.rect(screen, br[1], br[0])
        pygame.draw.rect(screen, (226, 232, 240), paddle)
        for b in balls:
            pygame.draw.circle(screen, (255, 255, 255), (int(b[0]), int(b[1])), 7)
        for p in powerups:
            col = (250, 204, 21) if p[2] == "multi" else (34, 197, 94)
            pygame.draw.rect(screen, col, (p[0] - 9, p[1] - 9, 18, 18))

        hud = font.render(f"Score: {score}   Lives: {lives}", True, (248, 250, 252))
        screen.blit(hud, (18, 16))
        if game_over or won:
            msg = "YOU WIN! Click or Space" if won else "GAME OVER! Click or Space"
            t = font.render(msg, True, (250, 204, 21))
            screen.blit(t, (W // 2 - t.get_width() // 2, H // 2))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


asyncio.run(main())
'''

FLAPPY_BIRD_PY = '''import asyncio
import random
import pygame

pygame.init()
W, H = 480, 640
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)


async def main():
    bird_y = float(H // 2)
    vel = 0.0
    pipes = []
    frame = 0
    score = 0
    dead = False

    def reset():
        nonlocal bird_y, vel, pipes, frame, score, dead
        bird_y = float(H // 2)
        vel = 0.0
        pipes = []
        frame = 0
        score = 0
        dead = False

    while True:
        for event in pygame.event.get():
            if (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE) or event.type == pygame.MOUSEBUTTONDOWN:
                if dead:
                    reset()
                else:
                    vel = -8.5

        if not dead:
            vel += 0.45
            bird_y += vel
            frame += 1
            if frame % 95 == 0:
                gap_y = random.randint(150, H - 150)
                pipes.append([float(W + 20), gap_y, False])

            bird_rect = pygame.Rect(108, int(bird_y) - 14, 28, 28)
            if bird_y < 14 or bird_y > H - 40:
                dead = True

            for p in pipes[:]:
                p[0] -= 3.2
                top_rect = pygame.Rect(int(p[0]), 0, 56, p[1] - 78)
                bot_rect = pygame.Rect(int(p[0]), p[1] + 78, 56, H - (p[1] + 78))
                if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bot_rect):
                    dead = True
                if not p[2] and p[0] + 56 < 108:
                    p[2] = True
                    score += 1
                if p[0] < -70:
                    pipes.remove(p)

        screen.fill((110, 195, 245))
        for p in pipes:
            pygame.draw.rect(screen, (34, 197, 94), (int(p[0]), 0, 56, p[1] - 78))
            pygame.draw.rect(screen, (34, 197, 94), (int(p[0]), p[1] + 78, 56, H - (p[1] + 78)))
        pygame.draw.rect(screen, (92, 169, 53), (0, H - 36, W, 36))
        pygame.draw.rect(screen, (250, 204, 21), (108, int(bird_y) - 14, 28, 28))

        s_txt = font.render(str(score), True, (255, 255, 255))
        screen.blit(s_txt, (W // 2 - s_txt.get_width() // 2, 24))
        if dead:
            over = font.render("GAME OVER - Tap/Space", True, (220, 38, 38))
            screen.blit(over, (W // 2 - over.get_width() // 2, H // 2 - 20))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


asyncio.run(main())
'''

TIC_TAC_TOE_PY = '''import asyncio
import random
import pygame

pygame.init()
W, H = 480, 560
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Tic-Tac-Toe vs AI")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 34)
big_font = pygame.font.Font(None, 88)

LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
]


def check_winner(board):
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    if all(board):
        return "D"
    return None


def ai_move(board):
    for mark in ("O", "X"):
        for i in range(9):
            if not board[i]:
                board[i] = mark
                if check_winner(board) == mark:
                    board[i] = ""
                    return i
                board[i] = ""
    if not board[4]:
        return 4
    empty = [i for i, v in enumerate(board) if not v]
    return random.choice(empty) if empty else None


async def main():
    board = [""] * 9
    winner = None
    scores = {"X": 0, "O": 0}
    restart_btn = pygame.Rect(W // 2 - 75, H - 58, 150, 40)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if restart_btn.collidepoint(mx, my):
                    board = [""] * 9
                    winner = None
                elif not winner and 40 <= mx <= 440 and 70 <= my <= 470:
                    col = (mx - 40) // 133
                    row = (my - 70) // 133
                    idx = row * 3 + col
                    if 0 <= idx < 9 and not board[idx]:
                        board[idx] = "X"
                        winner = check_winner(board)
                        if not winner:
                            move = ai_move(board)
                            if move is not None:
                                board[move] = "O"
                            winner = check_winner(board)
                        if winner in ("X", "O"):
                            scores[winner] += 1

        screen.fill((24, 24, 27))
        status = (
            f"You: {scores['X']}   AI: {scores['O']}"
            if not winner
            else ("Draw!" if winner == "D" else ("You Win!" if winner == "X" else "AI Wins!"))
        )
        t = font.render(status, True, (250, 204, 21) if winner else (244, 244, 245))
        screen.blit(t, (W // 2 - t.get_width() // 2, 20))

        for i in range(1, 3):
            pygame.draw.line(screen, (82, 82, 91), (40 + i * 133, 70), (40 + i * 133, 470), 4)
            pygame.draw.line(screen, (82, 82, 91), (40, 70 + i * 133), (440, 70 + i * 133), 4)

        for idx, val in enumerate(board):
            if val:
                r, c = divmod(idx, 3)
                col = (56, 189, 248) if val == "X" else (248, 113, 113)
                surf = big_font.render(val, True, col)
                cx, cy = 40 + c * 133 + 66, 70 + r * 133 + 66
                screen.blit(surf, (cx - surf.get_width() // 2, cy - surf.get_height() // 2))

        pygame.draw.rect(screen, (34, 197, 94), restart_btn)
        r_txt = font.render("Restart", True, (255, 255, 255))
        screen.blit(r_txt, (restart_btn.centerx - r_txt.get_width() // 2, restart_btn.y + 8))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


asyncio.run(main())
'''

CONNECT_4_PY = '''import asyncio
import random
import pygame

pygame.init()
COLS, ROWS = 7, 6
CELL = 72
W, H = COLS * CELL, (ROWS + 1) * CELL + 54
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Connect 4 vs AI")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)


def drop_row(board, col):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == 0:
            return r
    return -1


def check_win(board, p):
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == p for i in range(4)):
                return True
    for c in range(COLS):
        for r in range(ROWS - 3):
            if all(board[r + i][c] == p for i in range(4)):
                return True
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == p for i in range(4)):
                return True
            if all(board[r + 3 - i][c + i] == p for i in range(4)):
                return True
    return False


def ai_pick(board):
    valid = [c for c in range(COLS) if board[0][c] == 0]
    if not valid:
        return None
    for p in (2, 1):
        for c in valid:
            r = drop_row(board, c)
            board[r][c] = p
            win = check_win(board, p)
            board[r][c] = 0
            if win:
                return c
    return 3 if 3 in valid and random.random() < 0.5 else random.choice(valid)


async def main():
    board = [[0] * COLS for _ in range(ROWS)]
    winner = 0
    restart_btn = pygame.Rect(W // 2 - 70, H - 46, 140, 36)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if restart_btn.collidepoint(mx, my):
                    board = [[0] * COLS for _ in range(ROWS)]
                    winner = 0
                elif not winner and my < (ROWS + 1) * CELL:
                    col = mx // CELL
                    r = drop_row(board, col)
                    if r != -1:
                        board[r][col] = 1
                        if check_win(board, 1):
                            winner = 1
                        else:
                            ac = ai_pick(board)
                            if ac is not None:
                                ar = drop_row(board, ac)
                                board[ar][ac] = 2
                                if check_win(board, 2):
                                    winner = 2
                            if not winner and all(board[0][c] != 0 for c in range(COLS)):
                                winner = 3

        screen.fill((15, 23, 42))
        msg = "Your Turn (Red)" if winner == 0 else ("You Win!" if winner == 1 else ("AI Wins!" if winner == 2 else "Draw!"))
        t = font.render(msg, True, (250, 204, 21) if winner else (248, 250, 252))
        screen.blit(t, (W // 2 - t.get_width() // 2, 18))

        pygame.draw.rect(screen, (37, 99, 235), (0, CELL, W, ROWS * CELL))
        for r in range(ROWS):
            for c in range(COLS):
                val = board[r][c]
                col = (15, 23, 42) if val == 0 else ((239, 68, 68) if val == 1 else (250, 204, 21))
                pygame.draw.circle(screen, col, (c * CELL + CELL // 2, (r + 1) * CELL + CELL // 2), 28)

        pygame.draw.rect(screen, (34, 197, 94), restart_btn)
        rt = font.render("Restart", True, (255, 255, 255))
        screen.blit(rt, (restart_btn.centerx - rt.get_width() // 2, restart_btn.y + 6))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


asyncio.run(main())
'''

AIR_HOCKEY_PY = '''import asyncio
import math
import pygame

pygame.init()
W, H = 440, 620
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Air Hockey")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 34)


async def main():
    p_x, p_y = float(W // 2), float(H - 70)
    ai_x, ai_y = float(W // 2), 70.0
    puck_x, puck_y = float(W // 2), float(H // 2)
    pvx, pvy = 4.0, 4.5
    p_score, ai_score = 0, 0
    winner = None

    def reset_puck(dir_y):
        nonlocal puck_x, puck_y, pvx, pvy
        puck_x, puck_y = float(W // 2), float(H // 2)
        pvx, pvy = 3.5, dir_y * 4.5

    def collide_striker(sx, sy):
        nonlocal puck_x, puck_y, pvx, pvy
        dx = puck_x - sx
        dy = puck_y - sy
        dist = math.hypot(dx, dy)
        min_d = 38.0
        if 0 < dist < min_d:
            nx, ny = dx / dist, dy / dist
            puck_x = sx + nx * min_d
            puck_y = sy + ny * min_d
            speed = max(6.0, min(9.5, math.hypot(pvx, pvy) + 0.4))
            pvx, pvy = nx * speed, ny * speed

    while True:
        for event in pygame.event.get():
            if event.type == pygame.MOUSEMOTION and not winner:
                p_x = max(24.0, min(float(W - 24), float(event.pos[0])))
                p_y = max(float(H // 2 + 24), min(float(H - 24), float(event.pos[1])))
            if event.type == pygame.MOUSEBUTTONDOWN and winner:
                p_score, ai_score = 0, 0
                winner = None
                reset_puck(1)

        if not winner:
            target_x = max(28.0, min(float(W - 28), puck_x))
            ai_x += max(-5.0, min(5.0, target_x - ai_x))
            puck_x += pvx
            puck_y += pvy

            if puck_x <= 14:
                puck_x = 14
                pvx = abs(pvx)
            elif puck_x >= W - 14:
                puck_x = W - 14
                pvx = -abs(pvx)

            in_goal_x = (W // 2 - 70) < puck_x < (W // 2 + 70)
            if puck_y <= 14:
                if in_goal_x:
                    p_score += 1
                    if p_score >= 7:
                        winner = "You Win!"
                    reset_puck(1)
                else:
                    puck_y = 14
                    pvy = abs(pvy)
            elif puck_y >= H - 14:
                if in_goal_x:
                    ai_score += 1
                    if ai_score >= 7:
                        winner = "AI Wins!"
                    reset_puck(-1)
                else:
                    puck_y = H - 14
                    pvy = -abs(pvy)

            collide_striker(p_x, p_y)
            collide_striker(ai_x, ai_y)

        screen.fill((224, 242, 254))
        pygame.draw.line(screen, (147, 197, 253), (0, H // 2), (W, H // 2), 4)
        pygame.draw.circle(screen, (147, 197, 253), (W // 2, H // 2), 54, 4)
        pygame.draw.rect(screen, (15, 23, 42), (W // 2 - 70, 0, 140, 10))
        pygame.draw.rect(screen, (15, 23, 42), (W // 2 - 70, H - 10, 140, 10))
        pygame.draw.circle(screen, (239, 68, 68), (int(ai_x), int(ai_y)), 24)
        pygame.draw.circle(screen, (37, 99, 235), (int(p_x), int(p_y)), 24)
        pygame.draw.circle(screen, (15, 23, 42), (int(puck_x), int(puck_y)), 14)

        sc = font.render(f"AI {ai_score}  -  {p_score} You", True, (15, 23, 42))
        screen.blit(sc, (14, 16))
        if winner:
            wt = font.render(f"{winner} (Click)", True, (220, 38, 38))
            screen.blit(wt, (W // 2 - wt.get_width() // 2, H // 2 - 16))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


asyncio.run(main())
'''

SUDOKU_PY = '''import asyncio
import pygame

pygame.init()
W, H = 504, 570
CELL = 50
OX, OY = 27, 24
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Sudoku")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 34)

PUZZLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]


def has_conflict(grid, r, c, val):
    if val == 0:
        return False
    for i in range(9):
        if i != c and grid[r][i] == val:
            return True
        if i != r and grid[i][c] == val:
            return True
    br, bc = (r // 3) * 3, (c // 3) * 3
    for rr in range(br, br + 3):
        for cc in range(bc, bc + 3):
            if (rr, cc) != (r, c) and grid[rr][cc] == val:
                return True
    return False


async def main():
    grid = [row[:] for row in PUZZLE]
    selected = None
    reset_btn = pygame.Rect(W // 2 - 70, H - 56, 140, 36)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if reset_btn.collidepoint(mx, my):
                    grid = [row[:] for row in PUZZLE]
                    selected = None
                elif OX <= mx < OX + 9 * CELL and OY <= my < OY + 9 * CELL:
                    selected = ((my - OY) // CELL, (mx - OX) // CELL)
            if event.type == pygame.KEYDOWN and selected:
                r, c = selected
                if PUZZLE[r][c] == 0:
                    if pygame.K_1 <= event.key <= pygame.K_9:
                        grid[r][c] = event.key - pygame.K_0
                    elif event.key in (pygame.K_BACKSPACE, pygame.K_DELETE, pygame.K_0):
                        grid[r][c] = 0

        solved = all(
            grid[r][c] != 0 and not has_conflict(grid, r, c, grid[r][c])
            for r in range(9)
            for c in range(9)
        )

        screen.fill((245, 245, 244))
        for r in range(9):
            for c in range(9):
                rect = pygame.Rect(OX + c * CELL, OY + r * CELL, CELL, CELL)
                if selected == (r, c):
                    pygame.draw.rect(screen, (191, 219, 254), rect)
                val = grid[r][c]
                if val:
                    is_clue = PUZZLE[r][c] != 0
                    bad = not is_clue and has_conflict(grid, r, c, val)
                    col = (24, 24, 27) if is_clue else ((220, 38, 38) if bad else (37, 99, 235))
                    t = font.render(str(val), True, col)
                    screen.blit(t, (rect.centerx - t.get_width() // 2, rect.centery - t.get_height() // 2))

        for i in range(10):
            w = 3 if i % 3 == 0 else 1
            pygame.draw.line(screen, (28, 25, 23), (OX + i * CELL, OY), (OX + i * CELL, OY + 9 * CELL), w)
            pygame.draw.line(screen, (28, 25, 23), (OX, OY + i * CELL), (OX + 9 * CELL, OY + i * CELL), w)

        pygame.draw.rect(screen, (34, 197, 94) if solved else (68, 64, 60), reset_btn)
        lbl = "Solved! Reset" if solved else "Reset"
        rt = font.render(lbl, True, (255, 255, 255))
        screen.blit(rt, (reset_btn.centerx - rt.get_width() // 2, reset_btn.y + 6))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


asyncio.run(main())
'''

SNAKE_APPLE_PY = '''import asyncio
import random
import pygame

pygame.init()
W, H = 560, 560
GRID = 20
COLS, ROWS = W // GRID, H // GRID
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Snake & Apple")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)


def spawn_apple(snake):
    while True:
        pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if pos not in snake:
            return pos


async def main():
    snake = [(10, 14), (9, 14), (8, 14)]
    direction = (1, 0)
    next_dir = (1, 0)
    apple = spawn_apple(snake)
    score = 0
    dead = False
    tick_acc = 0

    def reset():
        nonlocal snake, direction, next_dir, apple, score, dead, tick_acc
        snake = [(10, 14), (9, 14), (8, 14)]
        direction = (1, 0)
        next_dir = (1, 0)
        apple = spawn_apple(snake)
        score = 0
        dead = False
        tick_acc = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if dead and event.key == pygame.K_SPACE:
                    reset()
                elif event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                    next_dir = (0, -1)
                elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                    next_dir = (0, 1)
                elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                    next_dir = (-1, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                    next_dir = (1, 0)
            if event.type == pygame.MOUSEBUTTONDOWN and dead:
                reset()

        if not dead:
            tick_acc += 1
            if tick_acc >= 7:
                tick_acc = 0
                direction = next_dir
                hx, hy = snake[0]
                nh = (hx + direction[0], hy + direction[1])
                if not (0 <= nh[0] < COLS and 0 <= nh[1] < ROWS) or nh in snake:
                    dead = True
                else:
                    snake.insert(0, nh)
                    if nh == apple:
                        score += 10
                        apple = spawn_apple(snake)
                    else:
                        snake.pop()

        screen.fill((20, 24, 28))
        pygame.draw.rect(screen, (239, 68, 68), (apple[0] * GRID, apple[1] * GRID, GRID, GRID))
        for i, seg in enumerate(snake):
            col = (74, 222, 128) if i == 0 else (34, 197, 94)
            pygame.draw.rect(screen, col, (seg[0] * GRID + 1, seg[1] * GRID + 1, GRID - 2, GRID - 2))

        st = font.render(f"Score: {score}", True, (248, 250, 252))
        screen.blit(st, (12, 10))
        if dead:
            ov = font.render("GAME OVER - Space or Click", True, (250, 204, 21))
            screen.blit(ov, (W // 2 - ov.get_width() // 2, H // 2))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


asyncio.run(main())
'''

PRESET_GAMES = {
    "brick_breaker": BRICK_BREAKER_PY,
    "flappy_bird": FLAPPY_BIRD_PY,
    "tic_tac_toe": TIC_TAC_TOE_PY,
    "connect_4": CONNECT_4_PY,
    "air_hockey": AIR_HOCKEY_PY,
    "sudoku": SUDOKU_PY,
    "snake_apple": SNAKE_APPLE_PY,
}
