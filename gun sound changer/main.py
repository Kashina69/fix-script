import sys
import pygame
import time

# For global mouse events:
try:
    from pynput import mouse, keyboard
except ImportError:
    print("Please install pynput (`pip install pynput`) for global mouse/keyboard support.")
    exit(1)

# ---- SOUND LIBRARIES ----

# These are 'all available sounds' for assignment
SOUND_OPTIONS = {
    "ak":      {"name": "AK (CS2)",   "sound_file": "sounds/ak47.wav",        "delay_ms": 100,  "is_auto": True},
    "m4a1":    {"name": "M4A1 (CS2)", "sound_file": "sounds/m4a1_01.wav",     "delay_ms": 90,   "is_auto": True},
    "m4a1s":   {"name": "M4A1-S (CS2)","sound_file": "sounds/m4a1_silencer_01.wav", "delay_ms": 100,"is_auto": True},
    "deagle":  {"name": "Deagle (CS2)", "sound_file": "sounds/deagle_01.wav", "delay_ms": 225,  "is_auto": False},
    "usp":     {"name": "USP (CS2)",  "sound_file": "sounds/usp_01.wav",      "delay_ms": 170,  "is_auto": False},
    "glock":   {"name": "Glock (CS2)", "sound_file": "sounds/glock_01.wav",   "delay_ms": 150,  "is_auto": False},
    "awp":     {"name": "AWP (CS2)",  "sound_file": "sounds/awp_01.wav",      "delay_ms": 1460, "is_auto": False},
    # You can add more sounds here. Use skin sounds etc in future.
    # "mycustomskin": ...
}

# VALORANT GUNS matched to closest CS2 gun

import os
import json

VAL_GUNS_FILE = os.path.expanduser('~/val_guns.json')

