from ursina import *
import math
import random

# ---------- helpers ----------
def rgb(r, g, b, a=1):
    return Color(r / 255, g / 255, b / 255, a)

def distance_2d(a, b):
    return math.hypot(a.x - b.x, a.z - b.z)

def angle_diff(target, current):
    return ((target - current + 180.0) % 360.0) - 180.0

SUF = ['', 'K', 'M', 'B', 'T', 'QD', 'QI', 'SX', 'SP', 'OC', 'NO', 'DE', 'UD', 'DD']
def fmt(n):
    if n < 1000:
        return str(int(n))
    i = 0
    val = float(n)
    while val >= 1000.0 and i < len(SUF) - 1:
        val /= 1000.0
        i += 1
    if val >= 1000.0:
        return f"{val:.2e}"
    return f"{val:.2f}{SUF[i]}"

# ---------- app & lighting ----------
app = Ursina()
window.title = 'Orb Realm 3D'
window.color = rgb(12, 16, 28)
window.fps_counter.enabled = False
camera.fov = 72
camera.clip_plane_far = 650
camera.clip_plane_near = 0.1

try:
    from ursina.shaders import basic_lighting_shader
    LIT_SHADER = basic_lighting_shader
except Exception:
    LIT_SHADER = None

def lit_entity(**kwargs):
    if LIT_SHADER and 'shader' not in kwargs and not kwargs.get('unlit', False):
        kwargs['shader'] = LIT_SHADER
    kwargs.pop('unlit', None)
    return Entity(**kwargs)

Sky(color=rgb(18, 28, 58))
scene.fog_color = rgb(18, 28, 52)
scene.fog_density = 0.0045

sun = DirectionalLight(shadows=False)
sun.look_at(Vec3(1, -2, 1))
AmbientLight(color=rgb(115, 130, 165))

# ---------- game data ----------
# 14 Orbs ordered by power rank (1 = strongest)
ORBS = [
    {'id': 'galaxy',      'name': 'Galaxy',      'rank': 1,  'req': 1e11,  'mult': 500.0, 'color': rgb(165, 90, 255)},
    {'id': 'dark',        'name': 'Dark',        'rank': 2,  'req': 1e9,   'mult': 150.0, 'color': rgb(35, 20, 65)},
    {'id': 'light',       'name': 'Light',       'rank': 2,  'req': 1e9,   'mult': 150.0, 'color': rgb(255, 250, 180)},
    {'id': 'void',        'name': 'Void',        'rank': 3,  'req': 5e7,   'mult': 75.0,  'color': rgb(95, 55, 220)},
    {'id': 'dragon',      'name': 'Dragon',      'rank': 4,  'req': 5e6,   'mult': 35.0,  'color': rgb(240, 65, 55)},
    {'id': 'shadow',      'name': 'Shadow',      'rank': 5,  'req': 2.5e6, 'mult': 24.0,  'color': rgb(85, 75, 125)},
    {'id': 'venom',       'name': 'Venom',       'rank': 6,  'req': 1e6,   'mult': 16.0,  'color': rgb(135, 230, 65)},
    {'id': 'electricity', 'name': 'Electricity', 'rank': 7,  'req': 1e5,   'mult': 9.0,   'color': rgb(255, 225, 65)},
    {'id': 'magnet',      'name': 'Magnet',      'rank': 8,  'req': 1e5,   'mult': 7.0,   'color': rgb(175, 185, 205)},
    {'id': 'fire',        'name': 'Fire',        'rank': 9,  'req': 1e4,   'mult': 4.5,   'color': rgb(255, 115, 45)},
    {'id': 'water',       'name': 'Water',       'rank': 9,  'req': 1e4,   'mult': 4.5,   'color': rgb(55, 155, 255)},
    {'id': 'wind',        'name': 'Wind',        'rank': 10, 'req': 3e3,   'mult': 3.0,   'color': rgb(170, 255, 220)},
    {'id': 'ice',         'name': 'Ice',         'rank': 11, 'req': 1e3,   'mult': 2.0,   'color': rgb(150, 225, 255)},
    {'id': 'nature',      'name': 'Nature',      'rank': 12, 'req': 1e3,   'mult': 1.8,   'color': rgb(80, 205, 90)},
]
ORB_MAP = {o['id']: o for o in ORBS}

# 10 Tiers of Mines / Caves (Tier 10 exact chances: Galaxy 0.0001%, Dark+Light 1%, Void 25%, rest 73.9999%)
MINES = [
    {'tier': 1,  'name': 'Moss Cavern',     'hp': 80,       'str': 120,      'xp': 25,    'egg': 0.10, 'pool': [('nature', 45), ('ice', 35), ('wind', 20)]},
    {'tier': 2,  'name': 'Frost Tunnel',    'hp': 240,      'str': 450,      'xp': 55,    'egg': 0.12, 'pool': [('nature', 25), ('ice', 35), ('wind', 25), ('water', 15)]},
    {'tier': 3,  'name': 'Gale Hollow',     'hp': 700,      'str': 1500,     'xp': 110,   'egg': 0.14, 'pool': [('wind', 35), ('fire', 25), ('water', 25), ('ice', 15)]},
    {'tier': 4,  'name': 'Ember Vein',      'hp': 2200,     'str': 6000,     'xp': 220,   'egg': 0.16, 'pool': [('fire', 30), ('water', 30), ('magnet', 20), ('electricity', 15), ('wind', 5)]},
    {'tier': 5,  'name': 'Lodestone Pit',   'hp': 8000,     'str': 28000,    'xp': 420,   'egg': 0.18, 'pool': [('magnet', 35), ('electricity', 35), ('fire', 15), ('water', 15)]},
    {'tier': 6,  'name': 'Storm Rift',      'hp': 32000,    'str': 130000,   'xp': 800,   'egg': 0.22, 'pool': [('electricity', 35), ('magnet', 30), ('shadow', 15), ('fire', 10), ('water', 10)]},
    {'tier': 7,  'name': 'Venomous Depths', 'hp': 150000,   'str': 650000,   'xp': 1500,  'egg': 0.26, 'pool': [('venom', 2.5), ('dragon', 1.0), ('shadow', 20), ('electricity', 26.5), ('magnet', 25), ('fire', 12.5), ('water', 12.5)]},
    {'tier': 8,  'name': 'Shadow Abyss',    'hp': 750000,   'str': 3200000,  'xp': 2800,  'egg': 0.30, 'pool': [('dragon', 2.0), ('venom', 4.0), ('shadow', 28), ('electricity', 26), ('magnet', 20), ('fire', 10), ('water', 10)]},
    {'tier': 9,  'name': "Dragon's Maw",    'hp': 4500000,  'str': 20000000, 'xp': 5000,  'egg': 0.35, 'pool': [('dragon', 3.5), ('venom', 6.5), ('shadow', 30), ('electricity', 25), ('magnet', 20), ('wind', 15)]},
    {'tier': 10, 'name': 'Cosmic Sanctum',  'hp': 40000000, 'str': 250000000,'xp': 12000, 'egg': 0.50, 'pool': [
        ('galaxy', 0.0001), ('dark', 0.5), ('light', 0.5), ('void', 25.0),
        ('dragon', 5.0), ('shadow', 8.0), ('venom', 9.0), ('electricity', 10.0),
        ('magnet', 10.0), ('fire', 8.0), ('water', 8.0), ('wind', 6.0),
        ('ice', 5.0), ('nature', 4.9999)
    ]},
]

