from ursina import *
import math, random

# ---------- helpers ----------
def rgb(r, g, b, a=1):
    return Color(r/255, g/255, b/255, a)

def distance_2d(a, b):
    return math.hypot(a.x - b.x, a.z - b.z)

SUF = ['', 'K', 'M', 'B', 'T', 'QD', 'QI', 'SX', 'SP', 'OC', 'NO', 'DE']
def fmt(n):
    if n < 1000: return str(int(n))
    i = 0
    while n >= 1000 and i < len(SUF) - 1:
        n /= 1000; i += 1
    return f"{n:.2f}{SUF[i]}"

# ---------- app ----------
app = Ursina()
window.title = 'Soul Leveling 3D'
window.color = rgb(10, 15, 25)
camera.fov = 70
camera.clip_plane_far = 500
camera.clip_plane_near = 0.1

# ---------- state ----------
class GameState:
    def __init__(self):
        self.strength = 0
        self.level = 1
        self.xp = 0
        self.orbs = {}
        self.pets = []
        self.eggs = 0
        self.village_mult = 1.0
        self.potion_timer = 0
S = GameState()
weapon_level = 1

def xp_needed():
    return int(60 * (S.level ** 1.55))

def mult():
    pet_bonus = 1 + sum(S.pets)
    potion = 2 if S.potion_timer > 0 else 1
    return S.village_mult * pet_bonus * potion

def gain(base):
    S.strength += base * mult()

def check_level():
    while S.level < 100 and S.xp >= xp_needed():
        S.xp -= xp_needed()
        S.level += 1
        gain(200 * S.level)

# ---------- orbs ----------
ORBS = {
    'nature':      {'name': 'Nature',      'req': 1e3,   'color': rgb(80, 200, 80)},
    'ice':         {'name': 'Ice',         'req': 1e3,   'color': rgb(150, 220, 255)},
    'wind':        {'name': 'Wind',        'req': 3e3,   'color': rgb(200, 240, 240)},
    'fire':        {'name': 'Fire',        'req': 1e4,   'color': rgb(255, 120, 60)},
    'water':       {'name': 'Water',       'req': 1e4,   'color': rgb(60, 140, 255)},
    'magnet':      {'name': 'Magnet',      'req': 1e5,   'color': rgb(160, 160, 160)},
    'electricity': {'name': 'Electricity', 'req': 1e5,   'color': rgb(255, 220, 80)},
    'venom':       {'name': 'Venom',       'req': 1e6,   'color': rgb(140, 200, 60)},
    'dragon':      {'name': 'Dragon',      'req': 5e6,   'color': rgb(230, 60, 60)},
    'void':        {'name': 'Void',        'req': 5e7,   'color': rgb(140, 70, 255)},
    'shadow':      {'name': 'Shadow',      'req': 1e8,   'color': rgb(90, 90, 120)},
    'dark':        {'name': 'Dark',        'req': 1e9,   'color': rgb(20, 20, 40)},
    'light':       {'name': 'Light',       'req': 1e9,   'color': rgb(255, 250, 190)},
    'galaxy':      {'name': 'Galaxy',      'req': 1e11,  'color': rgb(180, 100, 220)},
}

# ---------- world ----------
Sky(color=rgb(20, 30, 60))
ground = Entity(model='plane', scale=(320, 1, 320),
                color=rgb(40, 80, 50), texture='white_cube',
                texture_scale=(30, 30), collider='box')

def make_humanoid(body_color=color.blue, skin_color=rgb(240, 200, 160)):
    h = Entity()
    Entity(parent=h, model='sphere', color=skin_color, scale=0.55, position=(0, 1.65, 0))
    Entity(parent=h, model='cube', color=body_color, scale=(0.65, 0.9, 0.4), position=(0, 1.0, 0))
    Entity(parent=h, model='cube', color=skin_color, scale=(0.22, 0.75, 0.22), position=(-0.45, 1.05, 0), rotation_z=8)
    Entity(parent=h, model='cube', color=skin_color, scale=(0.22, 0.75, 0.22), position=(0.45, 1.05, 0), rotation_z=-8)
    Entity(parent=h, model='cube', color=rgb(50, 50, 60), scale=(0.25, 0.75, 0.25), position=(-0.17, 0.37, 0))
    Entity(parent=h, model='cube', color=rgb(50, 50, 60), scale=(0.25, 0.75, 0.25), position=(0.17, 0.37, 0))
    return h