def resource_path(relative_path):
    """Get absolute path to resource, works for dev and PyInstaller EXE."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

def load_val_guns():
    if os.path.exists(VAL_GUNS_FILE):
        try:
            with open(VAL_GUNS_FILE, 'r') as f:
                data = json.load(f)
                # Check if it's a list and not empty
                if isinstance(data, list) and len(data) > 0:
                    return data
        except Exception as e:
            print(f"Error reading {VAL_GUNS_FILE}: {e}")
    # If file doesn't exist or is empty/invalid, write default and return it
    default_val_guns = [
        {"key": "classic",  "name": "Classic",  "default_sound": "glock"},
        {"key": "ghost",    "name": "Ghost",    "default_sound": "usp"},
        {"key": "sheriff",  "name": "Sheriff",  "default_sound": "deagle"},
        {"key": "spectre",  "name": "Spectre",  "default_sound": "m4a1s"},
        {"key": "bulldog",  "name": "Bulldog",  "default_sound": "m4a1"},
        {"key": "phantom",  "name": "Phantom",  "default_sound": "ak"},
        {"key": "vandal",   "name": "Vandal",   "default_sound": "ak"},
        {"key": "operator", "name": "Operator", "default_sound": "awp"},
    ]
    # Ensure file and directory exists
    try:
        with open(VAL_GUNS_FILE, 'w') as f:
            json.dump(default_val_guns, f, indent=2)
    except Exception as e:
        print(f"Error writing {VAL_GUNS_FILE}: {e}")
    return default_val_guns

def save_val_guns(val_gun_sounds):
    """Save current gun sound configuration to JSON file."""
    try:
        # Load current VAL_GUNS to preserve structure
        current_guns = load_val_guns()
        # Update default_sound for each gun based on current assignments
        for gun in current_guns:
            if gun["key"] in val_gun_sounds:
                gun["default_sound"] = val_gun_sounds[gun["key"]]
        # Save updated configuration
        with open(VAL_GUNS_FILE, 'w') as f:
            json.dump(current_guns, f, indent=2)
    except Exception as e:
        print(f"Error saving {VAL_GUNS_FILE}: {e}")

VAL_GUNS = load_val_guns()

# Marvel Rivals character config
MR_CHARACTERS = [
    {"key": "psylocke", "name": "Psylocke"},
    # Add more characters in the future
]

# For each Marvel Rivals character, possible assignable moves
MR_BINDABLES = {
    "psylocke": {
        "primary": {"name": "Primary Fire", "default_key": "mouse_left", "default_sound": "m4a1"},
        "dash":    {"name": "Dash (Shift)", "default_key": "shift",      "default_sound": "m4a1s"},
        # Extendable for more abilities/buttons
    },
}

# --- Use pygame mixer for sound playback ---
pygame.mixer.init()


class DropDown:
    """Simple dropdown for pygame in a box."""
    def __init__(self, rect, font, options, selected_idx=0):
        self.rect = pygame.Rect(rect)
        self.font = font
        self.options = list(options)
        self.selected = selected_idx
        self.showing = False
        self.option_rects = []

    def handle_event(self, event):
        was_showing = self.showing
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.showing:
                for idx, opt_rect in enumerate(self.option_rects):
                    if opt_rect.collidepoint(mx, my):
                        self.selected = idx
                        self.showing = False
                        return True
                if not self.rect.collidepoint(mx, my):
                    self.showing = False
            elif self.rect.collidepoint(mx, my):
                self.showing = True
        return self.showing or was_showing

    def draw(self, surf, z_open=False):
        # Draw rect for current
        pygame.draw.rect(surf, (90,90,90), self.rect, 0, border_radius=4)
        pygame.draw.rect(surf, (200,200,200), self.rect, 2, border_radius=4)
        label = self.options[self.selected]
        surf.blit(self.font.render(label, True, (230,240,255)), (self.rect.x+6, self.rect.y+4))
        # Draw dropdown if opened, possibly on highest z-index (see below)
        self.option_rects = []
        if self.showing and not z_open:
            for i, opt in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x, self.rect.y + self.rect.height*(i+1), self.rect.width, self.rect.height)
                pygame.draw.rect(surf, (60,66,88) if i==self.selected else (44,44,56), opt_rect, 0)
                pygame.draw.rect(surf, (120,130,155), opt_rect, 1)
                surf.blit(self.font.render(opt, True, (230,240,255)), (opt_rect.x+6, opt_rect.y+4))
                self.option_rects.append(opt_rect)
        # Return whether open, and what needs to be drawn topmost
        return self.showing

    # Extra function for Z-index open dropdown rendering
    def draw_open(self, surf):
        self.option_rects = []
        for i, opt in enumerate(self.options):
            opt_rect = pygame.Rect(self.rect.x, self.rect.y + self.rect.height*(i+1), self.rect.width, self.rect.height)
            pygame.draw.rect(surf, (60,66,88) if i==self.selected else (44,44,56), opt_rect, 0)
            pygame.draw.rect(surf, (120,130,155), opt_rect, 1)
            surf.blit(self.font.render(opt, True, (230,240,255)), (opt_rect.x+6, opt_rect.y+4))
            self.option_rects.append(opt_rect)


class GameSoundMapper:
    def __init__(self, screen):
        self.screen = screen

        # Font
        if not pygame.font.get_init():
            pygame.font.init()
        self.font_big = pygame.font.SysFont(None, 32)
        self.font = pygame.font.SysFont(None, 26)
        self.info_font = pygame.font.SysFont(None, 18)

        # State
        # Show the current selected game above the game dropdown
        
        self.games = ["Valorant", "Marvel Rivals"]
        self.game_dd = DropDown(
            (30, 20, 180, 32), self.font_big, self.games, selected_idx=0
        )
        self.selected_game = self.games[self.game_dd.selected]
        current_game_label = self.font_big.render(f"Selected Game: {self.selected_game}", True, (220, 240, 180))
        self.screen.blit(current_game_label, (30, 0))
        # --- Valorant specific ---
        self.val_gun_sounds = {}  # Map: val_gun_key -> sound_id_key
        for vgun in VAL_GUNS:
            self.val_gun_sounds[vgun["key"]] = vgun["default_sound"]
        self.val_gun_dds = []
        self.val_gun_snd_dds = []

        # NEW: Track active selected gun for Valorant
        self.active_val_gun_idx = 1

        # Pre-build gun and sound dropdowns for valorant UI
        for idx, vgun in enumerate(VAL_GUNS):
            y = 70+idx*35
            gun_dd = DropDown((30, y, 120, 28), self.font, [vgun["name"]], 0)
            self.val_gun_dds.append(gun_dd)
            snd_dd = DropDown((180, y, 170, 28), self.font,
                [SOUND_OPTIONS[k]["name"] for k in SOUND_OPTIONS],
                list(SOUND_OPTIONS.keys()).index(self.val_gun_sounds[vgun["key"]]) if self.val_gun_sounds[vgun["key"]] in SOUND_OPTIONS else 0
            )
            self.val_gun_snd_dds.append(snd_dd)

        # --- Marvel Rivals ---
        self.mr_chars = [c["name"] for c in MR_CHARACTERS]
        self.mr_char_dd = DropDown((440, 70, 160, 30), self.font, self.mr_chars, 0)
        self.selected_mr_char = MR_CHARACTERS[0]["key"]

        # For each bindable button of selected char: sound + key + auto+timer option
        self.mr_active_binds = {}
        self._init_marvelriv_binds()

        # Listeners & state
        self.running = True
        self.last_shot_times = {}
        self.holding = {}

        # Button-to-bind mapping for Marvel Rivals
        self.key_to_bind = {}   # e.g. ('psylocke','primary') : {'sound':..., 'is_auto':..., 'delay':...}
        self._refresh_bind_map()

        # Pygame needs to periodically check pygame events due to UI as usual
        self._start_mouse_listener()
        self._start_key_listener()

        # Pre-load all sounds
        self.loaded_sounds = {}
        self._preload_sounds()

    def _preload_sounds(self):
        for s_key, s in SOUND_OPTIONS.items():
            try:
                # Build the correct sound file path
                sound_file_path = resource_path(s["sound_file"])
                
                # Load with pygame
                self.loaded_sounds[s_key] = pygame.mixer.Sound(sound_file_path)
            except Exception as e:
                print(f"File not found or failed to load {s['sound_file']}: {e}")
                self.loaded_sounds[s_key] = None

    def _init_marvelriv_binds(self):
        # Setup default binds for first char
        self.selected_mr_char = MR_CHARACTERS[self.mr_char_dd.selected]["key"]
        self.mr_active_binds = {}
        self.mr_bind_dropdowns = {}
        self.mr_timer_dropdowns = {}
        self.mr_auto_dropdowns = {}
        for bkey, bind in MR_BINDABLES[self.selected_mr_char].items():
            self.mr_active_binds[bkey] = {
                "sound": bind["default_sound"],
                "is_auto": True,
                "delay_ms": SOUND_OPTIONS[bind["default_sound"]]["delay_ms"],
                "key": bind["default_key"]
            }
        # And dropdowns
        self.mr_bind_dropdowns = {}
        self.mr_timer_dropdowns = {}
        self.mr_auto_dropdowns = {}
        for idx, (bkey, bind) in enumerate(MR_BINDABLES[self.selected_mr_char].items()):
            # Sound dropdown
            self.mr_bind_dropdowns[bkey] = DropDown((650, 70+idx*42, 160, 30), self.font,
                [SOUND_OPTIONS[k]["name"] for k in SOUND_OPTIONS.keys()],
                list(SOUND_OPTIONS.keys()).index(self.mr_active_binds[bkey]["sound"])
            )
            # Timer dropdown (different preset delays)
            timer_options = ["25ms", "50ms", "90ms", "100ms", "150ms", "200ms", "225ms", "350ms", "800ms", "1460ms"]
            default_timer_idx = timer_options.index(f'{SOUND_OPTIONS[self.mr_active_binds[bkey]["sound"]]["delay_ms"]}ms') if f'{SOUND_OPTIONS[self.mr_active_binds[bkey]["sound"]]["delay_ms"]}ms' in timer_options else 2
            self.mr_timer_dropdowns[bkey] = DropDown((820, 70+idx*42, 80, 30), self.font, timer_options, default_timer_idx)
            # Auto/manual
            self.mr_auto_dropdowns[bkey] = DropDown((910, 70+idx*42, 88, 30), self.font, ["AUTO", "SEMI"], 0 if self.mr_active_binds[bkey]["is_auto"] else 1)

    def _refresh_bind_map(self):
        self.key_to_bind = {}
        # Marvel Rivals only
        for cb_key, bind in self.mr_active_binds.items():
            self.key_to_bind[(self.selected_mr_char, cb_key)] = bind

    def handle_event(self, event):
        z_open = False

        # Handle game dropdown always at top, track if it's open for z-index
        game_open = self.game_dd.handle_event(event)
        if game_open:
            self.selected_game = self.games[self.game_dd.selected]
            # When you switch game, close any open val_gun or other dropdowns
            for gun_dd in self.val_gun_dds:
                gun_dd.showing = False
            for snd_dd in self.val_gun_snd_dds:
                snd_dd.showing = False
            return

        # --- Valorant ---
        if self.selected_game == "Valorant":
            # Handle Valorant gun switching (click gun name to select)
            for idx, gun_dd in enumerate(self.val_gun_dds):
                was_showing = gun_dd.showing
                handled = gun_dd.handle_event(event)
                if handled and not was_showing and gun_dd.rect.collidepoint(event.pos):
                    # Only gun selection box, not dropdown
                    self.active_val_gun_idx = idx
                    # Close all sound dropdowns if any are open (to prevent double-open issues)
                    for snd_dd in self.val_gun_snd_dds:
                        snd_dd.showing = False
                    # Don't return; allow still opening dropdown if wanted
            # Handle sound assignment dropdowns for Valorant
            # Only enable the currently active gun's sound dropdown for input
            for idx, dd in enumerate(self.val_gun_snd_dds):
                # Only handle event for active gun's dropdown
                if idx == self.active_val_gun_idx:
                    handled = dd.handle_event(event)
                    if handled:
                        sound_name = dd.options[dd.selected]
                        # Find corresponding sound key
                        for k, s in SOUND_OPTIONS.items():
                            if s["name"] == sound_name:
                                vgun = VAL_GUNS[idx]
                                old_sound = self.val_gun_sounds.get(vgun["key"])
                                self.val_gun_sounds[vgun["key"]] = k
                                # Save to JSON file when configuration changes
                                if old_sound != k:
                                    save_val_guns(self.val_gun_sounds)
                                break
                        # Only one dropdown open at a time:
                        for j, ddd in enumerate(self.val_gun_snd_dds):
                            if j != idx: ddd.showing = False
                else:
                    # Clicking on other sound dropdowns does nothing
                    self.val_gun_snd_dds[idx].showing = False

        # --- Marvel Rivals ---
        elif self.selected_game == "Marvel Rivals":
            if self.mr_char_dd.handle_event(event):
                self.selected_mr_char = MR_CHARACTERS[self.mr_char_dd.selected]["key"]
                self._init_marvelriv_binds()
                self._refresh_bind_map()
            # Dropdowns for all binds (sound, timer, auto)
            for bkey in list(MR_BINDABLES[self.selected_mr_char].keys()):
                if self.mr_bind_dropdowns[bkey].handle_event(event):
                    sound_name = self.mr_bind_dropdowns[bkey].options[self.mr_bind_dropdowns[bkey].selected]
                    for k, s in SOUND_OPTIONS.items():
                        if s["name"] == sound_name:
                            self.mr_active_binds[bkey]["sound"] = k
                            # When sound changes, also update delay
                            delay = SOUND_OPTIONS[k]["delay_ms"]
                            self.mr_active_binds[bkey]["delay_ms"] = delay
                            break
                    self._refresh_bind_map()
                if self.mr_timer_dropdowns[bkey].handle_event(event):
                    tval = self.mr_timer_dropdowns[bkey].options[self.mr_timer_dropdowns[bkey].selected]
                    tms = int(tval.replace('ms',''))
                    self.mr_active_binds[bkey]["delay_ms"] = tms
                    self._refresh_bind_map()
                if self.mr_auto_dropdowns[bkey].handle_event(event):
                    self.mr_active_binds[bkey]["is_auto"] = (self.mr_auto_dropdowns[bkey].selected == 0)
                    self._refresh_bind_map()
        if event.type == pygame.QUIT:
            self.running = False

    def play_sound(self, sound_key):
        snd = self.loaded_sounds.get(sound_key)
        if snd:
            snd.stop()
            snd.play()

    def _start_mouse_listener(self):
        # Valorant: left click = play assigned gun sound
        def on_click(x, y, button, pressed):
            import pynput.mouse
            if not self.running: return
            if self.selected_game == "Valorant":
                if button == pynput.mouse.Button.left:
                    if pressed:
                        # Track mouse hold state and play first shot
                        try:
                            gkey = VAL_GUNS[self.active_val_gun_idx]["key"]
                        except Exception:
                            gkey = VAL_GUNS[0]["key"]
                        s_key = self.val_gun_sounds.get(gkey)
                        if s_key:
                            # Track holding state for auto-fire
                            self.holding['mouse_left'] = True
                            # Get sound config to check if auto
                            sound_config = SOUND_OPTIONS.get(s_key, {})
                            is_auto = sound_config.get("is_auto", False)
                            now = int(time.time() * 1000)
                            # For auto guns, delay first shot handled in update()
                            # For semi-auto, fire immediately
                            if not is_auto:
                                last = self.last_shot_times.get("mouse_left", 0)
                                delay_ms = sound_config.get("delay_ms", 150)
                                if now - last >= delay_ms:
                                    self.last_shot_times["mouse_left"] = now
                                    self.play_sound(s_key)
                            else:
                                # Auto: play first shot and let update() handle repeats
                                if (now - self.last_shot_times.get("mouse_left", 0)) >= sound_config.get("delay_ms", 90):
                                    self.last_shot_times["mouse_left"] = now
                                    self.play_sound(s_key)
                    else:
                        # Button released - stop auto-fire
                        self.holding['mouse_left'] = False
        self._mouse_listener = mouse.Listener(on_click=on_click)
        self._mouse_listener.daemon = True
        self._mouse_listener.start()

    def _start_key_listener(self):
        # Marvel Rivals: react on key press to play assigned sounds
        def on_press(key):
            if not self.running: return
            if self.selected_game != "Marvel Rivals":
                return
            try:
                # We only support (for now): Left mouse and shift for psylocke
                if hasattr(key,"char") and key.char == None:
                    pass
                if key == keyboard.Key.shift:
                    # dash
                    bind = self.key_to_bind.get((self.selected_mr_char, "dash"))
                    if not bind: return
                    now = int(time.time() * 1000)
                    if bind.get("is_auto", True):
                        # Spam as long as Shift is held (handled via holding state)
                        self.holding['shift'] = True
                        if (now - self.last_shot_times.get("shift", 0)) >= bind.get("delay_ms",90):
                            self.last_shot_times["shift"] = now
                            self.play_sound(bind["sound"])
                    else:
                        # Only once per key-down with delay
                        last = self.last_shot_times.get("shift", 0)
                        if now - last >= bind.get("delay_ms",90):
                            self.last_shot_times["shift"] = now
                            self.play_sound(bind["sound"])
                if key == keyboard.Key.left:
                    # For demo only, you can add more keys here
                    pass
            except Exception as e:
                pass

        def on_release(key):
            if key == keyboard.Key.shift:
                self.holding['shift'] = False

        self.key_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
        self.key_listener.daemon = True
        self.key_listener.start()

    def update(self):
        now = int(time.time() * 1000)
        
        # For Valorant, handle auto-fire when mouse is held
        if self.selected_game == "Valorant":
            if self.holding.get("mouse_left", False):
                try:
                    gkey = VAL_GUNS[self.active_val_gun_idx]["key"]
                except Exception:
                    gkey = VAL_GUNS[0]["key"]
                s_key = self.val_gun_sounds.get(gkey)
                if s_key:
                    sound_config = SOUND_OPTIONS.get(s_key, {})
                    is_auto = sound_config.get("is_auto", False)
                    if is_auto:
                        # Auto-fire: continue shooting while held
                        last = self.last_shot_times.get("mouse_left", 0)
                        delay_ms = sound_config.get("delay_ms", 90)
                        if now - last >= delay_ms:
                            self.last_shot_times["mouse_left"] = now
                            self.play_sound(s_key)
        
        # For Marvel Rivals, spam sound if holding and "auto" enabled
        elif self.selected_game == "Marvel Rivals":
            # Only Psylocke for now
            for bkey in MR_BINDABLES[self.selected_mr_char]:
                bind = self.mr_active_binds[bkey]
                if bind["is_auto"] and self.holding.get(bind["key"], False):
                    last = self.last_shot_times.get(bind["key"],0)
                    if now - last >= bind["delay_ms"]:
                        self.last_shot_times[bind["key"]] = now
                        self.play_sound(bind["sound"])

    def draw_valorant_ui(self):
        # Left: guns, Right: sound assignment
        self.screen.fill((20,22,32))
        pygame.draw.rect(self.screen, (55,60,102), (20, 58, 360, 13+35*len(VAL_GUNS)), 0, 8)
        # Highlight active gun background row
        for idx, vgun in enumerate(VAL_GUNS):
            if idx == self.active_val_gun_idx:
                pygame.draw.rect(self.screen, (70,75,140), (28, 70+idx*35, 320, 30), 0, border_radius=7)
        # Draw dropdowns - all except for any open options menu
        open_dropdown = None
        open_type = None
        open_idx = None
        for idx, vgun in enumerate(VAL_GUNS):
            # Left: gun name (use dropdown widget for click/selection detection)
            gun_open = self.val_gun_dds[idx].draw(self.screen)
            # Right: sound drop-down; but only allow one open at a time
            snd_open = self.val_gun_snd_dds[idx].draw(self.screen, z_open=True)
            if gun_open:
                open_dropdown = self.val_gun_dds[idx]
                open_type = "gun"
                open_idx = idx
            if snd_open:
                open_dropdown = self.val_gun_snd_dds[idx]
                open_type = "sound"
                open_idx = idx
        # Column labels
        header = self.font.render("Valorant Guns (set their sound →)", True, (255,200,90))
        self.screen.blit(header, (30, 52))
        snd_header = self.font.render("Sound", True, (128,255,180))
        self.screen.blit(snd_header, (180, 52))
        # Info
        infoline = self.info_font.render("Assign any CS2/skin sound to any Valorant gun. Select a gun to set as active.", True, (190,210,210))
        self.screen.blit(infoline, (30, 50+len(VAL_GUNS)*36+25))
        # Draw open dropdown *again* on top for z-index effect
        if open_dropdown is not None:
            open_dropdown.draw_open(self.screen)

    def draw_marvelriv_ui(self):
        # Layout:
        # Select character (dropdown)
        # For each bindable: row of ability name | sound dropdown | timer | auto/semi
        self.screen.fill((20,30,44))
        char_head = self.font.render("Character:", True, (180,180,255))
        self.screen.blit(char_head, (370, 74))
        open_dropdown = None
        for idx, (bkey, bind) in enumerate(MR_BINDABLES[self.selected_mr_char].items()):
            # Name
            action_lbl = self.font.render(bind["name"], True, (255,200,120))
            self.screen.blit(action_lbl, (440, 110 + idx*42))
            # Sound dropdown
            b_open = self.mr_bind_dropdowns[bkey].draw(self.screen, z_open=True)
            # Timer dropdown
            t_open = self.mr_timer_dropdowns[bkey].draw(self.screen, z_open=True)
            # Auto/semi dropdown
            a_open = self.mr_auto_dropdowns[bkey].draw(self.screen, z_open=True)
            # Find which dropdown is actually open for z-index
            if b_open:
                open_dropdown = self.mr_bind_dropdowns[bkey]
            elif t_open:
                open_dropdown = self.mr_timer_dropdowns[bkey]
            elif a_open:
                open_dropdown = self.mr_auto_dropdowns[bkey]
            # Column labels
            if idx==0:
                lblsound = self.info_font.render("SOUND",True,(140,255,120))
                lbltimer = self.info_font.render("DELAY",True,(150,210,210))
                lblauto  = self.info_font.render("TYPE",True,(230,190,170))
                self.screen.blit(lblsound, (650, 52))
                self.screen.blit(lbltimer, (820, 52))
                self.screen.blit(lblauto, (910, 52))
        infoline = self.info_font.render("Assign sound, type (auto/semi), and repeat delay per button. Try Shift for Dash!", True, (185,210,255))
        self.screen.blit(infoline, (440, 300))
        if open_dropdown:
            open_dropdown.draw_open(self.screen)
        # Also the character dropdown may be open (draw on top for Z)
        if self.mr_char_dd.showing:
            self.mr_char_dd.draw_open(self.screen)

    def draw_ui(self):
        self.screen.fill((34,34,34))
        # Main Game selector at top
        self.game_dd.draw(self.screen)
        title = self.font_big.render("Game Sound Remapper", True, (210,255,230))
        self.screen.blit(title, (240, 24))
        if self.selected_game == "Valorant":
            self.draw_valorant_ui()
        elif self.selected_game == "Marvel Rivals":
            self.draw_marvelriv_ui()
        # Draw game selector drop-down on very top if open (z-index issue)
        if self.game_dd.showing:
            self.game_dd.draw_open(self.screen)
        # Footer info
        inf = self.info_font.render("← Use dropdowns to assign any sound. Select a Valorant gun row to set as active.", True, (180,180,180))
        self.screen.blit(inf, (34, 460))

def main():
    pygame.display.set_caption("Game Sound Remapper: Valorant / Marvel Rivals")
    screen = pygame.display.set_mode((1280, 800))
    if not pygame.font.get_init():
        pygame.font.init()
    clock = pygame.time.Clock()
    app = GameSoundMapper(screen)
    while app.running:
        for event in pygame.event.get():
            app.handle_event(event)
        app.update()
        app.draw_ui()
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