PET_TYPES = [
    {'name': 'Sprout Fox',     'mult': 0.5,  'color': rgb(110, 230, 120)},
    {'name': 'Mist Wolf',      'mult': 1.2,  'color': rgb(100, 195, 255)},
    {'name': 'Ember Tiger',    'mult': 3.0,  'color': rgb(255, 130, 50)},
    {'name': 'Void Dragonet',  'mult': 10.0, 'color': rgb(155, 80, 255)},
    {'name': 'Galaxy Phoenix', 'mult': 35.0, 'color': rgb(255, 215, 75)},
]

# ---------- state ----------
class GameState:
    def __init__(self):
        self.strength = 0.0
        self.level = 1
        self.xp = 0
        self.orbs = {}
        self.equipped_orb = None
        self.pets = []            # list of dicts: {'name', 'mult', 'color'}
        self.equipped_pets = []   # max 3
        self.eggs = 1
        self.potions = 0
        self.potion_timer = 0.0
        self.village_mult = 1.0
        self.in_safe_zone = True
        self.zone_name = 'Ember Village'
        self.weapon_level = 1
        self.task = {'kills': 0, 'goal': 5, 'reward': 1500}
        self.selected_mine_tier = 1
        self.duel_timer = 600.0   # 10-minute boss countdown
        self.duel_joined = False

S = GameState()

def xp_needed():
    return 1 if S.level >= 100 else int(60 * (S.level ** 1.5))

def total_mult():
    pet_bonus = 1.0 + sum(p['mult'] for p in S.equipped_pets)
    orb_bonus = ORB_MAP[S.equipped_orb]['mult'] if S.equipped_orb else 1.0
    weapon_bonus = 1.0 + (S.weapon_level - 1) * 0.35
    potion_bonus = 2.5 if S.potion_timer > 0 else 1.0
    return S.village_mult * pet_bonus * orb_bonus * weapon_bonus * potion_bonus

def gain_strength(base):
    gained = max(1.0, base * total_mult())
    S.strength += gained
    return gained

def check_level():
    leveled = False
    while S.level < 100 and S.xp >= xp_needed():
        S.xp -= xp_needed()
        S.level += 1
        gain_strength(250 * S.level)
        leveled = True
    if S.level >= 100:
        S.xp = 0
    if leveled:
        toast(f'LEVEL UP! Reached Level {S.level}/100!', rgb(110, 255, 165))

# ---------- world geometry & collisions ----------
obstacles = [] # list of (x, z, radius)
def add_obstacle(x, z, r):
    obstacles.append((x, z, r))

def resolve_obstacles(pos, radius=0.6):
    x, z = pos.x, pos.z
    for ox, oz, orad in obstacles:
        dx, dz = x - ox, z - oz
        dist = math.hypot(dx, dz)
        min_d = radius + orad
        if 0.0001 < dist < min_d:
            push = (min_d - dist) / dist
            x += dx * push
            z += dz * push
        elif dist <= 0.0001:
            x += min_d
    return Vec3(max(-150, min(150, x)), pos.y, max(-150, min(150, z)))

# Ground & glowing grid runes
ground = lit_entity(model='plane', scale=(340, 1, 340), color=rgb(32, 68, 44), texture='white_cube', texture_scale=(40, 40))

# Distant floating sky islands for 3D depth
for i in range(10):
    ang = i * (math.tau / 10)
    dist = random.uniform(170, 240)
    iy = random.uniform(22, 55)
    isl = Entity(position=(math.cos(ang) * dist, iy, math.sin(ang) * dist))
    lit_entity(parent=isl, model='icosphere', color=rgb(55, 48, 78), scale=(18, 8, 18))
    lit_entity(parent=isl, model='icosphere', color=rgb(50, 125, 75), scale=(19, 3, 19), position=(0, 3.5, 0))
    Entity(parent=isl, model='diamond', color=rgb(130, 195, 255), scale=(2.5, 6, 2.5), position=(0, 8, 0))

# ---------- 3D character & monster builders ----------
def make_humanoid(body_color=rgb(70, 130, 240), skin_color=rgb(240, 200, 165), has_sword=True):
    h = Entity()
    lit_entity(parent=h, model='sphere', color=skin_color, scale=0.55, position=(0, 1.72, 0))
    # Hair/bandana accent
    lit_entity(parent=h, model='cube', color=body_color * 0.65, scale=(0.58, 0.16, 0.58), position=(0, 1.92, 0))
    # Torso & belt
    lit_entity(parent=h, model='cube', color=body_color, scale=(0.68, 0.88, 0.42), position=(0, 1.05, 0))
    lit_entity(parent=h, model='cube', color=rgb(235, 190, 75), scale=(0.72, 0.12, 0.45), position=(0, 0.68, 0))

    # Pivoted limbs for smooth walk & swing animations
    l_arm_p = Entity(parent=h, position=(-0.46, 1.38, 0))
    lit_entity(parent=l_arm_p, model='cube', color=skin_color, scale=(0.22, 0.72, 0.22), position=(0, -0.32, 0))

    r_arm_p = Entity(parent=h, position=(0.46, 1.38, 0))
    lit_entity(parent=r_arm_p, model='cube', color=skin_color, scale=(0.22, 0.72, 0.22), position=(0, -0.32, 0))

    sword_p = Entity(parent=r_arm_p, position=(0, -0.62, 0.15), rotation=(45, 0, 0))
    blade = None
    if has_sword:
        lit_entity(parent=sword_p, model='cube', color=rgb(90, 60, 35), scale=(0.1, 0.45, 0.1), position=(0, 0.1, 0))
        lit_entity(parent=sword_p, model='cube', color=rgb(230, 190, 60), scale=(0.35, 0.08, 0.14), position=(0, 0.32, 0))
        blade = Entity(parent=sword_p, model='cube', color=rgb(150, 225, 255), scale=(0.08, 1.35, 0.16), position=(0, 1.02, 0))

    l_leg_p = Entity(parent=h, position=(-0.18, 0.62, 0))
    lit_entity(parent=l_leg_p, model='cube', color=rgb(42, 46, 62), scale=(0.25, 0.66, 0.25), position=(0, -0.31, 0))

    r_leg_p = Entity(parent=h, position=(0.18, 0.62, 0))
    lit_entity(parent=r_leg_p, model='cube', color=rgb(42, 46, 62), scale=(0.25, 0.66, 0.25), position=(0, -0.31, 0))

    h.l_arm = l_arm_p
    h.r_arm = r_arm_p
    h.l_leg = l_leg_p
    h.r_leg = r_leg_p
    h.sword_p = sword_p
    h.blade = blade
    h.walk_phase = 0.0
    return h

def animate_humanoid(h, moving, dt, speed_mult=1.0):
    if moving:
        h.walk_phase += dt * 11.0 * speed_mult
        swing = math.sin(h.walk_phase) * 35.0
        h.l_leg.rotation_x = swing
        h.r_leg.rotation_x = -swing
        h.l_arm.rotation_x = -swing * 0.75
        h.r_arm.rotation_x = swing * 0.5
    else:
        h.l_leg.rotation_x *= max(0, 1 - 12 * dt)
        h.r_leg.rotation_x *= max(0, 1 - 12 * dt)
        h.l_arm.rotation_x *= max(0, 1 - 12 * dt)
        h.r_arm.rotation_x *= max(0, 1 - 12 * dt)