def make_demon(level=1):
    d = Entity()
    body = Entity(parent=d, model='sphere', color=rgb(180, 30, 30), scale=(1.1, 1.3, 0.9), position=(0, 1.1, 0))
    Entity(parent=d, model='sphere', color=rgb(140, 20, 20), scale=(0.75, 0.75, 0.75), position=(0, 2.1, 0))
    Entity(parent=d, model='sphere', color=color.yellow, scale=0.12, position=(-0.18, 2.15, -0.3))
    Entity(parent=d, model='sphere', color=color.yellow, scale=0.12, position=(0.18, 2.15, -0.3))
    Entity(parent=d, model='cube', color=color.black, scale=(0.1, 0.5, 0.1), position=(-0.25, 2.6, 0), rotation_z=25)
    Entity(parent=d, model='cube', color=color.black, scale=(0.1, 0.5, 0.1), position=(0.25, 2.6, 0), rotation_z=-25)
    Entity(parent=d, model='cube', color=rgb(160, 25, 25), scale=(0.22, 0.9, 0.22), position=(-0.75, 1.15, 0))
    Entity(parent=d, model='cube', color=rgb(160, 25, 25), scale=(0.22, 0.9, 0.22), position=(0.75, 1.15, 0))
    Entity(parent=d, model='cube', color=rgb(100, 15, 15), scale=(0.3, 0.7, 0.3), position=(-0.28, 0.35, 0))
    Entity(parent=d, model='cube', color=rgb(100, 15, 15), scale=(0.3, 0.7, 0.3), position=(0.28, 0.35, 0))
    s = 1 + level * 0.12
    d.scale = (s, s, s)
    d.demon_level = level
    d.hp = 40 + level * 24
    d.max_hp = d.hp
    d.body_ref = body
    return d

def make_boss(level=1):
    b = Entity()
    Entity(parent=b, model='sphere', color=rgb(100, 10, 130), scale=(2.2, 2.6, 1.8), position=(0, 2.2, 0))
    Entity(parent=b, model='sphere', color=rgb(70, 5, 90), scale=(1.4, 1.4, 1.4), position=(0, 4.2, 0))
    Entity(parent=b, model='sphere', color=color.magenta, scale=0.25, position=(-0.3, 4.3, -0.55))
    Entity(parent=b, model='sphere', color=color.magenta, scale=0.25, position=(0.3, 4.3, -0.55))
    Entity(parent=b, model='cube', color=color.black, scale=(0.2, 1.0, 0.2), position=(-0.5, 5.2, 0), rotation_z=25)
    Entity(parent=b, model='cube', color=color.black, scale=(0.2, 1.0, 0.2), position=(0.5, 5.2, 0), rotation_z=-25)
    Entity(parent=b, model='cube', color=rgb(90, 10, 120), scale=(0.5, 1.8, 0.5), position=(-1.5, 2.4, 0))
    Entity(parent=b, model='cube', color=rgb(90, 10, 120), scale=(0.5, 1.8, 0.5), position=(1.5, 2.4, 0))
    Entity(parent=b, model='cube', color=rgb(60, 5, 80), scale=(0.6, 1.3, 0.6), position=(-0.55, 0.65, 0))
    Entity(parent=b, model='cube', color=rgb(60, 5, 80), scale=(0.6, 1.3, 0.6), position=(0.55, 0.65, 0))
    b.hp = 4000 + level * 3000
    b.max_hp = b.hp
    b.demon_level = level * 5
    return b

