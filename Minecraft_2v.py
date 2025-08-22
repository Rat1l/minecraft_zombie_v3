from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
from perlin_noise import PerlinNoise
from random import choice
import random

app = Ursina()
player = FirstPersonController(collider='box')
player.health = 100
player.cooldown = 0
player.start_cooldown = 10
player.enable = True
dragging = False

# Текстури
grass_texture = load_texture("Grass_Block.png")
stone_texture = load_texture("Stone_Block.png")
brick_texture = load_texture("Brick_Block.png")
dirt_texture = load_texture("Dirt_Block.png")
wood_texture = load_texture("Wood_Block.png")
bedrock_texture = load_texture("bedrock.png")
music_texture = load_texture("music3.png")
sky_texture = load_texture("Skybox.png")
arm_texture = load_texture("Arm_Texture.png")
zombie_texture = load_texture('zombie.png')

# Звуки
punch_sound = Audio("Punch_Sound.wav", loop=False, autoplay=False)
block_sound = Audio("sweden-m.mp3", loop=False, autoplay=False, volume=2)

window.exit_button.visible = True
block_pick = 1

noise = PerlinNoise(octaves=1, seed=random.randint(0, 10000))
blocks_dict = {}
generated_chunks = set()
GENERATE_RADIUS = 1
chunks_to_generate = []
inventory_slots = []
CHUNK_SIZE = 5
selected_texture = None
slot_size = 0.08
slot_spacing = 0.1
inventory_open = False


def update():
    global dragging
    if dragging:
        for item in inventory_items:
            if item.hovered:
                drag_item(item, rectangle)


rectangle = Entity(model='quad', color=color.white, texture='inv_minecraft.png',
                   scale=(1, 0.5), visible=False, parent=camera.ui)

for i in range(9):
    slot_x = rectangle.x - rectangle.scale_x/2 + 0.085 + i*slot_spacing
    slot_y = rectangle.y - rectangle.scale_y/2 + 0.075
    inventory_slots.append(Vec2(slot_x, slot_y))

grass_2d = Entity(
    parent=camera.ui,
    model='quad',
    texture='2d_minicraft_grass_block.png',
    scale=(0.08, 0.08),
    position=inventory_slots[0],
    visible=False,
    collider='box'
)
stone_2d = Entity(
    parent=camera.ui,
    model='quad',
    texture='Stone_2d.png',
    scale=(0.08, 0.08),
    position=inventory_slots[1],
    visible=False,
    collider='box'
)

brick_2d = Entity(
    parent=camera.ui,
    model='quad',
    texture='Brick_2d.png',
    scale=(0.08, 0.08),
    position=inventory_slots[2],
    visible=False,
    collider='box'
)

dirt_2d = Entity(
    parent=camera.ui,
    model='quad',
    texture='Dirt_2d.png',
    scale=(0.08, 0.08),
    position=inventory_slots[3],
    visible=False,
    collider='box'
)

wood_2d = Entity(
    parent=camera.ui,
    model='quad',
    texture='Wood_2d.png',
    scale=(0.08, 0.08),
    position=inventory_slots[4],
    visible=False,
    collider='box'
)

bedrock_2d = Entity(
    parent=camera.ui,
    model='quad',
    texture='Bedrock_2d.png',
    scale=(0.08, 0.08),
    position=inventory_slots[5],
    visible=False,
    collider='box'
)

music_2d = Entity(
    parent=camera.ui,
    model='quad',
    texture='Music_2d.png',
    scale=(0.08, 0.08),
    position=inventory_slots[6],
    visible=False,
    collider='box'
)
inventory_items = [grass_2d, stone_2d, dirt_2d, brick_2d, bedrock_2d, music_2d, wood_2d]
def drag_item(entity, rect):
    local_x = mouse.x - rect.x
    local_y = mouse.y - rect.y
    half_w = rect.scale_x / 2
    half_h = rect.scale_y / 2
    clamped_x = clamp(local_x, -half_w + entity.scale_x/2, half_w - entity.scale_x/2)
    clamped_y = clamp(local_y, -half_h + entity.scale_y/2, half_h - entity.scale_y/2)
    entity.position = Vec2(rect.x + clamped_x, rect.y + clamped_y)


def get_block_from_slot(slot_index):
    slot_mapping = [grass_2d, stone_2d, brick_2d, dirt_2d, wood_2d, bedrock_2d, music_2d]
    if same_pos(slot_mapping[slot_index].position, inventory_slots[slot_index]):
        textures = [grass_texture, stone_texture, brick_texture, dirt_texture, wood_texture, bedrock_texture, music_texture]
        return textures[slot_index]
    return None