def make_demon(level=1, is_mine_guardian=False, tier=1):
    d = Entity()
    base_col = rgb(190, 35, 45) if not is_mine_guardian else color.hsv((tier * 32) % 360, 0.75, 0.85)
    body = lit_entity(parent=d, model='icosphere' if is_mine_guardian else 'sphere', color=base_col, scale=(1.15, 1.35, 0.95), position=(0, 1.15, 0))
    lit_entity(parent=d, model='sphere', color=base_col * 0.8, scale=0.78, position=(0, 2.15, 0))
    # Glowing eyes & horns
    eye_col = rgb(255, 220, 40) if not is_mine_guardian else rgb(110, 245, 255)
    Entity(parent=d, model='sphere', color=eye_col, scale=0.14, position=(-0.18, 2.2, 0.34))
    Entity(parent=d, model='sphere', color=eye_col, scale=0.14, position=(0.18, 2.2, 0.34))
    lit_entity(parent=d, model='diamond', color=rgb(25, 20, 25), scale=(0.18, 0.65, 0.18), position=(-0.26, 2.65, 0), rotation_z=22)
    lit_entity(parent=d, model='diamond', color=rgb(25, 20, 25), scale=(0.18, 0.65, 0.18), position=(0.26, 2.65, 0), rotation_z=-22)
    # Limbs
    lit_entity(parent=d, model='cube', color=base_col * 0.9, scale=(0.24, 0.9, 0.24), position=(-0.78, 1.15, 0))
    lit_entity(parent=d, model='cube', color=base_col * 0.9, scale=(0.24, 0.9, 0.24), position=(0.78, 1.15, 0))
    lit_entity(parent=d, model='cube', color=base_col * 0.6, scale=(0.3, 0.72, 0.3), position=(-0.28, 0.36, 0))
    lit_entity(parent=d, model='cube', color=base_col * 0.6, scale=(0.3, 0.72, 0.3), position=(0.28, 0.36, 0))

    # 3D Floating HP Bar above head
    hp_bg = Entity(parent=d, model='quad', color=rgb(20, 20, 28), scale=(1.8, 0.2, 1), position=(0, 3.3, 0), billboard=True)
    hp_fill = Entity(parent=hp_bg, model='quad', color=rgb(235, 65, 65), scale=(0.94, 0.65, 1), position=(0, 0, -0.01))

    s = (1.0 + level * 0.08) if not is_mine_guardian else (1.1 + tier * 0.1)
    d.scale = (s, s, s)
    d.demon_level = level
    d.is_mine = is_mine_guardian
    d.mine_tier = tier
    d.hp = (60 + level * 35) if not is_mine_guardian else MINES[tier - 1]['hp']
    d.max_hp = d.hp
    d.body_ref = body
    d.base_color = base_col
    d.flash_timer = 0.0
    d.hp_fill = hp_fill
    return d

def make_boss(level=1):
    b = Entity()
    base_col = rgb(110, 15, 145)
    body = lit_entity(parent=b, model='sphere', color=base_col, scale=(2.3, 2.7, 1.9), position=(0, 2.3, 0))
    lit_entity(parent=b, model='sphere', color=rgb(75, 10, 105), scale=1.45, position=(0, 4.3, 0))
    Entity(parent=b, model='sphere', color=color.magenta, scale=0.28, position=(-0.32, 4.4, 0.6))
    Entity(parent=b, model='sphere', color=color.magenta, scale=0.28, position=(0.32, 4.4, 0.6))
    # Crown horns & wings
    lit_entity(parent=b, model='diamond', color=rgb(20, 15, 25), scale=(0.35, 1.3, 0.35), position=(-0.55, 5.3, 0), rotation_z=25)
    lit_entity(parent=b, model='diamond', color=rgb(20, 15, 25), scale=(0.35, 1.3, 0.35), position=(0.55, 5.3, 0), rotation_z=-25)
    Entity(parent=b, model='diamond', color=rgb(190, 40, 220, 0.7), scale=(3.2, 2.0, 0.2), position=(-1.8, 3.0, -0.8), rotation_z=25)
    Entity(parent=b, model='diamond', color=rgb(190, 40, 220, 0.7), scale=(3.2, 2.0, 0.2), position=(1.8, 3.0, -0.8), rotation_z=-25)

    hp_bg = Entity(parent=b, model='quad', color=rgb(20, 15, 25), scale=(5.0, 0.45, 1), position=(0, 6.4, 0), billboard=True)
    hp_fill = Entity(parent=hp_bg, model='quad', color=rgb(220, 50, 255), scale=(0.96, 0.65, 1), position=(0, 0, -0.01))

    b.hp = 4500 + level * 3500
    b.max_hp = b.hp
    b.demon_level = level * 5
    b.body_ref = body
    b.base_color = base_col
    b.flash_timer = 0.0
    b.hp_fill = hp_fill
    b.shockwave_cd = 5.0
    return b

# ---------- 5 safe-zone villages (2.5x to 10x) ----------
VILLAGES = [
    {'pos': Vec3(0, 0, 0),      'r': 24, 'name': 'Ember Village',      'mult': 2.5,  'color': rgb(255, 145, 70)},
    {'pos': Vec3(85, 0, -35),   'r': 22, 'name': 'Tide Haven',         'mult': 4.0,  'color': rgb(75, 185, 240)},
    {'pos': Vec3(-85, 0, -40),  'r': 22, 'name': 'Iron Peak Village',  'mult': 6.0,  'color': rgb(200, 145, 95)},
    {'pos': Vec3(75, 0, 80),    'r': 22, 'name': 'Spirit Temple',      'mult': 8.0,  'color': rgb(245, 200, 85)},
    {'pos': Vec3(-80, 0, 75),   'r': 24, 'name': 'Celestial Village',  'mult': 10.0, 'color': rgb(185, 110, 255)},
]

def build_pagoda(pos, roof_color):
    lit_entity(model='cube', color=rgb(95, 95, 108), scale=(7.5, 0.5, 7.5), position=pos + Vec3(0, 0.25, 0))
    for px, pz in [(-2.6, -2.6), (2.6, -2.6), (-2.6, 2.6), (2.6, 2.6)]:
        lit_entity(model='cube', color=rgb(110, 62, 36), scale=(0.55, 4.2, 0.55), position=pos + Vec3(px, 2.3, pz))
        add_obstacle(pos.x + px, pos.z + pz, 0.55)
    lit_entity(model='cube', color=roof_color, scale=(8.6, 0.6, 8.6), position=pos + Vec3(0, 4.6, 0))
    lit_entity(model='diamond', color=roof_color * 0.85, scale=(7.2, 2.6, 7.2), position=pos + Vec3(0, 6.0, 0))

for v in VILLAGES:
    # Stone plaza + glowing safe-zone aura ring
    lit_entity(model='circle', color=rgb(72, 76, 92), rotation_x=90, scale=v['r'] * 2, position=v['pos'] + Vec3(0, 0.04, 0))
    Entity(model='circle', color=Color(v['color'].r, v['color'].g, v['color'].b, 0.16), rotation_x=90, scale=v['r'] * 2.04, position=v['pos'] + Vec3(0, 0.08, 0))
    build_pagoda(v['pos'] + Vec3(0, 0, -10), v['color'])
    # Glowing lanterns around perimeter
    for k in range(6):
        ang = k * (math.tau / 6)
        lx = v['pos'].x + math.cos(ang) * (v['r'] - 2)
        lz = v['pos'].z + math.sin(ang) * (v['r'] - 2)
        lit_entity(model='cube', color=rgb(60, 55, 65), scale=(0.4, 3.2, 0.4), position=(lx, 1.6, lz))
        Entity(model='sphere', color=v['color'], scale=0.7, position=(lx, 3.4, lz))
        add_obstacle(lx, lz, 0.5)
    Text(text=f"{v['name']} ({v['mult']}x SAFE)", parent=scene, position=v['pos'] + Vec3(0, 8.5, -10),
         origin=(0, 0), scale=18, color=v['color'], billboard=True)

