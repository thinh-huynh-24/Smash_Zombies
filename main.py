import asyncio
import pygame
import sys
import random
import math
import time
from enum import Enum
from spritesheets.spritesheet import Spritesheet

pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=2048)
pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
FPS = 60
GAME_NAME = "Smash Zombies"
MAX_LIVES = 5
RED = (255, 80, 80)
GREEN = (80, 255, 120)
CYAN = (80, 220, 255)
ORANGE = (255, 165, 60)

ZOMBIE_WIDTH = 94
ZOMBIE_HEIGHT = 94

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255,250,160)

TURN_OFF_SOUND = False
window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

#####################################################################
class Image:
    def __init__(self):
        self.background = pygame.image.load('images/background.jpg') # Background image
        self.menu = pygame.image.load('images/menu.png') # Hammer image
        self.sword = pygame.image.load('images/sword.png') # Sword image
        self.click_sword = pygame.image.load('images/click_sword.png') # Click sword image
        self.pause = pygame.image.load('images/pause.png') # Pause image
        self.pause_background = pygame.image.load('images/pause_bg.png') # Pause background image
        self.game_over = pygame.image.load('images/game_over.png') # Game over image
    
image = Image()

#####################################################################

class Sound:    
    def __init__(self):
        self.enabled = True
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
            pygame.mixer.set_num_channels(16)
            self.background = self._load('sounds/maintrack.wav', 0.22) # Main game sound
            self.click = self._load('sounds/typing.wav', 0.5) # Click sound
            self.dead = self._load('sounds/dead.wav', 1.0) # Smash sound
            self.sword = self._load('sounds/sword.wav', 0.9) # Sword sound
            self.zombie = self._load('sounds/zombie.wav', 0.8) # Zombie sound
        except Exception:
            self.enabled = False
            self.background = self.click = self.dead = self.sword = self.zombie = None
        # More sound here

    def _load(self, path, volume=1.0):
        try:
            snd = pygame.mixer.Sound(path)
            snd.set_volume(volume)
            return snd
        except Exception:
            return None
    
    def turnOn(self, type):
        if not self.enabled:
            return
        if (type == 'background') and self.background:
            self.background.stop()
            self.background.play(-1)
        if (type == 'click') and self.click:
            self.click.play()
        if (type == 'dead') and self.dead:
            self.dead.play()
        if (type == 'sword') and self.sword:
            self.sword.play()
        if (type == 'zombie') and self.zombie:
            self.zombie.play()
            
    def turnOff(self, type):
        if not self.enabled:
            return
        if (type == 'background') and self.background:
            self.background.stop()
        if (type == 'click') and self.click:
            self.click.stop()
        
sound = Sound()

#####################################################################

class StateManager:
    def __init__(self, init_state):
        self.state = init_state
        
    def getState(self):
        return self.state
    
    def setState(self, new_state):
        self.state = new_state

#####################################################################

my_spritesheet = Spritesheet('spritesheets/spritesheet.png')
spawn_frames = [
    my_spritesheet.parse_sprite('spawn1.png'), #du thi xoa bot
    my_spritesheet.parse_sprite('spawn2.png'),
    my_spritesheet.parse_sprite('spawn3.png'), 
    my_spritesheet.parse_sprite('spawn4.png'), 
    my_spritesheet.parse_sprite('spawn5.png'), 
    my_spritesheet.parse_sprite('spawn6.png'),
    my_spritesheet.parse_sprite('spawn7.png'),
]
idle_frames = [
    my_spritesheet.parse_sprite('idle1.png'), #du thi xoa bot
    my_spritesheet.parse_sprite('idle2.png'),
    my_spritesheet.parse_sprite('idle3.png'), 
    my_spritesheet.parse_sprite('idle4.png'), 
    my_spritesheet.parse_sprite('idle5.png'), 
    my_spritesheet.parse_sprite('idle6.png'),
    my_spritesheet.parse_sprite('idle7.png'),
]
dead_frames = [
    my_spritesheet.parse_sprite('dead1.png'), #du thi xoa bot
    my_spritesheet.parse_sprite('dead2.png'),
    my_spritesheet.parse_sprite('dead3.png'), 
    my_spritesheet.parse_sprite('dead4.png'), 
    my_spritesheet.parse_sprite('dead5.png'), 
    my_spritesheet.parse_sprite('dead6.png'),
    my_spritesheet.parse_sprite('dead7.png'),
    my_spritesheet.parse_sprite('dead8.png'),
]
escape_frames = [
    my_spritesheet.parse_sprite('escape1.png'), #du thi xoa bot
    my_spritesheet.parse_sprite('escape2.png'),
    my_spritesheet.parse_sprite('escape3.png'), 
    my_spritesheet.parse_sprite('escape4.png'), 
    my_spritesheet.parse_sprite('escape5.png'), 
    my_spritesheet.parse_sprite('escape6.png'),
    my_spritesheet.parse_sprite('escape7.png'),
    my_spritesheet.parse_sprite('escape8.png'),
    my_spritesheet.parse_sprite('escape9.png'),
    my_spritesheet.parse_sprite('escape10.png'),
    my_spritesheet.parse_sprite('escape11.png'),
    my_spritesheet.parse_sprite('escape12.png'),
    my_spritesheet.parse_sprite('escape13.png'),
    my_spritesheet.parse_sprite('escape14.png'),
]

