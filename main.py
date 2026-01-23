import pygame
import sys
import os
import json
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from system.player import Player
pygame.init()

info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)
pygame.display.set_caption("DomE")
ico = pygame.image.load('assets/logo_dome.ico')
PRESETS_FILE = "presets/presets.json"
DEFAULT_DIR   = os.path.expanduser("~")
pygame.display.set_icon(ico)
font = pygame.font.Font(None, 50)
clock = pygame.time.Clock()
GRAVITY = 0.7
spawn_points = {
    "Вход в подземки": [(1, 1), (735, 749)],
    "Гора": [(3, 0), (1124, 807)],
}

def load_presets() -> dict:
    """Возвращает словарь {имя: [путь1, путь2]}"""
    if not os.path.exists(PRESETS_FILE):
        return {}
    with open(PRESETS_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)

            if isinstance(data, dict) and all(isinstance(v, list) for v in data.values()):
                return data
        except Exception:
            pass
    return {}

def save_presets(presets: dict):
    """Сохраняет словарь пресетов в JSON‑файл."""
    with open(PRESETS_FILE, "w", encoding="utf-8") as f:
        json.dump(presets, f, indent=2, ensure_ascii=False)

def select_image(entry: tk.Entry) -> str | None:
    filepath = filedialog.askopenfilename(
        title="Выберите изображение",
        initialdir=DEFAULT_DIR,
        filetypes=[
            ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
            ("All files", "*.*")
        ]
    )
    if filepath:
        entry.delete(0, tk.END)
        entry.insert(0, filepath)
        return filepath
    return None

def populate_preset_combo(combo: ttk.Combobox, presets: dict):
    combo['values'] = sorted(presets.keys())
    if presets:
        combo.current(0)

def start_room(event=None):
    global room_id, coords

    selected = room_combo.get()
    if not selected:
        room_id = [1, 1]
        coords = [735, 749]

    room_id  = list(spawn_points[selected][0])
    coords   = list(spawn_points[selected][1])

    print(f"Комната {room_id}: {coords}")

def on_select_preset(event=None):
    name = preset_combo.get()
    paths = presets.get(name, [])
    if len(paths) >= 2:
        entry_image_path1.delete(0, tk.END)
        entry_image_path1.insert(0, paths[0])
        entry_image_path2.delete(0, tk.END)
        entry_image_path2.insert(0, paths[1])

def on_save_preset():
    name = preset_name_var.get().strip()
    if not name:
        messagebox.showerror("Ошибка", "Введите имя пресета.")
        return

    p1 = entry_image_path1.get().strip()
    p2 = entry_image_path2.get().strip()

    if not (p1 and p2):
        messagebox.showerror("Ошибка", "Оба поля изображения должны быть заполнены.")
        return

    presets[name] = [p1, p2]
    save_presets(presets)
    populate_preset_combo(preset_combo, presets)
    preset_name_var.set("")           
    messagebox.showinfo("Успех", f"Пресет «{name}» сохранён.")

def on_start():
    global image_path1, image_path2
    image_path1 = entry_image_path1.get()
    image_path2 = entry_image_path2.get()
    root.destroy()
    main()

def load_level(image_pat):
    img = pygame.image.load(image_pat).convert_alpha()
    level_mask = pygame.mask.from_surface(img)
    return level_mask

def drb(screen, alpha=100):
    width, height = screen.get_size()
    border_thickness = 30
    rect = pygame.Rect(
        border_thickness,
        border_thickness,
        width - 2 * border_thickness,
        height - 2 * border_thickness
    )
    border_surface = pygame.Surface((width, height), pygame.SRCALPHA)
    color = (255, 0, 0, alpha * 2.55)
    pygame.draw.rect(border_surface, color, rect)
    screen.blit(border_surface, (0, 0))