# ---------- jungle scenery (trees + boulders + fireflies) ----------
fireflies = []
for _ in range(55):
    ang = random.uniform(0, math.tau)
    dist = random.uniform(28, 138)
    tx, tz = math.cos(ang) * dist, math.sin(ang) * dist
    # Keep clear of villages
    if any(math.hypot(tx - v['pos'].x, tz - v['pos'].z) < v['r'] + 4 for v in VILLAGES):
        continue
    h = random.uniform(4.0, 7.0)
    lit_entity(model='cube', color=rgb(85, 55, 34), scale=(0.9, h, 0.9), position=(tx, h * 0.5, tz))
    lit_entity(model='icosphere', color=rgb(35, 115, 52), scale=(4.2, 3.2, 4.2), position=(tx, h + 1.2, tz))
    lit_entity(model='icosphere', color=rgb(45, 145, 62), scale=(3.0, 2.4, 3.0), position=(tx, h + 2.8, tz))
    add_obstacle(tx, tz, 0.85)

for _ in range(28):
    ang = random.uniform(0, math.tau)
    dist = random.uniform(26, 135)
    rx, rz = math.cos(ang) * dist, math.sin(ang) * dist
    if any(math.hypot(rx - v['pos'].x, rz - v['pos'].z) < v['r'] + 3 for v in VILLAGES):
        continue
    rs = random.uniform(1.3, 2.6)
    lit_entity(model='icosphere', color=rgb(85, 90, 105), scale=(rs, rs * 0.7, rs), position=(rx, rs * 0.3, rz))
    add_obstacle(rx, rz, rs * 0.55)

for _ in range(35):
    f = Entity(model='sphere', color=rgb(175, 255, 140), scale=0.18,
               position=(random.uniform(-110, 110), random.uniform(1.0, 4.5), random.uniform(-110, 110)))
    f.base_y = f.y
    f.phase = random.uniform(0, math.tau)
    fireflies.append(f)

# ---------- points of interest (cave portal, arena, trade, craft) ----------
POIS = [
    {'pos': Vec3(32, 0, -24),  'kind': 'cave',  'label': '10-Tier Mine Portal', 'color': rgb(150, 90, 255)},
    {'pos': Vec3(-34, 0, -28), 'kind': 'arena', 'label': '10-Min Duel Arena',   'color': rgb(240, 60, 75)},
    {'pos': Vec3(22, 0, 22),   'kind': 'trade', 'label': 'Trading Place',       'color': rgb(60, 225, 195)},
    {'pos': Vec3(10, 0, 10),   'kind': 'craft', 'label': 'Weapon Craft Table',  'color': rgb(255, 175, 70)},
]

# Stylized 3D structures for POIs
# 1) Mine Crystal Portal
mp = POIS[0]['pos']
lit_entity(model='cube', color=rgb(70, 70, 85), scale=(1.2, 5.5, 1.2), position=mp + Vec3(-2.5, 2.75, 0))
lit_entity(model='cube', color=rgb(70, 70, 85), scale=(1.2, 5.5, 1.2), position=mp + Vec3(2.5, 2.75, 0))
lit_entity(model='cube', color=rgb(70, 70, 85), scale=(6.5, 1.2, 1.4), position=mp + Vec3(0, 5.6, 0))
portal_core = Entity(model='quad', color=rgb(155, 85, 255, 0.85), scale=(3.8, 4.8, 1), position=mp + Vec3(0, 2.6, 0), double_sided=True)
add_obstacle(mp.x - 2.5, mp.z, 0.8)
add_obstacle(mp.x + 2.5, mp.z, 0.8)

# 2) Duel Arena Ring & Pillars
ap = POIS[1]['pos']
lit_entity(model='circle', color=rgb(85, 30, 38), rotation_x=90, scale=28, position=ap + Vec3(0, 0.06, 0))
for k in range(8):
    ang = k * (math.tau / 8)
    px, pz = ap.x + math.cos(ang) * 13.5, ap.z + math.sin(ang) * 13.5
    lit_entity(model='cube', color=rgb(95, 45, 50), scale=(1.2, 5.5, 1.2), position=(px, 2.75, pz))
    Entity(model='diamond', color=rgb(255, 70, 70), scale=(0.9, 1.4, 0.9), position=(px, 6.3, pz))
    add_obstacle(px, pz, 0.9)

# 3) Trading Booth & 4) Craft Anvil
tp = POIS[2]['pos']
lit_entity(model='cube', color=rgb(50, 140, 130), scale=(4.5, 1.4, 2.2), position=tp + Vec3(0, 0.7, 0))
Entity(model='diamond', color=rgb(80, 245, 215), scale=(0.8, 1.4, 0.8), position=tp + Vec3(0, 2.5, 0))
add_obstacle(tp.x, tp.z, 1.5)

cp = POIS[3]['pos']
lit_entity(model='cube', color=rgb(85, 85, 95), scale=(2.6, 1.3, 1.6), position=cp + Vec3(0, 0.65, 0))
Entity(model='cube', color=rgb(255, 135, 40), scale=(1.2, 0.3, 0.9), position=cp + Vec3(0, 1.4, 0))
add_obstacle(cp.x, cp.z, 1.2)

for p in POIS:
    Text(text=p['label'], parent=scene, position=p['pos'] + Vec3(0, 6.8, 0),
         origin=(0, 0), scale=16, color=p['color'], billboard=True)

# Monk NPCs in starter village
MONKS = [Vec3(-7, 0, -5), Vec3(7, 0, -5)]
for mp_pos in MONKS:
    m = make_humanoid(body_color=rgb(235, 165, 55), skin_color=rgb(225, 185, 135), has_sword=False)
    m.position = mp_pos
    Entity(model='diamond', color=rgb(255, 225, 75), scale=(0.45, 0.75, 0.45), position=mp_pos + Vec3(0, 2.75, 0))
    Text(text='Monk (Task)', parent=scene, position=mp_pos + Vec3(0, 3.4, 0), origin=(0, 0), scale=12, color=rgb(255, 230, 110), billboard=True)

# ---------- player, 3D orb halo, pets, and 4-player team ----------
player = make_humanoid(body_color=rgb(65, 135, 245))
player.position = Vec3(0, 0, 2)
player_vel_y = 0.0
on_ground = True
dash_cd = 0.0
attack_cd = 0.0
sword_swing_timer = 0.0

# 3D Orbiting Equipped Orb
orbit_orb = Entity(model='icosphere', color=rgb(120, 200, 255), scale=0.45, visible=False)
orbit_angle = 0.0

# 3D Pet Companion entities (max 3)
pet_entities = []
def rebuild_pet_entities():
    for pe in pet_entities:
        destroy(pe)
    pet_entities.clear()
    for idx, pet_data in enumerate(S.equipped_pets[:3]):
        pe = Entity(model='diamond', color=pet_data['color'], scale=(0.55, 0.75, 0.55), position=player.position + Vec3(-1.5 + idx, 1.5, -1.5))
        Entity(parent=pe, model='sphere', color=color.white, scale=0.22, position=(-0.18, 0.2, 0.35))
        Entity(parent=pe, model='sphere', color=color.white, scale=0.22, position=(0.18, 0.2, 0.35))
        pet_entities.append(pe)

