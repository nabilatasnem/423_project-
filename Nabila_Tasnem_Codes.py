from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18, GLUT_BITMAP_TIMES_ROMAN_24


WIN_W, WIN_H = 1000, 800


camera_pos = [0.0, 500.0, 500.0]
fovY = 60
GRID_LENGTH = 600


score = 0
is_game_over = False
enemies_killed = 0  
breaches = 0
BREACH_LIMIT = 30

stage = 1  
frame_counter = 0
FRAMES_PER_SECOND = 60
SECONDS_PER_STAGE = 10


player_pos = [0.0, -200.0, 20.0]  
player_yaw_deg = 0.0  
player_speed = 6.0


TEMPLE_POS = [0.0, 0.0, 0.0]
TEMPLE_RADIUS = 60.0


enemies = []  
ENEMY_SPAWN_COOLDOWN = 120 
_enemy_spawn_timer = 0


red_dots = []  
RED_DOT_SPAWN_COOLDOWN = 60  
_red_spawn_timer = 0
RED_DOT_RADIUS = 22.0
RED_DOT_SPEED = 0.18  



bullets = []  
BULLET_SPEED = 20.0
BULLET_RADIUS = 6.0
BULLET_LIFETIME = 120  


keys_down = set()
cheat_mode = False  


def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    aspect = WIN_W / float(WIN_H)
    gluPerspective(fovY, aspect, 0.1, 3000.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(camera_pos[0], camera_pos[1], camera_pos[2], 0, 0, 0, 0, 0, 1)


def reset_game():
    global score, is_game_over, enemies, bullets, player_pos, player_yaw_deg, enemies_killed, breaches, red_dots, _enemy_spawn_timer, _red_spawn_timer, stage, frame_counter
    score = 0
    is_game_over = False
    enemies_killed = 0
    breaches = 0
    enemies = []
    red_dots = []
    bullets = []
    player_pos = [0.0, -200.0, 20.0]  
    player_yaw_deg = 0.0  
    _enemy_spawn_timer = 0
    _red_spawn_timer = 0
    stage = 1
    frame_counter = 0
    

def update_game():
    global _enemy_spawn_timer, _red_spawn_timer, is_game_over, score, enemies_killed, breaches, frame_counter, stage, cheat_mode
    if is_game_over:
        return
    
	
    move_forward = ('w' in keys_down) or ('W' in keys_down)
    move_back = ('s' in keys_down) or ('S' in keys_down)
    turn_left = ('a' in keys_down) or ('A' in keys_down)
    turn_right = ('d' in keys_down) or ('D' in keys_down)

    if turn_left:
        globals()['player_yaw_deg'] = (globals()['player_yaw_deg'] + 3.0) % 360.0
    if turn_right:
        globals()['player_yaw_deg'] = (globals()['player_yaw_deg'] - 3.0) % 360.0

    yaw_rad = math.radians(globals()['player_yaw_deg'])
    dx = math.sin(yaw_rad)
    dy = -math.cos(yaw_rad)
    if move_forward:
        player_pos[0] += dx * player_speed
        player_pos[1] += dy * player_speed
    if move_back:
        player_pos[0] -= dx * player_speed
        player_pos[1] -= dy * player_speed

    
    player_pos[0] = max(-GRID_LENGTH + 20, min(GRID_LENGTH - 20, player_pos[0]))
    player_pos[1] = max(-GRID_LENGTH + 20, min(GRID_LENGTH - 20, player_pos[1]))

    dist_to_temple = math.hypot(player_pos[0] - TEMPLE_POS[0], player_pos[1] - TEMPLE_POS[1])
    if dist_to_temple < TEMPLE_RADIUS + 40:
        angle_from_temple = math.atan2(player_pos[1] - TEMPLE_POS[1], player_pos[0] - TEMPLE_POS[0])
        player_pos[0] = TEMPLE_POS[0] + math.cos(angle_from_temple) * (TEMPLE_RADIUS + 40)
        player_pos[1] = TEMPLE_POS[1] + math.sin(angle_from_temple) * (TEMPLE_RADIUS + 40)

    
    if cheat_mode and not is_game_over:
        globals()['player_yaw_deg'] = (globals()['player_yaw_deg'] + 5.0) % 360.0

        yaw_rad = math.radians(globals()['player_yaw_deg'])

    
    frame_counter += 1
    elapsed_seconds = frame_counter // FRAMES_PER_SECOND
    if elapsed_seconds >= SECONDS_PER_STAGE * 2:
        stage = 3
    elif elapsed_seconds >= SECONDS_PER_STAGE * 1:
        stage = 2
    else:
        stage = 1

  
    _enemy_spawn_timer -= 1
    if _enemy_spawn_timer <= 0:
       
        _enemy_spawn_timer = ENEMY_SPAWN_COOLDOWN

   
    if stage >= 2:
        _red_spawn_timer -= 1
        if _red_spawn_timer <= 0:
           
            _red_spawn_timer = RED_DOT_SPAWN_COOLDOWN
        
    if cheat_mode and not is_game_over:
       
        globals()['player_yaw_deg'] = (globals()['player_yaw_deg'] + 5.0) % 360.0

       
        yaw_rad = math.radians(globals()['player_yaw_deg'])
        speed = BULLET_SPEED * (1.8 if stage >= 3 else 1.0)
        vx = math.sin(yaw_rad) * speed
        vy = -math.cos(yaw_rad) * speed
        vz = 0.0

        gun_offset_x = 15 * math.cos(yaw_rad - math.pi/2)
        gun_offset_y = 15 * math.sin(yaw_rad - math.pi/2)
        barrel_offset_x = 30 * math.sin(yaw_rad)
        barrel_offset_y = -30 * math.cos(yaw_rad)

        start_x = player_pos[0] + gun_offset_x + barrel_offset_x
        start_y = player_pos[1] + gun_offset_y + barrel_offset_y
        start_z = player_pos[2] + 2

        bullets.append({'pos': [start_x, start_y, start_z], 'vel': [vx, vy, vz], 'radius': BULLET_RADIUS, 'life': BULLET_LIFETIME})

    
    for enemy in enemies:
       
        vx = TEMPLE_POS[0] - enemy['pos'][0]
        vy = TEMPLE_POS[1] - enemy['pos'][1]
        len_v = math.hypot(vx, vy) + 1e-6  
        vx /= len_v  
        vy /= len_v 

        
        enemy['pos'][0] += vx * enemy['speed']
        enemy['pos'][1] += vy * enemy['speed']

 
    for b in bullets:
        b['pos'][0] += b['vel'][0]
        b['pos'][1] += b['vel'][1]
        b['pos'][2] += b['vel'][2]
        b['life'] -= 1

    
    bullets[:] = [b for b in bullets if b['life'] > 0 and abs(b['pos'][0]) <= GRID_LENGTH*1.2 and abs(b['pos'][1]) <= GRID_LENGTH*1.2]

    
    remaining_enemies = []
    for enemy in enemies:
        enemy_killed = False
        for b in bullets:
            dx = enemy['pos'][0] - b['pos'][0]
            dy = enemy['pos'][1] - b['pos'][1]
            dz = enemy['pos'][2] - b['pos'][2]
            d2 = dx*dx + dy*dy + dz*dz
            if d2 <= (enemy['radius'] + b['radius'])**2:
                enemy_killed = True
                b['life'] = 0
                break
        if not enemy_killed:
            remaining_enemies.append(enemy)
        else:
            score += 10  
            enemies_killed += 1  
    enemies[:] = remaining_enemies

   
    remaining_dots = []
    for dot in red_dots:
        killed = False
        for b in bullets:
            dx = dot['pos'][0] - b['pos'][0]
            dy = dot['pos'][1] - b['pos'][1]
            dz = dot['pos'][2] - b['pos'][2]
            d2 = dx*dx + dy*dy + dz*dz
            if d2 <= (dot['radius'] + b['radius'])**2:
                killed = True
                b['life'] = 0
                break
        if not killed:
            remaining_dots.append(dot)
        else:
            score += 25
    red_dots[:] = remaining_dots

    
    remaining_after_breach = []
    for enemy in enemies:
        dx = enemy['pos'][0] - TEMPLE_POS[0]
        dy = enemy['pos'][1] - TEMPLE_POS[1]
        if dx*dx + dy*dy <= (TEMPLE_RADIUS + enemy['radius'])**2:
            breaches += 1
            continue
        remaining_after_breach.append(enemy)
    enemies[:] = remaining_after_breach

    
    remaining_dots_after_breach = []
    for dot in red_dots:
        dx = dot['pos'][0] - TEMPLE_POS[0]
        dy = dot['pos'][1] - TEMPLE_POS[1]
        if dx*dx + dy*dy <= (TEMPLE_RADIUS + dot['radius'])**2:
            breaches += 1
            continue
        remaining_dots_after_breach.append(dot)
    red_dots[:] = remaining_dots_after_breach
    if breaches >= BREACH_LIMIT:
        is_game_over = True

   
    move_forward = ('w' in keys_down) or ('W' in keys_down)
    move_back = ('s' in keys_down) or ('S' in keys_down)
    turn_left = ('a' in keys_down) or ('A' in keys_down)
    turn_right = ('d' in keys_down) or ('D' in keys_down)

    if turn_left:
       
        globals()['player_yaw_deg'] = (globals()['player_yaw_deg'] + 3.0) % 360.0
    if turn_right:
        globals()['player_yaw_deg'] = (globals()['player_yaw_deg'] - 3.0) % 360.0

    
    yaw_rad = math.radians(globals()['player_yaw_deg'])
    dx = math.sin(yaw_rad)
    dy = -math.cos(yaw_rad)
    if move_forward:
        player_pos[0] += dx * player_speed
        player_pos[1] += dy * player_speed
    if move_back:
        player_pos[0] -= dx * player_speed
        player_pos[1] -= dy * player_speed

  
    player_pos[0] = max(-GRID_LENGTH + 20, min(GRID_LENGTH - 20, player_pos[0]))
    player_pos[1] = max(-GRID_LENGTH + 20, min(GRID_LENGTH - 20, player_pos[1]))

   
    dist_to_temple = math.hypot(player_pos[0] - TEMPLE_POS[0], player_pos[1] - TEMPLE_POS[1])
    if dist_to_temple < TEMPLE_RADIUS + 40:
      
        angle_from_temple = math.atan2(player_pos[1] - TEMPLE_POS[1], player_pos[0] - TEMPLE_POS[0])
        player_pos[0] = TEMPLE_POS[0] + math.cos(angle_from_temple) * (TEMPLE_RADIUS + 40)
        player_pos[1] = TEMPLE_POS[1] + math.sin(angle_from_temple) * (TEMPLE_RADIUS + 40)




def keyboard_down(key, x, y):
    global keys_down, cheat_mode
    try:
        k = key.decode('utf-8')
    except Exception:
        k = str(key)
    keys_down.add(k)

    if k in ('r', 'R'):
        reset_game()
    if k in ('c', 'C'):
        cheat_mode = not cheat_mode  


def keyboard_up(key, x, y):
    global keys_down
    try:
        k = key.decode('utf-8')
    except Exception:
        k = str(key)
    if k in keys_down:
        keys_down.remove(k)


def specialKeyListener(key, x, y):
    global camera_pos
    if key == GLUT_KEY_LEFT:
        camera_pos[0] -= 10.0
    elif key == GLUT_KEY_RIGHT:
        camera_pos[0] += 10.0
    elif key == GLUT_KEY_UP:
        camera_pos[2] -= 10.0
    elif key == GLUT_KEY_DOWN:
        camera_pos[2] += 10.0


def mouseListener(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN and not is_game_over:
       
        yaw_rad = math.radians(globals()['player_yaw_deg'])
        speed = BULLET_SPEED * (1.8 if stage >= 3 else 1.0)
        vx = math.sin(yaw_rad) * speed
        vy = -math.cos(yaw_rad) * speed
        vz = 0.0

        
        gun_offset_x = 15 * math.cos(yaw_rad - math.pi/2)
        gun_offset_y = 15 * math.sin(yaw_rad - math.pi/2)
        barrel_offset_x = 30 * math.sin(yaw_rad)
        barrel_offset_y = -30 * math.cos(yaw_rad)

        start_x = player_pos[0] + gun_offset_x + barrel_offset_x
        start_y = player_pos[1] + gun_offset_y + barrel_offset_y
        start_z = player_pos[2] + 2

        bullets.append({'pos': [start_x, start_y, start_z], 'vel': [vx, vy, vz], 'radius': BULLET_RADIUS, 'life': BULLET_LIFETIME})


def idle():
    update_game()
    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glViewport(0, 0, WIN_W, WIN_H)
    glLoadIdentity()
    setupCamera()


    glutSwapBuffers()



def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(50, 50)
    glutCreateWindow(b"Temple Defense - Guardian Statue")

    glEnable(GL_DEPTH_TEST)
    glShadeModel(GL_SMOOTH)
    glEnable(GL_COLOR_MATERIAL)

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboard_down)
    glutKeyboardUpFunc(keyboard_up)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    reset_game()
    glutMainLoop()


if __name__ == "__main__":
    main()