def main():
    print("Запущено со скинами:")
    print(f"Игрок 1: {image_path1}")
    print(f"Игрок 2: {image_path2}")
    player1 = Player(coords, image_path1)
    player2 = Player(coords, image_path2,
        A=pygame.K_KP4,
        D=pygame.K_KP6,
        W=pygame.K_KP8,
        S=pygame.K_KP5,
        E=pygame.K_KP9,
        SHIFT=pygame.K_UP,
        CTRL=pygame.K_LEFT,
        SPACE=pygame.K_KP_ENTER)
    room_x, room_y = room_id
    room = f'room_{room_x}{room_y}'
    level_mask = load_level(f'assets/hb/{room}.png')
    level_img = pygame.image.load(f'assets/bg/{room}_bg.png').convert_alpha()
    text = font.render("E - продолжить. TAB - выход.", True, (255, 255, 255))
    NoPl_vb = None
    d = False

    running = True
    stop = False
    abs_run = True
    while abs_run:

        while running:
            clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    stop = False
                    abs_run = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        player1.xy()
                        player2.xy()
                    if event.key == pygame.K_r:
                        if d:
                            d = False
                        else:
                            d = True
            keys = pygame.key.get_pressed()
            if keys[pygame.K_ESCAPE]:
                running = False
                stop = True

            a = True
            room_x, room_y, new_room = player1.new_room(room_x, room_y)
            if new_room != room:
                a = False
                try:
                    room = new_room
                    level_mask = load_level(f'assets/hb/{new_room}.png')
                    level_img = pygame.image.load(f'assets/bg/{new_room}_bg.png').convert_alpha()
                    player2.rect.topleft = player1.rect.topleft
                except FileNotFoundError:
                    print(f"Комната {new_room} не найдена")
                    running = False
                    stop = True

            if a:
                room_x, room_y, new_room = player2.new_room(room_x, room_y)
                if new_room != room:
                    try:
                        room = new_room
                        level_mask = load_level(f'assets/hb/{new_room}.png')
                        level_img = pygame.image.load(f'assets/bg/{new_room}_bg.png').convert_alpha()
                        player2.rect.topleft = player1.rect.topleft
                    except FileNotFoundError:
                        print(f"Комната {new_room} не найдена")
                        running = False
                        stop = True

            player1.update(level_mask, level_img)
            player2.update(level_mask, level_img)

            if d:
                if keys[pygame.K_1]:
                    NoPl_vb = 1
                elif keys[pygame.K_2]:
                    NoPl_vb = 2
            else:
                NoPl_vb = 0

            collision_point = pygame.sprite.collide_mask(player1, player2)
            if collision_point:

                dx = player1.rect.centerx - player2.rect.centerx
                if dx == 0:
                    dx = 1
                h_dir = dx / abs(dx)
                push_dist = 5

                new_rect1_h = player1.rect.move(h_dir * push_dist, 0)
                if not level_mask.overlap(player1.mask, new_rect1_h.topleft):
                    player1.rect.x += int(h_dir * push_dist)

                new_rect2_h = player2.rect.move(-h_dir * push_dist, 0)
                if not level_mask.overlap(player2.mask, new_rect2_h.topleft):
                    player2.rect.x -= int(h_dir * push_dist)

                dy = player1.rect.centery - player2.rect.centery
                if dy == 0:
                    dy = 1
                v_dir = dy / abs(dy)

                new_rect1_v = player1.rect.move(0, v_dir * push_dist)
                if not level_mask.overlap(player1.mask, new_rect1_v.topleft):
                    player1.rect.y += int(v_dir * push_dist)

                new_rect2_v = player2.rect.move(0, -v_dir * push_dist)
                if not level_mask.overlap(player2.mask, new_rect2_v.topleft):
                    player2.rect.y -= int(v_dir * push_dist)

                player1.vel.x = 0
                player1.vel.y = 0
                player2.vel.x = 0
                player2.vel.y = 0

            drb(screen, player1.health)
            screen.fill((100, 100, 100))
            screen.blit(level_img, (0, 0))

            if NoPl_vb == 1:
                screen.blit(player1.image, player1.rect)
            elif NoPl_vb == 2:
                screen.blit(player2.image, player2.rect)
            else:
                screen.blit(player1.image, player1.rect)
                screen.blit(player2.image, player2.rect)

            pygame.display.flip()

        while stop:
            clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    stop = False
                    abs_run = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        player1.xy()
                        player2.xy()
            keys = pygame.key.get_pressed()
            if keys[pygame.K_TAB]:
                running = False
                stop = False
                abs_run = False
            elif keys[pygame.K_e]:
                running = True
                stop = False

            drb(screen, player1.health)

            screen.fill((60, 60, 60))
            screen.blit(level_img, (0, 0))
            screen.blit(player1.image, player1.rect)
            screen.blit(player2.image, player2.rect)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT - 100))
            pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    image_path1 = None
    image_path2 = None

    root = tk.Tk()
    root.title("Запуск DomE 0.1")
    root.resizable(False, False)

    # ----- Поля для выбора изображений -----
    btn_browse1 = tk.Button(root, text="Выбор скина для игрока 1",
                            command=lambda: select_image(entry_image_path1))
    btn_browse1.pack(padx=10, pady=(10, 0))

    entry_image_path1 = tk.Entry(root, width=60)
    entry_image_path1.pack(padx=10, pady=5)

    btn_browse2 = tk.Button(root, text="Выбор скина для игрока 2",
                            command=lambda: select_image(entry_image_path2))
    btn_browse2.pack(padx=10, pady=(10, 0))

    entry_image_path2 = tk.Entry(root, width=60)
    entry_image_path2.pack(padx=10, pady=5)

    presets = load_presets()

    preset_frame = ttk.LabelFrame(root, text="Пресеты")
    preset_frame.pack(fill="x", padx=10, pady=(15, 0))

    preset_combo = ttk.Combobox(preset_frame, state="readonly")
    populate_preset_combo(preset_combo, presets)
    preset_combo.bind("<<ComboboxSelected>>", on_select_preset)
    preset_combo.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

    preset_name_var = tk.StringVar()
    entry_new_preset = ttk.Entry(preset_frame, textvariable=preset_name_var, width=20)
    entry_new_preset.grid(row=0, column=1, padx=5, pady=5)

    room_label = ttk.Label(root, text="Выберите стартовую комнату:")
    room_label.pack(padx=10, pady=(15, 0))

    room_combo = ttk.Combobox(
        root,
        state="readonly",
        values=list(spawn_points.keys())
    )
    room_combo.bind("<<ComboboxSelected>>", start_room)
    room_combo.pack(padx=10, pady=5)

    btn_save_preset = ttk.Button(preset_frame, text="Сохранить пресет", command=on_save_preset)
    btn_save_preset.grid(row=0, column=2, padx=5, pady=5)

    btn_start = tk.Button(root, text="Запуск", width=20, command=lambda: on_start())
    btn_start.pack(padx=10, pady=(15, 10))

    def on_start():
        global image_path1, image_path2
        image_path1 = entry_image_path1.get().strip()
        image_path2 = entry_image_path2.get().strip()

        if not (image_path1 and image_path2):
            messagebox.showerror("Ошибка", "Выберите изображения для обоих игроков.")
            return

        root.destroy()
        main()

    root.mainloop()