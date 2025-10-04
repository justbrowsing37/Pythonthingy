""" This is your starter code for the Asteroid Kaboom assignment.

You should rename this file and replace this docstring with your own,
as per the documentation standards.

To use this template, make sure that both this file and pixels.py are in the
same folder. From Pyzo, choose Run File as Script.

This template allows you to use a special check_pixel_color function.

For example, check_pixel_color(0, 0, "green") will return 1 if the pixel
at location (0,0) is "green", or 0 if it is not. When you are assigning
points for shots in the assignment, you can multiply the return value by
the number of points for hitting that color.

Sam Scott, McMaster, 2025"""

import turtle
from pixels import check_pixel_color
import math
import random

# ---------------- Constants ----------------
SCREEN_WIDTH = 450
SCREEN_HEIGHT = 450
WINDOW_TITLE = "My first Turtle Program"

STEP = 2.5          # base movement speed (pixels per frame)
UPDATE_DELAY = 20  # ms per frame (~50 FPS)
NUM_STARS = 100      # number of stars in background
stars = []
# ---------------- Setup ----------------
turtle.setup(SCREEN_WIDTH, SCREEN_HEIGHT)
screen = turtle.Screen()
screen.title(WINDOW_TITLE)
screen.bgcolor("black")   # space background

# Disable auto updates (fixes flicker)
screen.tracer(0)

# Background turtle for stars
bg = turtle.Turtle()
bg.hideturtle()
bg.speed(0)
bg.penup()

# Draw star field
stars = []  # store star positions (x, y, size)