# villages
VILLAGES = [
    {'pos': Vec3(0, 0, 0),     'r': 30, 'name': 'Ember',  'mult': 2.5,  'color': rgb(255, 140, 80)},
    {'pos': Vec3(90, 0, -30),  'r': 30, 'name': 'Tide',   'mult': 3.5,  'color': rgb(80, 180, 220)},
    {'pos': Vec3(-80, 0, 70),  'r': 30, 'name': 'Galaxy', 'mult': 10.0, 'color': rgb(180, 120, 220)},
]
for v in VILLAGES:
    Entity(model='circle', color=v['color'] * 0.4, rotation_x=90,
           scale=v['r'] * 2, position=v['pos'] + Vec3(0, 0.05, 0))

# points of interest
POIS = [
    (Vec3(30, 0, -30), 'Cave',     rgb(120, 80, 50)),
    (Vec3(-30, 0, -30), 'Arena',   rgb(200, 50, 50)),
    (Vec3(25, 0, 40),  'Trade',    rgb(60, 200, 180)),
    (Vec3(10, 0, 15),  'Craft',    rgb(160, 140, 100)),
]
for pos, name, c in POIS:
    Entity(model='cube', color=c, scale=(2, 3, 2), position=pos + Vec3(0, 1.5, 0))

# monks
MONKS = [Vec3(-6, 0, -8), Vec3(6, 0, -8)]
for mp in MONKS:
    m = make_humanoid(body_color=rgb(230, 170, 60), skin_color=rgb(220, 180, 130))
    m.position = mp

# ---------- player + camera ----------
player = make_humanoid(body_color=rgb(80, 130, 230))
player.position = Vec3(0, 0, 0)
cam_yaw = 0.0
cam_pitch = 20.0
cam_dist = 10.0
mouse.locked = True

# ---------- HUD ----------
hud_text = Text(text='', position=(-0.48, 0.48), origin=(-0.5, 0.5),
                scale=1.2, parent=camera.ui, color=color.white)
hint_text = Text(text='', position=(0, -0.46), origin=(0, 0),
                 scale=1.0, parent=camera.ui, color=rgb(255, 240, 120))
msg_text = Text(text='', position=(0, -0.36), origin=(0, 0),
                scale=1.3, parent=camera.ui, color=rgb(120, 220, 255))

def toast(msg):
    msg_text.text = msg
    invoke(setattr, msg_text, 'text', '', delay=2.5)

# ---------- demons ----------
demons = []
def spawn_demon():
    a = random.uniform(0, math.tau)
    dist = random.uniform(40, 90)
    lvl = max(1, int(dist / 10))
    d = make_demon(lvl)
    d.position = Vec3(math.cos(a) * dist, 0, math.sin(a) * dist)
    demons.append(d)

for _ in range(20):
    spawn_demon()

# ---------- boss ----------
boss = None
boss_timer = 0.0

# ---------- chests ----------
chests = []
def spawn_chest():
    a = random.uniform(0, math.tau)
    dist = random.uniform(30, 100)
    c = Entity(model='cube', color=rgb(255, 210, 40), scale=(1.5, 1.2, 1.5),
               position=(math.cos(a) * dist, 0.6, math.sin(a) * dist))
    chests.append(c)

for _ in range(3):
    spawn_chest()

# ---------- combat ----------
attack_cd = 0.0
def spawn_slash(pos):
    s = Entity(model='circle', color=rgb(120, 200, 255), scale=3,
               rotation_x=90, position=pos + Vec3(0, 0.2, 0))
    s.animate_scale(6, duration=0.18)
    destroy(s, delay=0.25)

def do_attack():
    global attack_cd, boss
    if attack_cd > 0: return
    attack_cd = 0.35
    spawn_slash(player.position)
    damage = 15 + weapon_level * 9 + S.level * 3
    atk_range = 4.0
    for d in demons[:]:
        if distance_2d(player.position, d.position) < atk_range + 1:
            d.hp -= damage
            try: d.body_ref.color = color.white
            except: pass
            invoke(setattr, d, 'scale', d.scale * 1.15, delay=0)
            invoke(setattr, d, 'scale', d.scale / 1.15, delay=0.1)
            if d.hp <= 0:
                kill_demon(d)
    if boss and distance_2d(player.position, boss.position) < atk_range + 3:
        boss.hp -= damage
        if boss.hp <= 0:
            kill_boss()

