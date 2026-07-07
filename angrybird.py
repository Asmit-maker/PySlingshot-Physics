import pygame
import pymunk
import pymunk.pygame_util
import math
import tkinter as tk
from tkinter import filedialog, simpledialog
import sys

# --- 1. Setup Dialog (Tkinter) ---
# Hide the main tkinter window
root = tk.Tk()
root.withdraw()

print("Please configure your game in the popup windows...")

# Get custom image and texts
custom_image_path = filedialog.askopenfilename(title="/Users/asmitanand/Documents/IMG_7410.jpg", filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
hit_text_input = simpledialog.askstring("Hit Text", "Enter text for when you HIT the target:", initialvalue="BOOM! Target Hit!")
miss_text_input = simpledialog.askstring("Miss Text", "Enter text for when you MISS:", initialvalue="Missed! Try Again.")

hit_text = hit_text_input if hit_text_input else "BOOM! Target Hit!"
miss_text = miss_text_input if miss_text_input else "Missed! Try Again."

root.destroy()

# --- 2. Pygame & Pymunk Initialization ---
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Python Slingshot Game")
clock = pygame.time.Clock()
font = pygame.font.SysFont("sans-serif", 48, bold=True)
small_font = pygame.font.SysFont("sans-serif", 24)

# Collision types
COLLISION_PROJECTILE = 1
COLLISION_TARGET = 2

# Game State
class GameState:
    def __init__(self):
        self.space = pymunk.Space()
        self.space.gravity = (0, 900)
        self.draw_options = pymunk.pygame_util.DrawOptions(screen)
        
        self.anchor = (150, 400)
        self.dragging = False
        self.drag_pos = self.anchor
        self.fired = False
        self.projectile_body = None
        
        self.target_hit = False
        self.missed = False
        self.target_shape = None
        
        self.load_custom_image()
        self.setup_level()
        self.setup_collisions()

    def load_custom_image(self):
        self.custom_img = None
        if custom_image_path:
            try:
                img = pygame.image.load(custom_image_path).convert_alpha()
                # INCREASED SIZE: Scaled to 80x80 instead of 40x40
                self.custom_img = pygame.transform.scale(img, (80, 80)) 
            except:
                print("Failed to load image. Using default red circle.")

    def setup_level(self):
        # Ground
        ground_body = pymunk.Body(body_type=pymunk.Body.STATIC)
        ground_shape = pymunk.Segment(ground_body, (0, 550), (WIDTH, 550), 10)
        ground_shape.friction = 1.0
        self.space.add(ground_body, ground_shape)

        # Target Blocks
        for i in range(3):
            y_pos = 520 - (i * 40)
            self.create_box(600, y_pos, 40, 40)
            self.create_box(680, y_pos, 40, 40)
            self.create_box(640, y_pos - 20, 120, 10) # Plank

        # Target Pig
        target_body = pymunk.Body(1, pymunk.moment_for_circle(1, 0, 20))
        target_body.position = (640, 500 - (3 * 40))
        self.target_shape = pymunk.Circle(target_body, 20)
        self.target_shape.elasticity = 0.5
        self.target_shape.friction = 0.5
        self.target_shape.collision_type = COLLISION_TARGET
        self.target_shape.color = pygame.Color("green")
        self.space.add(target_body, self.target_shape)

    def create_box(self, x, y, w, h):
        body = pymunk.Body(2, pymunk.moment_for_box(2, (w, h)))
        body.position = (x, y)
        shape = pymunk.Poly.create_box(body, (w, h))
        shape.friction = 0.5
        shape.color = pygame.Color("tan")
        self.space.add(body, shape)

    def setup_collisions(self):
        def hit_callback(arbiter, space, data):
            if not self.target_hit:
                self.target_hit = True
                self.trigger_explosion(self.target_shape.body.position)
                
                # In newer versions of Pymunk, it's safer to remove bodies 
                # AFTER the physics step is calculated to prevent crashes.
                def remove_target(space, key):
                    if self.target_shape in space.shapes:
                        space.remove(self.target_shape, self.target_shape.body)
                space.add_post_step_callback(remove_target, "remove_target")
            
        # The new Pymunk 7.0+ syntax for handling collisions
        self.space.on_collision(COLLISION_PROJECTILE, COLLISION_TARGET, begin=hit_callback)

    def trigger_explosion(self, center_pos):
        explosion_radius = 200
        for body in self.space.bodies:
            if body.body_type == pymunk.Body.DYNAMIC and body != self.projectile_body:
                dist = body.position.get_distance(center_pos)
                if 0 < dist < explosion_radius:
                    # Apply outward force
                    force_magnitude = 1000000 / (dist + 1) # Stronger closer to center
                    direction = (body.position - center_pos).normalized()
                    body.apply_impulse_at_world_point(direction * force_magnitude, body.position)

    def fire_projectile(self, release_pos):
        self.fired = True
        # Create Physics Body
        # INCREASED SIZE: Updated moment and radius to 40 so physics matches the 80x80 image
        self.projectile_body = pymunk.Body(1, pymunk.moment_for_circle(1, 0, 40))
        self.projectile_body.position = release_pos
        shape = pymunk.Circle(self.projectile_body, 40) 
        shape.elasticity = 0.5
        shape.friction = 0.5
        shape.collision_type = COLLISION_PROJECTILE
        shape.color = pygame.Color("red")
        self.space.add(self.projectile_body, shape)

        # Apply impulse based on drag distance
        impulse_vector = (self.anchor[0] - release_pos[0], self.anchor[1] - release_pos[1])
        self.projectile_body.apply_impulse_at_local_point((impulse_vector[0] * 15, impulse_vector[1] * 15))

    def reset(self):
        self.__init__() # Re-initialize the state

# --- 3. Main Game Loop ---
game = GameState()
running = True

while running:
    screen.fill((135, 206, 235)) # Sky blue background

    # Event Handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not game.fired:
                mouse_pos = pygame.mouse.get_pos()
                dist = math.hypot(mouse_pos[0] - game.anchor[0], mouse_pos[1] - game.anchor[1])
                if dist < 50: # Clicked near anchor
                    game.dragging = True
        
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if game.dragging:
                game.dragging = False
                game.fire_projectile(game.drag_pos)
        
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r: # Press R to Reset
                game.reset()

    # Dragging Logic Update
    if game.dragging:
        mouse_pos = pygame.mouse.get_pos()
        dx = mouse_pos[0] - game.anchor[0]
        dy = mouse_pos[1] - game.anchor[1]
        angle = math.atan2(dy, dx)
        dist = min(math.hypot(dx, dy), 100) # Max drag distance
        game.drag_pos = (game.anchor[0] + math.cos(angle) * dist, game.anchor[1] + math.sin(angle) * dist)

    # Physics Update
    game.space.step(1/60.0)

    # Check for miss
    if game.fired and not game.target_hit and not game.missed:
        if game.projectile_body.position.y > HEIGHT or game.projectile_body.position.x > WIDTH:
            game.missed = True

    # --- Drawing ---
    # Draw Physics shapes (ground, blocks)
    game.space.debug_draw(game.draw_options)

    # Draw Slingshot base and band
    pygame.draw.rect(screen, (92, 64, 51), (game.anchor[0]-10, game.anchor[1], 20, 150)) # Stand
    if not game.fired:
        pygame.draw.line(screen, (50, 50, 50), game.anchor, game.drag_pos, 5) # Band
        # Draw waiting projectile
        if game.custom_img:
            rect = game.custom_img.get_rect(center=game.drag_pos)
            screen.blit(game.custom_img, rect)
        else:
            # INCREASED SIZE: Default red circle updated to 40 radius to match
            pygame.draw.circle(screen, (255, 0, 0), (int(game.drag_pos[0]), int(game.drag_pos[1])), 40)

    # Draw flying projectile if custom image is used (Pymunk draws the red circle automatically above)
    if game.fired and game.custom_img and game.projectile_body:
        pos = int(game.projectile_body.position.x), int(game.projectile_body.position.y)
        rect = game.custom_img.get_rect(center=pos)
        screen.blit(game.custom_img, rect)

    # Draw Text Overlays
    instruction_text = small_font.render("Drag to shoot. Press 'R' to Reset.", True, (0,0,0))
    screen.blit(instruction_text, (10, 10))

    if game.target_hit:
        text_surface = font.render(hit_text, True, (255, 255, 0))
        screen.blit(text_surface, (WIDTH//2 - text_surface.get_width()//2, HEIGHT//4))
    elif game.missed:
        text_surface = font.render(miss_text, True, (255, 100, 100))
        screen.blit(text_surface, (WIDTH//2 - text_surface.get_width()//2, HEIGHT//4))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()