for _ in range(NUM_STARS):
    x = random.randint(-SCREEN_WIDTH//2, SCREEN_WIDTH//2)
    y = random.randint(-SCREEN_HEIGHT//2, SCREEN_HEIGHT//2)
    white = random.randint(150, 255)
    color = (white/255, white/255, white/255)
    screen.colormode(1.0)  # ensure float color values 0–1
    bg.goto(x, y)
    bg.dot(2, color)

    # save star info for later flicker
    stars.append((x, y, 2))

# Flicker effect
def flicker():
    for _ in range(5):  # flicker 5 random stars each update
        idx = random.randint(0, len(stars)-1)
        x, y, size = stars[idx]

        # pick new brightness between slightly dim to bright
        brightness = random.randint(150, 255) / 255
        color = (brightness, brightness, brightness)

        bg.goto(x, y)
        bg.dot(size, color)

    screen.update()
    screen.ontimer(flicker, 300)

# Create player
t = turtle.Turtle()
t.shape("arrow")
t.color("white")
t.shapesize(stretch_wid=0.25, stretch_len=0.5)
t.penup()
t.showturtle()          

# ---------------- Input Handling ----------------
key_state = {'Up': False, 'Down': False, 'Left': False, 'Right': False}

def clamp(val, minv, maxv):
    return max(minv, min(maxv, val))

def start_move(key):
    key_state[key] = True

def stop_move(key):
    key_state[key] = False

# ---------------- Movement ----------------
def do_movement():
    x, y = t.position()
    dx = dy = 0

    if key_state['Up']:
        dy += 1
    if key_state['Down']:
        dy -= 1
    if key_state['Right']:
        dx += 1
    if key_state['Left']:
        dx -= 1

    if dx != 0 or dy != 0:
        # normalize diagonal speed
        length = math.sqrt(dx*dx + dy*dy)
        dx = (dx / length) * STEP
        dy = (dy / length) * STEP

        new_x = clamp(x + dx, -SCREEN_WIDTH/2, SCREEN_WIDTH/2)
        new_y = clamp(y + dy, -SCREEN_HEIGHT/2, SCREEN_HEIGHT/2)

        t.setposition(new_x, new_y)

        # Face movement direction
        angle_deg = math.degrees(math.atan2(dy, dx))
        t.setheading(angle_deg)

# ---------------- Asteroids ----------------
ASTEROID_COLORS = ["brown", "red", "white", "gray", "dark gray", "light gray", "saddle brown"]
ASTEROID_MIN_SIZE = 1
ASTEROID_MAX_SIZE = 3
ASTEROID_MIN_SPEED = 2
ASTEROID_MAX_SPEED = 5

def create_asteroid():
    asteroid = turtle.Turtle()
    asteroid.shape("circle")
    asteroid.color(random.choice(ASTEROID_COLORS))
    size = random.uniform(ASTEROID_MIN_SIZE, ASTEROID_MAX_SIZE)
    asteroid.shapesize(size)
    asteroid.penup()
    asteroid.speed(0)

    # Random side spawn
    side = random.choice(["left", "right", "top", "bottom"])

    if side == "left":
        start_x = -SCREEN_WIDTH//2 - 50
        start_y = random.randint(-SCREEN_HEIGHT//2, SCREEN_HEIGHT//2)
        angle = random.randint(-60, 60)   # drifting right
    elif side == "right":
        start_x = SCREEN_WIDTH//2 + 50
        start_y = random.randint(-SCREEN_HEIGHT//2, SCREEN_HEIGHT//2)
        angle = random.randint(120, 240)  # drifting left
    elif side == "top":
        start_x = random.randint(-SCREEN_WIDTH//2, SCREEN_WIDTH//2)
        start_y = SCREEN_HEIGHT//2 + 50
        angle = random.randint(210, 330)  # drifting downward
    else:  # "bottom"
        start_x = random.randint(-SCREEN_WIDTH//2, SCREEN_WIDTH//2)
        start_y = -SCREEN_HEIGHT//2 - 50
        angle = random.randint(30, 150)   # drifting upward

    asteroid.goto(start_x, start_y)
    asteroid.setheading(angle)

    speed = random.randint(ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED)

    def move():
        asteroid.forward(speed)
        x, y = asteroid.position()

        # if it goes far outside screen, remove it
        if abs(x) > SCREEN_WIDTH//2 + 100 or abs(y) > SCREEN_HEIGHT//2 + 100:
            asteroid.hideturtle()
            asteroid.clear()
            return
        screen.ontimer(move, 30)

    move()

def spawn_asteroid():
    create_asteroid()
    # spawn next asteroid after a random delay (1–3 seconds)
    delay = random.randint(1000, 3000)
    screen.ontimer(spawn_asteroid, delay)

# ---------------- Player-Tracking Asteroids ----------------
PLAYER_TRACK_DELAY = 300  # ms between spawning tracking asteroids
ASTEROID_TRACK_SPEED = 4

# keeps track of the player’s most recent position
last_player_position = [0, 0]

def track_player_position():
    """Update player's last known position each frame."""
    last_player_position[0], last_player_position[1] = t.xcor(), t.ycor()
    screen.ontimer(track_player_position, 50)  # update 20 times/sec


def spawn_tracking_asteroid():
    """Spawn an asteroid at the player's *previous* position."""
    x, y = last_player_position

    asteroid = turtle.Turtle()
    asteroid.shape("circle")
    asteroid.color(random.choice(ASTEROID_COLORS))
    asteroid.shapesize(random.uniform(ASTEROID_MIN_SIZE, ASTEROID_MAX_SIZE))
    asteroid.penup()
    asteroid.speed(0)
    asteroid.goto(x, y)

    # Give it a random direction and speed so it flies away
    angle = random.randint(0, 360)
    asteroid.setheading(angle)
    speed = random.randint(ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED)

    def move():
        asteroid.forward(speed)
        x, y = asteroid.position()
        if abs(x) > SCREEN_WIDTH//2 + 100 or abs(y) > SCREEN_HEIGHT//2 + 100:
            asteroid.hideturtle()
            asteroid.clear()
            return
        screen.ontimer(move, 30)

    move()

    # schedule next tracking asteroid
    screen.ontimer(spawn_tracking_asteroid, PLAYER_TRACK_DELAY)

# ---------------- Game Loop ----------------
def update():
    do_movement()
    screen.update()  # redraw once per frame
    screen.ontimer(update, UPDATE_DELAY)

# ---------------- Key Bindings ----------------
screen.listen()
screen.onkeypress(lambda: start_move('Up'), 'Up')
screen.onkeypress(lambda: start_move('Down'), 'Down')
screen.onkeypress(lambda: start_move('Left'), 'Left')
screen.onkeypress(lambda: start_move('Right'), 'Right')
screen.onkeyrelease(lambda: stop_move('Up'), 'Up')
screen.onkeyrelease(lambda: stop_move('Down'), 'Down')
screen.onkeyrelease(lambda: stop_move('Left'), 'Left')
screen.onkeyrelease(lambda: stop_move('Right'), 'Right')

# ---------------- Example Pixel Check ----------------
print(check_pixel_color(100, 0, "white"))  # returns 1
print(check_pixel_color(0, 0, "white"))    # returns 0

# ---------------- Start Loop ----------------
flicker()
spawn_asteroid()
update()
screen.mainloop()
