import pygame
import sys

# Initialize Pygame
pygame.init()

# Game Setup
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pong - My Second Game")
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BG_COLOR = (30, 30, 30)

# Game Objects (x, y, width, height)
player = pygame.Rect(SCREEN_WIDTH - 20, SCREEN_HEIGHT // 2 - 70, 10, 140)
opponent = pygame.Rect(10, SCREEN_HEIGHT // 2 - 70, 10, 140)
ball = pygame.Rect(SCREEN_WIDTH // 2 - 15, SCREEN_HEIGHT // 2 - 15, 30, 30)

# Speed Variables
player_speed = 0
opponent_speed = 6  # Speed of the automated bot
ball_speed_x = 7
ball_speed_y = 7

# Scores
player_score = 0
opponent_score = 0
game_font = pygame.font.SysFont("Arial", 32)

def reset_ball():
    global ball_speed_x, ball_speed_y
    ball.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    ball_speed_x *= -1  # Send it to the other player

# Main Game Loop
while True:
    # 1. Event Handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        # Key Presses
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DOWN:
                player_speed += 7
            if event.key == pygame.K_UP:
                player_speed -= 7
        
        # Key Releases
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_DOWN:
                player_speed -= 7
            if event.key == pygame.K_UP:
                player_speed += 7

    # 2. Object Movement
    player.y += player_speed
    
    # Simple AI for the Opponent Paddle
    if opponent.top < ball.y:
        opponent.y += opponent_speed
    if opponent.bottom > ball.y:
        opponent.y -= opponent_speed

    # Ball Movement
    ball.x += ball_speed_x
    ball.y += ball_speed_y

    # 3. Collision Boundaries
    # Prevent paddles from leaving screen
    if player.top <= 0: player.top = 0
    if player.bottom >= SCREEN_HEIGHT: player.bottom = SCREEN_HEIGHT
    if opponent.top <= 0: opponent.top = 0
    if opponent.bottom >= SCREEN_HEIGHT: opponent.bottom = SCREEN_HEIGHT

    # Ball hitting Top/Bottom walls
    if ball.top <= 0 or ball.bottom >= SCREEN_HEIGHT:
        ball_speed_y *= -1

    # Ball hitting Left/Right (Scoring)
    if ball.left <= 0:
        player_score += 1
        reset_ball()
    if ball.right >= SCREEN_WIDTH:
        opponent_score += 1
        reset_ball()

    # Ball bouncing off Paddles
    if ball.colliderect(player) or ball.colliderect(opponent):
        ball_speed_x *= -1

    # 4. Drawing Everything
    screen.fill(BG_COLOR)
    pygame.draw.rect(screen, WHITE, player)
    pygame.draw.rect(screen, WHITE, opponent)
    pygame.draw.ellipse(screen, WHITE, ball)
    pygame.draw.aaline(screen, WHITE, (SCREEN_WIDTH // 2, 0), (SCREEN_WIDTH // 2, SCREEN_HEIGHT))

    # Render Score Text
    player_text = game_font.render(f"{player_score}", True, WHITE)
    screen.blit(player_text, (SCREEN_WIDTH // 2 + 20, 20))
    opponent_text = game_font.render(f"{opponent_score}", True, WHITE)
    screen.blit(opponent_text, (SCREEN_WIDTH // 2 - 40, 20))

    # Update Display & Tick Clock
    pygame.display.flip()
    clock.tick(60)