# 4-Player Team AI Companions (max 3 teammates + player = 4)
teammates = []
def add_teammate():
    if len(teammates) >= 3:
        toast('Team is full (4/4 players)!', rgb(255, 150, 80))
        return
    colors = [rgb(75, 205, 130), rgb(225, 105, 180), rgb(245, 180, 65)]
    t = make_humanoid(body_color=colors[len(teammates) % 3])
    t.position = player.position + Vec3(random.uniform(-3, 3), 0, random.uniform(-3, 3))
    t.atk_cd = 0.0
    teammates.append(t)
    toast(f'Teammate joined! Team size: {len(teammates) + 1}/4', rgb(120, 235, 255))

def remove_teammate():
    if not teammates:
        toast('Playing Solo (1/4)', rgb(200, 200, 200))
        return
    t = teammates.pop()
    destroy(t)
    toast(f'Teammate left. Team size: {len(teammates) + 1}/4', rgb(255, 190, 100))

# Camera setup
cam_yaw = 0.0
cam_pitch = 22.0
cam_dist = 11.0
mouse.locked = True

# ---------- HUD (properly corner-anchored) ----------
hud_panel = Entity(parent=camera.ui, model='quad', color=rgb(15, 18, 30, 0.72),
                   scale=(0.48, 0.21), position=window.top_left + Vec2(0.26, -0.12))
hud_text = Text(text='', parent=camera.ui, position=window.top_left + Vec2(0.04, -0.03),
                origin=(-0.5, 0.5), scale=1.05, color=color.white)

duel_panel = Entity(parent=camera.ui, model='quad', color=rgb(28, 16, 24, 0.75),
                    scale=(0.34, 0.11), position=window.top_right + Vec2(-0.19, -0.07))
duel_text = Text(text='', parent=camera.ui, position=window.top_right + Vec2(-0.04, -0.03),
                 origin=(0.5, 0.5), scale=1.0, color=rgb(255, 155, 120))

hint_text = Text(text='', parent=camera.ui, position=window.bottom + Vec2(0, 0.04),
                 origin=(0, -0.5), scale=1.0, color=rgb(255, 240, 125))
msg_text = Text(text='', parent=camera.ui, position=Vec2(0, 0.34),
                origin=(0, 0), scale=1.25, color=rgb(125, 230, 255))

def toast(msg, col=rgb(125, 230, 255)):
    msg_text.color = col
    msg_text.text = msg
    invoke(setattr, msg_text, 'text', '', delay=2.6)

# ---------- floating damage numbers & VFX ----------
def spawn_floating_text(pos, txt, col=rgb(255, 235, 90)):
    ft = Text(text=txt, parent=scene, position=pos + Vec3(random.uniform(-0.4, 0.4), 2.5, 0),
              origin=(0, 0), scale=14, color=col, billboard=True)
    ft.animate_y(ft.y + 2.2, duration=0.65)
    destroy(ft, delay=0.7)

def spawn_slash_vfx(pos, yaw_deg):
    col = ORB_MAP[S.equipped_orb]['color'] if S.equipped_orb else rgb(120, 215, 255)
    arc = Entity(model='circle', color=col, scale=2.2, rotation_x=90, position=pos + Vec3(0, 0.9, 0))
    arc.animate_scale(5.5, duration=0.18)
    arc.animate_color(Color(col.r, col.g, col.b, 0), duration=0.2)
    destroy(arc, delay=0.22)

def spawn_hit_sparks(pos, col):
    for _ in range(5):
        sp = Entity(model='diamond', color=col, scale=0.22, position=pos + Vec3(0, 1.2, 0))
        sp.animate_position(sp.position + Vec3(random.uniform(-2, 2), random.uniform(0.5, 2.2), random.uniform(-2, 2)), duration=0.28)
        sp.animate_scale(0, duration=0.3)
        destroy(sp, delay=0.32)

# ---------- enemies (demons, mine guardians, chests, boss) ----------
demons = []
def spawn_demon():
    a = random.uniform(0, math.tau)
    dist = random.uniform(35, 115)
    px, pz = math.cos(a) * dist, math.sin(a) * dist
    if any(math.hypot(px - v['pos'].x, pz - v['pos'].z) < v['r'] + 5 for v in VILLAGES):
        px, pz = 50, 50
    lvl = max(1, int(dist / 12))
    d = make_demon(lvl)
    d.position = Vec3(px, 0, pz)
    demons.append(d)

for _ in range(18):
    spawn_demon()

chests = []
def spawn_chest():
    a = random.uniform(0, math.tau)
    dist = random.uniform(34, 115)
    c = Entity(position=(math.cos(a) * dist, 0, math.sin(a) * dist))
    lit_entity(parent=c, model='cube', color=rgb(245, 190, 40), scale=(1.5, 1.0, 1.1), position=(0, 0.5, 0))
    lit_entity(parent=c, model='cube', color=rgb(150, 95, 30), scale=(1.6, 0.25, 1.2), position=(0, 1.05, 0))
    Entity(parent=c, model='diamond', color=rgb(255, 240, 120), scale=0.45, position=(0, 1.8, 0))
    chests.append(c)

for _ in range(4):
    spawn_chest()

boss = None

# ---------- combat ----------
def get_attack_damage():
    orb_mult = 1.0 + (ORB_MAP[S.equipped_orb]['mult'] * 0.25 if S.equipped_orb else 0.0)
    str_scale = 1.0 + (math.log10(max(1.0, S.strength) + 1.0) * 1.4)
    return (18 + S.weapon_level * 14 + S.level * 4) * orb_mult * str_scale

def update_hp_bar(enemy):
    ratio = max(0.0, enemy.hp / max(1.0, enemy.max_hp))
    enemy.hp_fill.scale_x = 0.95 * ratio
    enemy.hp_fill.x = -0.475 * (1.0 - ratio)

def kill_enemy(d):
    if d.is_mine:
        m = MINES[d.mine_tier - 1]
        gained = gain_strength(m['str'])
        S.xp += m['xp']
        if random.random() <= m['egg']:
            S.eggs += 1
            toast('Abyssal Cave Egg dropped!', rgb(255, 220, 90))
        keys = [k for k, _w in m['pool']]
        weights = [w for _k, w in m['pool']]
        orb_id = random.choices(keys, weights=weights, k=1)[0]
        o = ORB_MAP[orb_id]
        if S.strength >= o['req']:
            S.orbs[orb_id] = S.orbs.get(orb_id, 0) + 1
            toast(f"Tier {d.mine_tier} Clear! +{fmt(gained)} Str | ORB: {o['name']}!", o['color'])
        else:
            toast(f"{o['name']} Orb dropped (needs {fmt(o['req'])} Str)", rgb(255, 165, 85))
    else:
        gained = gain_strength(70 + d.demon_level * 40)
        S.xp += 12 + d.demon_level * 7
        if S.task['kills'] < S.task['goal']:
            S.task['kills'] += 1
            if S.task['kills'] == S.task['goal']:
                toast('Monk Task Complete! Return to a Monk!', rgb(100, 255, 150))
        toast(f'+{fmt(gained)} Strength | +{12 + d.demon_level * 7} XP', rgb(140, 235, 255))

    check_level()
    spawn_hit_sparks(d.position, d.base_color)
    if d in demons:
        demons.remove(d)
    was_mine = d.is_mine
    destroy(d)
    if not was_mine:
        invoke(spawn_demon, delay=3.0)