def kill_demon(d):
    gain(60 + d.demon_level * 35)
    S.xp += 8 + d.demon_level * 5
    check_level()
    if d in demons:
        demons.remove(d)
    destroy(d)
    invoke(spawn_demon, delay=2.5)

def kill_boss():
    global boss
    b = boss
    boss = None
    if b:
        destroy(b)
    gain(2_000_000 + S.level * 1_000_000)
    toast('Boss defeated! Huge strength gained')

# ---------- interaction ----------
near = None
near_label = ''

def find_near():
    global near, near_label
    near = None
    near_label = ''
    for pos, name, _c in POIS:
        if (player.position - pos).length() < 4:
            near = name.lower()
            near_label = name
            return
    for mp in MONKS:
        if (player.position - mp).length() < 4:
            near = 'monk'
            near_label = 'Monk'
            return
    for c in chests[:]:
        if (player.position - c.position).length() < 3:
            near = 'chest'
            near_label = 'Secret Chest'
            return

def do_interact():
    if not near:
        toast('Nothing nearby'); return
    if near == 'cave': roll_cave()
    elif near == 'arena': start_arena()
    elif near == 'trade': sell_first_orb()
    elif near == 'craft': upgrade_weapon()
    elif near == 'monk': monk_task()
    elif near == 'chest': open_chest()

def roll_cave():
    gain(500)
    if random.random() < 0.1:
        S.eggs += 1
        toast('Found an egg!')
    weights = [10, 10, 8, 6, 6, 4, 4, 2, 1, 0.5, 0.3, 0.1, 0.1, 0.001]
    keys = list(ORBS.keys())
    rarity = random.choices(keys, weights=weights, k=1)[0]
    o = ORBS[rarity]
    if S.strength < o['req']:
        toast(f'{o["name"]} Orb dropped — too weak (need {fmt(o["req"])})')
    else:
        S.orbs[rarity] = S.orbs.get(rarity, 0) + 1
        toast(f'Obtained {o["name"]} Orb!')

def sell_first_orb():
    for k, v in list(S.orbs.items()):
        if v > 0:
            S.orbs[k] -= 1
            S.strength += ORBS[k]['req']
            toast(f'Sold {ORBS[k]["name"]} Orb for {fmt(ORBS[k]["req"])}')
            return
    toast('No orbs to sell')

def upgrade_weapon():
    global weapon_level
    cost = 600 * (2.1 ** (weapon_level - 1))
    if S.strength < cost:
        toast(f'Need {fmt(cost)} strength'); return
    S.strength -= cost
    weapon_level += 1
    toast(f'Weapon upgraded to Lv {weapon_level}')

def monk_task():
    gain(800 + S.level * 400)
    if random.random() < 0.2:
        S.eggs += 1
    toast('Monk task complete!')

def open_chest():
    global chests
    gain(3000 * S.level)
    S.potion_timer = 30
    toast('Chest: strength + 30s x2 potion')
    # remove nearest
    best = None
    bd = 999
    for c in chests:
        d = (player.position - c.position).length()
        if d < bd:
            bd = d; best = c
    if best:
        chests.remove(best)
        destroy(best)

def start_arena():
    global boss, boss_timer
    if boss:
        toast('Boss already active!'); return
    boss = make_boss(S.level)
    boss.position = Vec3(-30, 0, -30)
    boss_timer = 600.0
    toast('Boss duel started! (10 minutes)')

def open_egg():
    if S.eggs <= 0:
        toast('No eggs'); return
    S.eggs -= 1
    bonus = 0.05 + random.random() * 0.2
    S.pets.append(bonus)
    toast(f'Pet hatched! +{int(bonus*100)}% strength')

# ---------- input ----------
def input(key):
    if key in ('space', 'left mouse down'):
        do_attack()
    elif key == 'e':
        do_interact()
    elif key == 'q':
        open_egg()
    elif key == 'm':
        mouse.locked = not mouse.locked

