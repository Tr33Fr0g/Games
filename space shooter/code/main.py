import pygame
from random import randint, uniform
from os.path import join
import sys
# Define screen size constants before using them
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720
death = False
#general setup
pygame.init()
display_surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Space Shooter')
running = True
clock = pygame.time.Clock() #controls framerate and other time related things


class Player(pygame.sprite.Sprite):
    def __init__(self, groups):
        super().__init__(groups)
        self.image = pygame.image.load(join('space shooter', 'images', 'player.png')).convert_alpha() #convert alpha is for images with transparency convert for non transparent
        self.rect = self.image.get_frect(center = (SCREEN_WIDTH/2, SCREEN_HEIGHT/2)) #get rect is for getting the rectangle of the image and we can use it for collision detection and other things
        self.direction = pygame.math.Vector2(0, 0)
        self.speed = 600
        #cooldown
        self.can_shoot = True
        self.laser_shoot_time = 0 #milliseconds
        self.cooldownduration = 400 #milliseconds
        self.mask = pygame.mask.from_surface(self.image)
    def laser_timer(self):
        if not self.can_shoot:
            current_time = pygame.time.get_ticks() #get the current time in milliseconds
            if current_time - self.laser_shoot_time >= self.cooldownduration: #if the time since the last shot is greater than or equal to the cooldown duration
                self.can_shoot = True

    def update(self, dt):
        
        keys = pygame.key.get_pressed()
        self.direction.x = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT]) or int(keys[pygame.K_d]) - int(keys[pygame.K_a]) #if right is pressed it will be 1 if left is pressed it will be -1 if both are pressed it will be 0
        self.direction.y = int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP]) or int(keys[pygame.K_s]) - int(keys[pygame.K_w]) #if down is pressed it will be 1 if up is pressed it will be -1 if both are pressed it will be 0
        self.direction = self.direction.normalize() if self.direction else self.direction #normalize the vector to have a magnitude of 1 if it is not zero
        self.rect.center += self.direction * self.speed * dt #move the player in the direction of the vector multiplied by the speed and the time since the last frame
        
        
        recent_keys = pygame.key.get_just_pressed()
        if recent_keys[pygame.K_SPACE] and self.can_shoot:
            Laser(laser_surf, self.rect.midtop, (all_sprites, laser_sprites))
            self.can_shoot = False
            self.laser_shoot_time = pygame.time.get_ticks() #get the current time in milliseconds
            laser_sound.play()
        self.laser_timer()

class Star(pygame.sprite.Sprite):
    def __init__(self, groups, surf):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(center = (randint(0, SCREEN_WIDTH), randint(0, SCREEN_HEIGHT))) #get rect is for getting the rectangle of the image and we can use it for collision detection and other things

class AnimatedExplosion(pygame.sprite.Sprite):
    def __init__(self, frames, pos, groups):
        super().__init__(groups)
        self.frames = frames
        self.frame_index = 0
        self.image = self.frames[self.frame_index]    
        self.rect = self.image.get_frect(center = pos)
    
    def update(self, dt):
        if self.frame_index < len(self.frames):
            self.frame_index += 20 * dt
            self.image = self.frames[int(self.frame_index) % len(self.frames)]   
        else:
            self.kill()