def kill_boss():
    global boss
    if not boss:
        return
    b_pos = boss.position
    destroy(boss)
    boss = None
    S.duel_joined = False
    spawn_hit_sparks(b_pos, color.magenta)
    gained = gain_strength(3_000_000 + S.level * 1_000_000)
    S.xp += 15000
    check_level()
    toast(f'BOSS DEFEATED! +{fmt(gained)} Huge Strength!', rgb(255, 215, 75))

def apply_damage_to(enemy, dmg):
    enemy.hp -= dmg
    enemy.body_ref.color = color.white
    enemy.flash_timer = 0.12
    update_hp_bar(enemy)
    spawn_floating_text(enemy.position, f'-{fmt(dmg)}')
    spawn_hit_sparks(enemy.position, enemy.base_color)

def do_attack():
    global attack_cd, sword_swing_timer
    if attack_cd > 0 or menu_open:
        return
    if S.in_safe_zone:
        toast('Cannot attack inside a Safe Zone!', rgb(255, 175, 100))
        return
    attack_cd = 0.32
    sword_swing_timer = 0.2
    spawn_slash_vfx(player.position, player.rotation_y)

    dmg = get_attack_damage()
    for d in demons[:]:
        if distance_2d(player.position, d.position) <= 5.2:
            apply_damage_to(d, dmg)
            if d.hp <= 0:
                kill_enemy(d)
    if boss and distance_2d(player.position, boss.position) <= 7.0:
        apply_damage_to(boss, dmg)
        if boss.hp <= 0:
            kill_boss()

# ---------- interactive UI menu (Tab / E) ----------
menu_open = False
menu_root = Entity(parent=camera.ui, enabled=False)
Entity(parent=menu_root, model='quad', color=rgb(14, 16, 26, 0.92), scale=(0.95, 0.78))
menu_title = Text(parent=menu_root, text='ORB REALM MENU', position=(0, 0.34), origin=(0, 0), scale=1.6, color=rgb(140, 210, 255))
menu_body = Text(parent=menu_root, text='', position=(-0.43, 0.25), origin=(-0.5, 0.5), scale=0.92, color=color.white)
menu_buttons = []

def clear_menu_buttons():
    for b in menu_buttons:
        destroy(b)
    menu_buttons.clear()

def close_menu():
    global menu_open
    menu_open = False
    menu_root.enabled = False
    clear_menu_buttons()
    mouse.locked = True

def open_menu(mode='main'):
    global menu_open
    menu_open = True
    menu_root.enabled = True
    mouse.locked = False
    clear_menu_buttons()

    def add_btn(txt, x, y, w, h, col, fn):
        b = Button(parent=menu_root, text=txt, position=(x, y), scale=(w, h), color=col, text_color=color.white)
        b.text_entity.scale *= 0.85
        b.on_click = fn
        menu_buttons.append(b)

    add_btn('Close [Tab]', 0.38, 0.34, 0.14, 0.055, rgb(180, 55, 55), close_menu)

    if mode == 'cave':
        menu_title.text = '10-TIER MINE CAVES (Select Tier)'
        menu_body.text = 'Fight Cave Guardians for Orbs, Eggs & Strength!\nTier 10: Galaxy 0.0001% | Dark+Light 1% | Void 25%'
        for i, m in enumerate(MINES):
            col = i % 2
            row = i // 2
            def spawn_tier(t=m['tier']):
                close_menu()
                g = make_demon(level=t * 5, is_mine_guardian=True, tier=t)
                g.position = Vec3(32, 0, -14)
                demons.append(g)
                player.position = Vec3(32, 0, -20)
                toast(f"Spawned Tier {t} Guardian: {MINES[t-1]['name']}!", rgb(180, 120, 255))
            add_btn(f"T{m['tier']}: {m['name']} (HP {fmt(m['hp'])})", -0.22 + col * 0.44, 0.12 - row * 0.095, 0.41, 0.075, rgb(70, 55, 135), spawn_tier)
    elif mode == 'trade':
        menu_title.text = 'GRAND TRADING PLACE'
        menu_body.text = 'Trade your Orbs for Strength or Weapon Power!'
        y = 0.14
        shown = 0
        for o in ORBS:
            cnt = S.orbs.get(o['id'], 0)
            if cnt > 0 and shown < 6:
                def sell(oid=o['id'], val=o['req']):
                    S.orbs[oid] -= 1
                    if S.equipped_orb == oid and S.orbs[oid] <= 0:
                        S.equipped_orb = None
                        orbit_orb.visible = False
                    S.strength += val
                    toast(f"Traded {ORB_MAP[oid]['name']} Orb for {fmt(val)} Str!", rgb(90, 240, 180))
                    open_menu('trade')
                add_btn(f"Trade {o['name']} (x{cnt}) -> +{fmt(o['req'])} Str", 0, y - shown * 0.085, 0.62, 0.07, rgb(45, 145, 130), sell)
                shown += 1
        if shown == 0:
            menu_body.text += '\n\nYou have no Orbs to trade yet. Clear Mine Caves first!'
    else:
        menu_title.text = 'ORB REALM — INVENTORY & UPGRADES'
        menu_body.text = (
            f"Strength: {fmt(S.strength)}   |   Weapon Lv.{S.weapon_level}   |   Eggs: {S.eggs}   |   Potions: {S.potions}\n"
            f"Equipped Orb: {ORB_MAP[S.equipped_orb]['name'] if S.equipped_orb else 'None'}   |   "
            f"Team: {len(teammates)+1}/4   |   Equipped Pets: {len(S.equipped_pets)}/3"
        )
        # Orbs grid (14 orbs)
        for idx, o in enumerate(ORBS):
            cnt = S.orbs.get(o['id'], 0)
            col_i = idx % 2
            row_i = idx // 2
            eq = (S.equipped_orb == o['id'])
            lbl = f"#{o['rank']} {o['name']} (x{cnt}) {'[EQ]' if eq else ''}"
            bcol = rgb(60, 165, 90) if eq else (rgb(70, 95, 175) if cnt > 0 else rgb(50, 52, 65))
            def equip_orb(oid=o['id']):
                if S.orbs.get(oid, 0) <= 0:
                    toast(f"Find {ORB_MAP[oid]['name']} in Mines first!", rgb(255, 140, 90))
                elif S.strength < ORB_MAP[oid]['req']:
                    toast(f"Need {fmt(ORB_MAP[oid]['req'])} Strength!", rgb(255, 110, 110))
                else:
                    S.equipped_orb = oid
                    orbit_orb.color = ORB_MAP[oid]['color']
                    orbit_orb.visible = True
                    toast(f"Equipped {ORB_MAP[oid]['name']} Orb ({ORB_MAP[oid]['mult']}x)!", ORB_MAP[oid]['color'])
                    open_menu('main')
            add_btn(lbl, -0.23 + col_i * 0.46, 0.14 - row_i * 0.068, 0.43, 0.056, bcol, equip_orb)

        # Bottom action buttons
        add_btn('Hatch Egg [Q]', -0.31, -0.32, 0.24, 0.065, rgb(200, 140, 45), lambda: (open_egg(), open_menu('main')))
        add_btn('Drink Potion', 0.0, -0.32, 0.24, 0.065, rgb(155, 75, 210), lambda: (drink_potion(), open_menu('main')))
        add_btn('Upgrade Weapon', 0.31, -0.32, 0.24, 0.065, rgb(65, 145, 215), lambda: (upgrade_weapon(), open_menu('main')))