def same_pos(p1, p2, eps=0.01):
    return abs(p1.x - p2.x) < eps and abs(p1.y - p2.y) < eps

def find_slot(entity):
    for i, slot in enumerate(inventory_slots):
        if distance_2d(entity.position, slot) < 0.05:
            return i
    return None


class Mob(Entity):
    def __init__(self, position=(0, 1, 0)):
        super().__init__(
            parent=scene,
            model='model.gltf',
            texture=zombie_texture,
            color=color.white,
            scale=1,
            position=position,
            collider='box'
        )
        self.speed = 1
        self.direction = Vec3(0, 0, 0)
        self.change_dir_time = 0
        self.health = 3

    def update(self):
        global player
        if player.cooldown > 0:
            player.cooldown -= time.dt
        if player.start_cooldown >= 0:
            player.start_cooldown -= time.dt
        if distance(self, player) <= 5:
            direction_to_player = (player.position - self.position).normalized()
            self.position += Vec3(direction_to_player.x, 0, direction_to_player.z) * self.speed * time.dt
        else:
            self.change_dir_time -= time.dt
            if self.change_dir_time <= 0:
                self.direction = choice([
                    Vec3(1, 0, 0),
                    Vec3(-1, 0, 0),
                    Vec3(0, 0, 1),
                    Vec3(0, 0, -1),
                    Vec3(0, 0, 0)
                ])
                self.change_dir_time = 2
            self.position += self.direction * self.speed * time.dt

        if self.intersects(player).hit:
            self.damage_player()

    def damage_player(self):
        global player
        if player.cooldown <= 0:
            player.health -= 10
            print("Залишилось HP:", player.health)
            player.cooldown = 1


def get_surface_positions():
    positions = []
    for pos, block in blocks_dict.items():
        above = (pos[0], pos[1] + 1, pos[2])
        if block.texture == grass_texture and above not in blocks_dict:
            positions.append((pos[0], pos[1] + 1, pos[2]))
    return positions


def get_chunks_around(player_chunk, radius):
    current_x, current_z = player_chunk
    chunks = []
    for x in range(current_x - radius, current_x + radius + 1):
        for z in range(current_z - radius, current_z + radius + 1):
            chunks.append((x, z))
    return chunks