# ---------- update loop ----------
hud_timer = 0.0
last_village = None

def update():
    global boss, boss_timer, hud_timer, last_village, attack_cd, cam_yaw, cam_pitch
    global attack_cd, cam_yaw, cam_pitch, boss_timer, hud_timer, last_village

    dt = time.dt

    # camera orbit
    if mouse.locked:
        mv = mouse.velocity
        try:
            cam_yaw += mv[0] * 250
            cam_pitch -= mv[1] * 250
        except Exception:
            pass
        cam_pitch = max(-30, min(70, cam_pitch))

    # movement relative to camera
    yaw_r = math.radians(cam_yaw)
    forward = Vec3(math.sin(yaw_r), 0, math.cos(yaw_r))
    right   = Vec3(math.cos(yaw_r), 0, -math.sin(yaw_r))
    move = Vec3(0, 0, 0)
    if held_keys['w']: move += forward
    if held_keys['s']: move -= forward
    if held_keys['d']: move += right
    if held_keys['a']: move -= right

    if move.length() > 0:
        move = move.normalized()
        speed = 8
        new_pos = player.position + move * speed * dt
        new_pos.x = max(-140, min(140, new_pos.x))
        new_pos.z = max(-140, min(140, new_pos.z))
        player.position = new_pos
        target_rot = math.degrees(math.atan2(move.x, move.z))
        player.rotation_y += (target_rot - player.rotation_y) * min(1, 15 * dt)

    # third-person camera
    yr = math.radians(cam_yaw)
    pr = math.radians(cam_pitch)
    cam_x = player.x - math.sin(yr) * cam_dist * math.cos(pr)
    cam_z = player.z - math.cos(yr) * cam_dist * math.cos(pr)
    cam_y = player.y + 2 + cam_dist * math.sin(pr)
    camera.position = Vec3(cam_x, cam_y, cam_z)
    camera.look_at(player.position + Vec3(0, 1.5, 0))

    if attack_cd > 0:
        attack_cd -= dt

    # village buff
    current_village = None
    for v in VILLAGES:
        if (player.position - v['pos']).length() < v['r']:
            current_village = v
            break
    if current_village != last_village:
        if current_village:
            toast(f'{current_village["name"]} buff: x{current_village["mult"]}')
        else:
            toast('Left village — buff ended')
        last_village = current_village
    S.village_mult = current_village['mult'] if current_village else 1.0

    if S.potion_timer > 0:
        S.potion_timer -= dt

    # demon AI
    for d in demons:
        try:
            dist_p = distance_2d(d.position, player.position)
            if 2 < dist_p < 30:
                dir_v = player.position - d.position
                dir_v.y = 0
                if dir_v.length() > 0:
                    d.position += dir_v.normalized() * 3 * dt
        except Exception:
            pass

    # boss AI
    if boss:
        boss_timer -= dt
        try:
            dist_b = distance_2d(boss.position, player.position)
            if dist_b > 4:
                dir_v = player.position - boss.position
                dir_v.y = 0
                if dir_v.length() > 0:
                    boss.position += dir_v.normalized() * 4 * dt
        except Exception:
            pass
        if boss_timer <= 0:
            destroy(boss)
            boss = None
            toast('Boss left the arena')

    find_near()

    # HUD (throttled)
    hud_timer += dt
    if hud_timer > 0.15:
        hud_timer = 0
        orb_count = sum(S.orbs.values())
        hud_text.text = (
            f'Strength: {fmt(S.strength)}\n'
            f'Level: {S.level}/100   XP: {int(S.xp)}/{xp_needed()}\n'
            f'Orbs: {orb_count}   Eggs: {S.eggs}   Pets: {len(S.pets)}\n'
            f'Weapon Lv {weapon_level}   Buff x{mult():.2f}'
        )
        if near:
            hint_text.text = f'[E] Interact — {near_label}'
        else:
            hint_text.text = 'WASD move • Space/LMB attack • E interact • Q egg • M mouse lock'

toast('Welcome to Soul Leveling 3D')
app.run()