class ZombieState(Enum):
    SPAWN = 0
    IDLE = 1
    DEAD = 2
    ESCAPE = 3
    NONE = 4

#####################################################################

class Zombie: 
    def __init__ (self, x, y, screen, life_time=3):
        self.state = ZombieState.SPAWN
        self.x = x
        self.y = y
        self.screen = screen
        self.hit_time = 0
        self.escape_time = 0
        self.life_time = life_time
        self.current_spawn_frame = 0
        self.current_idle_frame = 0
        self.current_dead_frame = 0
        self.current_escape_frame = 0
        
    def changeState(self, new_state):
        self.state = new_state
        
    def draw(self):
        if self.state == ZombieState.SPAWN:
            if self.current_spawn_frame < len(spawn_frames):
                frame = spawn_frames[int(self.current_spawn_frame)]
                self.screen.blit(frame, (self.x, self.y))
                self.current_spawn_frame += 0.2
            else:
                self.changeState(ZombieState.IDLE)
                
        if self.state == ZombieState.IDLE: #when zombie is smashed, how to change current_frame to 0 ??
            frame = idle_frames[int(self.current_idle_frame)]
            self.screen.blit(frame, (self.x, self.y))
            self.current_idle_frame = (self.current_idle_frame + 0.2) % len(idle_frames)
            
        if self.state == ZombieState.DEAD:
            if self.current_dead_frame < len(dead_frames):
                frame = dead_frames[int(self.current_dead_frame)]
                self.screen.blit(frame, (self.x, self.y))
                self.current_dead_frame += 0.2

        if self.state == ZombieState.ESCAPE:    
            if self.current_escape_frame < len(escape_frames):
                frame = escape_frames[int(self.current_escape_frame)]
                self.screen.blit(frame, (self.x, self.y))
                self.current_escape_frame += 0.2           

    def canEscape(self):
        if self.life_time ==  0:
            return True
        self.life_time -= 1
#####################################################################