class Laser(pygame.sprite.Sprite):
    def __init__(self, surf, pos, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(bottomleft = pos) #get rect is for getting the rectangle of the image and we can use it for collision detection and other things
        self.speed = 900
    def update(self, dt):
        self.rect.centery -= self.speed * dt #move the laser to the right
        if self.rect.bottom < 0: #if the laser goes off the screen
            self.kill() #remove the laser from the game

class Meteor(pygame.sprite.Sprite):
    def __init__(self, surf, pos, groups):
        super().__init__(groups)
        self.original_surf = surf
        self.image = self.original_surf
        self.rotation = 0
        self.rect = self.image.get_frect(center = pos) #get rect is for getting the rectangle of the image and we can use it for collision detection and other things
        self.speed = randint(200, 400)
        self.start_time = pygame.time.get_ticks() #get the current time in milliseconds
        self.lifetime = 2000 #milliseconds
        self.direction = pygame.math.Vector2(uniform(-0.5, 0.5),1) #random direction downwards
        self.rotation_speed = randint(50, 90)
    def update(self, dt):
        self.rect.center += self.direction * self.speed * dt #move the meteor downwards
        if pygame.time.get_ticks() - self.start_time >= self.lifetime: #if the meteor has been alive for longer than its lifetime
            
            self.kill() #remove the meteor from the game
        self.rotation += self.rotation_speed * dt
        self.image = pygame.transform.rotozoom(self.original_surf, self.rotation, 1)
        self.rect = self.image.get_frect(center = self.rect.center)

def collisions():
    collision_sprites = pygame.sprite.spritecollide(player, meteor_sprites, True, pygame.sprite.collide_mask)
    if collision_sprites:
        death_screen()
    
    for laser in laser_sprites:
        collided_sprites = pygame.sprite.spritecollide(laser, meteor_sprites, True)
        if collided_sprites:
            laser.kill()
            AnimatedExplosion(explosion_frames, laser.rect.midtop, all_sprites)
            explosion_sound.play()

def draw_text(text, font, color, surface, x, y):
    """Helper function to draw text centered at (x, y)."""
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect(center=(x, y))
    surface.blit(text_obj, text_rect)

def death_screen():
    while True:
        display_surface.fill("black")

        draw_text("YOU DIED", font_large, RED, display_surface,
                  SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3)
        draw_text("Press R to Restart", font_small, WHITE, display_surface,
                  SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        draw_text("Press Q to Quit", font_small, WHITE, display_surface,
                  SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return

                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()

def display_score():
    current_time = pygame.time.get_ticks() // 1000
    text_surf = font.render(str(current_time), True, (64, 133, 24))
    text_rect = text_surf.get_frect(midbottom = (SCREEN_WIDTH / 2, SCREEN_HEIGHT - 50))
    display_surface.blit(text_surf, text_rect)
    pygame.draw.rect(display_surface, (240, 240, 240), text_rect.inflate(20, 30).move(0, -8), 5, 10)
# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED   = (200, 0, 0)
GREEN = (0, 200, 0)
#import
meteor_surf = pygame.image.load(join('space shooter', 'images', 'meteor.png')).convert_alpha() #convert alpha is for images with transparency convert for non transparen
laser_surf = pygame.image.load(join('space shooter', 'images', 'laser.png')).convert_alpha() #convert alpha is for images with transparency convert for non transparent
star_surf = pygame.image.load(join('space shooter', 'images', 'star.png')).convert_alpha() #convert alpha is for images with transparency convert for non transparent
font = pygame.font.Font(join('space shooter', 'images', 'Oxanium-Bold.ttf'), 50)
font_large = pygame.font.SysFont(None, 72)
font_small = pygame.font.SysFont(None, 36)
explosion_frames = [pygame.image.load(join('space shooter', 'images', 'explosion', f'{i}.png')).convert_alpha() for i in range(21)]

#sound imports
laser_sound = pygame.mixer.Sound(join('space shooter', 'audio', 'laser.wav'))
laser_sound.set_volume(0.5)
explosion_sound = pygame.mixer.Sound(join('space shooter', 'audio', 'explosion.wav'))
explosion_sound.set_volume(0.5)
game_music = pygame.mixer.Sound(join('space shooter', 'audio', 'game_music.wav'))
game_music.set_volume(0.35)
game_music.play()
#sprites
all_sprites = pygame.sprite.Group()
meteor_sprites = pygame.sprite.Group()
laser_sprites = pygame.sprite.Group()
for i in range(20):
    Star(all_sprites, star_surf)
player = Player(all_sprites)


# custom events ---> meteor event
if death == False:
    meteor_event = pygame.event.custom_type() #create a custom event for spawning meteors
    pygame.time.set_timer(meteor_event, 500) #set the timer to trigger the meteor event every 500 milliseconds (0.5 second)

#game loop
while running:
    dt = clock.tick() / 1000 #limits the game to 60 frames per second
   
    #event loop
    for event in pygame.event.get():
        if event.type == meteor_event:
            x, y = randint(0, SCREEN_WIDTH), randint(-200, -100)
            Meteor(meteor_surf, (x, y), (all_sprites, meteor_sprites))
        if event.type == pygame.QUIT:
            running = False
    #update all sprites in the group, we can use this to update the position of the player and other things
   
    #update
    all_sprites.update(dt) #update all sprites in the group, we can use this to update the position of the player and other things
    
    collisions()
    
    if death:
        death_screen()
    #draw the game
    display_surface.fill('darkslategray')    
    display_score()
    all_sprites.draw(display_surface)

    
    #test collision
    
    pygame.display.update() #or pygame.display.flip() update does the whole window but flip only does the part that has changed

pygame.quit()

 
#git init
#git add README.md
#git commit -m "first commit"
#git branch -M main
#git remote add origin https://github.com/Tr33Fr0g/Games.git
#git push -u origin main