def update():
    global block_pick, player, dragging, selected_texture

    if player.health <= 0:
        print("You died")
        application.quit()

    for mob in mobs:
        mob.update()

    if (held_keys['left mouse'] or held_keys['right mouse']) and not inventory_open:
        hand.active()
    else:
        hand.passive()
 
    for i in range(1, 8):
        if held_keys[str(i)]:
            block_pick = i
            selected_texture = get_block_from_slot(i - 1)


    if player.y <= -12:
        player.position = Vec3(0, 0, 0)

    if held_keys['escape']:
        app.userExit()
    if dragging:
        drag_item(dragging, rectangle)

    current_chunk = (int(player.x // CHUNK_SIZE), int(player.z // CHUNK_SIZE))
    forward = Vec3(camera.forward.x, 0, camera.forward.z).normalized()
    next_chunk_pos = Vec3(player.x, 0, player.z) + forward * CHUNK_SIZE
    target_chunk = (int(next_chunk_pos.x // CHUNK_SIZE), int(next_chunk_pos.z // CHUNK_SIZE))
    unload_far_chunks(current_chunk, radius=2)

    for chunk in [current_chunk, target_chunk]:
        if chunk not in generated_chunks and chunk not in chunks_to_generate:
            chunks_to_generate.append(chunk)

    if chunks_to_generate:
        next_chunk = chunks_to_generate.pop(0)
        generator_blocks(next_chunk)
        generated_chunks.add(next_chunk)

 


class Main(Button):
    def __init__(self, position=(0, 0, 0), texture=grass_texture):
        super().__init__(
            parent=scene,
            position=position,
            model="Block",
            origin_y=0.5,
            texture=texture,
            color=color.color(0, 0, random.uniform(0.9, 1)),
            highlight_color=color.light_gray,
            scale=0.5)

    def input(self, key):
        if self.hovered:
            if key == "left mouse down" and not inventory_open:
                punch_sound.play()
                if selected_texture:  
                    new_block = Main(position=self.position+mouse.normal, texture=selected_texture)
                    blocks_dict[(round(new_block.x), round(new_block.y), round(new_block.z))] = new_block


            if key == "right mouse down" and not self.texture == bedrock_texture and not inventory_open:
                punch_sound.play()
                destroy(self)

            if key.lower() == 'q' and self.texture == music_texture:
                music_go()
            if key.lower() == 'e' and self.texture == music_texture:
                music_stop()


def input(key):
    global mobs, inventory_open, dragging
    if key == 'right mouse down' and not inventory_open:
        for mob in mobs[:]:
            if mouse.hovered_entity == mob:
                mob.health -= 1
                if mob.health <= 0:
                    destroy(mob)
                    mobs.remove(mob)
    if key == 'e':
        inventory_open = not inventory_open
        rectangle.visible = inventory_open
        grass_2d.visible = inventory_open
        stone_2d.visible = inventory_open
        dirt_2d.visible = inventory_open
        brick_2d.visible = inventory_open
        bedrock_2d.visible = inventory_open
        music_2d.visible = inventory_open
        wood_2d.visible = inventory_open
        player.enabled = not inventory_open
    if key == 'right mouse down' and inventory_open:
        for item in inventory_items:
            if item.hovered:
                dragging = item   
                break
    if key == 'right mouse up':
        dragging = None

class Sky(Entity):
    def __init__(self):
        super().__init__(
            parent=scene,
            model='Sphere',
            texture=sky_texture,
            scale=1500,
            double_sided=True)


class Hand(Entity):
    def __init__(self):
        super().__init__(
            parent=camera.ui,
            model="Arm",
            scale=0.2,
            texture=arm_texture,
            rotation=Vec3(150, -10, 0),
            position=Vec2(0.4, -0.6))

    def active(self):
        self.position = Vec2(0.3, -0.5)

    def passive(self):
        self.position = Vec2(0.4, -0.6)


min_height = -5
for z in range(10):
    for x in range(10):
        height = round(noise([x/10, z/10]) * 10)
        for y in range(height, min_height - 1, -1):
            pos = (x, y + min_height, z)
            if y == min_height:
                block = Main(position=pos, texture=bedrock_texture)
            elif height - y > 2:
                block = Main(position=pos, texture=stone_texture)
            elif y == height:
                block = Main(position=pos, texture=grass_texture)
            else:
                block = Main(position=pos, texture=dirt_texture)
            blocks_dict[pos] = block

surface_positions = get_surface_positions()
if surface_positions:
    mobs = [Mob(position=choice(surface_positions)) for _ in range(1)]
else:
    mobs = []


def generator_blocks(chunk):
    chunk_x, chunk_z = chunk
    for z in range(chunk_z * 5, chunk_z * 5 + 5):
        for x in range(chunk_x * 5, chunk_x * 5 + 5):
            height = round(noise([x/10, z/10]) * 10)
            for y in range(height, min_height - 1, -1):
                pos = (x, y + min_height, z)
                if y == min_height:
                    block = Main(position=pos, texture=bedrock_texture)
                elif height - y > 2:
                    block = Main(position=pos, texture=stone_texture)
                elif y == height:
                    block = Main(position=pos, texture=grass_texture)
                else:
                    block = Main(position=pos, texture=dirt_texture)
                blocks_dict[pos] = block

    if len(mobs) < 10 and random.random() < 0.3:
        surface_positions = get_surface_positions()
        if surface_positions:
            mobs.append(Mob(position=choice(surface_positions)))


def unload_far_chunks(player_chunk, radius=2):
    chunks_to_keep = set(get_chunks_around(player_chunk, radius))
    chunks_to_delete = generated_chunks - chunks_to_keep
    for chunk in chunks_to_delete:
        chunk_x, chunk_z = chunk
        for z in range(chunk_z * CHUNK_SIZE, chunk_z * CHUNK_SIZE + CHUNK_SIZE):
            for x in range(chunk_x * CHUNK_SIZE, chunk_x * CHUNK_SIZE + CHUNK_SIZE):
                height = round(noise([x / 10, z / 10]) * 10)
                for y in range(height, min_height - 1, -1):
                    pos = (x, y + min_height, z)
                    if pos in blocks_dict:
                        destroy(blocks_dict[pos])
                        del blocks_dict[pos]
        generated_chunks.remove(chunk)


def music_go():
    block_sound.play()


def music_stop():
    block_sound.stop()


sky = Sky()
hand = Hand()
app.run()