class Intro:
    def __init__ (self, screen, state):
        self.screen = screen
        self.state = state
        self.font = pygame.font.Font('fonts/m5x7.ttf', 50)
        # time variables
        self.interval = 100 # in milliseconds
        self.current = pygame.time.get_ticks() # time count tu luc lib pygame duoc chay den thoi diem hien tai
        self.next = self.current + self.interval
        self.index = 0
        
        self.curtain = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.curtain.fill(BLACK)
        self.alpha = 0;
    
    def run(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                self.state.setState('menu')  # switch screen
                sound.turnOff('click')
                sound.turnOn('background')
                return
            
        self.current = pygame.time.get_ticks()
        if self.current > self.next and self.index < len(GAME_NAME):
            self.next = self.current + self.interval
            self.index += 1
            sound.turnOn('click');
                
        self.screen.fill(BLACK)
        rendered_text = self.font.render(GAME_NAME[:self.index], True, WHITE)
        rectangle = rendered_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(rendered_text, rectangle)
        
        if self.index >= len(GAME_NAME):
            self.alpha += 5
            self.curtain.set_alpha(self.alpha)
            if self.alpha > 255:
                self.state.setState('menu')
                sound.turnOn('background')
            self.screen.blit(self.curtain, (0, 0))   
            sound.turnOff('click')

#####################################################################

class Menu:
    def __init__(self, screen, state, play_game):
        self.screen = screen
        self.state = state
        self.play_game = play_game
        self.font = pygame.font.Font('fonts/m5x7.ttf', 50)
        self.quit_hangover = False
        self.play_hangover = False
        self.volume_hangover = False
        
    def run(self):
        global TURN_OFF_SOUND
        mouse = pygame.mouse.get_pos()
        
        if self.quit_hangover:
            self.quit_text = self.font.render("Quit Game", True, YELLOW)
        else:
            self.quit_text = self.font.render("Quit Game", True, WHITE)
            
        if self.play_hangover:
            self.play_text = self.font.render("Play Game", True, YELLOW)
        else:
            self.play_text = self.font.render("Play Game", True, WHITE)
            
        if self.volume_hangover:
            if not TURN_OFF_SOUND:
                self.volume_text = self.font.render("Volume: On", True, YELLOW)
            else:
                self.volume_text = self.font.render("Volume: Off", True, YELLOW)
        else:
            if not TURN_OFF_SOUND:
                self.volume_text = self.font.render("Volume: On", True, WHITE)
            else:
                self.volume_text = self.font.render("Volume: Off", True, WHITE)
                
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: #left button clicked
                    if 285 <= mouse[0] <= 515 and 514 <= mouse[1] <= 596:
                        self.play_game.resetState()
                        self.state.setState('play_game')
                    if 29 <= mouse[0] <= 258 and 473 <= mouse[1] <= 555:
                        pygame.quit()
                        sys.exit()
                    if 542 <= mouse[0] <= 773 and 473 <= mouse[1] <= 555:
                        TURN_OFF_SOUND = not TURN_OFF_SOUND
                        if TURN_OFF_SOUND:    
                            sound.turnOff('background')
                        else:    
                            sound.turnOn('background') 
                            
        if 285 <= mouse[0] <= 515 and 514 <= mouse[1] <= 596:
            self.play_hangover = True
        else:
            self.play_hangover = False
        if 29 <= mouse[0] <= 258 and 473 <= mouse[1] <= 555:
            self.quit_hangover = True
        else:
            self.quit_hangover = False
        if 542 <= mouse[0] <= 773 and 473 <= mouse[1] <= 555:
            self.volume_hangover = True
        else:
            self.volume_hangover = False

        self.screen.blit(image.menu, (0, 0))
        self.screen.blit(self.play_text, (320, 530))
        self.screen.blit(self.quit_text, (64, 490))
        self.screen.blit(self.volume_text, (574, 490))
        
#####################################################################

class PlayGame:
    def __init__ (self, screen, state):
        self.screen = screen
        self.state = state
        self.elapsed_time = 0
        self.lives = MAX_LIVES
        self.damage_flash_until = 0
        self.damage_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.damage_overlay.fill((200, 0, 0))
        self.damage_overlay.set_alpha(90)
        self.freeze_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.freeze_overlay.fill((80, 200, 255))
        self.freeze_overlay.set_alpha(45)
        self.ult_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.ult_overlay.fill((255, 240, 120))
        self.ult_overlay.set_alpha(110)
        self.graves = [(195, 64), (516, 116), (143, 328), (625 , 328), (413, 434), (200 , 540), (571, 596)]
        
        self.cursor_img = image.sword
        self.cursor_rect = self.cursor_img.get_rect()
        self.pause_icon = image.pause
        self.pause_icon_rect = self.pause_icon.get_rect(topleft=(750, 10))
        
        self.font = pygame.font.Font('fonts/m5x7.ttf', 50)
        self.small_font = pygame.font.Font('fonts/m5x7.ttf', 34)
        self.score = 0
        self.zombies = []
        self.appear_interval = 2000
        self.escape_count = 0
        self.freeze_until = 0
        self.double_score_until = 0
        self.ult_charges = 0
        self.ult_flash_until = 0
        self.floating_texts = []
        self.ult_button_rect = pygame.Rect(20, 136, 260, 36)
        now = pygame.time.get_ticks()
        self.last_spawn_time = now
        self.last_second_time = now

    def resetState(self):
        self.elapsed_time = 0
        self.lives = MAX_LIVES
        self.damage_flash_until = 0
        self.appear_interval = 2000
        self.score = 0
        self.escape_count = 0
        self.freeze_until = 0
        self.double_score_until = 0
        self.ult_charges = 0
        self.ult_flash_until = 0
        self.floating_texts.clear()
        self.zombies.clear()
        now = pygame.time.get_ticks()
        self.last_spawn_time = now
        self.last_second_time = now
        
    def getScore(self):
        return self.score
    
    def checkEmptyGraves(self, position):
        for zombie in self.zombies:
            if position == (zombie.x, zombie.y):
                return False
        return True
        
    def generateZombie(self):
        new_position = ()
        while True:
            index = random.randint(0, 6)
            new_position = self.graves[index]
            if self.checkEmptyGraves(new_position):
                break
        return new_position
    
    
    def drawZombies(self):
        for zombie in self.zombies:
            zombie.draw()
            
    def checkCollision(self, click_x, click_y, zombie_x, zombie_y):
        zombie_center = (zombie_x + 48, zombie_y + 48)
        distance = math.sqrt(math.pow(zombie_center[0] - click_x, 2) + math.pow(zombie_center[1] - click_y, 2))
        return distance < 48 
    
    def addFloatingText(self, text, x, y, color, duration=1200):
        expire = pygame.time.get_ticks() + duration
        self.floating_texts.append([text, x, y, color, expire])

    def triggerKillReward(self, x, y, now):
        roll = random.random()
        if roll < 0.12:
            if self.lives < MAX_LIVES:
                self.lives += 1
                self.addFloatingText("+1 LIFE!", x, y, GREEN)
            else:
                self.score += 2
                self.addFloatingText("MAX HP! +2", x, y, GREEN)
        elif roll < 0.27:
            skill = random.choice(('freeze', 'double', 'ult'))
            if skill == 'freeze':
                self.freeze_until = max(self.freeze_until, now) + 5000
                self.addFloatingText("FREEZE 5s!", x, y, CYAN)
            elif skill == 'double':
                self.double_score_until = max(self.double_score_until, now) + 8000
                self.addFloatingText("2X SCORE 8s!", x, y, YELLOW)
            else:
                if self.ult_charges < 3:
                    self.ult_charges += 1
                    self.addFloatingText("MEGA SMASH +1!", x, y, ORANGE)
                else:
                    self.score += 3
                    self.addFloatingText("ULT FULL! +3", x, y, ORANGE)

    def useMegaSmash(self, now):
        if self.ult_charges <= 0:
            return
        self.ult_charges -= 1
        self.ult_flash_until = now + 220
        points_per_kill = 2 if now < self.double_score_until else 1
        killed = 0
        for zombie in self.zombies:
            if zombie.state in (ZombieState.IDLE, ZombieState.SPAWN, ZombieState.ESCAPE):
                self.score += points_per_kill
                zombie.changeState(ZombieState.DEAD)
                zombie.hit_time = now
                killed += 1
        if killed > 0 and not TURN_OFF_SOUND:
            sound.turnOn('dead')
        self.addFloatingText(f"MEGA SMASH! x{killed}", SCREEN_WIDTH // 2 - 90, SCREEN_HEIGHT // 2 - 40, ORANGE, 1400)

    def checkZombieSmashed(self, position):
        current = pygame.time.get_ticks()
        points_per_kill = 2 if current < self.double_score_until else 1
        for zombie in self.zombies:
            if self.checkCollision(position[0], position[1], zombie.x, zombie.y) and zombie.state in (ZombieState.IDLE, ZombieState.SPAWN, ZombieState.ESCAPE):
                self.score += points_per_kill
                zombie.changeState(ZombieState.DEAD)
                if not TURN_OFF_SOUND:
                    sound.turnOn('dead')
                zombie.draw()
                zombie.hit_time = current
                self.triggerKillReward(zombie.x, zombie.y, current)

    def removeZombie(self, frozen=False):
        current = pygame.time.get_ticks()
        for zombie in list(self.zombies):
            if not frozen and zombie.canEscape():
                if zombie.state == ZombieState.IDLE:
                    zombie.changeState(ZombieState.ESCAPE)
                    zombie.escape_time = current
                    self.escape_count += 1
                    self.lives -= 1
                    self.damage_flash_until = current + 200
                    if not TURN_OFF_SOUND:
                        sound.turnOn('zombie')
                zombie.draw()
            if zombie.state == ZombieState.DEAD:
                self.zombies.remove(zombie)
            elif zombie.state == ZombieState.ESCAPE and current - zombie.escape_time >= 2:
                self.zombies.remove(zombie)
                zombie.changeState(ZombieState.NONE)
                
    def displayLives(self):
        color = RED if self.lives <= 2 else WHITE
        lives_text = self.font.render(f"Lives: {self.lives}/{MAX_LIVES}", True, color)
        self.screen.blit(lives_text, (20, 10))
        
    def displayScore(self):
        score_text = self.font.render("Score: " + str(self.getScore()), True, WHITE)
        self.screen.blit(score_text, (20, 50))
            
    def displayTime(self):
        time_text = self.font.render(f"Time: {self.elapsed_time}s", True, WHITE)
        self.screen.blit(time_text, (20, 90))

    def displaySkills(self, now):
        ult_color = ORANGE if self.ult_charges > 0 else (180, 180, 180)
        ult_text = self.small_font.render(f"Mega Smash [E]: {self.ult_charges}/3", True, ult_color)
        self.screen.blit(ult_text, (20, 138))

        y_offset = 172
        if now < self.freeze_until:
            rem = (self.freeze_until - now) / 1000.0
            freeze_text = self.small_font.render(f"FREEZE: {rem:.1f}s", True, CYAN)
            self.screen.blit(freeze_text, (20, y_offset))
            y_offset += 32
        if now < self.double_score_until:
            rem = (self.double_score_until - now) / 1000.0
            double_text = self.small_font.render(f"2X SCORE: {rem:.1f}s", True, YELLOW)
            self.screen.blit(double_text, (20, y_offset))

    def drawFloatingTexts(self, now):
        for item in list(self.floating_texts):
            text, x, y, color, expire = item
            if now >= expire:
                self.floating_texts.remove(item)
                continue
            item[2] -= 0.7
            rendered = self.small_font.render(text, True, color)
            self.screen.blit(rendered, (int(x), int(item[2])))
        
    def run(self):
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.cursor_img = image.click_sword
                    click_position = pygame.mouse.get_pos()
                    if self.pause_icon_rect.collidepoint(click_position):
                        self.state.setState('pause')
                    elif self.ult_charges > 0 and self.ult_button_rect.collidepoint(click_position):
                        self.useMegaSmash(now)
                    else:
                        self.checkZombieSmashed(click_position)
                        if not TURN_OFF_SOUND:
                            sound.turnOn('sword')
                elif event.button == 3:
                    self.useMegaSmash(now)
                else:
                    self.cursor_img = image.sword
                    
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_p or event.key == pygame.K_SPACE:
                    self.state.setState('pause')
                elif event.key in (pygame.K_e, pygame.K_q):
                    self.useMegaSmash(now)

        frozen = now < self.freeze_until
        # Tang toc do va so luong spawn zombie theo thoi gian
        self.appear_interval = max(450, 2000 - self.elapsed_time * 25)
        if not frozen and now - self.last_spawn_time >= self.appear_interval:
            self.last_spawn_time = now
            if self.elapsed_time < 20:
                spawn_count = 1
            elif self.elapsed_time < 45:
                spawn_count = random.randint(1, 2)
            else:
                spawn_count = random.randint(2, 3)

            max_life = 4 if self.elapsed_time < 30 else 3
            min_life = 3 if self.elapsed_time < 20 else 2
            for _ in range(spawn_count):
                if len(self.zombies) < 7:
                    new_position = self.generateZombie()
                    life_time = random.randint(min_life, max_life)
                    self.zombies.append(Zombie(new_position[0], new_position[1], self.screen, life_time))

        if now - self.last_second_time >= 1000:
            self.last_second_time = now
            self.elapsed_time += 1
            self.removeZombie(frozen=frozen)
            if self.lives <= 0:
                self.zombies.clear()
                self.state.setState('game_over')
        
        self.screen.blit(image.background, (0, 0))
        self.screen.blit(self.pause_icon, (740, 15))
        self.drawZombies()
        
        if frozen:
            self.screen.blit(self.freeze_overlay, (0, 0))
        if now < self.ult_flash_until:
            self.screen.blit(self.ult_overlay, (0, 0))
        if now < self.damage_flash_until:
            self.screen.blit(self.damage_overlay, (0, 0))

        self.displayLives()
        self.displayScore()
        self.displayTime()
        self.displaySkills(now)
        self.drawFloatingTexts(now)
        
        pygame.mouse.set_visible(False)
        self.cursor_rect.center = pygame.mouse.get_pos()
        self.screen.blit(self.cursor_img, self.cursor_rect)

#####################################################################

class PauseGame:
    def __init__ (self, screen, state, play_game):
        self.screen = screen
        self.state = state
        self.play_game = play_game
        self.font = pygame.font.Font('fonts/m5x7.ttf', 50)
        self.pause_center = image.pause.get_rect().center
        self.transition_speed = 10
        self.resume_hangover = False
        self.menu_hangover = False
        self.resume_text = self.font.render("Resume", True, WHITE)
        self.menu_text = self.font.render("Menu", True, WHITE)
    
    def run(self):
        pygame.mouse.set_visible(True)
        mouse = pygame.mouse.get_pos()
        
        if 285 <= mouse[0] <= 515 and 292 <= mouse[1] <= 375:
            self.resume_hangover = True
        else:
            self.resume_hangover = False
        if 285 <= mouse[0] <= 515 and 397 <= mouse[1] <= 480:
            self.menu_hangover = True
        else:
            self.menu_hangover = False
        
        if self.resume_hangover:
            self.resume_text = self.font.render("Resume", True, YELLOW)
        else: 
            self.resume_text = self.font.render("Resume", True, WHITE)
        if self.menu_hangover:
            self.menu_text = self.font.render("Menu", True, YELLOW)
        else:
            self.menu_text = self.font.render("Menu", True, WHITE)
                
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if 285 <= mouse[0] <= 515 and 292 <= mouse[1] <= 375:
                        self.state.setState('play_game')
                    if 285 <= mouse[0] <= 515 and 397 <= mouse[1] <= 480:
                        self.state.setState('menu')
                        self.play_game.resetState()
        
        self.screen.blit(image.pause_background, (0, 0))
        self.screen.blit(self.resume_text, (338, 310))
        self.screen.blit(self.menu_text, (360, 415))
        

#####################################################################

class GameOver:
    def __init__ (self, screen, state, play_game):
        self.screen = screen
        self.state = state
        self.play_game = play_game
        self.font = pygame.font.Font('fonts/m5x7.ttf', 50)
        self.game_over_center = image.game_over.get_rect().center
        self.transition_speed = 10
        self.menu_hangover = False
        self.play_again_hangover = False
        self.menu_text = self.font.render("Menu", True, WHITE)
        self.play_again_text = self.font.render("Play Again", True, WHITE)
        
    def run(self):
        pygame.mouse.set_visible(True)
        mouse = pygame.mouse.get_pos()
        
        if 285 <= mouse[0] <= 515 and 405 <= mouse[1] <= 488:
            self.play_again_hangover = True
        else:
            self.play_again_hangover = False
        if 285 <= mouse[0] <= 515 and 510 <= mouse[1] <= 593:
            self.menu_hangover = True
        else:
            self.menu_hangover = False
        
        if self.menu_hangover:
            self.menu_text = self.font.render("Menu", True, YELLOW)
        else: 
            self.menu_text = self.font.render("Menu", True, WHITE)
        if self.play_again_hangover:
            self.play_again_text = self.font.render("Play Again", True, YELLOW)
        else:
            self.play_again_text = self.font.render("Play Again", True, WHITE)
                
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if 285 <= mouse[0] <= 515 and 405 <= mouse[1] <= 488:
                        self.state.setState('play_game')
                        self.play_game.resetState()
                    if 285 <= mouse[0] <= 515 and 510 <= mouse[1] <= 593:
                        self.state.setState('menu')
                        self.play_game.resetState()
        
        self.screen.blit(image.game_over, (0, 0))
        self.screen.blit(self.play_again_text, (318, 420))
        self.screen.blit(self.menu_text, (360, 525))
        
        score_text = self.font.render("Score: " + str(self.play_game.getScore()), True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
        self.screen.blit(score_text, score_rect)
        
        time_text = self.font.render(f"Time: {self.play_game.elapsed_time}s", True, WHITE)
        time_rect = time_text.get_rect(center=(SCREEN_WIDTH // 2, 330))
        self.screen.blit(time_text, time_rect)
############## MAIN CLASS ###########################################

class Game:
    def __init__(self):
        # Initialize Pygame
        self.clock = pygame.time.Clock()
        
        # Set up the display
        self.screen = window
        pygame.display.set_caption(GAME_NAME)

        self.state = StateManager('intro')
        self.intro = Intro(self.screen, self.state)
        self.play_game = PlayGame(self.screen, self.state)
        self.menu = Menu(self.screen, self.state, self.play_game)
        self.game_over = GameOver(self.screen, self.state, self.play_game)
        self.pause = PauseGame(self.screen, self.state, self.play_game)
        self.states = {'intro': self.intro, 'menu': self.menu, 'play_game': self.play_game, 'game_over': self.game_over, 'pause': self.pause}
        
    async def run(self):
        while True: #loop every 1/60 seconds
            self.states[self.state.getState()].run()
            pygame.display.update()
            self.clock.tick(FPS)
            await asyncio.sleep(0)
            
#####################################################################

async def main():
    game = Game()
    await game.run()

asyncio.run(main())