# ---------- interactions ----------
near = None
near_label = ''

def find_near():
    global near, near_label
    near = None
    near_label = ''
    for p in POIS:
        if distance_2d(player.position, p['pos']) < 5.0:
            near, near_label = p['kind'], p['label']
            return
    for mp_pos in MONKS:
        if distance_2d(player.position, mp_pos) < 4.5:
            near, near_label = 'monk', 'Monk Task'
            return
    for c in chests:
        if distance_2d(player.position, c.position) < 3.8:
            near, near_label = 'chest', 'Secret Chest'
            return

def upgrade_weapon():
    cost = 600 * (2.0 ** (S.weapon_level - 1))
    if S.strength < cost:
        toast(f'Need {fmt(cost)} Strength to upgrade weapon!', rgb(255, 120, 90))
        return
    S.strength -= cost
    S.weapon_level += 1
    if player.blade:
        player.blade.scale_y = min(2.6, 1.35 + S.weapon_level * 0.08)
        player.blade.color = color.hsv((S.weapon_level * 35) % 360, 0.75, 1.0)
    toast(f'Weapon Upgraded to Lv.{S.weapon_level}!', rgb(120, 255, 165))

def monk_task():
    if S.task['kills'] >= S.task['goal']:
        gained = gain_strength(S.task['reward'])
        S.eggs += 1
        S.task['kills'] = 0
        S.task['goal'] = min(25, S.task['goal'] + 3)
        S.task['reward'] *= 3
        toast(f'Monk Reward: +{fmt(gained)} Str & +1 Egg!', rgb(120, 255, 170))
    else:
        toast(f"Monk Task: Defeat Demons ({S.task['kills']}/{S.task['goal']})", rgb(255, 225, 120))

def open_chest():
    gained = gain_strength(3000 * S.level)
    S.potions += 1
    S.potion_timer = 45.0
    toast(f'Secret Chest: +{fmt(gained)} Str & +1 Potion (45s 2.5x active)!', rgb(255, 215, 75))
    best = min(chests, key=lambda c: distance_2d(player.position, c.position), default=None)
    if best:
        chests.remove(best)
        destroy(best)
        invoke(spawn_chest, delay=20.0)

def open_egg():
    if S.eggs <= 0:
        toast('No eggs! Complete Monk Tasks or Caves.', rgb(255, 130, 90))
        return
    S.eggs -= 1
    pet_def = random.choices(PET_TYPES, weights=[50, 30, 14, 5, 1], k=1)[0]
    S.pets.append(pet_def)
    if len(S.equipped_pets) < 3:
        S.equipped_pets.append(pet_def)
    else:
        # Auto-replace weakest if better
        weakest = min(S.equipped_pets, key=lambda p: p['mult'])
        if pet_def['mult'] > weakest['mult']:
            S.equipped_pets.remove(weakest)
            S.equipped_pets.append(pet_def)
    rebuild_pet_entities()
    toast(f"Hatched {pet_def['name']} (+{pet_def['mult']}x Str)!", pet_def['color'])

def drink_potion():
    if S.potions <= 0:
        toast('No potions! Open Secret Chests in the Jungle.', rgb(255, 140, 90))
        return
    S.potions -= 1
    S.potion_timer = 60.0
    toast('Potion Active: 2.5x Strength for 60s!', rgb(200, 120, 255))

def spawn_duel_boss():
    global boss
    if boss:
        toast('Duel Boss is already active!', rgb(255, 130, 90))
        return
    boss = make_boss(S.level)
    boss.position = POIS[1]['pos'] + Vec3(0, 0, 2)
    toast('ARCH-DEMON SOVEREIGN HAS ENTERED THE DUEL ARENA!', rgb(255, 80, 220))

def do_interact():
    if not near:
        toast('Walk up to a Village Monk, Craft Table, Cave Portal, Trade Booth, Arena, or Chest.')
        return
    if near == 'cave':
        open_menu('cave')
    elif near == 'trade':
        open_menu('trade')
    elif near == 'craft':
        upgrade_weapon()
    elif near == 'monk':
        monk_task()
    elif near == 'chest':
        open_chest()
    elif near == 'arena':
        spawn_duel_boss()

# ---------- input ----------
def input(key):
    global cam_dist, player_vel_y, on_ground, dash_cd
    if key == 'tab':
        close_menu() if menu_open else open_menu('main')
        return
    if menu_open:
        return

    if key in ('left mouse down', 'f'):
        do_attack()
    elif key == 'space' and on_ground:
        player_vel_y = 9.5
        on_ground = False
    elif key == 'left shift' and dash_cd <= 0:
        dash_cd = 1.2
        yaw_r = math.radians(cam_yaw)
        dash_dir = Vec3(math.sin(yaw_r), 0, math.cos(yaw_r))
        for k in range(4):
            ghost = Entity(model='sphere', color=rgb(100, 210, 255, 0.6), scale=0.8, position=player.position + Vec3(0, 1, 0) + dash_dir * (k * 1.3))
            ghost.animate_scale(0, duration=0.28)
            destroy(ghost, delay=0.3)
        player.position = resolve_obstacles(player.position + dash_dir * 6.5)
    elif key == 'e':
        do_interact()
    elif key == 'q':
        open_egg()
    elif key == 't':
        add_teammate()
    elif key == 'r':
        remove_teammate()
    elif key == 'j':
        S.duel_joined = not S.duel_joined
        toast('Joined 10-Min Boss Duel!' if S.duel_joined else 'Left Boss Duel.', rgb(255, 150, 90))
    elif key == 'm':
        mouse.locked = not mouse.locked
    elif key == 'scroll up':
        cam_dist = max(5.0, cam_dist - 1.2)
    elif key == 'scroll down':
        cam_dist = min(22.0, cam_dist + 1.2)

# ---------- update loop ----------
hud_timer = 0.0
last_village = None

def update():
    global boss, hud_timer, last_village, attack_cd, dash_cd, sword_swing_timer
    global cam_yaw, cam_pitch, player_vel_y, on_ground, orbit_angle

    dt = min(time.dt, 0.05)

    # Smooth camera orbit (locked mouse OR holding right-mouse button)
    if not menu_open and (mouse.locked or held_keys['right mouse']):
        mv = mouse.velocity
        cam_yaw += mv[0] * 180.0
        cam_pitch -= mv[1] * 180.0
        cam_pitch = max(8.0, min(65.0, cam_pitch))

    # Camera-relative WASD movement
    move = Vec3(0, 0, 0)
    if not menu_open:
        yaw_r = math.radians(cam_yaw)
        forward = Vec3(math.sin(yaw_r), 0, math.cos(yaw_r))
        right = Vec3(math.cos(yaw_r), 0, -math.sin(yaw_r))
        if held_keys['w']: move += forward
        if held_keys['s']: move -= forward
        if held_keys['d']: move += right
        if held_keys['a']: move -= right

    moving = move.length() > 0.01
    if moving:
        move = move.normalized()
        speed = 11.5
        next_pos = resolve_obstacles(player.position + move * speed * dt)
        player.position = next_pos
        target_rot = math.degrees(math.atan2(move.x, move.z))
        player.rotation_y += angle_diff(target_rot, player.rotation_y) * min(1.0, 14.0 * dt)

    animate_humanoid(player, moving, dt)

    # Gravity & jump
    if not on_ground or player.y > 0:
        player_vel_y -= 24.0 * dt
        player.y += player_vel_y * dt
        if player.y <= 0:
            player.y = 0
            player_vel_y = 0
            on_ground = True

    # Sword swing animation
    if sword_swing_timer > 0:
        sword_swing_timer -= dt
        player.r_arm.rotation_x = -85.0 * math.sin((sword_swing_timer / 0.2) * math.pi)
    elif not moving:
        player.r_arm.rotation_x *= max(0, 1 - 12 * dt)

    # Cooldowns & timers
    if attack_cd > 0: attack_cd -= dt
    if dash_cd > 0: dash_cd -= dt
    if S.potion_timer > 0: S.potion_timer = max(0.0, S.potion_timer - dt)

    # Smooth 3rd-person camera with floor clamp
    yr = math.radians(cam_yaw)
    pr = math.radians(cam_pitch)
    desired_cam = Vec3(
        player.x - math.sin(yr) * cam_dist * math.cos(pr),
        max(1.0, player.y + 1.8 + cam_dist * math.sin(pr)),
        player.z - math.cos(yr) * cam_dist * math.cos(pr)
    )
    camera.position = lerp(camera.position, desired_cam, min(1.0, 16.0 * dt))
    camera.look_at(player.position + Vec3(0, 1.5, 0))

    # Orbiting Equipped Orb + Floating Pets
    if orbit_orb.visible:
        orbit_angle += dt * 2.5
        orbit_orb.position = player.position + Vec3(math.cos(orbit_angle) * 1.4, 1.5 + math.sin(orbit_angle * 2) * 0.25, math.sin(orbit_angle) * 1.4)
        orbit_orb.rotation_y += 90 * dt

    for idx, pe in enumerate(pet_entities):
        target_p = player.position + Vec3(-1.3 + idx * 1.3, 1.6 + math.sin(time.time() * 4 + idx) * 0.25, -1.6)
        pe.position = lerp(pe.position, target_p, min(1.0, 6.0 * dt))
        pe.rotation_y += 80 * dt

    # 4-Player Team AI Follow & Combat
    for idx, tm in enumerate(teammates):
        offset = Vec3(math.cos(idx * 2.1) * 2.8, 0, math.sin(idx * 2.1) * 2.8)
        target_pos = player.position + offset
        delta = target_pos - tm.position
        delta.y = 0
        tm_moving = delta.length() > 1.2
        if tm_moving:
            tm.position += delta.normalized() * 9.5 * dt
            t_rot = math.degrees(math.atan2(delta.x, delta.z))
            tm.rotation_y += angle_diff(t_rot, tm.rotation_y) * min(1.0, 12.0 * dt)
        animate_humanoid(tm, tm_moving, dt)
        if tm.atk_cd > 0:
            tm.atk_cd -= dt
        elif not S.in_safe_zone:
            for d in demons[:]:
                if distance_2d(tm.position, d.position) < 6.0:
                    tm.atk_cd = 0.8
                    apply_damage_to(d, get_attack_damage() * 0.5)
                    if d.hp <= 0:
                        kill_enemy(d)
                    break

    # Village Safe Zone & Buff check
    curr_v = next((v for v in VILLAGES if distance_2d(player.position, v['pos']) < v['r']), None)
    if curr_v != last_village:
        if curr_v:
            toast(f"{curr_v['name']} [SAFE ZONE | {curr_v['mult']}x Strength]", curr_v['color'])
        else:
            toast('Entered Wild Demon Jungle [COMBAT ZONE]', rgb(255, 130, 95))
        last_village = curr_v
    S.in_safe_zone = curr_v is not None
    S.village_mult = curr_v['mult'] if curr_v else 1.0
    S.zone_name = curr_v['name'] if curr_v else 'Wild Jungle'

    # Portal spin + Firefly float
    portal_core.color = color.hsv((time.time() * 45) % 360, 0.7, 0.95, 0.82)
    for f in fireflies:
        f.y = f.base_y + math.sin(time.time() * 2.5 + f.phase) * 0.45

    # Demon & Boss AI + hit flash restore
    for d in demons[:]:
        if d.flash_timer > 0:
            d.flash_timer -= dt
            if d.flash_timer <= 0:
                d.body_ref.color = d.base_color
        dist_p = distance_2d(d.position, player.position)
        if 2.2 < dist_p < 28.0 and not S.in_safe_zone:
            dir_v = (player.position - d.position)
            dir_v.y = 0
            if dir_v.length() > 0:
                d.position += dir_v.normalized() * 3.4 * dt
                d.rotation_y = math.degrees(math.atan2(dir_v.x, dir_v.z))

    # 10-Minute Duel Arena Boss Countdown
    S.duel_timer -= dt
    if S.duel_timer <= 0:
        S.duel_timer = 600.0
        if S.duel_joined:
            spawn_duel_boss()
            player.position = POIS[1]['pos'] + Vec3(0, 0, -9)
        else:
            toast('10-Min Boss Duel passed (you chose not to join).', rgb(200, 200, 200))

    if boss:
        if boss.flash_timer > 0:
            boss.flash_timer -= dt
            if boss.flash_timer <= 0:
                boss.body_ref.color = boss.base_color
        dist_b = distance_2d(boss.position, player.position)
        if dist_b > 4.0 and not S.in_safe_zone:
            dir_b = (player.position - boss.position)
            dir_b.y = 0
            if dir_b.length() > 0:
                boss.position += dir_b.normalized() * 4.5 * dt
                boss.rotation_y = math.degrees(math.atan2(dir_b.x, dir_b.z))
        boss.shockwave_cd -= dt
        if boss.shockwave_cd <= 0:
            boss.shockwave_cd = 5.0
            ring = Entity(model='circle', color=rgb(255, 60, 220, 0.65), rotation_x=90, scale=2, position=boss.position + Vec3(0, 0.25, 0))
            ring.animate_scale(14, duration=0.6)
            ring.animate_color(Color(1, 0.2, 0.9, 0), duration=0.6)
            destroy(ring, delay=0.65)

    find_near()

    # Throttled HUD update
    hud_timer += dt
    if hud_timer >= 0.12:
        hud_timer = 0.0
        orb_total = sum(S.orbs.values())
        pot_str = f" | Potion {int(S.potion_timer)}s" if S.potion_timer > 0 else ""
        hud_text.text = (
            f"ORB REALM | Lv.{S.level}/100 (XP {int(S.xp)}/{xp_needed()})\n"
            f"Strength: {fmt(S.strength)}  (Total {total_mult():.1f}x{pot_str})\n"
            f"Zone: {S.zone_name} ({'SAFE' if S.in_safe_zone else 'COMBAT'}) | Team: {len(teammates)+1}/4\n"
            f"Weapon Lv.{S.weapon_level} | Orbs: {orb_total} | Eggs: {S.eggs} | Pets: {len(S.pets)}"
        )
        mins, secs = divmod(int(max(0, S.duel_timer)), 60)
        duel_text.text = (
            f"10-Min Duel Boss: {mins:02d}:{secs:02d}\n"
            f"Status: {'JOINED' if S.duel_joined else 'Not Joined'} [J]"
        )
        if near:
            hint_text.text = f"[E] Interact — {near_label}"
        else:
            hint_text.text = "WASD Move • Space Jump • Shift Dash • LMB/F Attack • Tab Menu • T/R Team • J Duel • M Mouse"

toast('Welcome to Orb Realm 3D! Press Tab for Menu.', rgb(130, 230, 255))
app.run(info=False)

