# Python 3.9+ / pygame 2.x
# -*- coding: utf-8 -*-


import pygame as pg
import random, math, sys, time
import os, json, hashlib, base64, subprocess, shutil
import array

pg.init()
try:
    pg.mixer.init()
    AUDIO_AVAILABLE = True
except Exception as e:
    AUDIO_AVAILABLE = False
    print("Audio indisponible:", e)

# chemin du dossier ou se trouve le script
base_path = os.path.dirname(os.path.abspath(__file__))

# Dossiers cibles (structure propre)
DATA_DIR = os.path.join(base_path, "data")
ASSETS_DIR = os.path.join(base_path, "assets")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
MUSIC_DIR = os.path.join(AUDIO_DIR, "music")
SFX_DIR = os.path.join(AUDIO_DIR, "sfx")
VOICE_DIR = os.path.join(AUDIO_DIR, "voice")
VIDEO_DIR = os.path.join(ASSETS_DIR, "video")
FONT_DIR = os.path.join(ASSETS_DIR, "fonts")

# chemins legacy pour migration automatique
LEGACY_MUSIC_DIR = os.path.join(base_path, "musi")
LEGACY_CLICK_FILES = [
    os.path.join(base_path, "Click.wav"),
    os.path.join(base_path, "Click2.mp3"),
    os.path.join(base_path, "Click3.mp3"),
]
LEGACY_TUTORIAL_PREF = os.path.join(base_path, "tuto.txt")
LEGACY_MENU_MUSIC = os.path.join(base_path, "az.mp3")
LEGACY_VOICE = os.path.join(base_path, "voix.mp3")
LEGACY_VIDEO = os.path.join(base_path, "intro.mp4")
LEGACY_FONT_OTF = os.path.join(base_path, "playful_boxes.otf")
LEGACY_FONT_TTF = os.path.join(base_path, "playful_boxes.ttf")

# noms cibles
MENU_MUSIC_NAME = "menu_theme.mp3"
INTRO_NAME = "intro.mp4"
TUTORIAL_VOICE_NAME = "tutorial_voice.mp3"
CLICK_NAMES = ["ui_click_1.wav", "ui_click_2.mp3", "ui_click_3.mp3"]

# chemins cibles
MENU_MUSIC_PATH = os.path.join(MUSIC_DIR, MENU_MUSIC_NAME)
INTRO_PATH = os.path.join(VIDEO_DIR, INTRO_NAME)
TITLE_FONT_PATH = os.path.join(FONT_DIR, "playful_boxes.otf")
TITLE_FONT_FALLBACK = os.path.join(FONT_DIR, "playful_boxes.ttf")
BEST_SCORE_PATH = os.path.join(DATA_DIR, "best_score.txt")
SFX_NEAR_PATH = os.path.join(SFX_DIR, "sfx_near.wav")
SFX_NEAR_FALLBACK = os.path.join(SFX_DIR, "sfx_near.mp3")
SFX_DEATH_PATH = os.path.join(SFX_DIR, "sfx_death.wav")
SFX_DEATH_FALLBACK = os.path.join(SFX_DIR, "sfx_death.mp3")
QUEST_PATH = os.path.join(DATA_DIR, "quests.json")
LEADERBOARD_PATH = os.path.join(DATA_DIR, "leaderboard.json")
LEADERBOARD_SALT = "reflexe_lb_salt_v1"
LEADERBOARD_MAX = 50
ACH_PATH = os.path.join(DATA_DIR, "achievements.json")
EXPORT_LEVEL_PATH = os.path.join(DATA_DIR, "export_level.json")
SKIN_PANEL_OVERLAY_ALPHA = 235
SFX_CLICK_FILES = [os.path.join(SFX_DIR, n) for n in CLICK_NAMES]
GITHUB_URL = "https://github.com/BiblitechLab"
MUSIC_END_EVENT = pg.USEREVENT + 1
TUTORIAL_PREF_PATH = os.path.join(DATA_DIR, "tutorial_pref.txt")
TUTORIAL_VOICE_PATH = os.path.join(VOICE_DIR, TUTORIAL_VOICE_NAME)

def _safe_move(src, dst):
    try:
        if os.path.abspath(src) == os.path.abspath(dst):
            return False
        if not os.path.exists(src):
            return False
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst):
            return False
        shutil.move(src, dst)
        rel = os.path.relpath(dst, base_path)
        print(f"[reorg] {os.path.basename(src)} -> {rel}")
        return True
    except Exception as e:
        print(f"[reorg] impossible de deplacer {src} -> {dst} : {e}")
        return False

def ensure_clean_structure():
    """Cree la hierarchie cible et migre les fichiers legacy vers des noms clairs."""
    for d in (DATA_DIR, ASSETS_DIR, AUDIO_DIR, MUSIC_DIR, SFX_DIR, VOICE_DIR, VIDEO_DIR, FONT_DIR):
        try:
            os.makedirs(d, exist_ok=True)
        except Exception:
            pass

    # Donnees persistantes
    data_map = {
        os.path.join(base_path, "best_score.txt"): BEST_SCORE_PATH,
        os.path.join(base_path, "quests.json"): QUEST_PATH,
        os.path.join(base_path, "achievements.json"): ACH_PATH,
        os.path.join(base_path, "leaderboard.json"): LEADERBOARD_PATH,
        os.path.join(base_path, "export_level.json"): EXPORT_LEVEL_PATH,
        LEGACY_TUTORIAL_PREF: TUTORIAL_PREF_PATH,
    }
    for src, dst in data_map.items():
        _safe_move(src, dst)

    # Audio SFX
    for src, name in zip(LEGACY_CLICK_FILES, CLICK_NAMES):
        _safe_move(src, os.path.join(SFX_DIR, name))
    _safe_move(os.path.join(base_path, "sfx_near.wav"), SFX_NEAR_PATH)
    _safe_move(os.path.join(base_path, "sfx_near.mp3"), SFX_NEAR_FALLBACK)
    _safe_move(os.path.join(base_path, "sfx_death.wav"), SFX_DEATH_PATH)
    _safe_move(os.path.join(base_path, "sfx_death.mp3"), SFX_DEATH_FALLBACK)

    # Audio voix / musique
    _safe_move(LEGACY_VOICE, TUTORIAL_VOICE_PATH)
    _safe_move(LEGACY_MENU_MUSIC, MENU_MUSIC_PATH)
    if os.path.isdir(LEGACY_MUSIC_DIR):
        try:
            for name in os.listdir(LEGACY_MUSIC_DIR):
                full = os.path.join(LEGACY_MUSIC_DIR, name)
                if os.path.isfile(full):
                    _safe_move(full, os.path.join(MUSIC_DIR, name))
        except Exception as e:
            print(f"[reorg] scan musique legacy impossible: {e}")

    # Video / polices
    _safe_move(LEGACY_VIDEO, INTRO_PATH)
    _safe_move(LEGACY_FONT_OTF, TITLE_FONT_PATH)
    _safe_move(LEGACY_FONT_TTF, TITLE_FONT_FALLBACK)

ensure_clean_structure()

try:
    if AUDIO_AVAILABLE and os.path.exists(MENU_MUSIC_PATH):
        pg.mixer.music.load(MENU_MUSIC_PATH)
        pg.mixer.music.set_volume(0.35)
    elif not AUDIO_AVAILABLE:
        print("Audio indisponible - musique desactivee.")
    else:
        print("Musique introuvable (menu_theme.mp3) - son coupe.")
except Exception as e:
    print("Erreur chargement musique:", e)


# ---------- Config ----------
W, H = 1280, 720
FPS = 60

BG = (8, 10, 16)
BG_TOP = (14, 18, 26)
BG_BOT = (12, 10, 20)
FG = (238, 244, 255)
UI_DIM = (150, 158, 172)
SPIKE_COL = (220, 50, 50)
TP_COL = (70, 150, 255)
LINE_COL = (126, 164, 210)
LASER_COL = (120, 210, 255)
ACCENT = (108, 202, 255)
ACCENT_ALT = (255, 176, 186)
BTN_BG = (20, 26, 36)
BTN_BG_HOVER = (32, 40, 56)
BTN_BORDER = (86, 126, 180)
BTN_SHADOW = (0, 0, 0, 70)
BG_FILTER_COL = (236, 238, 244)
POST_BLOOM_ALPHA = 12
POST_GRAIN_ALPHA = 4
POST_GRAIN_REFRESH = 0.75
POST_TINT_COL = (255, 255, 255)
THEME_LIGHT = False
BG_TOP_LIGHT = (220, 224, 236)
BG_BOT_LIGHT = (200, 206, 222)
BG_LIGHT = (235, 238, 245)
BG_THEMES = [
    {
        "name": "Neo Blue",
        "top": (16, 22, 34),
        "bot": (10, 12, 18),
        "halos": [
            (0.28, 0.32, 260, (90, 170, 240, 26)),
            (0.72, 0.64, 320, (230, 120, 150, 22)),
        ],
    },
    {
        "name": "Sunset Pulse",
        "top": (40, 18, 28),
        "bot": (18, 10, 20),
        "halos": [
            (0.25, 0.30, 240, (240, 110, 110, 24)),
            (0.70, 0.66, 320, (230, 180, 110, 22)),
        ],
    },
    {
        "name": "Cyber Lime",
        "top": (16, 26, 20),
        "bot": (8, 12, 12),
        "halos": [
            (0.30, 0.34, 260, (120, 230, 160, 24)),
            (0.76, 0.60, 300, (80, 180, 230, 22)),
        ],
    },
    {
        "name": "Aurora Grid",
        "top": (12, 18, 28),
        "bot": (6, 10, 18),
        "halos": [
            (0.22, 0.28, 260, (140, 200, 255, 20)),
            (0.68, 0.58, 320, (120, 255, 210, 18)),
        ],
    },
    {
        "name": "Crimson Dusk",
        "top": (32, 12, 16),
        "bot": (14, 6, 10),
        "halos": [
            (0.30, 0.34, 240, (255, 120, 140, 24)),
            (0.74, 0.64, 300, (180, 90, 180, 18)),
        ],
    },
    {
        "name": "Violet Drift",
        "top": (22, 16, 34),
        "bot": (12, 10, 22),
        "halos": [
            (0.26, 0.30, 240, (180, 140, 255, 22)),
            (0.70, 0.66, 320, (120, 200, 255, 20)),
        ],
    },
    {
        "name": "Noir",
        "top": (0, 0, 0),
        "bot": (0, 0, 0),
        "halos": [],
    },
]
EDITOR_DEFAULT_BG_IDX = len(BG_THEMES) - 1

PLAYER_R = 10
GAP = PLAYER_R * 2
LINE_THICK = 1
MARGIN_TOP = 60
MARGIN_BOT = 60

PLAYER_X = int(W * 0.28)
BG_BASE_SURF = pg.Surface((W, H))
BG_GLOW_SURF = pg.Surface((W, H), pg.SRCALPHA)
BG_SOFT_FOG_SURF = pg.Surface((W, H), pg.SRCALPHA)
BG_FILTER_SURF = pg.Surface((W, H))
POST_TINT_SURF = pg.Surface((W, H))
BG_FILTER_SURF.fill(BG_FILTER_COL)
POST_TINT_SURF.fill(POST_TINT_COL)
# halos doux (fond original)
pg.draw.circle(BG_SOFT_FOG_SURF, (70, 110, 150, 18), (int(W * 0.50), int(H * 0.55)), int(W * 0.72))
pg.draw.circle(BG_SOFT_FOG_SURF, (110, 80, 120, 12), (int(W * 0.20), int(H * 0.30)), int(W * 0.36))
pg.draw.circle(BG_SOFT_FOG_SURF, (60, 90, 140, 10), (int(W * 0.82), int(H * 0.74)), int(W * 0.34))

# Difficulte (progressive)
SCROLL_BASE = 470
SCROLL_GROWTH = 0.020
SPAWN_BASE = 290
SPAWN_MIN = 220
DENSITY_GROWTH = 0.004
DIFF_CAP = 3.0
RELIEF_DIST = 2200
RELIEF_TIME = 2.4
RELIEF_SCROLL_FAC = 0.66
RELIEF_SPAWN_FAC = 1.35
RELIEF_MAX = 3
RELIEF_SCORE_STEP = 500
AI_STEPS = 14
AI_CELL_X_MIN = 60
AI_CELL_X_MAX = 110
AI_CELL_SCROLL_FAC = 0.18
AI_COLL_COST = 1200
AI_NEAR_COST = 110
AI_DIST_COST = 0.10
AI_LANE_CHANGE_COST = 6
AI_CLOSE_WEIGHT = 1.35
AI_SAFE_LANE_BONUS = 8
AI_DEAD_END_PENALTY = 280
AI_DASH_LOOK_STEPS = 4
AI_EMERGENCY_THRESHOLD = 360

# --- Comfort Mode ---
COMFORT_MODE = True
FOCUS_BAND = GAP * 1.6
LINE_ALPHA_NEAR = 180
LINE_ALPHA_FAR  = 40
LINE_THICK_PLAY = 1

# Scanlines du menu
MENU_SCAN_SPACING = 6
MENU_SCAN_ALPHA = 10   # un peu plus doux

# Triangles
TRI_W = PLAYER_R * 2
TRI_H = PLAYER_R * 2

MAX_LINES_PER_COLUMN = 3
NEAR_T = 6
NEAR_DECAY_S = 1.0
NEAR_STEP = 0.2
NEAR_CAP = 3.0

# Lasers / Clapets
LASER_LEN = 110
LASER_DEPTH = PLAYER_R
LASER_TELE = 0.5
LASER_ACTIVE = 0.35
LASER_COOLDOWN = 0.9

CLAP_ACTIVE = 0.7
CLAP_REST = 1.2
CLAP_DEPTH = GAP

# Drones / Mines
DRONE_R = 8
MINE_R = 10
MINE_REVEAL_DIST = 300
MINE_ARM_TIME = 0.30

# Lame pivot
BLADE_ARM = 26
BLADE_SPEED = 2.2  # rad/s

# Lasers diag
DIAG_LEN = 70
DIAG_THICK = 6
DIAG_ACTIVE = 0.22
DIAG_COOL = 1.2

# Turrets / projectiles
TURRET_R = 10
TURRET_FIRE_MIN = 1.0
TURRET_FIRE_MAX = 2.2
PROJECTILE_SPEED = 420
PROJECTILE_R = 6
PROJECTILE_WARN = 0.3

# Pulse walls
PULSE_THICK = 18
PULSE_TELE = 0.5
PULSE_ACTIVE = 0.35
PULSE_COOL = 1.0

# TP
TP_R = 24
TP_CD = 0.35

DEFAULT_SEED = 1337

# ---------- Levels & Editor ----------
DIFF_LABELS = ["Facile", "Moyen", "Dur", "Extra", "Mega", "Insane", "Extreme", "AUTO"]
SIZE_LABELS = ["Petit", "Moyen", "Grand", "XL", "XXL"]
LEVEL_DB_PATH = os.path.join(os.path.dirname(base_path), ".projectx_data", "levels_db.json")
ACCOUNT_PATH = os.path.join(os.path.dirname(base_path), ".projectx_data", "account.json")

# ---------- SKINS ----------
SKINS = [
    {"name":"Classique", "req":0, "col":(20,20,20), "style":"classic"},
    {"name":"Neon Bleu", "req":200, "col":(90,180,255), "style":"classic"},
    {"name":"Crimson", "req":400, "col":(255,80,110), "style":"classic"},
    {"name":"Void Ring", "req":600, "col":(190,160,255), "style":"classic"},
    {"name":"Spectre", "req":900, "col":(160,255,200), "style":"classic"},
    {"name":"Orbite", "req":1200, "col":(255,220,120), "style":"classic"},
    {"name":"Nocturne", "req":1500, "col":(40,40,60), "style":"classic"},
    {"name":"Cyan Pulse", "req":1800, "col":(80,220,240), "style":"classic"},
    {"name":"Rose Quartz", "req":2200, "col":(240,160,200), "style":"classic"},
    {"name":"Lime Flash", "req":2600, "col":(150,255,150), "style":"classic"},
    {"name":"Amber Core", "req":3000, "col":(255,200,120), "style":"classic"},
    {"name":"Arctic", "req":3400, "col":(180,240,255), "style":"classic"},
    {"name":"Obsidienne", "req":3800, "col":(15,15,25), "style":"classic"},
    {"name":"Solaris", "req":4200, "col":(255,180,90), "style":"classic"},
]

PATCH_NOTES = [
    {
        "ver": "1.6.3",
        "date": "2025-12-06",
        "items": [
            "Menu principal: layout resserre et aligne, barre superieure retiree, icones des boutons redessinees et palette harmonisee",
            "Endless: suppression du cap 10k, vitesse lissée au-dessus pour garder un flow jouable sans coupure",
            "Notes/roadmap actualisees pour signaler la refonte du menu et la levee de la limite 10k"
        ],
    },
    {
        "ver": "1.4.5",
        "date": "2024-07-08",
        "items": [
            "Cosmetiques & QoL: unlocks de skins via succes, skins prestige, particules custom et trails dynamiques",
            "Options avancees en jeu: FPS lock, theme clair/sombre, toggle vignette/scanlines, confort affine",
            "Modes bonus actifs: Zen (pas de mort), Chaos (vitesse random + obstacles modules), Mirror, IA Only",
            "Ecran Aide plein ecran avec recap commandes/modes/options"
        ],
    },
    {
        "ver": "1.4.4",
        "date": "2024-07-07",
        "items": [
            "Parametres plein ecran avec bouton Retour et grille options (FPS/theme/scanlines/vignette/trails/modes)",
            "Modes bonus actifs: Zen, Chaos, Mirror, IA Only + toggles mirroir/IA/chaos/zen",
            "Options avancees: FPS lock, theme clair/sombre, vignette/scanlines switchables, trails dynamiques",
            "Cosmetiques a venir: skins prestige, particules custom et unlocks par succes"
        ],
    },
    {
        "ver": "1.4.3",
        "date": "2024-07-07",
        "items": [
            "Panneau Parametres aligne aux boutons (fps/theme/vignette/scanlines/trails/modes)",
            "Nouveaux modes bonus: Zen, Chaos, Mirror, IA Only",
            "Options avancées: FPS lock, theme clair/sombre, toggle vignette/scanlines",
            "Cosmetiques: trails dynamiques et prochaines skins prestige"
        ],
    },
    {
        "ver": "1.4.2",
        "date": "2024-07-06",
        "items": [
            "Refonte boutons menu: nouvelles icones (engrenage, carnet, etoile) et croix alignee",
            "Layout menu resserre au centre avec marge sup/inf plus aeree",
            "Hover plus lisible (glow) et texte/padding ajustes pour les labels longs",
            "Notes plein ecran: clipping/scroll et sections release/snapshot/roadmap"
        ],
    },
    {
        "ver": "1.4.1",
        "date": "2024-07-05",
        "items": [
            "Boutons du menu recalés (plus de débordement bas)",
            "Notes plein écran: clipping corrigé et barre de scroll alignée"
        ],
    },
    {
        "ver": "1.4.0",
        "date": "2024-07-01",
        "items": [
            "Nouveau mode Notes plein écran avec défilement",
            "Bouton Paramètres pour régler musique/SFX",
            "Interface menu retouchée (navigation claire)"
        ],
    },
    {
        "ver": "1.3.0",
        "date": "2024-06-25",
        "items": [
            "IA plus forte : grille dynamique, anticipation lasers/clapets, dash d'urgence",
            "Nouveau panneau Notes dans le menu principal",
            "Support direct pour playful_boxes.otf"
        ],
    },
    {
        "ver": "1.2.0",
        "date": "2024-06-10",
        "items": [
            "Ajout des tourelles et projectiles avertis",
            "Equilibrage des murs pulsés et des lasers diagonaux",
            "Visuels du menu retouchés (scanlines plus doux)"
        ],
    },
    {
        "ver": "1.1.0",
        "date": "2024-05-20",
        "items": [
            "Mode confort activé par défaut",
            "Nouvelles particules de traînée pour le joueur",
            "Optimisations des collisions et du spawn"
        ],
    },
]
CURRENT_VERSION = "1.6.3"
VERSION = CURRENT_VERSION

RELEASE_NOTES = [
    {
        "ver": "1.6.3",
        "date": "2025-12-06",
        "items": [
            "Menu: boutons recentres/resserres, icones restylees, palette harmonisee et barre superieure masque pour un rendu plus propre",
            "Endless: suppression du cap 10k, la vitesse se lisse au-dessus et la run continue sans soft lock",
            "Notes: section mise a jour pour refleter la refonte du menu et la levee de la limite 10k"
        ],
        "channel": "Stable",
    },
    {
        "ver": "1.6.2",
        "date": "2025-12-05",
        "items": [
            "Endless: softcap score 10k -> vitesse clamee a 1300 et plus aucun obstacle pour laisser respirer la run",
            "Notes/Roadmap: badges de canal (Release/Stable/Snapshot) homogenes sur toutes les sections",
            "Tutoriel d'accueil avec BOT-01 (voix + bulle animée, musique apres tuto) + preferenciation dans tuto.txt / toggle menu",
            "Arrieres-plans multithemes (Neo/Sunset/Lime + Aurora/Crimson/Violet) choisis aleatoirement a chaque run",
            "Playlist musique: pistes dans assets/audio/music (legacy /musi toujours lu), ordre melange au lancement",
            "Leaderboard: filtres >10k, couronnes (or/argent/bronze), badge Createur pour BibliTechLab, vue Comptes (niveaux créés/finis)",
            "Editeur: placement souris restaure, aide detaillee (fonctions avancées, touches, TP double clic)",
            "Corrections: crash editor (key sur event non KEYDOWN), refs deco audio nettoyees"
        ],
        "channel": "Stable",
    },
    {
        "ver": "1.6.1",
        "date": "2025-12-02",
        "items": [
            "Leaderboard persistant (pseudo, score, seed, hash) avec ecran dedie",
            "Quetes locales HUD en noir, bouton leaderboard dans le menu",
            "Mode entrainement toggle (seed 0, scroll reduit)"
        ],
        "channel": "Release",
    },
    {
        "ver": "1.6.0",
        "date": "2025-12-01",
        "items": [
            "Polish & QoL Pack : lisibilite (telegraphies lasers, halos nets), identite joueur (trail leger, glow), HUD quetes locales, mode entrainement seed 0/slow, fade menu->jeu",
            "Editeur: bases pour aligner/dupliquer/effacer (raccourci E), preview basse (à finaliser)",
            "Menu: glow pulsé sur boutons, fond animé discret",
            "Quetes locales persistees (quests.json), affichage HUD"
        ],
        "channel": "Stable",
    },
    {
        "ver": "1.5.2",
        "date": "2025-11-29",
        "items": [
            "Joueur par défaut noir (skin Classique) pour un contraste plus lisible sur fond clair/foncé",
            "Fond restauré (plus de teinte additive accidentelle sur le grand halo)",
            "Notes/patches enrichies et mieux structurées (version courante documentée, formats Release/Stable/Snapshot)"
        ],
        "channel": "Release",
    },
    {
        "ver": "1.5.0",
        "date": "2025-11-26",
        "items": [
            "Editeur refondu : panneaux lisibles, halo couleur par type, grille precision et apercu en direct",
            "Placement precis : mode precision (F), nudges A/D/W/S, ENTER pour poser, palette couleur pour les piques",
            "Import express : Ctrl+V dans le menu Niveaux pour coller un code base64, export toujours en un clic",
            "Aide enrichie pour l'editeur et la creation de niveaux custom"
        ],
        "channel": "Stable",
    },
    {
        "ver": "Release 1.4",
        "date": "2024-07-01",
        "items": [
            "Build stable recentree sur la lisibilite du menu",
            "Reequilibrage global apres les nouvelles tourelles",
        ],
        "channel": "Release",
    },
    {
        "ver": "Release 1.3",
        "date": "2024-06-25",
        "items": [
            "Stabilisation IA + seeds fixes pour le mode classement",
            "Compatibilite police playful_boxes sur plus de machines",
        ],
        "channel": "Release",
    },
]

SNAPSHOT_NOTES = [
    {
        "ver": "Snapshot polish-plan",
        "date": "A venir",
        "items": [
            "Lisibilite: lasers pre-telegraphes plus clairs, halos obstacles plus nets, mini ombre joueur",
            "Identite joueur: trail leger, contour net adaptatif, micro-lumiere suiveuse",
            "Menu: glow pulse lent sur icones, fade 150ms vers le jeu, fond anime discret",
            "Mode entrainement: vitesse fixe + seed 0, slow +25%, restart instant",
            "HUD + quetes: score shake au dash precis, barre invul dash, petites quetes locales",
            "Spawn/mort: invul 0.7s + fade-in depart, desintegration en 8 particules"
        ],
        "channel": "Snapshot",
    },
    {
        "ver": "Snapshot safe-endless",
        "date": "2025-12-04",
        "items": [
            "Endless: tests softcap >10k avec vitesse figée 1300 et obstacles désactivés",
            "Nettoyage deco audio expérimental (retiré)",
            "Stabilisation key events éditeur"
        ],
        "channel": "Snapshot",
    },
    {
        "ver": "1.5.1",
        "date": "2025-11-29",
        "items": [
            "Volume musique reduit par defaut, clics UI plus audibles et choisis parmi Click/Click2/Click3",
            "Connexion Compte persistante (hash + sel enregistre dans la base locale) et verification du mot de passe",
            "Panneau Compte deplacable et moins intrusif, avec statut visuel et sons de clic"
        ],
        "channel": "Snapshot",
    },
    {
        "ver": "Snapshot r4207",
        "date": "2024-07-04",
        "items": [
            "Test du dash IA plus agressif",
            "Ajustement de la densite drone/mine",
            "Premieres couleurs pour le mode plein ecran Notes",
        ],
        "channel": "Snapshot",
    },
    {
        "ver": "Snapshot r4188",
        "date": "2024-07-02",
        "items": [
            "Laser diagonaux: telegraphies plus lisibles",
            "Scanlines menus alloupees pour moins de flicker",
        ],
        "channel": "Snapshot",
    },
]

UPCOMING_NOTES = [
    {
        "ver": "Multijoueur",
        "date": "Bientot",
        "items": [
            "Matchmaking rapide et lobby amis en preparation",
            "Sync des seeds et obstacles partagee pour runs duo",
            "Alpha fermee tres bientot: reste connecte !",
        ],
    },
]
# ---------- Utils ----------
_FONT_CACHE = {}
def get_font(size, bold=True):
    font_path = None
    for p in (TITLE_FONT_PATH, TITLE_FONT_FALLBACK):
        if p and os.path.exists(p):
            font_path = p
            break
    key = (size, bold, font_path or "sys")
    f = _FONT_CACHE.get(key)
    if f is None:
        try:
            if font_path:
                f = pg.font.Font(font_path, size)
                try:
                    f.set_bold(bold)
                except Exception:
                    pass
            else:
                f = pg.font.SysFont("consolas", size, bold=bold)
        except Exception:
            f = pg.font.SysFont("consolas", size, bold=bold)
        _FONT_CACHE[key] = f
    return f

def ob_x(o):
    if hasattr(o, "xc"): return o.xc
    if hasattr(o, "x"): return o.x
    if hasattr(o, "inp"): return o.inp[0]
    return 0.0

def draw_text(surf, txt, size, x, y, align="topleft", col=FG, bold=True, shadow=False, stroke=False):
    font = get_font(size, bold=bold)
    img = font.render(txt, True, col)
    r = img.get_rect()
    setattr(r, align, (x, y))
    if shadow:
        sh = font.render(txt, True, (0,0,0))
        sr = sh.get_rect(); setattr(sr, align, (x+2, y+2))
        surf.blit(sh, sr)
    if stroke:
        for ox,oy in ((-1,0),(1,0),(0,-1),(0,1)):
            st = font.render(txt, True, (0,0,0))
            sr = st.get_rect(); setattr(sr, align, (x+ox, y+oy)); surf.blit(st, sr)
    surf.blit(img, r)

def circle_mask(r):
    s = pg.Surface((r*2, r*2), pg.SRCALPHA)
    pg.draw.circle(s, FG, (r, r), r)
    return s, pg.mask.from_surface(s)

def triangle_surface(w, h, orientation="up"):
    surf = pg.Surface((w, h), pg.SRCALPHA)
    if orientation == "up":
        pts = [(0, h), (w, h), (w//2, 0)]
    else:
        pts = [(0, 0), (w, 0), (w//2, h)]
    pg.draw.polygon(surf, FG, pts)
    return surf, pg.mask.from_surface(surf)

def rect_from_cxcywh(cx, cy, w, h):
    return pg.Rect(int(cx - w/2), int(cy - h/2), int(w), int(h))

def clamp(v, a, b):
    return a if v < a else b if v > b else v

def circle_rect_collide(cx, cy, cr, rect: pg.Rect):
    px = clamp(cx, rect.left, rect.right)
    py = clamp(cy, rect.top, rect.bottom)
    dx, dy = cx - px, cy - py
    return (dx*dx + dy*dy) <= cr*cr

def compute_lines():
    usable = H - MARGIN_TOP - MARGIN_BOT
    n_gaps = max(1, usable // GAP)
    total_gap = n_gaps * GAP
    top = (H - total_gap) // 2
    ys = [top + i*GAP for i in range(int(n_gaps)+1)]
    return ys

# Comfort-mode lines drawing
def draw_lines_comfort(surf, lines, player_y, color=FG, thick=2):
    if not COMFORT_MODE:
        for y in lines:
            pg.draw.line(surf, color, (0, int(y)), (W, int(y)), thick)
        return
    layer = pg.Surface((W, surf.get_height()), pg.SRCALPHA)
    for y in lines:
        d = abs(y - player_y)
        t = min(1.0, d / FOCUS_BAND)
        alpha = int(LINE_ALPHA_NEAR * (1.0 - t) + LINE_ALPHA_FAR * t)
        pg.draw.line(layer, (*color, alpha), (0, int(y)), (W, int(y)), thick)
    surf.blit(layer, (0, 0))

# ---------- Level storage ----------
class LevelManager:
    def __init__(self, path=LEVEL_DB_PATH):
        self.path = path
        self.data = {"levels": [], "profiles": {}, "stats": {}}
        self._ensure_dir()
        self._load()

    def _ensure_dir(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
        except Exception:
            pass

    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
            self.data.setdefault("levels", [])
            self.data.setdefault("profiles", {})
            self.data.setdefault("stats", {})
        except Exception:
            self.data = {"levels": [], "profiles": {}, "stats": {}}

    def _save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=True, indent=2)
        except Exception:
            pass

    def _hash(self, pseudo, pwd):
        h = hashlib.sha256()
        h.update(f"{pseudo}:{pwd}".encode("utf-8"))
        return h.hexdigest()

    def _new_id(self):
        return f"lvl_{int(time.time()*1000)}_{random.randint(1000,9999)}"

    def upsert_level(self, level_dict):
        if not level_dict.get("id"):
            level_dict["id"] = self._new_id()
            self.data["levels"].append(level_dict)
            is_new = True
        else:
            is_new = False
            found = False
            for i, lv in enumerate(self.data["levels"]):
                if lv.get("id") == level_dict["id"]:
                    self.data["levels"][i] = level_dict
                    found = True
                    break
            if not found:
                self.data["levels"].append(level_dict)
        pseudo = level_dict.get("author", {}).get("pseudo", "")
        pwd_hash = level_dict.get("author", {}).get("password_hash", "")
        if pseudo and pwd_hash:
            self.data["profiles"][pseudo] = pwd_hash
        if pseudo:
            self.bump_stat(pseudo, "created", 1 if is_new else 0)
        self._save()
        return level_dict["id"]

    def list_levels(self):
        return list(self.data.get("levels", []))

    def get_level(self, lvl_id):
        for lv in self.data.get("levels", []):
            if lv.get("id") == lvl_id:
                return lv
        return None

    def vote_difficulty(self, lvl_id, label):
        lv = self.get_level(lvl_id)
        if not lv or label not in DIFF_LABELS:
            return False
        votes = lv.setdefault("difficulty_votes", {k:0 for k in DIFF_LABELS})
        votes[label] = votes.get(label, 0) + 1
        lv["updated_at"] = time.time()
        self._save()
        return True

    def bump_stat(self, pseudo, key, delta=1):
        if not pseudo:
            return
        stats = self.data.setdefault("stats", {})
        st = stats.get(pseudo, {"created": 0, "finished": 0})
        st[key] = st.get(key, 0) + delta
        stats[pseudo] = st
        self._save()

    def get_stats(self, pseudo):
        if not pseudo:
            return {"created": 0, "finished": 0}
        st = self.data.get("stats", {}).get(pseudo, {})
        return {"created": st.get("created", 0), "finished": st.get("finished", 0)}

    def current_difficulty(self, lv):
        votes = lv.get("difficulty_votes", {})
        if not votes:
            return "AUTO"
        best = max(DIFF_LABELS, key=lambda k: votes.get(k, 0))
        if votes.get(best, 0) == 0:
            return "AUTO"
        return best

    def export_code(self, lvl):
        try:
            payload = json.dumps(lvl)
            b = base64.urlsafe_b64encode(payload.encode("utf-8")).decode("ascii")
            return b
        except Exception:
            return ""

    def import_code(self, code):
        try:
            raw = base64.urlsafe_b64decode(code.encode("ascii")).decode("utf-8")
            lv = json.loads(raw)
            return lv
        except Exception:
            return None

    def build_author(self, pseudo, pwd):
        return {"pseudo": pseudo, "password_hash": self._hash(pseudo, pwd or "")}

# ---------- Account ----------
class AccountManager:
    def __init__(self, path=ACCOUNT_PATH):
        self.path = path
        self._ensure_dir()
        self.profile = self._load()

    def _ensure_dir(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
        except Exception:
            pass

    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    data["pseudo"] = data.get("pseudo", "")
                    data["password_hash"] = data.get("password_hash", "")
                    data["password_salt"] = data.get("password_salt", "")
                    data["logged_in"] = bool(data.get("logged_in", False))
                    return data
        except Exception:
            pass
        # default pseudo random pour eviter les doublons evidents
        pseudo = f"Player{random.randint(1000,9999)}"
        return {"pseudo": pseudo, "password_hash": "", "password_salt": "", "logged_in": False}

    def save(self, profile):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(profile, f, ensure_ascii=True, indent=2)
            self.profile = profile
        except Exception:
            pass

    def delete(self):
        try:
            if os.path.exists(self.path):
                os.remove(self.path)
        except Exception:
            pass
        # reset to a fresh random profile
        self.profile = {"pseudo": f"Player{random.randint(1000,9999)}", "password_hash": "", "password_salt": "", "logged_in": False}

# ---------- Leaderboard ----------
class LeaderboardManager:
    def __init__(self, path=LEADERBOARD_PATH, salt=LEADERBOARD_SALT):
        self.path = path
        self.salt = salt
        self.entries = []
        self._load()

    def _load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    self.entries = json.load(f)
            # purge au-dessus de 10k (mode safe: pas d'obstacles, donc on ignore ces runs)
            self.entries = [e for e in self.entries if e.get("score", 0) < 10000]
        except Exception:
            self.entries = []

    def _save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, indent=2, ensure_ascii=True)
        except Exception:
            pass

    def _hash_score(self, pseudo, score, seed):
        h = hashlib.sha256()
        h.update(f"{pseudo}:{score}:{seed}:{self.salt}".encode("utf-8"))
        return h.hexdigest()

    def submit(self, pseudo, score, seed=0, replay_hash=None, created=0, finished=0):
        # validation basique
        if score <= 0:
            return False
        pseudo = (pseudo or "Player").strip()[:24]
        sig = self._hash_score(pseudo, int(score), seed)
        entry = {
            "pseudo": pseudo,
            "score": int(score),
            "seed": seed,
            "ts": time.time(),
            "sig": sig,
            "replay": replay_hash or "",
            "created": int(created or 0),
            "finished": int(finished or 0),
        }
        self.entries.append(entry)
        # tri + truncate
        self.entries.sort(key=lambda e: e.get("score", 0), reverse=True)
        # filtre scores safe-zone (>=10k) pour garder la compet propre
        self.entries = [e for e in self.entries if e.get("score", 0) < 10000][:LEADERBOARD_MAX]
        self._save()
        return True

    def top(self, n=20):
        return self.entries[:n]

    def valid_entries(self):
        res = []
        for e in self.entries:
            sig = self._hash_score(e.get("pseudo",""), e.get("score",0), e.get("seed",0))
            if sig == e.get("sig",""):
                res.append(e)
        return res

# ---------- Level Editor (menu) ----------
class LevelEditor:
    TYPES = [
        ("tri", "Triangles"),
        ("laser", "Laser"),
        ("clap", "Clapet"),
        ("drone", "Drone"),
        ("mine", "Mine"),
        ("turret", "Tourelle"),
        ("tp", "Portail"),
        ("pulse", "Mur pulse"),
        ("trigger", "Trigger"),
    ]

    def __init__(self, game):
        self.game = game
        self.lines = compute_lines()
        self.corr = [(self.lines[i] + self.lines[i+1]) / 2 for i in range(len(self.lines)-1)]
        self.reset()

    def reset(self):
        self.objects = []
        self.selected_idx = 0
        self.level_length = 2800
        self.cam_x = 0
        self.cam_y = 0
        self.zoom = 1.0
        self.size_idx = 0
        self.level_name = "Mon niveau"
        self.author = ""
        self.password = ""
        self.info = "Clic sur la grille pour poser des obstacles"
        self.active_field = None
        self.last_saved_id = None
        self.pending_tp = None
        self.status = ""
        self.precision_mode = False
        self.preview_x = 0
        self.preview_lane = 0
        self.preview_y = 0.0
        self.current_level_loaded = None
        self.login_mode = False
        self.login_field = "pseudo"
        self.login_pseudo = ""
        self.login_pwd = ""
        self.require_login = True
        self.bg_theme_idx = EDITOR_DEFAULT_BG_IDX
        self.speed_mul = 1.0
        self.light_mode = False
        self.test_world = None
        self.test_player = None
        self.test_trail = None
        self.test_view_surf = None
        self.test_running = False
        self.test_status = ""
        self.test_speed_mul = 1.0
        self.test_light_override = False
        self.test_score = 0.0
        self._last_draw_t = pg.time.get_ticks() / 1000.0
        self._cam_dragging = False
        self._cam_drag_last_y = 0
        self._palette_slots_cache = []
        self._palette_rect_cache = pg.Rect(0, 0, 0, 0)
        self._last_canvas_rect = None
        self._last_panel_rect = None

    def _canvas_rect(self):
        pad = 80
        w = W - pad*2
        h = int(H*0.55)
        x = pad
        y = int(H*0.26)
        return pg.Rect(x, y, w, h)

    def _panel_rect(self):
        w = int(W * 0.94)
        h = int(H * 0.88)
        r = pg.Rect(0, 0, w, h)
        r.center = (W // 2, H // 2 + 6)
        return r

    def _palette_layout(self, canvas_rect=None, panel_rect=None):
        canvas_rect = canvas_rect or self._last_canvas_rect or self._canvas_rect()
        panel_rect = panel_rect or self._last_panel_rect or self._panel_rect()
        cols = 3
        slot_w, slot_h = 108, 38
        gap_x, gap_y = 12, 10
        rows = math.ceil(len(self.TYPES) / cols)
        palette_w = cols * slot_w + (cols - 1) * gap_x + 32
        palette_h = rows * slot_h + (rows - 1) * gap_y + 78
        palette_rect = pg.Rect(canvas_rect.right - palette_w - 12, canvas_rect.top - palette_h - 12, palette_w, palette_h)
        palette_rect.y = max(int(panel_rect.top + 60), palette_rect.y)
        slots = []
        start_x = palette_rect.left + 16
        start_y = palette_rect.top + 46
        for i in range(len(self.TYPES)):
            row = i // cols
            col = i % cols
            slot = pg.Rect(start_x + col * (slot_w + gap_x), start_y + row * (slot_h + gap_y), slot_w, slot_h)
            slots.append((slot, i))
        self._palette_slots_cache = slots
        self._palette_rect_cache = palette_rect
        return palette_rect, slots

    def _palette_hit_test(self, pos):
        palette_rect, slots = self._palette_layout()
        if not palette_rect.collidepoint(pos):
            return None
        for slot, idx in slots:
            if slot.collidepoint(pos):
                return idx
        return None

    def _snap_to_grid(self):
        for o in self.objects:
            o["x"] = round(o.get("x", 0) / 10) * 10
            if "custom_y" in o:
                o["custom_y"] = self._closest_lane(o["custom_y"])
        self.status = "Objets alignes sur grille"

    def _duplicate_last(self):
        if not self.objects:
            self.status = "Rien a dupliquer"
            return
        last = dict(self.objects[-1])
        last["x"] = last.get("x", 0) + 60
        self.objects.append(last)
        self.status = "Dernier objet duplique"

    def _remove_at_mouse(self, pos):
        if not self.objects:
            return
        rect = self._canvas_rect()
        world_x = self._screen_to_dist(pos[0])
        world_y = (pos[1] - rect.top) / max(0.1, self.zoom) + rect.top + self.cam_y
        lane = self._closest_lane(world_y)
        best_idx = None; best_dx = 9999
        for i, o in enumerate(self.objects):
            if int(o.get("lane", 0)) != int(lane):
                continue
            dx = abs(o.get("x", 0) - world_x)
            if dx < best_dx and dx < 40:
                best_dx = dx; best_idx = i
        if best_idx is not None:
            self.objects.pop(best_idx)
            self.status = "Objet efface (E)"

    def _screen_to_dist(self, mx):
        rect = self._canvas_rect()
        return clamp(self.cam_x + (mx - rect.left) / max(0.1, self.zoom), 0, self.level_length)

    def _closest_lane(self, my_world):
        best = 0; best_d = 1e9
        for i, y in enumerate(self.lines):
            d = abs(my_world - y)
            if d < best_d:
                best_d = d; best = i
        return best

    def _obj_color(self, typ):
        return {
            "tri": (255, 140, 120),
            "laser": (120, 210, 255),
            "clap": (220, 220, 120),
            "drone": (140, 255, 160),
            "mine": (220, 120, 200),
            "turret": (255, 210, 120),
            "tp": (70, 150, 255),
            "pulse": (200, 120, 255),
        }.get(typ, FG)

    def _place_at(self, dist, lane):
        typ = self.TYPES[self.selected_idx][0]
        line_count = len(self.lines)
        ori = "down" if lane == 0 else "up" if lane == line_count-1 else "up"
        if typ == "tp":
            if self.pending_tp is None:
                self.pending_tp = {"x": dist, "lane": lane}
                self.status = "Portail entree place - clic/Entrer pour sortie"
                return
            entry = self.pending_tp
            obj = {"type": "tp", "x": entry["x"], "lane": entry["lane"], "dest_lane": lane, "dx": 260}
            self.objects.append(obj)
            self.pending_tp = None
            self.status = "Portail cree"
            return
        obj = {"type": typ, "x": dist, "lane": lane, "ori": ori, "custom_y": self.preview_y}
        self.objects.append(obj)
        self.status = f"{typ} ajoute (lane {lane}, x {int(dist)})"

    def _add_object(self, pos):
        rect = self._canvas_rect()
        if not rect.collidepoint(pos):
            return
        dist = self._screen_to_dist(pos[0])
        lane = self._closest_lane(pos[1])
        self.preview_x = dist
        self.preview_lane = lane
        self._place_at(dist, lane)

    def _place_preview(self):
        self._place_at(self.preview_x, self.preview_lane)

    def _handle_text_input(self, e):
        if self.active_field is None:
            return
        target = {"name": "level_name", "author": "author", "password": "password"}.get(self.active_field)
        if target is None:
            return
        cur = getattr(self, target)
        if e.key == pg.K_BACKSPACE:
            setattr(self, target, cur[:-1])
        elif e.key == pg.K_RETURN:
            self.active_field = None
        else:
            ch = e.unicode
            if ch and 32 <= ord(ch) <= 126 and len(cur) < 24:
                setattr(self, target, cur + ch)

    def _update_preview(self):
        mx, my = pg.mouse.get_pos()
        rect = self._canvas_rect()
        if rect.collidepoint((mx, my)):
            self.preview_x = self._screen_to_dist(mx)
            world_y = (my - rect.top) / max(0.1, self.zoom) + rect.top + self.cam_y
            self.preview_lane = self._closest_lane(world_y)
            self.preview_y = world_y
        else:
            self.preview_x = clamp(self.preview_x, self.cam_x, self.cam_x + rect.width / max(0.1, self.zoom))
            self.preview_lane = clamp(self.preview_lane, 0, len(self.lines)-1)
            self.preview_y = clamp(self.preview_y, rect.top + self.cam_y, rect.bottom + self.cam_y)

    def _remove_nearest(self, pos):
        if not self.objects:
            return
        rect = self._canvas_rect()
        if not rect.collidepoint(pos):
            return
        distx = self._screen_to_dist(pos[0])
        world_y = (pos[1] - rect.top) / max(0.1, self.zoom) + rect.top + self.cam_y
        lane = self._closest_lane(world_y)
        best_i = None; best_d = 1e9
        for i, obj in enumerate(self.objects):
            dx = abs(obj.get("x", 0) - distx)
            dy = abs(obj.get("custom_y", self.lines[obj.get("lane", 0)]) - world_y)
            d = dx + dy*0.25 + abs(obj.get("lane", 0) - lane)*5
            if d < best_d:
                best_d = d; best_i = i
        if best_i is not None:
            removed = self.objects.pop(best_i)
            self.status = f"Objet supprime ({removed.get('type','?')})"

    def _build_level_dict(self):
        diff_votes = {k:0 for k in DIFF_LABELS}
        active_pseudo = self.game.user_profile.get("pseudo", "") if self.game.user_profile else ""
        active_pwdhash = self.game.user_profile.get("password_hash", "") if self.game.user_profile else ""
        author = {"pseudo": active_pseudo, "password_hash": active_pwdhash}
        length = max(self.level_length, max([o["x"] for o in self.objects], default=0) + 600)
        return {
            "id": self.last_saved_id,
            "name": self.level_name or "Niveau",
            "author": author,
            "size": SIZE_LABELS[self.size_idx],
            "objects": self.objects,
            "length": length,
            "difficulty_votes": diff_votes,
            "created_at": time.time(),
            "updated_at": time.time(),
            "bg_theme": self.bg_theme_idx % len(BG_THEMES),
            "speed_mul": self.speed_mul,
            "light_mode": self.light_mode,
        }

    def _cam_pan(self, dy):
        self.cam_y = clamp(self.cam_y + dy, -800, 800)
        self.status = f"Pan Y: {self.cam_y:+.0f}px"

    def _set_zoom(self, z):
        self.zoom = clamp(z, 0.5, 2.0)
        self.status = f"Zoom x{self.zoom:.2f}"

    def save_level(self):
        if self.require_login and not (self.game.user_profile and self.game.user_profile.get("pseudo")):
            self.status = "Connexion requise pour sauvegarder"
            return
        lvl = self._build_level_dict()
        lvl_id = self.game.level_manager.upsert_level(lvl)
        # export auto sur disque pour partage simple
        try:
            with open(EXPORT_LEVEL_PATH, "w", encoding="utf-8") as f:
                json.dump(lvl, f, ensure_ascii=True, indent=2)
        except Exception:
            pass
        self.last_saved_id = lvl_id
        self.status = f"Niveau enregistre ({lvl_id})"

    def _stop_playtest(self, msg="", clear=False):
        if msg:
            self.status = msg
            self.test_status = msg
        self.test_running = False
        if clear:
            self.test_world = None
            self.test_player = None
            self.test_trail = None
            self.test_view_surf = None

    def _start_inline_playtest(self):
        lvl = self._build_level_dict()
        self.test_world = World(self.game.seed)
        self.test_world.load_custom_level(lvl)
        self.test_speed_mul = float(lvl.get("speed_mul", 1.0))
        self.test_world.scroll = SCROLL_BASE * self.test_speed_mul
        self.test_light_override = bool(lvl.get("light_mode"))
        self.test_player = Player(self.test_world.corr_centers, SKINS[self.game.skin_idx])
        self.test_player.mirror_input = False
        self.test_player.ia_only_mode = False
        self.test_trail = ParticleTrail()
        self.test_score = 0.0
        self.test_running = True
        self.test_status = "Playtest en cours (Esc stop, R/Entree relance)"
        if self.test_view_surf is None or self.test_view_surf.get_size() != (W, H):
            self.test_view_surf = pg.Surface((W, H))
        self._last_draw_t = pg.time.get_ticks() / 1000.0

    def _update_playtest(self, dt):
        if not self.test_running or not self.test_world or not self.test_player:
            return
        w = self.test_world; p = self.test_player
        w.scroll = SCROLL_BASE * self.test_speed_mul
        w.update(dt)
        p.update(dt)
        boosted = p.invulnerable() or p.spark_t > 0
        if self.test_trail:
            self.test_trail.emit(dt, p.x - p.r * 0.6, p.y, p.skin["col"], boosted)
            self.test_trail.update(dt)
        for o in list(w.obs):
            if isinstance(o, OneWayTP):
                o.collide(p)
            if isinstance(o, Turret):
                proj = o.spawn_projectile()
                if proj:
                    w.obs.append(proj)
        if any(o.near(p, p.near_mask) for o in w.obs):
            p.on_near()
        if (not p.invulnerable()) and p.alive:
            for o in w.obs:
                if not isinstance(o, OneWayTP) and o.collide(p):
                    p.alive = False
                    self.test_running = False
                    self.test_status = "Playtest: collision"
                    return
        self.test_score += (w.scroll * dt) / 10.0
        if w.custom_mode and w.world_x >= w.custom_length and p.alive:
            self.test_running = False
            self.test_status = "Playtest termine (R pour rejouer)"

    def _draw_playtest_preview(self, surf, rect, t):
        if not self.test_world or not self.test_player or not self.test_view_surf:
            return
        view = self.test_view_surf
        view.fill((0, 0, 0))
        prev_light = THEME_LIGHT
        globals()['THEME_LIGHT'] = self.light_mode or self.test_light_override
        draw_background(view, t, theme_idx=self.bg_theme_idx)
        globals()['THEME_LIGHT'] = prev_light
        self.test_world.draw(view, t, player_y=self.test_player.y)
        if self.test_trail:
            self.test_trail.draw(view)
        self.test_player.draw(view, t)
        scaled = pg.transform.smoothscale(view, (rect.width, rect.height))
        surf.blit(scaled, rect.topleft)
        pg.draw.rect(surf, BTN_BORDER, rect, 1, border_radius=8)
        status_txt = self.test_status or "Playtest pret (Entree)"
        draw_text(surf, status_txt, 14, rect.left + 8, rect.top + 8, "topleft", col=ACCENT if self.test_running else UI_DIM, bold=False)

    def playtest(self):
        if self.require_login and not (self.game.user_profile and self.game.user_profile.get("pseudo")):
            self.status = "Connexion requise pour tester"
            return
        self._start_inline_playtest()

    def load_level(self, lv):
        self.reset()
        self.last_saved_id = lv.get("id")
        self.level_name = lv.get("name", "Niveau")
        self.size_idx = SIZE_LABELS.index(lv.get("size", SIZE_LABELS[0])) if lv.get("size") in SIZE_LABELS else 0
        self.level_length = int(lv.get("length", 2800))
        self.author = lv.get("author", {}).get("pseudo", self.author)
        self.password = ""
        self.bg_theme_idx = int(lv.get("bg_theme", EDITOR_DEFAULT_BG_IDX)) % len(BG_THEMES)
        self.speed_mul = float(lv.get("speed_mul", 1.0))
        self.light_mode = bool(lv.get("light_mode", False))
        self.objects = lv.get("objects", [])
        if self.objects:
            self.preview_x = self.objects[-1].get("x", 0)
            self.preview_lane = self.objects[-1].get("lane", 0)
            self.preview_y = self.objects[-1].get("custom_y", self.corr[self.preview_lane] if self.preview_lane < len(self.corr) else self.corr[0])
        self.current_level_loaded = lv.get("id")
        self.status = "Edition du niveau charge"

    def handle_event(self, e):
        if self.test_running:
            if e.type == pg.KEYDOWN:
                if e.key == pg.K_ESCAPE:
                    self._stop_playtest("Playtest interrompu")
                elif e.key in (pg.K_RETURN, pg.K_SPACE, pg.K_r):
                    self.playtest()
                return
            if e.type in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP):
                return
        elif (self.test_world and e.type == pg.KEYDOWN):
            if e.key == pg.K_ESCAPE:
                self._stop_playtest("Playtest ferme")
                return
            if e.key in (pg.K_RETURN, pg.K_SPACE, pg.K_r):
                self.playtest()
                return
        if e.type == pg.KEYDOWN and self.active_field:
            self._handle_text_input(e); return
        if e.type == pg.KEYDOWN:
            if e.key == pg.K_ESCAPE:
                self.game.state = "menu"
            elif e.key == pg.K_TAB:
                order = ["name", "author", "password"]
                if self.active_field is None:
                    self.active_field = "name"
                else:
                    idx = order.index(self.active_field)
                    self.active_field = order[(idx+1)%len(order)]
            elif e.key == pg.K_n:
                self.active_field = "name"
            elif e.key == pg.K_a:
                self.active_field = "author"
            elif e.key == pg.K_p:
                self.active_field = "password"
            elif e.key == pg.K_t:
                self.size_idx = (self.size_idx + 1) % len(SIZE_LABELS)
            elif e.key == pg.K_s:
                self.save_level()
            elif e.key == pg.K_f:
                self.precision_mode = not self.precision_mode
                self.status = "Precision ON" if self.precision_mode else "Precision OFF"
            elif e.key == pg.K_b:
                self.bg_theme_idx = (self.bg_theme_idx + 1) % len(BG_THEMES)
                self.status = f"Theme: {self.bg_theme_idx}"
            elif e.key == pg.K_v:
                self.bg_theme_idx = (self.bg_theme_idx - 1) % len(BG_THEMES)
                self.status = f"Theme: {self.bg_theme_idx}"
            elif e.key == pg.K_MINUS:
                self.speed_mul = max(0.5, self.speed_mul - 0.1)
                self.status = f"Vitesse x{self.speed_mul:.1f}"
            elif e.key == pg.K_EQUALS or e.key == pg.K_PLUS:
                self.speed_mul = min(1.8, self.speed_mul + 0.1)
                self.status = f"Vitesse x{self.speed_mul:.1f}"
            elif e.key == pg.K_h:
                self.light_mode = not self.light_mode
                self.status = "Light mode ON" if self.light_mode else "Light mode OFF"
            elif e.key == pg.K_BACKSPACE:
                if self.objects:
                    self.objects.pop()
                    self.status = "Dernier objet supprime"
            elif e.key == pg.K_DELETE:
                self.objects = []; self.status = "Grille vide"
            elif e.key == pg.K_g:
                self._snap_to_grid()
            elif e.key == pg.K_y:
                self._duplicate_last()
            elif e.key == pg.K_e:
                self._remove_at_mouse(pg.mouse.get_pos())
            elif e.key == pg.K_RETURN:
                if self.precision_mode:
                    self._place_preview()
                else:
                    self.playtest()
            elif e.key in (pg.K_LEFT, pg.K_q) and (not self.precision_mode):
                self.cam_x = clamp(self.cam_x - 180, 0, max(0, self.level_length - self._canvas_rect().width))
            elif e.key in (pg.K_RIGHT, pg.K_d) and (not self.precision_mode):
                self.cam_x = clamp(self.cam_x + 180, 0, max(0, self.level_length - self._canvas_rect().width))
            elif e.key in (pg.K_LEFTBRACKET,):
                self.level_length = max(800, self.level_length - 200)
            elif e.key in (pg.K_RIGHTBRACKET,):
                self.level_length = min(6000, self.level_length + 200)
            elif self.precision_mode and e.key in (pg.K_a, pg.K_d, pg.K_w, pg.K_s):
                step = 10 if e.key in (pg.K_a, pg.K_d) else 1
                if e.key == pg.K_a:
                    self.preview_x = max(0, self.preview_x - step)
                elif e.key == pg.K_d:
                    self.preview_x = min(self.level_length, self.preview_x + step)
                elif e.key == pg.K_w:
                    rect = self._canvas_rect()
                    self.preview_y = max(rect.top + self.cam_y, self.preview_y - 4)
                    self.preview_lane = self._closest_lane(self.preview_y)
                elif e.key == pg.K_s:
                    rect = self._canvas_rect()
                    self.preview_y = min(rect.bottom + self.cam_y, self.preview_y + 4)
                    self.preview_lane = self._closest_lane(self.preview_y)
            else:
                for i in range(len(self.TYPES)):
                    if e.key == getattr(pg, f"K_{i+1}", None):
                        self.selected_idx = i
                        self.pending_tp = None
                        self.status = f"Type: {self.TYPES[i][1]}"
                        break
        elif e.type == pg.MOUSEBUTTONDOWN:
            if (pg.key.get_mods() & pg.KMOD_CTRL):
                self._cam_dragging = True
                self._cam_drag_last_y = e.pos[1]
                return
            if e.button == 1:
                hit_idx = self._palette_hit_test(e.pos)
                if hit_idx is not None:
                    self.selected_idx = hit_idx
                    self.pending_tp = None
                    self.status = f"Type: {self.TYPES[hit_idx][1]}"
                    return
                self._add_object(e.pos)
            elif e.button == 3:
                self._remove_nearest(e.pos)
        elif e.type == pg.MOUSEBUTTONUP:
            self._cam_dragging = False
        elif e.type == pg.MOUSEMOTION:
            if getattr(self, "_cam_dragging", False):
                dy = e.pos[1] - getattr(self, "_cam_drag_last_y", e.pos[1])
                self._cam_drag_last_y = e.pos[1]
                self._cam_pan(dy)
        elif e.type == pg.MOUSEWHEEL:
            if (pg.key.get_mods() & pg.KMOD_CTRL):
                self._set_zoom(self.zoom + e.y * 0.1)

    def draw(self, surf):
        t = pg.time.get_ticks()/1000.0
        dt = clamp(t - getattr(self, "_last_draw_t", t), 0.0, 0.05)
        self._last_draw_t = t
        if self.test_running:
            self._update_playtest(dt)
        self._update_preview()
        prev_light = THEME_LIGHT
        globals()['THEME_LIGHT'] = self.light_mode
        draw_background(surf, t, theme_idx=self.bg_theme_idx)
        globals()['THEME_LIGHT'] = prev_light

        # Overlay halos
        for ox, oy, rad, col in [(W*0.22, H*0.18, 220, (80, 200, 255, 60)), (W*0.78, H*0.24, 200, (255, 160, 210, 50)), (W*0.55, H*0.70, 280, (120, 90, 255, 40))]:
            pg.draw.circle(surf, col, (int(ox), int(oy)), rad)

        pr = self._panel_rect()
        self._last_panel_rect = pr
        panel = make_panel(pr.width, pr.height, alpha=230)
        surf.blit(panel, pr.topleft)

        header_y = pr.top + 10
        draw_text(surf, "Editeur de niveaux", 46, pr.centerx, header_y, "midtop", shadow=True, stroke=True)

        # Metadata cards (pseudo auto)
        meta_y = header_y + 54
        meta_x = pr.left + 20
        meta_band = pg.Rect(meta_x - 10, meta_y - 6, pr.width * 0.50, 96)
        pg.draw.rect(surf, (10, 14, 24, 230), meta_band, border_radius=10)
        line_h = 22
        user_pseudo = self.game.user_profile.get("pseudo", "") if self.game.user_profile else ""
        meta = [
            f"Nom (N/Tab) : {self.level_name}",
            f"Compte : {user_pseudo or 'non connecte'}",
            f"Taille (T) : {SIZE_LABELS[self.size_idx]}",
            f"Longueur [{int(self.level_length)}]  <[ / ]> pour ajuster",
        ]
        for i, txt in enumerate(meta):
            col = FG if i == 0 else UI_DIM
            draw_text(surf, txt, 18, meta_x, meta_y + i*line_h, "topleft", col=col, bold=(i==0))

        rect = self._canvas_rect()
        rect.y = meta_band.bottom + 16
        self._last_canvas_rect = rect
        pg.draw.rect(surf, (8, 10, 16), rect, border_radius=14)
        pg.draw.rect(surf, BTN_BORDER, rect, width=2, border_radius=14)

        # canvas clip pour la grille/objets
        canvas = pg.Surface((rect.width, rect.height), pg.SRCALPHA)

        # timeline and grid teinte par la couleur du type selectionne
        tint = self._obj_color(self.TYPES[self.selected_idx][0])
        tint_dim = (tint[0]//2 + 20, tint[1]//2 + 20, tint[2]//2 + 20)
        for x in range(0, int(self.level_length)+1, 200):
            # work in local space
            sx = (x - self.cam_x) * self.zoom
            if 0 <= sx <= rect.width:
                pg.draw.line(canvas, (*tint_dim, 140), (int(sx), 8), (int(sx), rect.height-8), 1)
                draw_text(canvas, str(x), 12, int(sx), 8, "midtop", col=(220,220,220), bold=False)
        for y in self.lines:
            ly = int((y - rect.top - self.cam_y) * self.zoom)
            if 0 <= ly <= rect.height:
                pg.draw.line(canvas, (*tint_dim, 120), (0, ly), (rect.width, ly), 1)

        # objects and preview on clipped canvas
        for obj in self.objects:
            sx = (obj["x"] - self.cam_x) * self.zoom
            if sx < -80 or sx > rect.width+80:
                continue
            ly_abs = obj.get("custom_y")
            if ly_abs is None:
                ly_abs = self.lines[obj["lane"]] if obj["type"] in ("tri","laser") else self.corr[obj["lane"]] if obj["type"] in ("clap","drone","mine","turret","tp","pulse") else self.lines[obj["lane"]]
            ly = (ly_abs - rect.top - self.cam_y) * self.zoom
            col = self._obj_color(obj["type"])
            if obj["type"] == "tri":
                s = 8 * self.zoom
                h = 14 * self.zoom
                pg.draw.polygon(canvas, col, [(sx-s, ly), (sx+s, ly), (sx, ly - h if obj.get("ori","up")=="up" else ly + h)])
            elif obj["type"] == "laser":
                pg.draw.line(canvas, col, (sx-18*self.zoom, ly), (sx+18*self.zoom, ly), max(1, int(3*self.zoom)))
            elif obj["type"] == "clap":
                pg.draw.rect(canvas, col, (sx-14*self.zoom, ly-10*self.zoom, 28*self.zoom, 20*self.zoom), border_radius=int(6*self.zoom))
            elif obj["type"] == "drone":
                pg.draw.circle(canvas, col, (int(sx), int(ly)), max(2, int(8*self.zoom)), max(1, int(2*self.zoom)))
            elif obj["type"] == "mine":
                pg.draw.circle(canvas, col, (int(sx), int(ly)), max(2, int(10*self.zoom)), max(1, int(self.zoom)))
            elif obj["type"] == "turret":
                pg.draw.rect(canvas, col, (sx-10*self.zoom, ly-10*self.zoom, 20*self.zoom, 20*self.zoom), border_radius=int(4*self.zoom))
            elif obj["type"] == "tp":
                pg.draw.circle(canvas, TP_COL, (int(sx), int(ly)), max(3, int(12*self.zoom)), max(1, int(2*self.zoom)))
                dest_lane = obj.get("dest_lane", obj["lane"])
                dy = (self.corr[dest_lane] - rect.top - self.cam_y) * self.zoom
                dx = obj.get("dx", 240) * self.zoom
                pg.draw.circle(canvas, (90, 180, 255), (int(sx + dx), int(dy)), max(2, int(10*self.zoom)), max(1, int(self.zoom)))
                pg.draw.line(canvas, (90,180,255), (int(sx), int(ly)), (int(sx + dx), int(dy)), max(1, int(self.zoom)))
            elif obj["type"] == "pulse":
                pg.draw.rect(canvas, col, (sx-10*self.zoom, 12, 20*self.zoom, rect.height-24), max(1, int(2*self.zoom)), border_radius=int(6*self.zoom))

        # preview ghost
        ghost_x = (self.preview_x - self.cam_x) * self.zoom
        ghost_lane_y = (self.preview_y if self.precision_mode else (self.lines[self.preview_lane] if self.preview_lane < len(self.lines) else self.lines[-1])) - rect.top - self.cam_y
        ghost_lane_y *= self.zoom
        ghost_col = self._obj_color(self.TYPES[self.selected_idx][0])
        if -20 <= ghost_x <= rect.width+20:
            pg.draw.line(canvas, (*ghost_col, 120), (ghost_x, 0), (ghost_x, rect.height), 1)
            pg.draw.line(canvas, (*ghost_col, 120), (0, ghost_lane_y), (rect.width, ghost_lane_y), 1)
            pg.draw.circle(canvas, (*ghost_col, 160), (int(ghost_x), int(ghost_lane_y)), 6, 2)

        # blit clipped canvas
        surf.blit(canvas, rect.topleft)

        # Inline playtest preview (scaled)
        test_rect = pg.Rect(rect.right - 332, rect.top + 16, 320, 180)
        if self.test_world:
            pg.draw.rect(surf, (10, 12, 18, 200), test_rect, border_radius=10)
            self._draw_playtest_preview(surf, test_rect, t)

        # Palette bar (draw after grid, anchored top-right of rect)
        palette_rect, palette_slots = self._palette_layout(rect, pr)
        pg.draw.rect(surf, (4, 6, 10, 140), palette_rect.inflate(8, 10), border_radius=14)
        pg.draw.rect(surf, (16, 18, 26, 235), palette_rect, border_radius=12)
        pg.draw.rect(surf, (70, 120, 200, 30), palette_rect.inflate(-6, -6), border_radius=10)
        pg.draw.rect(surf, BTN_BORDER, palette_rect, 2, border_radius=12)
        draw_text(surf, f"Palette (1-{len(self.TYPES)})", 19, palette_rect.left + 16, palette_rect.top + 10, "topleft", col=FG, bold=True)
        draw_text(surf, "Clic pour choisir un element", 13, palette_rect.left + 16, palette_rect.top + 30, "topleft", col=UI_DIM, bold=False)
        mouse_pos = pg.mouse.get_pos()
        for slot, i in palette_slots:
            typ, label = self.TYPES[i]
            col = self._obj_color(typ)
            active = (i == self.selected_idx)
            hovered = slot.collidepoint(mouse_pos)
            bg_alpha = 120 if active else 70
            if hovered and not active:
                bg_alpha = 95
            glow_col = (*col, 34 if active or hovered else 18)
            pg.draw.rect(surf, glow_col, slot.inflate(10, 10), border_radius=12)
            pg.draw.rect(surf, (*col, bg_alpha), slot, border_radius=9)
            pg.draw.rect(surf, col, slot, 2 if active else 1, border_radius=9)
            outline_col = tuple(min(255, c + 60) for c in col)
            pg.draw.rect(surf, outline_col, slot.inflate(4, 4), 1, border_radius=10)
            badge = pg.Rect(slot.right - 22, slot.top + 6, 16, 16)
            pg.draw.rect(surf, (8, 10, 16, 220), badge, border_radius=6)
            draw_text(surf, str(i+1), 12, badge.centerx, badge.centery-1, "center", col=FG if active or hovered else UI_DIM, bold=True)
            label_col = FG if active or hovered else UI_DIM
            draw_text(surf, label, 15, slot.left + 12, slot.centery-8, "topleft", col=label_col, bold=active)
            detail_col = tuple(min(255, c + 80) for c in col)
            draw_text(surf, typ.upper(), 12, slot.left + 12, slot.centery+6, "topleft", col=detail_col, bold=False)

        info_y = rect.bottom + 12
        info_band = pg.Rect(pr.left + 8, info_y - 6, pr.width - 16, 46)
        pg.draw.rect(surf, (10, 12, 18, 220), info_band, border_radius=10)
        precision_txt = "Precision ON (A/D/W/S + ENTREE)" if self.precision_mode else "Precision OFF (F)"
        draw_text(surf, f"{precision_txt} | Type actif: {self.TYPES[self.selected_idx][1]} (1-{len(self.TYPES)}) | Clic pour poser | Entree/R: playtest inline | S: sauvegarder | Esc: stop test/menu", 16, info_band.left + 10, info_band.top + 6, "topleft", col=UI_DIM, bold=False)
        draw_text(surf, self.status or self.info, 18, info_band.left + 10, info_band.top + 24, "topleft", col=ACCENT, bold=False)
        if self.current_level_loaded:
            draw_text(surf, f"Edition: {self.current_level_loaded}", 14, pr.left + 12, info_y + 44, "topleft", col=UI_DIM, bold=False)
        # preview basse
        preview_band = pg.Rect(pr.left + 8, info_y + 60, pr.width - 16, 34)
        pg.draw.rect(surf, (8, 10, 14, 220), preview_band, border_radius=10)
        tips = f"Theme B/V: {self.bg_theme_idx} (Noir defaut) | Vitesse +/-: x{self.speed_mul:.1f} | Light (H): {'ON' if self.light_mode else 'OFF'} | Playtest: Entree/R lance, Esc stop | G: grille | Y: dupliquer | E: effacer | Preview lane: {self.preview_lane}"
        draw_text(surf, tips, 14, preview_band.left + 10, preview_band.centery-8, "topleft", col=UI_DIM, bold=False)

        if self.active_field:
            y_map = {"name": meta_y, "author": meta_y+line_h, "password": meta_y+2*line_h}
            y = y_map.get(self.active_field)
            if y:
                pg.draw.line(surf, ACCENT, (meta_x-2, y+18), (meta_x+240, y+18), 2)


# ---------- UI helpers ----------
def make_panel(w, h, alpha=210):
    s = pg.Surface((w, h), pg.SRCALPHA)
    base_col = (18, 20, 26, alpha)
    top_glow = (60, 80, 120, max(0, alpha - 100))
    pg.draw.rect(s, base_col, (0, 0, w, h), border_radius=14)
    pg.draw.rect(s, top_glow, (0, 0, w, h // 3), border_radius=14)
    pg.draw.rect(s, BTN_BORDER, (0, 0, w, h), width=2, border_radius=14)
    return s

def make_vignette(w, h):
    v = pg.Surface((w, h), pg.SRCALPHA)
    step = 8
    for i in range(0, min(w, h)//2, step):
        a = int(6 + 240 * (i / (min(w, h)//2))**2 * 0.08)
        pg.draw.rect(v, (0, 0, 0, a), (i, i, w - 2*i, h - 2*i), width=step)
    return v

def draw_scanlines(surf, spacing=4, alpha=28, clip_rect=None):
    sl = pg.Surface((surf.get_width(), surf.get_height()), pg.SRCALPHA)
    for y in range(0, surf.get_height(), spacing*2):
        pg.draw.line(sl, (255, 255, 255, alpha), (0, y), (surf.get_width(), y))
    if clip_rect:
        # on "efface" autour de la zone pour ne pas gener la lisibilite
        mask = pg.Surface((surf.get_width(), surf.get_height()), pg.SRCALPHA)
        mask.blit(sl, (0,0))
        pg.draw.rect(mask, (0,0,0,0), clip_rect)
        surf.blit(mask, (0,0))
    else:
        surf.blit(sl, (0, 0))


def draw_background(surf, t, theme_idx=0):
    theme = BG_THEMES[theme_idx % len(BG_THEMES)]
    top_base, bot_base = (BG_TOP_LIGHT, BG_BOT_LIGHT) if THEME_LIGHT else (theme["top"], theme["bot"])
    grad = pg.Surface((1, 2))
    top = tuple(clamp(top_base[i] + int(7*math.sin(t*0.16 + i)), 0, 255) for i in range(3))
    bot = tuple(clamp(bot_base[i] + int(10*math.sin(t*0.12 + i*0.7)), 0, 255) for i in range(3))
    grad.set_at((0, 0), top); grad.set_at((0, 1), bot)
    pg.transform.smoothscale(grad, (W, H), BG_BASE_SURF)
    surf.blit(BG_BASE_SURF, (0, 0))
    BG_GLOW_SURF.fill((0, 0, 0, 0))
    halos = theme.get("halos", [])
    for x, y, r, col in halos:
        px = W * x + math.sin(t*0.35 + x) * 26
        py = H * y + math.cos(t*0.28 + y) * 22
        pg.draw.circle(BG_GLOW_SURF, col, (int(px), int(py)), int(r))
    surf.blit(BG_GLOW_SURF, (0, 0), special_flags=pg.BLEND_ADD)
    surf.blit(BG_SOFT_FOG_SURF, (0, 0), special_flags=pg.BLEND_RGBA_ADD)
    surf.blit(BG_FILTER_SURF, (0, 0), special_flags=pg.BLEND_RGBA_MULT)

def _make_grain_surface():
    w, h = max(1, W // 6), max(1, H // 6)
    s = pg.Surface((w, h), pg.SRCALPHA)
    dots = int(w * h * 0.05)
    for _ in range(dots):
        val = random.randint(70, 190)
        s.set_at((random.randrange(w), random.randrange(h)), (val, val, val, random.randint(30, 90)))
    return s

def _post_grain_layer(t):
    last = getattr(_post_grain_layer, "last", -999)
    buf = getattr(_post_grain_layer, "buf", None)
    if buf is None or (t - last) > POST_GRAIN_REFRESH:
        small = _make_grain_surface()
        buf = pg.transform.smoothscale(small, (W, H))
        buf.set_alpha(POST_GRAIN_ALPHA)
        _post_grain_layer.buf = buf
        _post_grain_layer.last = t
    return buf

def apply_post_fx(surf, t, strength=1.0):
    # Post-processing désactivé (demande utilisateur).
    return


class Button:
    def __init__(self, rect, text, on_click, icon="none"):
        self.rect = pg.Rect(rect)
        self.text = text
        self.on_click = on_click
        self.hover = False
        self._font = pg.font.SysFont("consolas", 26, bold=True)
        self.icon = icon  # "play","dice","quit","skin","left","right","select","back"
        self.click_cb = None  # callback sonore

    def update(self, mouse_pos):
        self.hover = self.rect.collidepoint(mouse_pos)

    def handle_event(self, e):
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and self.hover:
            if self.click_cb:
                self.click_cb()
            self.on_click()

    def _draw_icon(self, surf, area):
        cx, cy = area.center
        accent_main = ACCENT if self.hover else tuple(int(c * 0.78) for c in ACCENT)
        main_col = accent_main
        dim_col = UI_DIM
        if self.icon == "play":
            w,h = 18,20
            pg.draw.circle(surf, (*main_col, 80), (cx, cy), h//2 + 6, 2)
            pts = [(cx - w//3, cy - h//2), (cx - w//3, cy + h//2), (cx + w//2, cy)]
            pg.draw.polygon(surf, main_col, pts)
        elif self.icon == "dice":
            r = pg.Rect(0,0,26,26); r.center = (cx,cy)
            pg.draw.rect(surf, (*main_col, 16), r.inflate(4,4), 0, border_radius=8)
            pg.draw.rect(surf, main_col, r, 2, border_radius=6)
            for dx,dy in [(-6,-6),(6,-6),(-6,6),(6,6),(0,0)]:
                pg.draw.circle(surf, main_col, (r.centerx+dx, r.centery+dy), 3)
        elif self.icon == "quit":
            size = 14
            pg.draw.circle(surf, (*ACCENT_ALT, 80), (cx, cy), size+2, 2)
            pg.draw.line(surf, main_col, (cx-size, cy-size), (cx+size, cy+size), 3)
            pg.draw.line(surf, main_col, (cx+size, cy-size), (cx-size, cy+size), 3)
        elif self.icon == "skin":
            w,h = 28,20
            pg.draw.polygon(surf, main_col, [(cx-w//2,cy-h//2),(cx-w//6,cy-h//2),(cx,cy-h//3),
                                             (cx+w//6,cy-h//2),(cx+w//2,cy-h//2),
                                             (cx+w//3,cy+h//2),(cx-w//3,cy+h//2)], 2)
            pg.draw.circle(surf, main_col, (cx, cy+2), 3)
        elif self.icon == "left":
            pg.draw.polygon(surf, main_col, [(cx+8,cy-12),(cx-8,cy),(cx+8,cy+12)])
        elif self.icon == "right":
            pg.draw.polygon(surf, main_col, [(cx-8,cy-12),(cx+8,cy),(cx-8,cy+12)])
        elif self.icon == "gear":
            r = 12
            for i in range(6):
                ang = math.tau * i / 6
                ox = math.cos(ang) * (r + 3)
                oy = math.sin(ang) * (r + 3)
                pg.draw.rect(surf, main_col, (cx + ox - 3, cy + oy - 3, 6, 6), border_radius=2)
            pg.draw.circle(surf, main_col, (cx, cy), r, 2)
            pg.draw.circle(surf, ACCENT, (cx, cy), 5, 0)
        elif self.icon == "note":
            w,h = 22,26
            rect = pg.Rect(0,0,w,h); rect.center = (cx,cy)
            pg.draw.rect(surf, main_col, rect, 2, border_radius=4)
            fold = pg.Rect(rect.right-10, rect.top, 10, 10)
            pg.draw.polygon(surf, (*ACCENT_ALT, 160), [(fold.left, fold.top+2),(fold.right-2, fold.top+2),(fold.right-2, fold.bottom-2)])
            pg.draw.line(surf, main_col, (rect.left+4, rect.top+8), (rect.right-12, rect.top+8), 2)
            pg.draw.line(surf, main_col, (rect.left+4, rect.centery), (rect.right-12, rect.centery), 2)
            pg.draw.circle(surf, ACCENT, (rect.right-8, rect.top+6), 3)
        elif self.icon == "star":
            pts = []
            for i in range(5):
                ang = math.tau * i / 5 - math.pi/2
                r1 = 11; r2 = 5
                pts.append((cx + math.cos(ang)*r1, cy + math.sin(ang)*r1))
                ang += math.tau / 10
                pts.append((cx + math.cos(ang)*r2, cy + math.sin(ang)*r2))
            pg.draw.polygon(surf, main_col, pts, 0)
            pg.draw.circle(surf, (*ACCENT_ALT, 120), (cx, cy), 14, 2)
        elif self.icon == "help":
            pg.draw.circle(surf, main_col, (cx, cy), 12, 2)
            pg.draw.circle(surf, (*ACCENT, 80), (cx, cy), 14, 1)
            font = pg.font.SysFont("consolas", 18, bold=True)
            img = font.render("?", True, main_col)
            r = img.get_rect(center=(cx, cy))
            surf.blit(img, r)
        elif self.icon == "select":
            pg.draw.circle(surf, main_col, (cx,cy), 11, 2)
            pg.draw.circle(surf, ACCENT, (cx,cy), 5)
        elif self.icon == "back":
            pg.draw.polygon(surf, main_col, [(cx+10,cy-10),(cx-6,cy),(cx+10,cy+10)], 0)
            pg.draw.circle(surf, (*dim_col, 80), (cx+6, cy), 10, 1)

    def draw(self, surf):
        layer = pg.Surface((self.rect.width, self.rect.height), pg.SRCALPHA)
        base_col = BTN_BG_HOVER if self.hover else BTN_BG
        pg.draw.rect(layer, base_col, (0, 0, self.rect.width, self.rect.height), border_radius=14)
        gloss = pg.Surface((self.rect.width, self.rect.height//2), pg.SRCALPHA)
        gloss.fill((255, 255, 255, 16 if self.hover else 10))
        layer.blit(gloss, (0, 0))
        glow = pg.Surface((self.rect.width, self.rect.height), pg.SRCALPHA)
        pg.draw.rect(glow, (*ACCENT, 26 if self.hover else 12), glow.get_rect(), border_radius=16)
        layer.blit(glow, (0, 0), special_flags=pg.BLEND_ADD)
        pg.draw.rect(layer, BTN_BORDER, (0, 0, self.rect.width, self.rect.height), width=1, border_radius=14)
        cy = self.rect.height // 2
        icon_rect = pg.Rect(14, cy-14, 30, 28)
        self._draw_icon(layer, icon_rect)
        img = self._font.render(self.text, True, FG)
        r = img.get_rect(midleft=(icon_rect.right + 14, cy))
        layer.blit(img, r)
        surf.blit(layer, self.rect.topleft)

# ---------- Tutorial bubble ----------
def _draw_robot_face(surf, center, r=28, mouth_scale=1.0, eye_scale=1.0):
    x, y = center
    pg.draw.circle(surf, (30, 40, 60, 220), (x, y), r+4)
    pg.draw.circle(surf, (80, 140, 220), (x, y), r)
    pg.draw.circle(surf, (240, 240, 240), (x-8, y-4), int(8*eye_scale))
    pg.draw.circle(surf, (240, 240, 240), (x+10, y-2), int(10*eye_scale))
    pg.draw.circle(surf, (30, 50, 90), (x-8, y-4), int(3*eye_scale))
    pg.draw.circle(surf, (30, 50, 90), (x+10, y-2), int(4*eye_scale))
    pg.draw.rect(surf, (20, 30, 40), (x-16, y+12, 32, int(10*mouth_scale)), border_radius=4)

# ---------- Base obstacle ----------
class Ob:
    def update(self, dt, scroll): ...
    def draw(self, surf, t): ...
    def alive(self): return True
    def collide(self, player): return False
    def near(self, player, near_mask): return False

# ---------- Triangles ----------
class SpikeTri(Ob):
    def __init__(self, x, line_y, line_idx, orientation):
        self.cx = float(x); self.y_line = float(line_y); self.line_idx = line_idx
        self.ori = orientation
        self.r = PLAYER_R
        self.w = self.h = self.r * 2
        self.surf = pg.Surface((self.w, self.h), pg.SRCALPHA)
        pg.draw.circle(self.surf, SPIKE_COL, (self.r, self.r), self.r)
        self.mask = pg.mask.from_surface(self.surf)
        self.cy = self.y_line - self.r if self.ori == "up" else self.y_line + self.r
        self.bltx = self.cx - self.r
        self.blty = self.cy - self.r
    def update(self, dt, scroll):
        self.cx -= scroll*dt
        self.bltx = self.cx - self.r
        self.blty = self.cy - self.r
    def alive(self): return self.cx + self.r > -80
    def draw(self, surf, t):
        surf.blit(self.surf, (int(self.bltx), int(self.blty)))
    def _overlap_mask(self, player_mask, player_rect):
        offx = int(player_rect.left - self.bltx); offy = int(player_rect.top - self.blty)
        return self.mask.overlap(player_mask, (offx, offy)) is not None
    def collide(self, player): return self._overlap_mask(player.circle_mask, player.rect())
    def near(self, player, near_mask):
        if self.collide(player): return False
        return self._overlap_mask(near_mask, player.near_rect())

class SlidingSpike(SpikeTri):
    def __init__(self, x, line_y, line_idx, orientation, amp=20, speed=1.4, phase=0.0):
        super().__init__(x, line_y, line_idx, orientation)
        self.amp = amp; self.speed = speed; self.phase = phase
        self.base_x = self.cx
    def update(self, dt, scroll):
        self.base_x -= scroll*dt
        self.phase += self.speed*dt
        loc = math.sin(self.phase) * self.amp
        self.cx = self.base_x + loc
        self.bltx = self.cx - self.r
        self.blty = self.cy - self.r

# ---------- Double triangles helper ----------
def spawn_double_triangles(world, xbase, lines):
    if len(lines) < 3: return []
    li = random.randint(1, len(lines)-2)
    objs = []
    objs.append(SpikeTri(xbase, lines[li], li, "up"))
    objs.append(SpikeTri(xbase + random.randint(40, 80), lines[li-1], li-1, "down"))
    return objs

# ---------- Blade pivot ----------
class BladePivot(Ob):
    def __init__(self, x, line_y, line_idx, phase=0.0):
        self.cx = float(x); self.cy = float(line_y); self.line_idx = line_idx; self.phase = phase
        self.w = TRI_W; self.h = TRI_H
        self.base_surf, self.base_mask = triangle_surface(self.w, self.h, "up")
        side = int(max(self.w, self.h)*1.6)
        self.canvas = pg.Surface((side, side), pg.SRCALPHA)
        self.canvas.blit(self.base_surf, ((side-self.w)//2, (side-self.h)//2))
        self.canvas_mask = pg.mask.from_surface(self.canvas)
        self.angle = 0.0; self.end_pos = (self.cx, self.cy)
        self._rot_surf = self.canvas; self._rot_mask = self.canvas_mask
        self.rect_blit = self._rot_surf.get_rect(center=(int(self.cx), int(self.cy)))
    def update(self, dt, scroll):
        self.cx -= scroll*dt
        self.angle = math.sin(pg.time.get_ticks()*0.001*BLADE_SPEED + self.phase) * 70
        rad = math.radians(self.angle - 90)
        ex = self.cx + math.cos(rad)*BLADE_ARM
        ey = self.cy + math.sin(rad)*BLADE_ARM
        self.end_pos = (ex, ey)
        self._rot_surf = pg.transform.rotate(self.canvas, self.angle)
        self._rot_mask = pg.mask.from_surface(self._rot_surf)
        self.rect_blit = self._rot_surf.get_rect(center=(int(ex), int(ey)))
    def alive(self): return self.rect_blit.right > -80
    def draw(self, surf, t):
        pg.draw.line(surf, FG, (int(self.cx), int(self.cy)), (int(self.end_pos[0]), int(self.end_pos[1])), 2)
        surf.blit(self._rot_surf, self.rect_blit.topleft)
    def collide(self, player):
        off = (int(player.rect().left - self.rect_blit.left), int(player.rect().top - self.rect_blit.top))
        return self._rot_mask.overlap(player.circle_mask, off) is not None
    def near(self, player, near_mask):
        if self.collide(player): return False
        off = (int(player.near_rect().left - self.rect_blit.left), int(player.near_rect().top - self.rect_blit.top))
        return self._rot_mask.overlap(near_mask, off) is not None

# ---------- Lasers de ligne ----------
class LaserSegment(Ob):
    def __init__(self, xcenter, line_y, line_idx, orientation, length=LASER_LEN):
        self.xc = float(xcenter); self.y_line = float(line_y); self.line_idx = line_idx
        self.ori = orientation; self.len = length
        self.state = "tele"; self.timer = LASER_TELE
    def update(self, dt, scroll):
        self.xc -= scroll*dt
        self.timer -= dt
        if self.timer <= 0:
            if self.state == "tele": self.state = "active"; self.timer = LASER_ACTIVE
            elif self.state == "active": self.state = "cool"; self.timer = LASER_COOLDOWN
            else: self.state = "tele"; self.timer = LASER_TELE
    def alive(self): return self.xc + self.len/2 > -80
    def _rect(self):
        x1 = self.xc - self.len/2
        if self.ori == "up":
            rect = pg.Rect(int(x1), int(self.y_line - LASER_DEPTH), int(self.len), int(LASER_DEPTH))
        else:
            rect = pg.Rect(int(x1), int(self.y_line), int(self.len), int(LASER_DEPTH))
        return rect
    def draw(self, surf, t):
        x1 = int(self.xc - self.len/2); x2 = int(self.xc + self.len/2)
        pg.draw.line(surf, LASER_COL, (x1, int(self.y_line)), (x2, int(self.y_line)), 1)
        rect = self._rect()
        if self.state == "tele": pg.draw.rect(surf, LASER_COL, rect, 1)
        elif self.state == "active": pg.draw.rect(surf, LASER_COL, rect)
    def collide(self, player):
        if self.state != "active": return False
        return circle_rect_collide(player.x, player.y, player.r, self._rect())
    def near(self, player, near_mask):
        if self.state != "active": return False
        rect = self._rect()
        return (not self.collide(player)) and circle_rect_collide(player.x, player.y, player.r+NEAR_T, rect)

# ---------- Clapets ----------
class Clapet(Ob):
    def __init__(self, xcenter, lane_center, width=TRI_W*2):
        self.xc = float(xcenter); self.yc = float(lane_center)
        self.width = width; self.state = "rest"; self.timer = CLAP_REST
    def update(self, dt, scroll):
        self.xc -= scroll*dt; self.timer -= dt
        if self.timer <= 0:
            if self.state == "rest": self.state = "active"; self.timer = CLAP_ACTIVE
            else: self.state = "rest"; self.timer = CLAP_REST
    def alive(self): return self.xc + self.width/2 > -80
    def _rect(self): return rect_from_cxcywh(self.xc, self.yc, self.width, CLAP_DEPTH)
    def draw(self, surf, t):
        rect = self._rect()
        if self.state == "active": pg.draw.rect(surf, FG, rect)
        else: pg.draw.rect(surf, FG, rect, 1)
    def collide(self, player):
        if self.state != "active": return False
        return circle_rect_collide(player.x, player.y, player.r, self._rect())
    def near(self, player, near_mask):
        if self.state != "active": return False
        rect = self._rect()
        return (not self.collide(player)) and circle_rect_collide(player.x, player.y, player.r+NEAR_T, rect)

# ---------- Drones & Mines ----------
class Drone(Ob):
    def __init__(self, x, lane_center):
        self.x = float(x); self.y = float(lane_center); self.r = DRONE_R
        self.surf, self.mask = circle_mask(self.r)
    def update(self, dt, scroll): self.x -= scroll*dt
    def alive(self): return self.x + self.r > -80
    def draw(self, surf, t): surf.blit(self.surf, (int(self.x - self.r), int(self.y - self.r)), special_flags=0)
    def collide(self, player):
        offx = int(player.x - self.x); offy = int(player.y - self.y)
        return (offx*offx + offy*offy) <= (self.r + player.r)*(self.r + player.r)
    def near(self, player, near_mask):
        if self.collide(player): return False
        offx = int(player.x - self.x); offy = int(player.y - self.y)
        return (offx*offx + offy*offy) <= (self.r + player.r + NEAR_T)**2

class GhostMine(Drone):
    def __init__(self, x, lane_center):
        super().__init__(x, lane_center); self.state = "hidden"; self.timer = 0.0
    def draw(self, surf, t):
        if self.state == "hidden": return
        elif self.state == "reveal": pg.draw.circle(surf, FG, (int(self.x), int(self.y)), self.r, 1)
        else: pg.draw.circle(surf, FG, (int(self.x), int(self.y)), self.r)
    def update(self, dt, scroll):
        self.x -= scroll * dt
        if self.state == "hidden":
            if self.x - PLAYER_X <= MINE_REVEAL_DIST:
                self.state = "reveal"; self.timer = MINE_ARM_TIME
        elif self.state == "reveal":
            self.timer -= dt
            if self.timer <= 0: self.state = "armed"
    def collide(self, player):
        if self.state != "armed": return False
        return super().collide(player)
    def near(self, player, near_mask):
        if self.state != "armed": return False
        return super().near(player, near_mask)

# ---------- Laser diagonal ----------
class DiagLaser(Ob):
    def __init__(self, xcenter, lane_center, slope=1):
        self.xc = float(xcenter); self.yc = float(lane_center)
        self.slope = slope; self.state = "cool"; self.timer = DIAG_COOL
        self.base = pg.Surface((DIAG_LEN, DIAG_THICK), pg.SRCALPHA)
        pg.draw.rect(self.base, LASER_COL, self.base.get_rect())
        self.angle = 35 if slope>0 else -35
        self.rot = pg.transform.rotate(self.base, self.angle)
        self.mask = pg.mask.from_surface(self.rot)
        self.rect = self.rot.get_rect(center=(int(self.xc), int(self.yc)))
    def update(self, dt, scroll):
        self.xc -= scroll*dt; self.timer -= dt
        if self.timer <= 0:
            if self.state == "cool": self.state = "active"; self.timer = DIAG_ACTIVE
            else: self.state = "cool"; self.timer = DIAG_COOL
        self.rect = self.rot.get_rect(center=(int(self.xc), int(self.yc)))
    def alive(self): return self.rect.right > -80
    def draw(self, surf, t):
        if self.state == "active": surf.blit(self.rot, self.rect.topleft)
        else: pg.draw.rect(surf, LASER_COL, self.rect, 1)
    def collide(self, player):
        if self.state != "active": return False
        off = (int(player.rect().left - self.rect.left), int(player.rect().top - self.rect.top))
        return self.mask.overlap(player.circle_mask, off) is not None
    def near(self, player, near_mask):
        if self.state != "active": return False
        if self.collide(player): return False
        off = (int(player.near_rect().left - self.rect.left), int(player.near_rect().top - self.rect.top))
        return self.mask.overlap(near_mask, off) is not None

# ---------- Spirales sens unique ----------
class OneWayTP(Ob):
    def __init__(self, x_in, y_in, x_out, y_out):
        self.inp = [float(x_in), float(y_in)]; self.out = [float(x_out), float(y_out)]
    def update(self, dt, scroll):
        self.inp[0] -= scroll*dt; self.out[0] -= scroll*dt
    def alive(self): return self.out[0] > -120
    def draw(self, surf, t):
        self._draw_portal(surf, self.inp[0], self.inp[1], t, filled=False)
        self._draw_portal(surf, self.out[0], self.out[1], t, filled=True)
    def _draw_portal(self, surf, cx, cy, t, filled=False):
        pulse = 2 + math.sin(t*4) * 2
        glow_r = TP_R + int(pulse)
        core_r = TP_R - 4
        pg.draw.circle(surf, (*TP_COL, 90), (int(cx), int(cy)), glow_r)
        if filled:
            pg.draw.circle(surf, TP_COL, (int(cx), int(cy)), TP_R)
            pg.draw.circle(surf, (255, 255, 255), (int(cx), int(cy)), core_r, 2)
        else:
            pg.draw.circle(surf, TP_COL, (int(cx), int(cy)), TP_R, 2)
            pg.draw.circle(surf, TP_COL, (int(cx), int(cy)), core_r, 1)
            pg.draw.polygon(surf, TP_COL, [(int(cx+TP_R+8), int(cy)), (int(cx+TP_R-2), int(cy-6)), (int(cx+TP_R-2), int(cy+6))])
    def collide(self, player):
        dx = player.x - self.inp[0]; dy = player.y - self.inp[1]
        if dx*dx + dy*dy <= (TP_R + player.r)**2 and player.tp_cd <= 0 and not player.tp_lock:
            player.lock_to_portal(self)
        return False
    def near(self, player, near_mask): return False

# ---------- Turret / Projectiles ----------
class Projectile(Ob):
    def __init__(self, x, y):
        self.x = float(x); self.y = float(y); self.r = PROJECTILE_R
    def update(self, dt, scroll):
        self.x -= (scroll + PROJECTILE_SPEED) * dt
    def alive(self): return self.x + self.r > -80
    def draw(self, surf, t):
        pg.draw.circle(surf, LASER_COL, (int(self.x), int(self.y)), self.r)
    def collide(self, player):
        dx = player.x - self.x; dy = player.y - self.y
        return (dx*dx + dy*dy) <= (self.r + player.r)*(self.r + player.r)
    def near(self, player, near_mask):
        if self.collide(player): return False
        dx = player.x - self.x; dy = player.y - self.y
        return (dx*dx + dy*dy) <= (self.r + player.r + NEAR_T)**2

class Turret(Ob):
    def __init__(self, x, lane_center):
        self.x = float(x); self.y = float(lane_center); self.r = TURRET_R
        self.fire_cd = random.uniform(TURRET_FIRE_MIN, TURRET_FIRE_MAX)
        self.warn_t = 0.0
        self.shot_this_cycle = False
    def update(self, dt, scroll):
        self.x -= scroll * dt
        if self.warn_t > 0: self.warn_t -= dt
        self.fire_cd -= dt
        if self.fire_cd <= 0:
            self.warn_t = PROJECTILE_WARN
            self.fire_cd = random.uniform(TURRET_FIRE_MIN, TURRET_FIRE_MAX)
            self.shot_this_cycle = False
    def alive(self): return self.x + self.r > -80
    def draw(self, surf, t):
        pg.draw.circle(surf, LASER_COL, (int(self.x), int(self.y)), self.r, 2)
        if self.warn_t > 0:
            pg.draw.circle(surf, LASER_COL, (int(self.x), int(self.y)), self.r + 6, 1)
    def spawn_projectile(self):
        if self.warn_t <= 0.02 and not self.shot_this_cycle:
            self.shot_this_cycle = True
            return Projectile(self.x, self.y)
        return None
    def collide(self, player):
        dx = player.x - self.x; dy = player.y - self.y
        return (dx*dx + dy*dy) <= (self.r + player.r)*(self.r + player.r)
    def near(self, player, near_mask):
        if self.collide(player): return False
        dx = player.x - self.x; dy = player.y - self.y
        return (dx*dx + dy*dy) <= (self.r + player.r + NEAR_T)**2

# ---------- Pulse wall ----------
class PulseWall(Ob):
    def __init__(self, x):
        self.x = float(x)
        self.state = "tele"
        self.timer = PULSE_TELE
        self.width = PULSE_THICK
    def update(self, dt, scroll):
        self.x -= scroll * dt
        self.timer -= dt
        if self.timer <= 0:
            if self.state == "tele":
                self.state = "active"; self.timer = PULSE_ACTIVE
            elif self.state == "active":
                self.state = "cool"; self.timer = PULSE_COOL
            else:
                self.state = "tele"; self.timer = PULSE_TELE
    def alive(self): return self.x + self.width > -40
    def draw(self, surf, t):
        rect = pg.Rect(int(self.x - self.width/2), 0, int(self.width), H)
        if self.state == "tele":
            pg.draw.rect(surf, (80,80,80), rect, 1)
        elif self.state == "active":
            pg.draw.rect(surf, LASER_COL, rect)
    def collide(self, player):
        if self.state != "active": return False
        rect = pg.Rect(int(self.x - self.width/2), 0, int(self.width), H)
        return rect.colliderect(player.rect())
    def near(self, player, near_mask):
        if self.state != "active": return False
        rect = pg.Rect(int(self.x - self.width/2), 0, int(self.width), H)
        return rect.colliderect(player.near_rect())

# ---------- Joueur (avec skins) ----------
class Player:
    def __init__(self, corridor_centers, skin):
        self.x = PLAYER_X; self.centers = corridor_centers
        self.lane = len(corridor_centers)//2; self.y = float(self.centers[self.lane])
        self.r = PLAYER_R
        self.circle_surf, self.circle_mask = circle_mask(self.r)
        self.near_surf, self.near_mask = circle_mask(self.r + NEAR_T)
        self.alive = True; self.tp_cd = 0.0
        self.tp_lock = False; self.tp_lock_timer = 0.0; self.tp_portal = None; self.tp_target = (PLAYER_X, 0.0)
        self.mult = 1.0; self.last_near_t = 0.0; self.spark_t = 0.0
        self.near_sfx_cd = 0.0
        self.ai_mode = False; self.ai_dir = 0
        # dash
        self.dash_cd = 0.0; self.dash_timer = 0.0
        self.dash_cooldown = 1.5; self.dash_duration = 0.18  # dash plus court (moins cheat)
        # spin anim periodique
        self.spin_interval = 5.0; self.spin_duration = 0.6; self.spin_max = math.radians(22)
        self._spin_cd = self.spin_interval; self._spin_t = 0.0; self._angle = 0.0
        # skin
        self.skin = skin
        self._build_glow()

    def _build_glow(self):
        size = self.r * 6
        self.glow_surf = pg.Surface((size, size), pg.SRCALPHA)  # vide: pas de glow

    def rect(self):
        return pg.Rect(int(self.x - self.r), int(self.y - self.r), self.r*2, self.r*2)

    def near_rect(self):
        rr = self.r + NEAR_T
        return pg.Rect(int(self.x - rr), int(self.y - rr), rr*2, rr*2)

    def input_axis(self):
        if self.ai_mode:
            return self.ai_dir
        m = pg.mouse.get_pressed(3); keys = pg.key.get_pressed()
        up = m[0] or keys[pg.K_UP]; down = m[2] or keys[pg.K_DOWN]
        if getattr(self, "ia_only_mode", False):
            return 0
        if getattr(self, "mirror_input", False):
            up, down = down, up
        if up and not down: return -1
        if down and not up: return +1
        return 0

    def try_dash(self):
        keys = pg.key.get_pressed()
        if keys[pg.K_LSHIFT] or keys[pg.K_RSHIFT]:
            if self.dash_cd <= 0.0:
                self.dash_timer = self.dash_duration
                self.dash_cd = self.dash_cooldown

    def ai_dash(self):
        if self.dash_cd <= 0.0:
            self.dash_timer = self.dash_duration
            self.dash_cd = self.dash_cooldown

    def lock_to_portal(self, portal):
        self.tp_lock = True
        self.tp_lock_timer = TP_CD
        self.tp_portal = portal
        self.tp_target = (PLAYER_X, portal.out[1])
        self.x, self.y = PLAYER_X, portal.inp[1]

    def invulnerable(self):
        return self.dash_timer > 0.0

    def step_to(self, target_lane):
        if target_lane < self.lane: self.lane -= 1
        elif target_lane > self.lane: self.lane += 1
        self.lane = max(0, min(self.lane, len(self.centers)-1))
        self.y = float(self.centers[self.lane])

    def update(self, dt):
        if not self.alive: return
        # verrouillage dans un portail: on reste collé à l'entrée jusqu'au tp effectif
        if self.tp_lock:
            if self.tp_portal:
                # garder l'ancrage "X" fixe pour éviter le décalage caméra
                self.x, self.y = PLAYER_X, self.tp_portal.inp[1]
            self.tp_lock_timer -= dt
            if self.tp_lock_timer <= 0.0:
                self.x, self.y = self.tp_target
                self.tp_cd = TP_CD
                self.tp_lock = False
                self.tp_portal = None
                self.spark_t = 0.18
            return

        self.try_dash()
        mv = self.input_axis()
        if mv != 0: self.step_to(self.lane + (-1 if mv < 0 else 1))
        if self.tp_cd > 0: self.tp_cd -= dt
        if self.dash_cd > 0: self.dash_cd -= dt
        if self.dash_timer > 0: self.dash_timer -= dt
        self.last_near_t += dt
        if self.last_near_t > NEAR_DECAY_S: self.mult = max(1.0, self.mult - 0.5*dt)
        if self.spark_t > 0: self.spark_t -= dt
        if self.near_sfx_cd > 0: self.near_sfx_cd -= dt

        # spin
        self._spin_cd -= dt
        if self._spin_cd <= 0.0:
            self._spin_cd += self.spin_interval; self._spin_t = self.spin_duration
        if self._spin_t > 0.0:
            p = 1.0 - (self._spin_t / self.spin_duration)
            self._angle = self.spin_max * math.sin(math.pi * p); self._spin_t -= dt
        else:
            self._angle = 0.0

    def on_near(self):
        self.last_near_t = 0.0; self.mult = min(NEAR_CAP, self.mult + NEAR_STEP); self.spark_t = 0.15
        self.near_sfx_cd = 0.15

    def draw(self, surf, t):
        col = self.skin["col"]
        gx, gy = int(self.x), int(self.y)
        st = self.skin["style"]
        # pas de glow additionnel pour tous les skins
        # corps du joueur en simple contour fin
        pg.draw.circle(surf, col, (gx, gy), self.r, 2)
        # croix tournante
        L = self.r + 6; c = math.cos(self._angle); s = math.sin(self._angle)
        x1, y1 = gx - L*c, gy - L*s; x2, y2 = gx + L*c, gy + L*s
        pg.draw.line(surf, col, (x1, y1), (x2, y2), 1)
        cp, sp = -s, c
        x3, y3 = gx - L*cp, gy - L*sp; x4, y4 = gx + L*cp, gy + L*sp
        pg.draw.line(surf, col, (x3, y3), (x4, y4), 1)
        if self.invulnerable():
            pg.draw.circle(surf, col, (gx, gy), self.r + 6, 2)

        if st == "glow":
            pg.draw.circle(surf, col, (gx, gy), self.r+10, 2)
        elif st == "ring":
            pg.draw.circle(surf, col, (gx, gy), self.r-4, 1)
        elif st == "crown":
            # mini couronne
            y = gy - self.r - 6
            x = gx
            pts = [(x-10,y+8),(x-6,y),(x-2,y+8),(x+2,y),(x+6,y+8),(x+10,y)]
            pg.draw.lines(surf, col, False, pts, 2)
        elif st == "ghost":
            for i in range(6):
                ang = t*6 + i*math.tau/6
                pg.draw.circle(surf, (*col, 120), (int(self.x+math.cos(ang)*10), int(self.y+math.sin(ang)*10)), 1)

        if self.spark_t > 0:
            for i in range(6):
                ang = t*8 + i*math.tau/6
                x = self.x + math.cos(ang)*(self.r+6); y = self.y + math.sin(ang)*(self.r+6)
                pg.draw.line(surf, col, (self.x, self.y), (x, y), 1)

# ---------- Particules ----------
class TrailParticle:
    def __init__(self, x, y, col, boosted=False):
        self.x = x + random.uniform(-3, 3)
        self.y = y + random.uniform(-4, 4)
        self.vx = random.uniform(-90, -60) * (1.35 if boosted else 1.05)
        self.vy = random.uniform(-22, 22)
        self.life = random.uniform(0.38, 0.60)
        self.age = 0.0
        self.col = col
        self.scale = random.uniform(0.8, 1.2) * (1.25 if boosted else 1.0)

    def update(self, dt):
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy *= 0.97

    def alive(self):
        return self.age < self.life

    def draw(self, surf):
        if not self.alive(): return
        p = 1.0 - (self.age / self.life)
        a = clamp(int(140 * p), 0, 180)
        r = max(1, int(self.scale * 3 * p))
        pg.draw.circle(surf, (*self.col, a), (int(self.x), int(self.y)), r)

class DeathParticle:
    def __init__(self, x, y):
        ang = random.random() * math.tau
        speed = random.uniform(90, 180)
        self.vx = math.cos(ang) * speed
        self.vy = math.sin(ang) * speed
        self.x = x
        self.y = y
        self.age = 0.0
        self.life = 0.5
    def update(self, dt):
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.96
        self.vy *= 0.96
    def alive(self):
        return self.age < self.life
    def draw(self, surf):
        if not self.alive(): return
        p = 1.0 - (self.age / self.life)
        a = int(200 * p)
        r = max(1, int(3 * p))
        pg.draw.circle(surf, (255, 255, 255, a), (int(self.x), int(self.y)), r)


class ParticleTrail:
    def __init__(self):
        self.parts = []
        self.spawn_accum = 0.0
        self.max_parts = 220

    def clear(self):
        self.parts.clear()
        self.spawn_accum = 0.0

    def emit(self, dt, x, y, col, boosted=False):
        rate = 32 if boosted else 18
        self.spawn_accum += rate * dt
        while self.spawn_accum >= 1.0:
            self.spawn_accum -= 1.0
            if len(self.parts) < self.max_parts:
                self.parts.append(TrailParticle(x, y, col, boosted))

    def update(self, dt):
        for p in self.parts:
            p.update(dt)
        self.parts = [p for p in self.parts if p.alive()]

    def draw(self, surf):
        for p in self.parts:
            p.draw(surf)

# ---------- Monde ----------
class World:
    def __init__(self, seed=DEFAULT_SEED):
        random.seed(seed); self.seed = seed
        self.lines = compute_lines()
        self.corr_centers = [(self.lines[i] + self.lines[i+1]) / 2 for i in range(len(self.lines)-1)]
        self.scroll = SCROLL_BASE; self.world_x = 0.0
        self.generated_until = 0.0; self.spawn_gap = SPAWN_BASE
        self.relief_timer = 0.0
        self.relief_used = 0
        self.relief_next_score = RELIEF_SCORE_STEP
        self.obs = []
        self.custom_mode = False
        self.custom_length = 0.0
        self.custom_level_id = None
        self.score_softcap = 0.0
    def diff(self):
        # difficulté plafonnée pour éviter l'effet "mur"
        base = 1.0 + self.world_x / 6000.0
        return min(base, 1.0 + DIFF_CAP)
    def update_params(self):
        if self.custom_mode:
            self.scroll = SCROLL_BASE
            self.spawn_gap = SPAWN_BASE
            return
        safe_run = getattr(self, "score_softcap", 0.0) >= 10000.0
        self.scroll = SCROLL_BASE + SCROLL_GROWTH * self.world_x
        if safe_run:
            self.scroll = 1300.0
        self.spawn_gap = max(SPAWN_MIN, SPAWN_BASE - DENSITY_GROWTH * self.world_x)
        if self.relief_timer > 0.0:
            self.scroll *= RELIEF_SCROLL_FAC
            self.spawn_gap *= RELIEF_SPAWN_FAC
    def spawn_column(self):
        d = self.diff(); total_lines = len(self.lines)
        max_this_col = min(MAX_LINES_PER_COLUMN, 1 + int(min(3, d)))
        choice_count = random.randint(1, min(max_this_col, total_lines))
        family = random.choices(
            population=["tri", "slide", "double", "laser", "clap", "drone", "mine", "diag", "tp1", "turret", "pulse"],
            weights=[32, 16, 10, 8, 7, 7, 5, 4, 3, 4, 4], k=1
        )[0]
        xbase = W + self.generated_until + random.randint(-12, 12)
        if family == "tri":
            idxs = random.sample(range(total_lines), choice_count)
            for li in idxs:
                ori = "down" if li==0 else "up" if li==total_lines-1 else random.choice(["up","down"])
                self.obs.append(SpikeTri(xbase, self.lines[li], li, ori))
        elif family == "slide":
            idxs = random.sample(range(total_lines), choice_count)
            for li in idxs:
                ori = "down" if li==0 else "up" if li==total_lines-1 else random.choice(["up","down"])
                amp = random.randint(16, 30); speed = random.uniform(1.2, 2.2); phase = random.random()*math.tau
                self.obs.append(SlidingSpike(xbase, self.lines[li], li, ori, amp, speed, phase))
        elif family == "double":
            self.obs += spawn_double_triangles(self, xbase, self.lines)
        elif family == "laser":
            li = random.randint(0, total_lines-1)
            ori = "down" if li==0 else "up" if li==total_lines-1 else random.choice(["up","down"])
            self.obs.append(LaserSegment(xbase, self.lines[li], li, ori, length=LASER_LEN))
        elif family == "clap":
            lane = random.randint(0, len(self.corr_centers)-1)
            self.obs.append(Clapet(xbase, self.corr_centers[lane], width=TRI_W*2))
        elif family == "drone":
            lane = random.randint(0, len(self.corr_centers)-1)
            self.obs.append(Drone(xbase, self.corr_centers[lane]))
        elif family == "mine":
            lane = random.randint(0, len(self.corr_centers)-1)
            self.obs.append(GhostMine(xbase, self.corr_centers[lane]))
        elif family == "diag":
            lane = random.randint(0, len(self.corr_centers)-1)
            slope = random.choice([1,-1])
            self.obs.append(DiagLaser(xbase, self.corr_centers[lane], slope))
        elif family == "tp1":
            if len(self.corr_centers) >= 2:
                c1 = random.randint(0, len(self.corr_centers)-1)
                c2 = random.randint(0, len(self.corr_centers)-1)
                while c2 == c1: c2 = random.randint(0, len(self.corr_centers)-1)
                x1 = xbase + 80; x2 = x1 + random.randint(180, 360)
                self.obs.append(OneWayTP(x1, self.corr_centers[c1], x2, self.corr_centers[c2]))
        elif family == "turret":
            lane = random.randint(0, len(self.corr_centers)-1)
            self.obs.append(Turret(xbase, self.corr_centers[lane]))
        elif family == "pulse":
            self.obs.append(PulseWall(xbase))
        if random.random() < 0.10:
            li = random.randint(1, total_lines-2) if total_lines>2 else 0
            self.obs.append(BladePivot(xbase+random.randint(40,120), self.lines[li], li, phase=random.random()*math.tau))
        if random.random() < 0.15:
            self.generated_until += random.randint(10, 30)
    def generate_until(self):
        if self.custom_mode:
            return
        while self.generated_until < self.world_x + W*2:
            self.spawn_column(); self.generated_until += self.spawn_gap
    def update(self, dt):
        self.world_x += self.scroll*dt
        if self.relief_timer > 0.0:
            self.relief_timer -= dt
        self.update_params(); self.generate_until()
        for o in self.obs:
            o.update(dt, self.scroll)
        self.obs = [o for o in self.obs if o.alive()]
    def draw(self, surf, t, player_y=None):
        center_y = player_y if player_y is not None else H // 2
        draw_lines_comfort(surf, self.lines, center_y, color=LINE_COL, thick=LINE_THICK_PLAY)
        for o in self.obs:
            o.draw(surf, t)

    # ---------- Custom levels ----------
    def _build_obj(self, data):
        typ = data.get("type")
        lane = int(clamp(data.get("lane", 0), 0, len(self.lines)-1))
        dist = float(data.get("x", 0.0))
        x = PLAYER_X + dist
        cy_custom = data.get("custom_y", None)
        if typ == "tri":
            ori = data.get("ori") or ("down" if lane == 0 else "up" if lane == len(self.lines)-1 else "up")
            y_line = cy_custom if cy_custom is not None else self.lines[lane]
            return SpikeTri(x, y_line, lane, ori)
        if typ == "laser":
            ori = data.get("ori") or ("down" if lane == 0 else "up" if lane == len(self.lines)-1 else "up")
            length = data.get("len", LASER_LEN)
            y_line = cy_custom if cy_custom is not None else self.lines[lane]
            return LaserSegment(x, y_line, lane, ori, length=length)
        if typ == "clap":
            width = data.get("w", TRI_W*2)
            y_c = cy_custom if cy_custom is not None else self.corr_centers[lane]
            return Clapet(x, y_c, width=width)
        if typ == "drone":
            y_c = cy_custom if cy_custom is not None else self.corr_centers[lane]
            return Drone(x, y_c)
        if typ == "mine":
            y_c = cy_custom if cy_custom is not None else self.corr_centers[lane]
            return GhostMine(x, y_c)
        if typ == "turret":
            y_c = cy_custom if cy_custom is not None else self.corr_centers[lane]
            return Turret(x, y_c)
        if typ == "tp":
            dest_lane = int(clamp(data.get("dest_lane", lane), 0, len(self.corr_centers)-1))
            dx = data.get("dx", 240)
            y_from = cy_custom if cy_custom is not None else self.corr_centers[lane]
            return OneWayTP(x, y_from, x + dx, self.corr_centers[dest_lane])
        if typ == "pulse":
            return PulseWall(x)
        return None

    def load_custom_level(self, level_data):
        self.custom_mode = True
        self.custom_length = float(level_data.get("length", 2400.0))
        self.custom_level_id = level_data.get("id")
        self.world_x = 0.0
        self.generated_until = 0.0
        self.relief_timer = 0.0
        self.obs = []
        for data in level_data.get("objects", []):
            o = self._build_obj(data)
            if o:
                self.obs.append(o)

# ---------- Jeu ----------
class Game:
    def __init__(self):
        pg.init()
        pg.display.set_caption("REFLEXE - Reloaded (Endless Mecha + GOD + Comfort)")
        self.screen = pg.display.set_mode((W, H))
        self.clock = pg.time.Clock()
        self._intro_played = False
        self._play_intro_wmp_window()
        self.fps_cap = FPS
        self.theme_light = False
        self.enable_vignette = True
        self.enable_scanlines = True
        self.mode_cycle = ["Normal", "Zen", "Chaos", "Mirror", "IA Only"]
        self.mode_idx = 0
        self.dynamic_trails = True
        self.unlock_skins = True
        self.level_manager = LevelManager()
        self.account_manager = AccountManager()
        self.user_profile = self.account_manager.profile
        self.leaderboard_manager = LeaderboardManager()
        self.level_editor = LevelEditor(self)
        self.levels_cursor = 0
        self.levels_scroll = 0
        self.level_import_buffer = ""
        self.import_mode = False
        self.last_played_level = None
        self.custom_running = False
        self.custom_finished_success = False
        self.current_custom_level = None
        self.show_tutorial = True
        self.tutorial_audio_played = False
        self.tutorial_voice = None
        self.disable_tutorial = False
        self.logged_custom_finish = False
        # charger pref tuto avant musique
        self._load_tutorial_pref()
        self.levels_status = ""
        self.show_auth_modal = False
        self.fade_timer = 0.0
        self.training_mode = False
        self.auth_mode = "login"
        self.auth_pseudo = ""
        self.auth_pwd = ""
        self.auth_field = "pseudo"
        self.auth_status = ""
        self.lb_mode = "score"

        self.state = "menu"
        self.seed = DEFAULT_SEED
        self.world = World(self.seed)
        self.show_credits = False
        self.show_notes = False
        self.show_settings = False
        self.show_help = False
        self.show_skins_panel = False
        self.show_leaderboard = False
        self.lb_scroll = 0.0
        self.notes_scroll = 0.0
        self.help_scroll = 0.0
        self.settings_hitboxes = {}
        self.version = VERSION
        self.music_vol = 0.35
        self.sfx_vol = 1.0
        self.mirror_input = False
        self.chaos_mode = False
        self.zen_mode = False
        self.ia_only_mode = False
        self.used_god = False
        self._init_quests()
        self._init_achievements()

        # skins
        self.best_score = self._load_best()
        self.score = 0.0
        self.skin_idx = 0
        self.player = Player(self.world.corr_centers, SKINS[self.skin_idx])
        self.player.mirror_input = self.mirror_input
        self.player.ia_only_mode = self.ia_only_mode
        self.trail = ParticleTrail()
        self.bg_theme_idx = random.randint(0, len(BG_THEMES)-1)
        self.death_parts = []
        self.dash_saves = 0
        # quetes locales (initialisation paresseuse si disponibles)
        if hasattr(self, "_init_quests"):
            self._init_quests()
        if hasattr(self, "_init_achievements"):
            self._init_achievements()

        # GOD mode
        self.god = False
        self.ai_enabled = False
        self.ia_only_mode = False

        # sfx
        self.sfx_near = self._load_sfx(SFX_NEAR_PATH, fallback=SFX_NEAR_FALLBACK, volume=0.8)
        self.sfx_death = self._load_sfx(SFX_DEATH_PATH, fallback=SFX_DEATH_FALLBACK, volume=1.0)
        self.sfx_clicks = []
        self._init_click_sounds()
        self._apply_audio_settings()
        self.music_tracks = []
        self.music_idx = 0
        self.music_last_idx = None
        self._load_tutorial_pref()
        self.music_blocked = self.show_tutorial
        self._start_music_playlist()
        if not self.music_blocked:
            try:
                pg.mixer.music.set_volume(self.music_vol)
                pg.mixer.music.unpause()
            except Exception:
                pass

        # UI
        self.vignette = make_vignette(W, H)
        self.play_vignette = make_vignette(W, H)
        self.left_panel = make_panel(int(W*0.46), int(H*0.82))
        self.small_panel = make_panel(int(W*0.46), 120)
        if os.path.exists(TITLE_FONT_PATH):
            self.font_title = pg.font.Font(TITLE_FONT_PATH, 84)
        elif os.path.exists(TITLE_FONT_FALLBACK):
            self.font_title = pg.font.Font(TITLE_FONT_FALLBACK, 84)
        else:
            self.font_title = pg.font.SysFont("consolas", 84, bold=True)
        self.font_sub = pg.font.SysFont("consolas", 24, bold=True)
        self.font_small = pg.font.SysFont("consolas", 18, bold=False)

        # Auth panel (deplacable)
        self.auth_panel_pos = [int(W*0.58), int(H*0.18)]
        self.auth_panel_size = (360, 230)
        self.auth_panel_dragging = False
        self.auth_panel_drag_off = (0, 0)
        self.auth_panel_rect = None
        self.auth_header_rect = None

        # Buttons
        col_x = int(W*0.08); col_y = int(H*0.16)
        bw, bh, gap = 360, 50, 5
        self.btn_play = Button((col_x, col_y, bw, bh), "Jouer", self.reset, icon="play")
        self.btn_custom_levels = Button((col_x, col_y + (bh+gap), bw, bh), "Niveaux custom", self.open_levels_menu, icon="select")
        self.btn_editor = Button((col_x, col_y + 2*(bh+gap), bw, bh), "Editeur de niveaux", self.open_editor, icon="gear")
        self.btn_seed = Button((col_x, col_y + 3*(bh+gap), bw, bh), "Nouveau seed (menu)", self.new_seed_menu, icon="dice")
        self.btn_skins = Button((col_x, col_y + 4*(bh+gap), bw, bh), "Skins", self.toggle_skins_panel, icon="skin")
        self.btn_settings = Button((col_x, col_y + 5*(bh+gap), bw, bh), "Paramètres", self.toggle_settings, icon="gear")
        self.btn_notes = Button((col_x, col_y + 6*(bh+gap), bw, bh), "Notes", self.toggle_notes, icon="note")
        self.btn_help = Button((col_x, col_y + 7*(bh+gap), bw, bh), "Aide", self.toggle_help, icon="help")
        self.btn_credits = Button((col_x, col_y + 8*(bh+gap), bw, bh), "Credits", self.toggle_credits, icon="star")
        self.btn_leaderboard = Button((col_x, col_y + 9*(bh+gap), bw, bh), "Leaderboard", self.toggle_leaderboard, icon="select")
        self.btn_quit = Button((col_x, col_y + 10*(bh+gap), bw, bh), "Quitter", self.quit_game, icon="quit")
        self.btn_notes_back = Button((int(W*0.06), int(H*0.12), 220, 52), "Retour menu", self.toggle_notes, icon="back")
        self.btn_leaderboard_back = Button((int(W*0.06), int(H*0.12), 220, 52), "Retour menu", self.toggle_leaderboard, icon="back")
        self.btn_settings_back = Button((int(W*0.06), int(H*0.12), 220, 52), "Retour menu", self.toggle_settings, icon="back")
        self.btn_help_back = Button((int(W*0.06), int(H*0.12), 220, 52), "Retour menu", self.toggle_help, icon="back")
        self.buttons = [self.btn_play, self.btn_custom_levels, self.btn_editor, self.btn_seed, self.btn_skins, self.btn_settings, self.btn_notes, self.btn_leaderboard, self.btn_help, self.btn_quit]
        self.copy_btn_rect = None
        self.copy_feedback_t = 0.0
        for b in self.buttons + [self.btn_notes_back, self.btn_leaderboard_back, self.btn_settings_back, self.btn_help_back]:
            b.click_cb = self._play_ui_click
        # reposition propre et compact (décollé du titre) et qui tient dans le panneau
        panel_top = int(H * 0.12)
        panel_h = int(H * 0.82)
        panel_left = int(W * 0.06)
        panel_w = int(W * 0.46)
        bw, bh, gap = int(panel_w * 0.82), 46, 8
        btn_count = len(self.buttons)
        block_h = btn_count * (bh + gap) - gap
        top_margin = 132  # laisse la place au titre
        available = panel_h - top_margin - 12
        if block_h > available:
            scale = available / block_h
            bh = max(38, int(bh * scale))
            gap = max(4, int(gap * scale))
            block_h = btn_count * (bh + gap) - gap
        col_y = panel_top + top_margin + max(0, (available - block_h) // 2)
        col_x = panel_left + (panel_w - bw) // 2
        for i, b in enumerate(self.buttons):
            b.rect.update(col_x, col_y + i * (bh + gap), bw, bh)

        # clipboard init (best effort)
        try:
            if not pg.scrap.get_init():
                pg.scrap.init()
        except Exception:
            pass

    # ---------- Flow ----------
    def _load_best(self):
        try:
            if os.path.exists(BEST_SCORE_PATH):
                with open(BEST_SCORE_PATH, "r", encoding="utf-8") as f:
                    return float(f.read().strip() or 0.0)
        except Exception:
            pass
        return 0.0

    def _save_best(self):
        try:
            with open(BEST_SCORE_PATH, "w", encoding="utf-8") as f:
                f.write(str(self.best_score))
        except Exception:
            pass

    def _play_intro_ffmpeg_window(self):
        if not os.path.exists(INTRO_PATH):
            return False
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            return False
        target_w = min(960, W - 120)
        target_h = min(540, H - 140)
        vf = f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2"
        cmd = [
            ffmpeg, "-loglevel", "error",
            "-i", INTRO_PATH,
            "-vf", vf,
            "-pix_fmt", "rgb24",
            "-f", "rawvideo",
            "-"
        ]
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        except Exception as e:
            print("Intro via ffmpeg impossible a lancer:", e)
            return False
        if not proc.stdout:
            return False
        frame_size = target_w * target_h * 3
        clock = pg.time.Clock()
        start_ms = pg.time.get_ticks()
        duration = 0.0
        chrome_rect = pg.Rect(0, 0, target_w + 36, target_h + 92)
        chrome_rect.center = (W // 2, H // 2 + 12)
        video_rect = chrome_rect.inflate(-36, -92)
        title_rect = pg.Rect(chrome_rect.left, chrome_rect.top, chrome_rect.width, 34)
        controls_rect = pg.Rect(chrome_rect.left, chrome_rect.bottom - 52, chrome_rect.width, 40)
        inner_rect = video_rect
        font = get_font(18, bold=True)
        small = get_font(14, bold=False)
        try:
            pg.mixer.music.pause()
        except Exception:
            pass
        try:
            while True:
                buf = proc.stdout.read(frame_size)
                if not buf or len(buf) < frame_size:
                    break
                for event in pg.event.get():
                    if event.type == pg.QUIT:
                        proc.terminate()
                        pg.quit()
                        sys.exit()
                    if event.type == pg.KEYDOWN and event.key in (pg.K_ESCAPE, pg.K_SPACE, pg.K_RETURN):
                        proc.terminate()
                        return True
                try:
                    surf = pg.image.frombuffer(buf, (target_w, target_h), "RGB")
                except Exception:
                    continue
                self.screen.fill((12, 16, 24))
                pg.draw.rect(self.screen, (28, 34, 46), chrome_rect, border_radius=10)
                pg.draw.rect(self.screen, (20, 24, 32), title_rect, border_radius=10)
                pg.draw.rect(self.screen, (18, 22, 30), controls_rect, border_radius=10)
                self.screen.blit(font.render("Windows Media Player", True, (210, 220, 235)), (title_rect.left + 12, title_rect.top + 6))
                btn_y = title_rect.centery
                for i, col in enumerate([(235, 110, 110), (240, 200, 120), (140, 200, 140)]):
                    pg.draw.circle(self.screen, col, (title_rect.right - 18 - i*18, btn_y), 6)
                pg.draw.rect(self.screen, (0, 0, 0), video_rect, border_radius=6)
                self.screen.blit(surf, inner_rect.topleft)
                elapsed = (pg.time.get_ticks() - start_ms) / 1000.0
                progress = 0.0 if duration <= 0 else min(1.0, elapsed / duration)
                bar_rect = controls_rect.inflate(-24, -16)
                pg.draw.rect(self.screen, (52, 66, 86), bar_rect, border_radius=6)
                fill_w = int(bar_rect.width * progress)
                if fill_w > 0:
                    pg.draw.rect(self.screen, (108, 202, 255), (bar_rect.left, bar_rect.top, fill_w, bar_rect.height), border_radius=6)
                timer_txt = f"{int(elapsed//60):02d}:{int(elapsed%60):02d}"
                tot_txt = "--:--" if duration <= 0 else f"{int(duration//60):02d}:{int(duration%60):02d}"
                self.screen.blit(small.render(f"{timer_txt} / {tot_txt}", True, (210, 220, 235)), (bar_rect.left, controls_rect.top - 18))
                pg.display.flip()
                clock.tick(24)
        finally:
            try:
                proc.stdout.close()
            except Exception:
                pass
            try:
                proc.terminate()
            except Exception:
                pass
            try:
                pg.mixer.music.unpause()
            except Exception:
                pass
        return True

    def _play_intro_wmp_window(self):
        if getattr(self, "_intro_played", False):
            return
        self._intro_played = True
        if not os.path.exists(INTRO_PATH):
            return
        try:
            import moviepy.editor as mpe
        except Exception as e:
            print("Intro via moviepy impossible:", e)
            if self._play_intro_ffmpeg_window():
                return
            return
        try:
            clip = mpe.VideoFileClip(INTRO_PATH)
        except Exception as e:
            print("Intro video introuvable ou illisible:", e)
            if self._play_intro_ffmpeg_window():
                return
            return
        try:
            pg.mixer.music.pause()
        except Exception:
            pass
        fps = clip.fps or 24
        clock = pg.time.Clock()
        target_w = min(W - 140, 960)
        target_h = int(target_w * clip.h / max(1, clip.w))
        if target_h > H - 160:
            target_h = H - 160
            target_w = int(target_h * clip.w / max(1, clip.h))
        video_rect = pg.Rect(0, 0, target_w, target_h)
        video_rect.center = (W // 2, H // 2 + 12)
        chrome_rect = video_rect.inflate(36, 92)
        title_rect = pg.Rect(chrome_rect.left, chrome_rect.top, chrome_rect.width, 34)
        controls_rect = pg.Rect(chrome_rect.left, chrome_rect.bottom - 52, chrome_rect.width, 40)
        padding = 12
        inner_rect = video_rect.inflate(-padding*0, -padding*0)
        font = get_font(18, bold=True)
        small = get_font(14, bold=False)
        duration = clip.duration or 0.0
        start_ms = pg.time.get_ticks()
        for frame in clip.iter_frames(fps=fps, dtype="uint8"):
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    clip.close()
                    pg.quit()
                    sys.exit()
                if event.type == pg.KEYDOWN and event.key in (pg.K_ESCAPE, pg.K_SPACE, pg.K_RETURN):
                    clip.close()
                    return
            try:
                surf = pg.surfarray.make_surface(frame.swapaxes(0, 1))
            except Exception:
                continue
            surf = pg.transform.smoothscale(surf, (inner_rect.width, inner_rect.height))
            self.screen.fill((12, 16, 24))
            pg.draw.rect(self.screen, (28, 34, 46), chrome_rect, border_radius=10)
            pg.draw.rect(self.screen, (20, 24, 32), title_rect, border_radius=10)
            pg.draw.rect(self.screen, (18, 22, 30), controls_rect, border_radius=10)
            self.screen.blit(font.render("Windows Media Player", True, (210, 220, 235)), (title_rect.left + 12, title_rect.top + 6))
            # faux boutons titre
            btn_y = title_rect.centery
            for i, col in enumerate([(235, 110, 110), (240, 200, 120), (140, 200, 140)]):
                pg.draw.circle(self.screen, col, (title_rect.right - 18 - i*18, btn_y), 6)
            # cadre video
            pg.draw.rect(self.screen, (0, 0, 0), video_rect, border_radius=6)
            self.screen.blit(surf, inner_rect.topleft)
            # barre de controle
            elapsed = (pg.time.get_ticks() - start_ms) / 1000.0
            progress = 0.0 if duration <= 0 else min(1.0, elapsed / duration)
            bar_rect = controls_rect.inflate(-24, -16)
            pg.draw.rect(self.screen, (52, 66, 86), bar_rect, border_radius=6)
            fill_w = int(bar_rect.width * progress)
            if fill_w > 0:
                pg.draw.rect(self.screen, (108, 202, 255), (bar_rect.left, bar_rect.top, fill_w, bar_rect.height), border_radius=6)
            timer_txt = f"{int(elapsed//60):02d}:{int(elapsed%60):02d}"
            tot_txt = f"{int((duration or 0)//60):02d}:{int((duration or 0)%60):02d}"
            self.screen.blit(small.render(f"{timer_txt} / {tot_txt}", True, (210, 220, 235)), (bar_rect.left, controls_rect.top - 18))
            pg.display.flip()
            clock.tick(fps)
        clip.close()
        try:
            pg.mixer.music.unpause()
        except Exception:
            pass

    # ---------- Quetes locales ----------
    def _init_quests(self):
        self.quests = [
            {"id": "survive_60", "name": "Survivre 60s", "target": 60, "type": "time"},
            {"id": "dash_precision", "name": "Dash precis", "target": 5, "type": "dashsave"},
            {"id": "drones_evade", "name": "Eviter 50 drones", "target": 50, "type": "dodge"},
        ]
        self.quests_progress = self._load_quests_data()

    def _load_quests_data(self):
        try:
            if os.path.exists(QUEST_PATH):
                with open(QUEST_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def _save_quests(self):
        try:
            data = self.quests_progress if hasattr(self, "quests_progress") else {}
            with open(QUEST_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=True)
        except Exception:
            pass

    def _update_quests(self, dt):
        if not getattr(self, "quests", None):
            return
        if not getattr(self, "quests_progress", None):
            self.quests_progress = {}
        if self.state != "playing" or not getattr(self, "player", None) or not self.player.alive or getattr(self, "god", False) or getattr(self, "used_god", False):
            return
        changed = False
        for q in self.quests:
            prog = self.quests_progress.get(q["id"], {"progress": 0, "done": False})
            if prog.get("done"):
                continue
            if q["type"] == "time":
                prog["progress"] = prog.get("progress", 0) + dt
                if prog["progress"] >= q["target"]:
                    prog["done"] = True
            elif q["type"] == "dashsave":
                prog["progress"] = self.dash_saves
                if prog["progress"] >= q["target"]:
                    prog["done"] = True
            self.quests_progress[q["id"]] = prog
            if prog.get("done"):
                changed = True
        if changed:
            self._save_quests()

    # ---------- Achievements (persisted) ----------
    def _init_achievements(self):
        self.achievements = [
            {"id": "ach_survive_120", "name": "Marathon", "target": 120, "type": "time"},
            {"id": "ach_score_5000", "name": "Score 5k", "target": 5000, "type": "score"},
            {"id": "ach_no_hit_60", "name": "No-hit 60s", "target": 60, "type": "nohit"},
        ]
        self.ach_progress = self._load_ach_data()

    def _load_ach_data(self):
        try:
            if os.path.exists(ACH_PATH):
                with open(ACH_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def _save_ach(self):
        try:
            data = self.ach_progress if hasattr(self, "ach_progress") else {}
            with open(ACH_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=True)
        except Exception:
            pass

    def _update_achievements(self, dt):
        if not getattr(self, "achievements", None):
            return
        if self.state != "playing" or getattr(self, "god", False) or getattr(self, "used_god", False):
            return
        changed = False
        for a in self.achievements:
            prog = self.ach_progress.get(a["id"], {"progress": 0, "done": False})
            if prog.get("done"):
                continue
            if a["type"] == "time":
                prog["progress"] = prog.get("progress", 0) + dt
                if prog["progress"] >= a["target"]:
                    prog["done"] = True
            elif a["type"] == "score":
                if self.score >= a["target"]:
                    prog["done"] = True
            elif a["type"] == "nohit":
                # here we approximate: use player.last_near_t; reset if dead
                prog["progress"] = prog.get("progress", 0) + dt
                if prog["progress"] >= a["target"]:
                    prog["done"] = True
            self.ach_progress[a["id"]] = prog
            if prog.get("done"):
                changed = True
        if changed:
            self._save_ach()

    def _load_sfx(self, path, fallback=None, volume=1.0):
        if not AUDIO_AVAILABLE:
            return None
        try:
            p = path if os.path.exists(path) else fallback
            if p and os.path.exists(p):
                s = pg.mixer.Sound(p)
                s.set_volume(min(1.0, max(0.0, volume)))
                return s
        except Exception:
            pass
        return None

    def _init_click_sounds(self):
        self.sfx_clicks = []
        for p in SFX_CLICK_FILES:
            snd = self._load_sfx(p, fallback=None, volume=0.9)
            if snd:
                snd.set_volume(self.sfx_vol * 0.9)
                self.sfx_clicks.append(snd)
        # fallback synthetique si aucun fichier dispo
        if not self.sfx_clicks:
            freqs = [1100, 880, 660]
            durs = [32, 38, 44]
            for f, d in zip(freqs, durs):
                snd = self._make_click_sound(freq=f, dur_ms=d)
                if snd:
                    snd.set_volume(self.sfx_vol * 0.9)
                    self.sfx_clicks.append(snd)

    def _make_click_sound(self, freq=900, dur_ms=40):
        """Genere un clic rapide synthetique (buffer) pour fallback."""
        init = pg.mixer.get_init()
        if not init:
            return None
        rate, fmt, chans = init
        bits = abs(fmt) if fmt else 16
        signed = fmt < 0
        if bits not in (8, 16):
            bits = 16; signed = True
        samples = max(12, int(rate * (dur_ms / 1000.0)))
        amp = 9000 if bits == 16 else 70
        sample_type = "h" if bits == 16 else ("b" if signed else "B")
        buf = array.array(sample_type)
        for i in range(samples):
            env = 1.0 - (i / samples)
            val = math.sin(2 * math.pi * freq * i / rate) * env
            sample = int(val * amp)
            if bits == 8 and not signed:
                sample = max(0, min(255, 128 + sample))
            elif bits == 16:
                sample = max(-32768, min(32767, sample))
            else:
                sample = max(-128, min(127, sample))
            for _ in range(chans or 1):
                buf.append(sample)
        try:
            return pg.mixer.Sound(buffer=buf.tobytes())
        except Exception:
            return None

    def _play_ui_click(self):
        if not self.sfx_clicks:
            return
        try:
            snd = random.choice(self.sfx_clicks)
            snd.set_volume(self.sfx_vol * 0.6)
            snd.play()
        except Exception:
            pass

    def _apply_audio_settings(self):
        self.music_vol = clamp(self.music_vol, 0.0, 1.0)
        self.sfx_vol = clamp(self.sfx_vol, 0.0, 1.0)
        try:
            pg.mixer.music.set_volume(self.music_vol)
        except Exception:
            pass
        for s in (self.sfx_near, self.sfx_death):
            try:
                if s:
                    s.set_volume(self.sfx_vol)
            except Exception:
                pass
        for s in (self.sfx_clicks or []):
            try:
                if s:
                    s.set_volume(self.sfx_vol * 0.9)
            except Exception:
                pass
        globals()['THEME_LIGHT'] = self.theme_light
        if hasattr(self, "_save_quests"):
            self._save_quests()

    def _load_music_library(self):
        tracks = []
        seen = set()
        def add_folder(folder):
            if not os.path.isdir(folder):
                return
            for name in os.listdir(folder):
                if name.lower().endswith((".mp3", ".ogg", ".wav", ".flac")):
                    full = os.path.join(folder, name)
                    if full not in seen:
                        seen.add(full); tracks.append(full)
        add_folder(MUSIC_DIR)
        if os.path.isdir(LEGACY_MUSIC_DIR) and LEGACY_MUSIC_DIR != MUSIC_DIR:
            add_folder(LEGACY_MUSIC_DIR)
        if os.path.exists(MENU_MUSIC_PATH) and MENU_MUSIC_PATH not in seen:
            seen.add(MENU_MUSIC_PATH); tracks.append(MENU_MUSIC_PATH)
        # pref assets/audio/music, fallback legacy dir + menu_theme
        tracks.sort()
        return tracks

    def _play_track(self, idx):
        if not AUDIO_AVAILABLE:
            return
        if not self.music_tracks:
            return
        path = self.music_tracks[idx % len(self.music_tracks)]
        try:
            pg.mixer.music.stop()
            pg.mixer.music.load(path)
            vol = self.music_vol if not getattr(self, "music_blocked", False) else 0.0
            pg.mixer.music.set_volume(vol)
            pg.mixer.music.play(0, fade_ms=800)
            pg.mixer.music.set_endevent(MUSIC_END_EVENT)
            self.music_last_idx = idx % len(self.music_tracks)
            roll = self.music_last_idx + 1
            print(f"Piste musique choisie ({roll}/{len(self.music_tracks)}): {os.path.basename(path)}")
        except Exception as e:
            print("Erreur lecture musique:", e)

    def _pick_next_track_idx(self):
        """Choisit un numero entre 1 et 8 (ou len) sans repeter la piste precedente."""
        if not self.music_tracks:
            return None
        total = len(self.music_tracks)
        if total == 1:
            return 0
        choices = list(range(total))
        if self.music_last_idx is not None and self.music_last_idx in choices:
            choices.remove(self.music_last_idx)
        return random.choice(choices)

    def _play_random_track(self):
        if not AUDIO_AVAILABLE:
            return
        idx = self._pick_next_track_idx()
        if idx is None:
            return
        self.music_idx = idx
        self._play_track(idx)

    def _load_tutorial_pref(self):
        pref = None
        try:
            if os.path.exists(TUTORIAL_PREF_PATH):
                with open(TUTORIAL_PREF_PATH, "r", encoding="utf-8") as f:
                    pref = (f.read().strip() or "").lower()
                    self.disable_tutorial = (pref == "non")
            else:
                self.disable_tutorial = False
        except Exception:
            self.disable_tutorial = False
        # afficher le tuto au demarrage uniquement si le fichier indique "oui" (par defaut: on)
        if pref == "non":
            self.show_tutorial = False
        elif pref == "oui" or pref is None:
            self.show_tutorial = True
        else:
            self.show_tutorial = False
        self.tutorial_audio_played = False
        self.music_blocked = self.show_tutorial

    def _save_tutorial_pref(self):
        try:
            with open(TUTORIAL_PREF_PATH, "w", encoding="utf-8") as f:
                f.write("non" if self.disable_tutorial else "oui")
        except Exception:
            pass

    def _start_music_playlist(self):
        if not AUDIO_AVAILABLE:
            self.music_tracks = []
            self.music_last_idx = None
            return
        self.music_tracks = self._load_music_library()
        self.music_last_idx = None
        if not self.music_tracks:
            return
        self._play_random_track()

    def _next_track(self):
        if not AUDIO_AVAILABLE:
            return
        if not self.music_tracks:
            return
        self._play_random_track()

    def _pause_music(self):
        try:
            pg.mixer.music.pause()
        except Exception:
            pass

    def _resume_music(self):
        try:
            if getattr(self, "music_blocked", False) or not AUDIO_AVAILABLE:
                return
            pg.mixer.music.unpause()
            pg.mixer.music.set_volume(self.music_vol)
        except Exception:
            pass

    def _copy_text(self, txt):
        try:
            if not pg.scrap.get_init():
                pg.scrap.init()
            pg.scrap.put(pg.SCRAP_TEXT, txt.encode("utf-8"))
            return True
        except Exception:
            return False

    def _paste_text(self):
        try:
            if not pg.scrap.get_init():
                pg.scrap.init()
            data = pg.scrap.get(pg.SCRAP_TEXT)
            if not data:
                return ""
            try:
                return data.decode("utf-8")
            except Exception:
                return data.decode("latin-1", errors="ignore")
        except Exception:
            return ""

    def _hash_pwd(self, pseudo, pwd, salt):
        h = hashlib.sha256()
        h.update(f"{pseudo}:{pwd}:{salt}".encode("utf-8"))
        return h.hexdigest()

    def _open_auth_modal(self, mode):
        self.show_auth_modal = True
        self.auth_mode = mode
        self.auth_field = "pseudo"
        self.auth_pseudo = self.user_profile.get("pseudo", "") if self.user_profile else ""
        self.auth_pwd = ""
        self.auth_status = ""

    def _auth_confirm(self):
        pseudo = (self.auth_pseudo or "").strip()
        pwd = (self.auth_pwd or "")
        if not pseudo or not pwd:
            self.auth_status = "Pseudo et mot de passe requis."
            return
        if self.auth_mode == "signup":
            # pseudo unique: pas de duplicat dans le leaderboard
            if hasattr(self, "leaderboard_manager"):
                for e in self.leaderboard_manager.entries:
                    if e.get("pseudo","").lower() == pseudo.lower():
                        self.auth_status = "Pseudo deja pris dans le leaderboard."
                        return
            salt = base64.urlsafe_b64encode(os.urandom(8)).decode("ascii")
            pwd_hash = self._hash_pwd(pseudo, pwd, salt)
            prof = {"pseudo": pseudo, "password_hash": pwd_hash, "password_salt": salt, "logged_in": True}
            self.user_profile = prof
            self.account_manager.save(prof)
            self.auth_status = "Compte cree et connecte."
            self.show_auth_modal = False
        else:
            stored = self.account_manager.profile or {}
            salt = stored.get("password_salt", "")
            # compat legacy (sans sel)
            if not salt and stored.get("password_hash"):
                legacy = hashlib.sha1(f"{pseudo}:{pwd}".encode("utf-8")).hexdigest()
                if pseudo == stored.get("pseudo") and legacy == stored.get("password_hash"):
                    salt = base64.urlsafe_b64encode(os.urandom(8)).decode("ascii")
                    stored["password_salt"] = salt
                    stored["password_hash"] = self._hash_pwd(pseudo, pwd, salt)
            if not salt:
                self.auth_status = "Aucun compte enregistre."
                return
            pwd_hash = self._hash_pwd(pseudo, pwd, salt)
            if pseudo == stored.get("pseudo") and pwd_hash == stored.get("password_hash"):
                stored["logged_in"] = True
                self.user_profile = stored
                self.account_manager.save(stored)
                self.auth_status = "Connecte."
                self.show_auth_modal = False
            else:
                self.auth_status = "Identifiants invalides."

    def _prompt_signup(self):
        self._open_auth_modal("signup")

    def _prompt_login(self):
        self._open_auth_modal("login")

    def _logout_account(self):
        prof = self.account_manager.profile or {}
        prof["logged_in"] = False
        self.user_profile = prof
        self.account_manager.save(prof)
        self.auth_status = "Deconnecte."

    def _delete_account(self):
        self.account_manager.delete()
        self.user_profile = self.account_manager.profile
        self.auth_status = "Compte supprime."
        # purge scores du leaderboard pour ce pseudo
        try:
            if hasattr(self, "leaderboard_manager"):
                pseudo = self.user_profile.get("pseudo", "")
                self.leaderboard_manager.entries = [e for e in self.leaderboard_manager.entries if e.get("pseudo") != pseudo]
                self.leaderboard_manager._save()
        except Exception:
            pass

    def _auth_handle_event(self, e):
        if e.type == pg.KEYDOWN:
            if e.key == pg.K_ESCAPE:
                self.show_auth_modal = False
                return
            if e.key == pg.K_TAB:
                self.auth_field = "pwd" if self.auth_field == "pseudo" else "pseudo"
                return
            if e.key == pg.K_RETURN:
                self._auth_confirm()
                return
            if self.auth_field == "pseudo":
                if e.key == pg.K_BACKSPACE:
                    self.auth_pseudo = self.auth_pseudo[:-1]
                else:
                    ch = e.unicode
                    if ch and 32 <= ord(ch) <= 126 and len(self.auth_pseudo) < 24:
                        self.auth_pseudo += ch
            else:
                if e.key == pg.K_BACKSPACE:
                    self.auth_pwd = self.auth_pwd[:-1]
                else:
                    ch = e.unicode
                    if ch and 32 <= ord(ch) <= 126 and len(self.auth_pwd) < 24:
                        self.auth_pwd += ch

    def _copy_github_link(self):
        if self._copy_text(GITHUB_URL):
            self.copy_feedback_t = 1.2
        else:
            self.copy_feedback_t = 0.6

    def quit_game(self):
        pg.quit(); sys.exit(0)

    def reset(self):
        self.custom_running = False
        self.custom_finished_success = False
        self.current_custom_level = None
        # nouvel arrière-plan aléatoire à chaque run endless
        self.bg_theme_idx = random.randint(0, len(BG_THEMES)-1)
        self.logged_custom_finish = False
        self.world = World(self.seed if not self.training_mode else 0)
        if self.training_mode:
            self.world.scroll = SCROLL_BASE * 0.75
            self.world.spawn_gap = SPAWN_BASE
        self.player = Player(self.world.corr_centers, SKINS[self.skin_idx])
        self.player.mirror_input = self.mirror_input
        self.player.ia_only_mode = self.ia_only_mode
        self.trail.clear()
        self.score = 0.0
        self.state = "playing"
        self.used_god = False
        self.fade_timer = 0.15
        self._resume_music()
        self.chaos_mode = (self.mode_cycle[self.mode_idx].lower() == "chaos")
        self.zen_mode = (self.mode_cycle[self.mode_idx].lower() == "zen")
        self.mirror_input = (self.mode_cycle[self.mode_idx].lower() == "mirror")
        self.ia_only_mode = (self.mode_cycle[self.mode_idx].lower() == "ia only")
        self.ai_enabled = self.ia_only_mode
        self.player.mirror_input = self.mirror_input
        self.player.ia_only_mode = self.ia_only_mode
        self.dash_saves = 0

    def new_seed(self):
        self.seed = int(time.time()) & 0x7fffffff
        self.reset()

    def new_seed_menu(self):
        self.seed = int(time.time()) & 0x7fffffff
        self.world = World(self.seed)
        self._resume_music()

    def start_custom_level(self, level_data):
        self.custom_running = True
        self.custom_finished_success = False
        self.current_custom_level = level_data
        if not level_data.get("id"):
            level_data["id"] = self.level_manager.upsert_level(level_data)
        else:
            self.level_manager.upsert_level(level_data)
        self.last_played_level = level_data.get("id")
        self.world = World(self.seed)
        if level_data.get("bg_theme") is not None:
            self.bg_theme_idx = int(level_data.get("bg_theme", 0))
        speed_mul = float(level_data.get("speed_mul", 1.0))
        self.world.scroll = SCROLL_BASE * speed_mul
        if level_data.get("light_mode"):
            globals()['THEME_LIGHT'] = True
        self.world.load_custom_level(level_data)
        self.player = Player(self.world.corr_centers, SKINS[self.skin_idx])
        self.player.mirror_input = False
        self.player.ia_only_mode = False
        self.trail.clear()
        self.score = 0.0
        self.state = "playing"
        self._resume_music()
        # modes off for custom
        self.chaos_mode = False
        self.zen_mode = False
        self.mirror_input = False
        self.ia_only_mode = False
        self.ai_enabled = False

    def toggle_credits(self):
        self.show_credits = not self.show_credits

    def toggle_leaderboard(self):
        self.show_leaderboard = not self.show_leaderboard
        self.lb_scroll = 0.0
        if self.show_leaderboard:
            self.show_notes = False
            self.show_settings = False
            self.show_credits = False
            self.show_help = False
            self.show_skins_panel = False

    def toggle_settings(self):
        self.show_settings = not self.show_settings
        self.auth_panel_dragging = False
        if self.show_settings:
            self.show_notes = False
            self.show_credits = False
            self.show_leaderboard = False
            self.show_help = False
            self.show_skins_panel = False

    def toggle_notes(self):
        self.show_notes = not self.show_notes
        self.notes_scroll = 0.0
        if self.show_notes:
            self.show_settings = False
            self.show_credits = False
            self.show_leaderboard = False
            self.show_help = False
            self.show_skins_panel = False

    def toggle_help(self):
        self.show_help = not self.show_help
        self.help_scroll = 0.0
        if self.show_help:
            self.show_settings = False
            self.show_credits = False
            self.show_leaderboard = False
            self.show_notes = False
            self.show_skins_panel = False

    def open_editor(self):
        self.show_settings = False
        self.show_credits = False
        self.show_notes = False
        self.show_help = False
        self.show_skins_panel = False
        self.level_editor.reset()
        self.state = "editor"

    def open_levels_menu(self):
        self.show_settings = False
        self.show_credits = False
        self.show_notes = False
        self.show_help = False
        self.show_skins_panel = False
        self.state = "levels_menu"
        self.levels_cursor = 0
        self.levels_scroll = 0
        self.level_import_buffer = ""
        self.import_mode = False
        self.levels_status = ""
        self.level_editor.login_mode = False

    def _handle_levels_event(self, e):
        levels = self.level_manager.list_levels()
        if e.type == pg.MOUSEWHEEL:
            self.levels_scroll += e.y * 30
            return
        if e.type != pg.KEYDOWN:
            return
        if self.import_mode:
            if e.key == pg.K_v and (e.mod & pg.KMOD_CTRL):
                pasted = self.game._paste_text()
                if pasted:
                    self.level_import_buffer = pasted.strip()
                return
            if e.key == pg.K_ESCAPE:
                self.import_mode = False
                return
            if e.key == pg.K_RETURN:
                lv = self.level_manager.import_code(self.level_import_buffer.strip())
                if lv:
                    self.level_manager.upsert_level(lv)
                    self.levels_status = "Niveau importe: %s" % lv.get("name", "?")
                else:
                    self.levels_status = "Code invalide"
                self.import_mode = False
                return
            if e.key == pg.K_BACKSPACE:
                self.level_import_buffer = self.level_import_buffer[:-1]
                return
            ch = e.unicode
            if ch and 32 <= ord(ch) <= 126:
                self.level_import_buffer += ch
            return
        if e.key == pg.K_ESCAPE:
            self.state = "menu"; return
        if e.key == pg.K_UP:
            self.levels_cursor = max(0, self.levels_cursor - 1)
        elif e.key == pg.K_DOWN:
            self.levels_cursor = min(max(0, len(levels)-1), self.levels_cursor + 1)
        elif e.key in (pg.K_RETURN, pg.K_SPACE):
            if levels:
                idx = min(self.levels_cursor, len(levels)-1)
                self.start_custom_level(levels[idx])
        elif e.key == pg.K_e and levels:
            idx = min(self.levels_cursor, len(levels)-1)
            code = self.level_manager.export_code(levels[idx])
            if code:
                copied = self._copy_text(code)
                self.levels_status = "Code copie" if copied else "Code: %s..." % code[:64]
            else:
                self.levels_status = "Export impossible"
        elif e.key == pg.K_i:
            self.import_mode = True
            self.level_import_buffer = ""
        elif e.key == pg.K_v and (e.mod & pg.KMOD_CTRL):
            pasted = self._paste_text()
            if pasted:
                lv = self.level_manager.import_code(pasted.strip())
                if lv:
                    self.level_manager.upsert_level(lv)
                    self.levels_status = "Niveau importe via presse-papier"
                else:
                    self.levels_status = "Code presse-papier invalide"
        elif e.key == pg.K_l and levels:
            idx = min(self.levels_cursor, len(levels)-1)
            self.level_editor.load_level(levels[idx])
            self.state = "editor"
        elif e.key == pg.K_o:
            self._open_auth_modal("login")

    def _handle_custom_complete_event(self, e):
        if e.type != pg.KEYDOWN:
            return
        if e.key in (pg.K_RETURN, pg.K_SPACE):
            if self.current_custom_level:
                self.start_custom_level(self.current_custom_level)
            return
        if e.key == pg.K_m:
            self.custom_running = False
            self.state = "menu"
            self._resume_music()
            return
        if pg.K_1 <= e.key <= pg.K_8:
            idx = e.key - pg.K_1
            if idx < len(DIFF_LABELS) and self.current_custom_level:
                if not self.current_custom_level.get("id"):
                    self.current_custom_level["id"] = self.level_manager.upsert_level(self.current_custom_level)
                label = DIFF_LABELS[idx]
                self.level_manager.vote_difficulty(self.current_custom_level["id"], label)
                self.levels_status = "Vote: %s" % label
            return

    def toggle_skins_panel(self):
        self.show_skins_panel = not self.show_skins_panel
        # remettre le skin sélectionné
        self.player.skin = SKINS[self.skin_idx]
        self.player._build_glow()
        if self.show_skins_panel:
            self.show_settings = False
            self.show_notes = False
            self.show_help = False
            self.show_leaderboard = False

    def next_skin(self):
        self.skin_idx = (self.skin_idx + 1) % len(SKINS)
        self._enforce_skin_unlock()
        self.player.skin = SKINS[self.skin_idx]
        self.player._build_glow()

    def prev_skin(self):
        self.skin_idx = (self.skin_idx - 1) % len(SKINS)
        self._enforce_skin_unlock()
        self.player.skin = SKINS[self.skin_idx]
        self.player._build_glow()

    def _enforce_skin_unlock(self):
        if not self.unlock_skins:
            return
        best = int(self.best_score)
        pseudo = (self.user_profile.get("pseudo") if self.user_profile else "")
        if not pseudo:
            self.skin_idx = 0
            return
        if best < SKINS[self.skin_idx]["req"]:
            unlocked = [i for i, s in enumerate(SKINS) if best >= s["req"]]
            self.skin_idx = unlocked[-1] if unlocked else 0

    # ---------- Events ----------
    def handle_events(self):
        for e in pg.event.get():
            if e.type == pg.QUIT:
                self.quit_game()
            if e.type == MUSIC_END_EVENT:
                self._next_track()
                continue
            if self.state == "menu" and self.show_auth_modal:
                self._auth_handle_event(e)
                continue
            if self.state == "editor":
                self.level_editor.handle_event(e)
                continue
            if self.state == "levels_menu":
                self._handle_levels_event(e)
                continue
            if self.state == "custom_complete":
                self._handle_custom_complete_event(e)
                continue
            if self.show_tutorial:
                if (e.type == pg.KEYDOWN and e.key in (pg.K_SPACE, pg.K_RETURN, pg.K_ESCAPE)) or (e.type == pg.MOUSEBUTTONDOWN):
                    self.show_tutorial = False
                    self.music_blocked = False
                    try:
                        if self.tutorial_voice:
                            self.tutorial_voice.stop()
                    except Exception:
                        pass
                    try:
                        pg.mixer.music.set_volume(self.music_vol)
                        pg.mixer.music.unpause()
                    except Exception:
                        pass
                    self._save_tutorial_pref()
                continue
            if e.type == pg.KEYDOWN:
                if e.key == pg.K_ESCAPE:
                    self.quit_game()
                if e.key == pg.K_s:
                    if self.state == "menu": self.new_seed_menu()
                    elif self.state == "playing" and (not self.custom_running): self.new_seed()
                if e.key == pg.K_p and self.state == "playing":
                    self.state = "pause"
                elif e.key == pg.K_p and self.state == "pause":
                    self.state = "playing"
                if e.key == pg.K_i and self.state == "playing":
                    self.ai_enabled = not self.ai_enabled
                    self.player.ai_mode = self.ai_enabled
                if self.state == "pause" and e.key == pg.K_m:
                    self.state = "menu"; self._resume_music()
                if self.state == "menu" and self.show_skins_panel:
                    if e.key == pg.K_LEFT: self.prev_skin()
                    elif e.key == pg.K_RIGHT: self.next_skin()
                if self.state == "menu" and e.key in (pg.K_RETURN, pg.K_SPACE): self.reset()
                elif self.state == "dead" and e.key in (pg.K_r, pg.K_RETURN, pg.K_SPACE): self.reset()
                elif self.state == "dead" and e.key == pg.K_m:
                    self.state = "menu"; self._resume_music()
                elif self.state == "playing":
                    if e.key == pg.K_r: self.reset()
                    elif e.key == pg.K_g:
                        self.god = not self.god
                        self.used_god = self.used_god or self.god
                    elif e.key == pg.K_c:
                        globals()['COMFORT_MODE'] = not globals()['COMFORT_MODE']
                    elif e.key == pg.K_t:
                        self.training_mode = not self.training_mode
                        self.reset()
            # clics en menu
            if self.state == "menu":
                if self.show_notes:
                    if e.type == pg.MOUSEWHEEL:
                        self.notes_scroll += e.y * 22
                    if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                        self.btn_notes_back.handle_event(e)
                    continue
                if getattr(self, "show_leaderboard", False):
                    if e.type == pg.MOUSEWHEEL:
                        self.lb_scroll += e.y * 22
                    if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                        if getattr(self, "lb_mode_rects", None):
                            if self.lb_mode_rects.get("score", pg.Rect(0,0,0,0)).collidepoint(e.pos):
                                self.lb_mode = "score"
                                continue
                            if self.lb_mode_rects.get("creator", pg.Rect(0,0,0,0)).collidepoint(e.pos):
                                self.lb_mode = "creator"
                                continue
                        self.btn_leaderboard_back.handle_event(e)
                    continue
                if self.show_help:
                    if e.type == pg.MOUSEWHEEL:
                        self.help_scroll += e.y * 22
                    if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                        self.btn_help_back.handle_event(e)
                    continue
                if self.show_settings:
                    if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                        if self.auth_header_rect and self.auth_header_rect.collidepoint(e.pos):
                            self.auth_panel_dragging = True
                            self.auth_panel_drag_off = (e.pos[0] - self.auth_panel_pos[0], e.pos[1] - self.auth_panel_pos[1])
                        else:
                            self._handle_settings_click(e.pos)
                        self.btn_settings_back.handle_event(e)
                    elif e.type == pg.MOUSEBUTTONUP and e.button == 1:
                        self.auth_panel_dragging = False
                    elif e.type == pg.MOUSEMOTION and self.auth_panel_dragging:
                        w, h = self.auth_panel_size
                        nx = e.pos[0] - self.auth_panel_drag_off[0]
                        ny = e.pos[1] - self.auth_panel_drag_off[1]
                        self.auth_panel_pos[0] = clamp(nx, 8, W - w - 8)
                        self.auth_panel_pos[1] = clamp(ny, int(H*0.08), H - h - 8)
                    continue
                # boutons principaux
                for b in self.buttons:
                    b.handle_event(e)
                # copie github
                if self.show_credits and e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and self.copy_btn_rect:
                    if self.copy_btn_rect.collidepoint(e.pos):
                        self._copy_github_link()

    # ---------- Update ----------
    def update(self, dt):
        if self.state != "playing": return
        self.last_dt = dt
        if self.custom_running and self.world.custom_mode and self.world.world_x >= self.world.custom_length:
            self.custom_finished_success = True
            self.state = "custom_complete"
            self._pause_music()
            return
        if self.ai_enabled:
            self.player.ai_mode = True
            self.player.ai_dir = self.ai_decide()
            if self.ai_should_dash():
                self.player.ai_dash()
        else:
            self.player.ai_mode = False
        self.player.update(dt)
        boosted_trail = self.player.invulnerable() or self.player.spark_t > 0
        self.trail.emit(dt, self.player.x - self.player.r * 0.6, self.player.y, self.player.skin["col"], boosted_trail and self.dynamic_trails)
        self.trail.update(dt)
        if self.chaos_mode:
            base_scroll = self.world.scroll
            jitter = 1.0 + random.uniform(-0.18, 0.22)
            self.world.scroll = clamp(base_scroll * jitter, SCROLL_BASE * 0.5, SCROLL_BASE * 1.8)
            self.world.spawn_gap = clamp(self.world.spawn_gap * jitter, SPAWN_MIN, SPAWN_BASE * 1.2)
            self.world.update(dt)
            self.world.scroll = base_scroll
        else:
            self.world.update(dt)

        base = self.world.scroll * dt / 10.0
        self.score += base * self.player.mult
        self.world.score_softcap = self.score
        if self.custom_running and self.custom_finished_success and not self.logged_custom_finish:
            self.logged_custom_finish = True
            pseudo = (self.user_profile.get("pseudo") if self.user_profile else "") or f"Player{random.randint(1000,9999)}"
            self.level_manager.bump_stat(pseudo, "finished", 1)
        # quetes locales
        self._update_quests(dt)
        # achievements
        self._update_achievements(dt)
        # déclenche les respirations: max 3, tous les RELIEF_SCORE_STEP points
        if self.world.relief_used < RELIEF_MAX and self.score >= self.world.relief_next_score:
            self.world.relief_timer = RELIEF_TIME
            self.world.relief_used += 1
            self.world.relief_next_score += RELIEF_SCORE_STEP

        for o in self.world.obs:
            if isinstance(o, OneWayTP): o.collide(self.player)
            if isinstance(o, Turret):
                proj = o.spawn_projectile()
                if proj: self.world.obs.append(proj)

        if any(o.near(self.player, self.player.near_mask) for o in self.world.obs):
            prev_cd = self.player.near_sfx_cd
            self.player.on_near()
            if self.sfx_near and prev_cd <= 0:
                self.sfx_near.play()

        if self.zen_mode:
            self.player.alive = True
        if (not self.god) and self.player.alive and (not self.player.invulnerable()) and (not self.zen_mode):
            for o in self.world.obs:
                if not isinstance(o, OneWayTP) and o.collide(self.player):
                    self.player.alive = False
                    self._pause_music()
                    if self.sfx_death: self.sfx_death.play()
                    break
        # dash save (invul) collision check
        if self.player.invulnerable():
            for o in self.world.obs:
                if not isinstance(o, OneWayTP) and o.collide(self.player):
                    self.dash_saves += 1
                    break

        if not self.player.alive:
            if self.custom_running:
                self.custom_finished_success = False
                self.state = "custom_complete"
            else:
                self.best_score = max(self.best_score, self.score)
                self._save_best()
                # submit leaderboard
                try:
                    # pas de soumission en GOD mode (même si activé brièvement)
                    if not self.god and getattr(self, "used_god", False) is False:
                        pseudo = (self.user_profile.get("pseudo") if self.user_profile else "") or f"Player{random.randint(1000,9999)}"
                        if hasattr(self, "leaderboard_manager"):
                            stats = self.level_manager.get_stats(pseudo)
                            self.leaderboard_manager.submit(pseudo, int(self.score), seed=self.seed, replay_hash="", created=stats.get("created",0), finished=stats.get("finished",0))
                except Exception:
                    pass
                self.state = "dead"
        # achievements update
        self._update_achievements(dt)

    # ---------- Draw ----------
    def draw_hud(self):
        meters = int(self.world.world_x // 10)
        scr = int(self.score); best = int(self.best_score)
        draw_text(self.screen, f"Score: {scr}  (x{self.player.mult:.1f})", 28, 12, 10, "topleft")
        draw_text(self.screen, f"Record: {best}   Seed: {self.seed}", 18, 14, 44, "topleft", col=UI_DIM, bold=False)
        dash_txt = "Dash prêt" if self.player.dash_cd <= 0 else f"Dash: {self.player.dash_cd:.1f}s"
        draw_text(self.screen, dash_txt, 16, 14, 66, "topleft", col=UI_DIM, bold=False)
        draw_text(self.screen, f"Vitesse: {int(self.world.scroll)}  Densite: {int(self.world.spawn_gap)}  Dist(m): {meters}", 16, W-12, 12, "topright", col=UI_DIM, bold=False)
        if self.world.relief_timer > 0:
            draw_text(self.screen, "Respire...", 18, W-12, 34, "topright", col=LINE_COL, bold=False)
        if self.ai_enabled:
            draw_text(self.screen, "IA (I)", 18, W-12, 56, "topright", col=LINE_COL, bold=False)
        if self.god:
            draw_text(self.screen, "GOD MODE", 20, W//2, 12, "midtop")
        # version en overlay discret
        draw_text(self.screen, f"v{self.version}", 14, W-12, H-12, "bottomright", col=UI_DIM, bold=False)
        # quetes (indicatif)
        if hasattr(self, "quests_progress"):
            qy = 84
            for q in self.quests:
                done = self.quests_progress.get(q["id"], {}).get("done", False)
                prog = int(self.quests_progress.get(q["id"], {}).get("progress", 0))
                targ = q.get("target", 1)
                txt = f"{q['name']}: {'OK' if done else f'{prog}/{targ}'}"
                draw_text(self.screen, txt, 14, W-12, qy, "topright", col=(0,0,0) if done else (30,30,30), bold=False)
                qy += 18
        if COMFORT_MODE:
            draw_text(self.screen, "CONFORT ON (C)", 16, W//2, 58, "midtop", col=UI_DIM, bold=False)
        else:
            draw_text(self.screen, "CONFORT OFF (C)", 16, W//2, 58, "midtop", col=UI_DIM, bold=False)

    def _draw_title_block(self, lp_rect):
        # Titre + bande sombre pour lisibilite
        t = pg.time.get_ticks()/1000.0
        title_bob = int(math.sin(t*2.0) * 4)
        title_txt = "REFLEXE"
        # contour + ombre
        draw_text(self.screen, title_txt, 84, lp_rect.centerx, lp_rect.top + 12 + title_bob, "midtop", col=FG, shadow=True, stroke=True)
        # sous-titre optionnel (vide pour ne pas afficher)
        sub = ""
        if sub:
            band = pg.Rect(lp_rect.left+16, lp_rect.top+110, lp_rect.width-32, 30)
            pg.draw.rect(self.screen, (0,0,0,160), band, border_radius=6)
            sub_img = self.font_sub.render(sub, True, (230,230,230))
            self.screen.blit(sub_img, (band.left+10, band.top+4))

    def _draw_tutorial_bubble(self, popup_x=None):
        bw, bh = 240, 120
        bubble = make_panel(bw, bh)
        br = bubble.get_rect(topleft=(int(W*0.04), int(H*0.06)))
        self.screen.blit(bubble, br.topleft)
        # petite animation bouche/yeux: phase sur ticks
        t = pg.time.get_ticks() / 1000.0
        mouth = 1.0 + 0.4 * math.sin(t * 6.0)
        eyes = 1.0 + 0.2 * math.sin(t * 3.5 + 1.2)
        _draw_robot_face(self.screen, (br.left + 50, br.centery), r=26, mouth_scale=mouth, eye_scale=eyes)
        # indicateur vocal discret (barres pulsantes)
        pulse = 6 + 3 * math.sin(t * 8.0)
        for i in range(3):
            h = 8 + pulse * (0.8 - i*0.2)
            pg.draw.rect(self.screen, ACCENT, (br.left + 100 + i*10, br.centery + 10, 6, -h), border_radius=3)
        draw_text(self.screen, "BOT-01", 16, br.left + 100, br.top + 8, "topleft", col=UI_DIM, bold=False)
        draw_text(self.screen, "Appuie pour passer", 14, br.left + 100, br.bottom - 20, "topleft", col=ACCENT, bold=False)

    def _draw_github_icon(self, surf, center, main_col=FG):
        cx, cy = center
        r = 11
        bg_col = (230, 235, 240)
        cat_col = main_col if len(main_col)==3 else main_col[:3]
        pg.draw.circle(surf, bg_col, (cx, cy), r+3)
        pg.draw.circle(surf, cat_col, (cx, cy+2), r)
        # decoupe pour le cou
        pg.draw.rect(surf, bg_col, pg.Rect(cx-6, cy+3, 12, 8))
        # oreilles
        pg.draw.polygon(surf, cat_col, [(cx-6, cy-2), (cx-8, cy-10), (cx-2, cy-4)])
        pg.draw.polygon(surf, cat_col, [(cx+6, cy-2), (cx+8, cy-10), (cx+2, cy-4)])
        # queue
        pg.draw.arc(surf, cat_col, pg.Rect(cx+4, cy+2, 10, 10), math.radians(30), math.radians(220), 3)

    def _draw_slider(self, label, rect, value, color):
        draw_text(self.screen, label, 16, rect.left, rect.top - 16, "topleft", col=UI_DIM, bold=False)
        pg.draw.rect(self.screen, (60, 60, 60), rect.inflate(4, 8), border_radius=10)
        pg.draw.rect(self.screen, (30, 30, 30), rect, border_radius=8)
        fill_w = int(rect.width * clamp(value, 0.0, 1.0))
        pg.draw.rect(self.screen, color, (rect.left, rect.top, fill_w, rect.height), border_radius=8)
        pct = int(value * 100)
        draw_text(self.screen, f"{pct}%", 14, rect.right - 4, rect.centery - 2, "midright", col=FG, bold=True)

    def _draw_settings_panel(self, popup_x=None, sr_override=None):
        if sr_override:
            sr = sr_override
        else:
            sr = pg.Rect(int(popup_x), int(H*0.12), int(W*0.36), 300)
        panel = make_panel(sr.width, sr.height)
        self.screen.blit(panel, sr.topleft)
        draw_text(self.screen, "Parametres", 26, sr.centerx, sr.top + 10, "midtop")

        music_rect = pg.Rect(sr.left + 18, sr.top + 60, sr.width - 36, 18)
        sfx_rect = pg.Rect(sr.left + 18, sr.top + 104, sr.width - 36, 18)
        self._draw_slider("Musique", music_rect, self.music_vol, (90, 180, 255))
        self._draw_slider("SFX", sfx_rect, self.sfx_vol, (255, 180, 120))

        comfort_rect = pg.Rect(sr.left + 18, sr.top + 144, 160, 32)
        pg.draw.rect(self.screen, (40, 40, 40), comfort_rect, border_radius=14)
        if COMFORT_MODE:
            pg.draw.rect(self.screen, (120, 200, 255), comfort_rect, 0, border_radius=14)
            draw_text(self.screen, "Confort ON", 16, comfort_rect.centerx, comfort_rect.centery-2, "center")
        else:
            pg.draw.rect(self.screen, (60, 60, 60), comfort_rect, 0, border_radius=14)
            draw_text(self.screen, "Confort OFF", 16, comfort_rect.centerx, comfort_rect.centery-2, "center", col=UI_DIM, bold=False)
        draw_text(self.screen, "Clique pour basculer", 12, comfort_rect.right + 6, comfort_rect.centery-2, "midleft", col=UI_DIM, bold=False)

        training_rect = pg.Rect(sr.left + 18, sr.top + 184, 160, 32)
        pg.draw.rect(self.screen, (40, 40, 40), training_rect, border_radius=14)
        if self.training_mode:
            pg.draw.rect(self.screen, (120, 200, 160), training_rect, 0, border_radius=14)
            draw_text(self.screen, "Training ON", 16, training_rect.centerx, training_rect.centery-2, "center")
        else:
            pg.draw.rect(self.screen, (60, 60, 60), training_rect, 0, border_radius=14)
            draw_text(self.screen, "Training OFF", 16, training_rect.centerx, training_rect.centery-2, "center", col=UI_DIM, bold=False)
        draw_text(self.screen, "Entrainement: seed 0, scroll reduit", 12, training_rect.right + 6, training_rect.centery-2, "midleft", col=UI_DIM, bold=False)

        row_y = training_rect.bottom + 12
        btn_h = 30
        btn_w = 120
        # fps lock
        fps_rect = pg.Rect(sr.left + 18, row_y, btn_w, btn_h)
        pg.draw.rect(self.screen, (40, 40, 40), fps_rect, border_radius=10)
        pg.draw.rect(self.screen, BTN_BORDER, fps_rect, 1, border_radius=10)
        draw_text(self.screen, f"FPS: {self.fps_cap}", 14, fps_rect.centerx, fps_rect.centery-2, "center")

        theme_rect = pg.Rect(fps_rect.right + 12, row_y, btn_w, btn_h)
        pg.draw.rect(self.screen, (40, 40, 40), theme_rect, border_radius=10)
        pg.draw.rect(self.screen, BTN_BORDER, theme_rect, 1, border_radius=10)
        draw_text(self.screen, "Clair" if self.theme_light else "Sombre", 14, theme_rect.centerx, theme_rect.centery-2, "center")

        scan_rect = pg.Rect(theme_rect.right + 12, row_y, btn_w, btn_h)
        pg.draw.rect(self.screen, (40, 40, 40), scan_rect, border_radius=10)
        pg.draw.rect(self.screen, BTN_BORDER, scan_rect, 1, border_radius=10)
        draw_text(self.screen, "Scanlines ON" if self.enable_scanlines else "Scanlines OFF", 12, scan_rect.centerx, scan_rect.centery-2, "center")

        row2_y = row_y + btn_h + 10
        vignette_rect = pg.Rect(sr.left + 18, row2_y, btn_w + 20, btn_h)
        pg.draw.rect(self.screen, (40, 40, 40), vignette_rect, border_radius=10)
        pg.draw.rect(self.screen, BTN_BORDER, vignette_rect, 1, border_radius=10)
        draw_text(self.screen, "Vignette ON" if self.enable_vignette else "Vignette OFF", 12, vignette_rect.centerx, vignette_rect.centery-2, "center")

        trail_rect = pg.Rect(vignette_rect.right + 12, row2_y, btn_w + 20, btn_h)
        pg.draw.rect(self.screen, (40, 40, 40), trail_rect, border_radius=10)
        pg.draw.rect(self.screen, BTN_BORDER, trail_rect, 1, border_radius=10)
        draw_text(self.screen, "Trails dyn." if self.dynamic_trails else "Trails simples", 12, trail_rect.centerx, trail_rect.centery-2, "center")

        tutorial_rect = pg.Rect(trail_rect.right + 12, row2_y, btn_w + 40, btn_h)
        pg.draw.rect(self.screen, (40, 40, 40), tutorial_rect, border_radius=10)
        pg.draw.rect(self.screen, BTN_BORDER, tutorial_rect, 1, border_radius=10)
        draw_text(self.screen, "Ne plus afficher le tuto", 12, tutorial_rect.centerx, tutorial_rect.centery-2, "center", col=ACCENT if self.disable_tutorial else UI_DIM)

        mode_rect = pg.Rect(sr.left + 18, row2_y + btn_h + 12, sr.width - 36, 32)
        pg.draw.rect(self.screen, (40, 40, 40), mode_rect, border_radius=12)
        pg.draw.rect(self.screen, BTN_BORDER, mode_rect, 1, border_radius=12)
        draw_text(self.screen, f"Mode: {self.mode_cycle[self.mode_idx]}", 14, mode_rect.centerx, mode_rect.centery-2, "center")
        hint = "Audio, confort, fps lock, theme, vignette/scanlines, trails dynamiques, modes bonus."
        draw_text(self.screen, hint, 12, sr.left + 18, sr.bottom - 18, "topleft", col=UI_DIM, bold=False)

        self.settings_hitboxes["music"] = music_rect
        self.settings_hitboxes["sfx"] = sfx_rect
        self.settings_hitboxes["comfort"] = comfort_rect
        self.settings_hitboxes["training"] = training_rect
        self.settings_hitboxes["fps"] = fps_rect
        self.settings_hitboxes["theme"] = theme_rect
        self.settings_hitboxes["scan"] = scan_rect
        self.settings_hitboxes["vignette"] = vignette_rect
        self.settings_hitboxes["trail"] = trail_rect
        self.settings_hitboxes["tutorial"] = tutorial_rect
        self.settings_hitboxes["mode"] = mode_rect

        # Auth card aside (flottante et deplacable)
        card_w = min(int(sr.width * 0.5), 420)
        card_h = 230
        self.auth_panel_size = (card_w, card_h)
        self.auth_panel_pos[0] = clamp(self.auth_panel_pos[0], 8, W - card_w - 8)
        self.auth_panel_pos[1] = clamp(self.auth_panel_pos[1], int(H*0.08), H - card_h - 8)
        card = make_panel(card_w, card_h, alpha=230)
        cr = card.get_rect(topleft=(int(self.auth_panel_pos[0]), int(self.auth_panel_pos[1])))
        self.auth_panel_rect = cr
        self.auth_header_rect = pg.Rect(cr.left, cr.top, cr.width, 34)
        self.screen.blit(card, cr.topleft)
        pg.draw.rect(self.screen, (255, 255, 255, 32), self.auth_header_rect, border_radius=10)
        draw_text(self.screen, "Compte", 22, cr.left + 14, cr.top + 8, "topleft")
        draw_text(self.screen, "Glisser pour deplacer", 12, cr.right - 14, cr.top + 14, "topright", col=UI_DIM, bold=False)
        pseudo = self.user_profile.get("pseudo", "") if self.user_profile else ""
        pseudo_display = pseudo if (self.user_profile.get("logged_in") and pseudo) else "aucun"
        draw_text(self.screen, f"Connecte: {pseudo_display}", 16, cr.left + 12, cr.top + 44, "topleft", col=UI_DIM, bold=False)
        if self.auth_status:
            draw_text(self.screen, self.auth_status, 14, cr.left + 12, cr.top + 62, "topleft", col=ACCENT, bold=False)

        btn_w, btn_h, pad = cr.width - 24, 34, 10
        btn_signup = pg.Rect(cr.left + 12, cr.top + 74, btn_w, btn_h)
        btn_login = pg.Rect(cr.left + 12, cr.top + 74 + btn_h + pad, btn_w, btn_h)
        btn_logout = pg.Rect(cr.left + 12, cr.top + 74 + 2*(btn_h + pad), btn_w, btn_h)
        btn_delete = pg.Rect(cr.left + 12, cr.top + 74 + 3*(btn_h + pad), btn_w, btn_h)
        for rect, txt in [(btn_signup, "Sign up"), (btn_login, "Login"), (btn_logout, "Logout"), (btn_delete, "Supprimer compte")]:
            pg.draw.rect(self.screen, BTN_BG, rect, border_radius=10)
            pg.draw.rect(self.screen, BTN_BORDER, rect, 2, border_radius=10)
            draw_text(self.screen, txt, 16, rect.centerx, rect.centery-8, "midtop")
        self.auth_buttons = {"signup": btn_signup, "login": btn_login, "logout": btn_logout, "delete": btn_delete}
        if self.show_auth_modal:
            modal_w, modal_h = 320, 240
            modal = make_panel(modal_w, modal_h, alpha=245)
            mr = modal.get_rect(center=(int(sr.left + sr.width*0.30), sr.centery))
            self.screen.blit(modal, mr.topleft)
            draw_text(self.screen, "Identification", 24, mr.centerx, mr.top + 12, "midtop")
            lab1 = "Pseudo"
            lab2 = "Mot de passe"
            draw_text(self.screen, lab1, 16, mr.left + 14, mr.top + 52, "topleft")
            draw_text(self.screen, lab2, 16, mr.left + 14, mr.top + 102, "topleft")
            inp1 = pg.Rect(mr.left + 12, mr.top + 70, modal_w - 24, 26)
            inp2 = pg.Rect(mr.left + 12, mr.top + 120, modal_w - 24, 26)
            for rect, active in [(inp1, self.auth_field=="pseudo"), (inp2, self.auth_field=="pwd")]:
                pg.draw.rect(self.screen, (20,20,20), rect, border_radius=6)
                pg.draw.rect(self.screen, ACCENT if active else BTN_BORDER, rect, 2, border_radius=6)
            draw_text(self.screen, self.auth_pseudo, 16, inp1.left + 8, inp1.centery-2, "midleft", col=FG)
            masked = "*"*len(self.auth_pwd)
            draw_text(self.screen, masked, 16, inp2.left + 8, inp2.centery-2, "midleft", col=FG)
            draw_text(self.screen, "Entree: valider / Echap: fermer / Tab: changer champ", 14, mr.centerx, mr.bottom - 18, "midtop", col=UI_DIM, bold=False)
        

    def _handle_settings_click(self, pos):
        if not self.settings_hitboxes:
            return
        action_done = False
        music_rect = self.settings_hitboxes.get("music")
        sfx_rect = self.settings_hitboxes.get("sfx")
        comfort_rect = self.settings_hitboxes.get("comfort")
        fps_rect = self.settings_hitboxes.get("fps")
        theme_rect = self.settings_hitboxes.get("theme")
        scan_rect = self.settings_hitboxes.get("scan")
        vignette_rect = self.settings_hitboxes.get("vignette")
        trail_rect = self.settings_hitboxes.get("trail")
        mode_rect = self.settings_hitboxes.get("mode")
        if getattr(self, "auth_buttons", None):
            if self.auth_buttons["signup"].collidepoint(pos):
                self._prompt_signup()
                return self._play_ui_click()
            if self.auth_buttons["login"].collidepoint(pos):
                self._prompt_login()
                return self._play_ui_click()
            if self.auth_buttons["logout"].collidepoint(pos):
                self._logout_account()
                return self._play_ui_click()
            if self.auth_buttons["delete"].collidepoint(pos):
                self._delete_account()
                return self._play_ui_click()
        if music_rect and music_rect.collidepoint(pos):
            rel = (pos[0] - music_rect.left) / music_rect.width
            self.music_vol = clamp(rel, 0.0, 1.0)
            self._apply_audio_settings()
            action_done = True
        elif sfx_rect and sfx_rect.collidepoint(pos):
            rel = (pos[0] - sfx_rect.left) / sfx_rect.width
            self.sfx_vol = clamp(rel, 0.0, 1.0)
            self._apply_audio_settings()
            action_done = True
        elif comfort_rect and comfort_rect.collidepoint(pos):
            globals()['COMFORT_MODE'] = not globals()['COMFORT_MODE']
            action_done = True
        elif self.settings_hitboxes.get("training") and self.settings_hitboxes["training"].collidepoint(pos):
            self.training_mode = not self.training_mode
            action_done = True
        elif fps_rect and fps_rect.collidepoint(pos):
            self.fps_cap = 120 if self.fps_cap == 60 else (0 if self.fps_cap == 120 else 60)
            action_done = True
        elif theme_rect and theme_rect.collidepoint(pos):
            self.theme_light = not self.theme_light
            globals()['THEME_LIGHT'] = self.theme_light
            action_done = True
        elif scan_rect and scan_rect.collidepoint(pos):
            self.enable_scanlines = not self.enable_scanlines
            action_done = True
        elif vignette_rect and vignette_rect.collidepoint(pos):
            self.enable_vignette = not self.enable_vignette
            action_done = True
        elif trail_rect and trail_rect.collidepoint(pos):
            self.dynamic_trails = not self.dynamic_trails
            action_done = True
        elif self.settings_hitboxes.get("tutorial") and self.settings_hitboxes["tutorial"].collidepoint(pos):
            self.disable_tutorial = not self.disable_tutorial
            self.show_tutorial = not self.disable_tutorial
            self.music_blocked = self.show_tutorial
            self.tutorial_audio_played = False
            self._save_tutorial_pref()
            action_done = True
        elif mode_rect and mode_rect.collidepoint(pos):
            self.mode_idx = (self.mode_idx + 1) % len(self.mode_cycle)
            self.chaos_mode = (self.mode_cycle[self.mode_idx].lower() == "chaos")
            self.zen_mode = (self.mode_cycle[self.mode_idx].lower() == "zen")
            self.mirror_input = (self.mode_cycle[self.mode_idx].lower() == "mirror")
            self.ia_only_mode = (self.mode_cycle[self.mode_idx].lower() == "ia only")
            self.ai_enabled = self.ia_only_mode
            if self.player:
                self.player.mirror_input = self.mirror_input
                self.player.ia_only_mode = self.ia_only_mode
            action_done = True
        if action_done:
            self._play_ui_click()

    def draw_notes_fullscreen(self):
        overlay = pg.Surface((W, H), pg.SRCALPHA)
        overlay.fill((2, 2, 6, 255))
        self.screen.blit(overlay, (0, 0))

        draw_text(self.screen, "Notes & Roadmap", 46, int(W*0.52), int(H*0.10), "midtop", shadow=True, stroke=True)
        draw_text(self.screen, "Releases, snapshots, patch notes et multijoueur", 20, int(W*0.52), int(H*0.17), "midtop", col=UI_DIM, bold=False)

        panel = make_panel(int(W*0.90), int(H*0.74))
        pr = panel.get_rect(center=(W//2, int(H*0.58)))
        self.screen.blit(panel, pr.topleft)

        content_clip = pr.inflate(-26, -30)
        prev_clip = self.screen.get_clip()
        self.screen.set_clip(content_clip)

        start_y = content_clip.top + 18
        y = start_y + self.notes_scroll
        sections = [
            ("Releases", RELEASE_NOTES, (90, 180, 255)),
            ("Snapshots", SNAPSHOT_NOTES, (160, 255, 200)),
            ("Patch notes", PATCH_NOTES, (255, 220, 120)),
            ("Roadmap", UPCOMING_NOTES, (255, 140, 160)),
        ]
        x = content_clip.left + 8
        for title, entries, col in sections:
            draw_text(self.screen, title, 22, x, y, "topleft", col=col)
            y += 24
            for entry in entries:
                # badge couleur selon canal (affiche uniquement si canal defini ou inferé par section)
                infer = "Patch" if title == "Patch notes" else ("Roadmap" if title == "Roadmap" else None)
                chan = entry.get("channel") or infer
                if chan:
                    badge_col = {
                        "Release": (90, 200, 120),
                        "Stable": (90, 160, 240),
                        "Snapshot": (240, 160, 80),
                        "Patch": (255, 220, 90),
                        "Roadmap": (255, 120, 120),
                    }.get(chan, (120, 120, 120))
                    badge_w, badge_h = 70, 18
                    badge_rect = pg.Rect(x + 10, int(y), badge_w, badge_h)
                    pg.draw.rect(self.screen, badge_col, badge_rect, border_radius=6)
                    draw_text(self.screen, chan, 14, badge_rect.centerx, badge_rect.centery-2, "center", col=(0,0,0))
                    draw_text(self.screen, f"{entry['ver']}  ({entry['date']})", 18, badge_rect.right + 8, y, "topleft")
                    y += 20
                else:
                    draw_text(self.screen, f"{entry['ver']}  ({entry['date']})", 18, x + 10, y, "topleft")
                    y += 18
                for it in entry["items"]:
                    draw_text(self.screen, f"- {it}", 16, x + 22, y, "topleft", col=UI_DIM, bold=False)
                    y += 18
                y += 6
            y += 12
        content_height = y - start_y - self.notes_scroll
        view_h = content_clip.height
        min_offset = min(0, view_h - content_height - 12)
        self.notes_scroll = clamp(self.notes_scroll, min_offset, 0)
        if content_height > view_h:
            scroll_range = (0 - min_offset) or 1
            bar_h = max(50, int(view_h * (view_h / content_height)))
            rel = abs(self.notes_scroll) / scroll_range
            bar_y = content_clip.top + int((view_h - bar_h) * rel)
            bar_x = pr.right - 12
            pg.draw.rect(self.screen, (80, 80, 80), (bar_x, bar_y, 4, bar_h), border_radius=4)

        self.screen.set_clip(prev_clip)

        self.btn_notes_back.update(pg.mouse.get_pos())
        self.btn_notes_back.draw(self.screen)

    def draw_leaderboard_fullscreen(self):
        overlay = pg.Surface((W, H), pg.SRCALPHA)
        overlay.fill((2, 2, 6, 255))
        self.screen.blit(overlay, (0, 0))

        draw_text(self.screen, "Leaderboard", 46, int(W*0.52), int(H*0.10), "midtop", shadow=True, stroke=True)
        panel = make_panel(int(W*0.90), int(H*0.74))
        pr = panel.get_rect(center=(W//2, int(H*0.58)))
        self.screen.blit(panel, pr.topleft)

        content_clip = pr.inflate(-26, -30)
        prev_clip = self.screen.get_clip()
        self.screen.set_clip(content_clip)

        start_y = content_clip.top + 18
        y = start_y + self.lb_scroll
        x = content_clip.left + 12
        entries = self.leaderboard_manager.valid_entries()
        # bouton mode
        btn_w, btn_h = 120, 26
        score_rect = pg.Rect(content_clip.right - btn_w*2 - 16, content_clip.top, btn_w, btn_h)
        creator_rect = pg.Rect(content_clip.right - btn_w - 8, content_clip.top, btn_w, btn_h)
        self.lb_mode_rects = {"score": score_rect, "creator": creator_rect}
        for rect, label, active in [
            (score_rect, "Scores", self.lb_mode == "score"),
            (creator_rect, "Comptes", self.lb_mode == "creator"),
        ]:
            pg.draw.rect(self.screen, (40, 40, 40), rect, border_radius=8)
            pg.draw.rect(self.screen, ACCENT if active else BTN_BORDER, rect, 2, border_radius=8)
            draw_text(self.screen, label, 14, rect.centerx, rect.centery-2, "center", col=ACCENT if active else FG)

        user_pseudo = (self.user_profile.get("pseudo") if self.user_profile else "") or "Player"
        draw_text(self.screen, f"Pseudo: {user_pseudo}", 18, x, y, "topleft", col=UI_DIM, bold=False)
        y += 24
        if not entries:
            draw_text(self.screen, "Aucun score pour le moment.", 20, x, y, "topleft", col=UI_DIM, bold=False)
        else:
            if self.lb_mode == "score":
                for idx, e in enumerate(entries[:20], start=1):
                    pseudo = e.get('pseudo','???')
                    score = e.get('score',0)
                    seed = e.get('seed',0)
                    badge = None
                    if idx == 1:
                        badge = ("or", (255, 215, 80))
                    elif idx == 2:
                        badge = ("argent", (180, 190, 200))
                    elif idx == 3:
                        badge = ("bronze", (220, 140, 90))
                    crown_col = badge[1] if badge else None
                    if pseudo.lower() == "bibliTechLab".lower():
                        badge = ("Createur", (80, 180, 255))
                        crown_col = (100, 180, 255)
                    if badge:
                        btxt, bcol = badge
                        brect = pg.Rect(x, int(y), 90, 20)
                        pg.draw.rect(self.screen, bcol, brect, border_radius=6)
                        draw_text(self.screen, btxt, 14, brect.centerx, brect.centery-2, "center", col=(0,0,0))
                        cx = brect.right + 6
                    else:
                        cx = x
                    if crown_col:
                        pg.draw.polygon(self.screen, crown_col, [(cx+10, y+2),(cx+18,y+14),(cx+26,y+2),(cx+34,y+14),(cx+42,y+2)])
                        cx += 48
                    txt = f"#{idx}  {pseudo}  -  {score:.0f}  (seed {seed})"
                    draw_text(self.screen, txt, 20, cx, y, "topleft")
                    y += 22
            else:
                creators = {}
                for e in entries:
                    p = e.get("pseudo","")
                    if not p: continue
                    st = creators.setdefault(p, {"created":0,"finished":0})
                    st["created"] = max(st["created"], int(e.get("created",0)))
                    st["finished"] = max(st["finished"], int(e.get("finished",0)))
                creator_list = sorted(creators.items(), key=lambda kv: (kv[1]["created"], kv[1]["finished"]), reverse=True)
                for idx, (pseudo, st) in enumerate(creator_list[:20], start=1):
                    badge = None
                    crown_col = None
                    if idx == 1:
                        badge = ("or", (255, 215, 80))
                    elif idx == 2:
                        badge = ("argent", (180, 190, 200))
                    elif idx == 3:
                        badge = ("bronze", (220, 140, 90))
                    if pseudo.lower() == "bibliTechLab".lower():
                        badge = ("Createur", (80, 180, 255))
                        crown_col = (100, 180, 255)
                    if badge:
                        btxt, bcol = badge
                        brect = pg.Rect(x, int(y), 90, 20)
                        pg.draw.rect(self.screen, bcol, brect, border_radius=6)
                        draw_text(self.screen, btxt, 14, brect.centerx, brect.centery-2, "center", col=(0,0,0))
                        cx = brect.right + 6
                    else:
                        cx = x
                    if crown_col:
                        pg.draw.polygon(self.screen, crown_col, [(cx+10, y+2),(cx+18,y+14),(cx+26,y+2),(cx+34,y+14),(cx+42,y+2)])
                        cx += 48
                    txt = f"#{idx}  {pseudo}  -  Crees: {st['created']}  Finis: {st['finished']}"
                    draw_text(self.screen, txt, 20, cx, y, "topleft")
                    y += 22
        content_height = y - start_y - self.lb_scroll
        view_h = content_clip.height
        min_offset = min(0, view_h - content_height - 12)
        self.lb_scroll = clamp(self.lb_scroll, min_offset, 0)
        if content_height > view_h:
            scroll_range = (0 - min_offset) or 1
            bar_h = max(50, int(view_h * (view_h / content_height)))
            rel = abs(self.lb_scroll) / scroll_range
            bar_y = content_clip.top + int((view_h - bar_h) * rel)
            bar_x = pr.right - 12
            pg.draw.rect(self.screen, (80, 80, 80), (bar_x, bar_y, 4, bar_h), border_radius=4)

        self.screen.set_clip(prev_clip)
        self.btn_leaderboard_back.update(pg.mouse.get_pos())
        self.btn_leaderboard_back.draw(self.screen)

    def draw_settings_fullscreen(self):
        overlay = pg.Surface((W, H), pg.SRCALPHA)
        overlay.fill((2, 2, 6, 245))
        self.screen.blit(overlay, (0, 0))
        draw_text(self.screen, "Parametres", 46, int(W*0.52), int(H*0.10), "midtop", shadow=True, stroke=True)
        sr = pg.Rect(int(W*0.08), int(H*0.18), int(W*0.84), int(H*0.64))
        self._draw_settings_panel(sr_override=sr)

        self.btn_settings_back.update(pg.mouse.get_pos())
        self.btn_settings_back.draw(self.screen)

    def draw_help_fullscreen(self):
        overlay = pg.Surface((W, H), pg.SRCALPHA)
        overlay.fill((2, 2, 6, 245))
        self.screen.blit(overlay, (0, 0))
        draw_text(self.screen, "Aide & Infos", 46, int(W*0.52), int(H*0.10), "midtop", shadow=True, stroke=True)
        panel = make_panel(int(W*0.90), int(H*0.74))
        pr = panel.get_rect(center=(W//2, int(H*0.58)))
        self.screen.blit(panel, pr.topleft)

        content_clip = pr.inflate(-26, -30)
        prev_clip = self.screen.get_clip()
        self.screen.set_clip(content_clip)

        y = content_clip.top + 12 + self.help_scroll
        x = content_clip.left + 8
        sections = [
            ("Commandes", [
                "Souris/Haut/Bas : deplacement",
                "P : pause   /   M : menu",
                "C : Confort ON/OFF   /   G : GOD mode",
                "I : IA on/off (mode IA Only force l'IA)",
                "S : nouveau seed (menu ou en jeu)",
                "Entree / Espace : lancer une partie",
            ]),
            ("Editeur de niveaux", [
                "1-8 : choisir type (Tri, Laser, Clap, Drone, Mine, Tourelle, TP, Pulse)",
                "Clic pour poser  /  F : mode precision (ghost couleur, pose au curseur)",
                "Precision: A/D micro-nudge X, W/S change de ligne, Entree pour placer",
                "Touches: [ ] longueur niveau | T: taille (Petit->XXL) | S: sauvegarder | Entree: playtest",
                "G: snap grille | Y: dupliquer le dernier | E: supprimer objet sous la souris",
                "Couleurs: piques rouge, lasers cyan, clap or, drone vert, mine rose, tourelle or, TP bleu, pulse violet",
                "TP: 1er clic entree, 2e clic sortie (dx auto), dest_lane visible en preview",
                "Theme B/V: B avance (theme suivant), V recule",
            ]),
            ("Fonctions avancées éditeur", [
                "Preview fantôme: ligne verticale + cercle pour viser placement",
                "Export/Import: menu Niveaux > E (export code base64) / I ou Ctrl+V (coller)",
                "Votes difficulté: après partie custom, 1-8 = Facile..AUTO",
                "Stats créateur: niveaux créés/finis comptent dans le leaderboard Comptes",
            ]),
            ("Niveaux custom", [
                "Menu Niveaux: Haut/Bas pour choisir, Entree pour jouer",
                "E : exporter (copie code base64)  /  I ou Ctrl+V : importer un code colle",
                "Votes difficulte apres partie : 1-8 = Facile..AUTO (majorite)",
            ]),
            ("Modes bonus", [
                "Zen : pas de mort (entrainement tranquille)",
                "Chaos : vitesse et spawn fluctuent",
                "Mirror : commandes inversees",
                "IA Only : l'IA joue a votre place",
            ]),
            ("Audio & Musique", [
                "Volume musique/SFX ajustables (Parametres)",
                "Playlist auto : tous les .mp3/.ogg/.wav/.flac dans assets/audio/music (legacy /musi ok)",
                "Passage auto au morceau suivant en fin de piste",
            ]),
            ("Cosmetiques & QoL", [
                "Skins via succes + skins prestige (a venir)",
                "Particules personnalisees, trails dynamiques",
                "Theme clair/sombre, FPS lock, scanlines/vignette toggles",
            ]),
            ("Astuce", [
                "Gauche/Droite : changer de skin dans le menu",
                "Dash : Shift (si dispo) ; TP: auto sur portail quand tp_cd <= 0",
                "IA: active avec I ou via mode IA Only",
            ]),
        ]
        for title, items in sections:
            draw_text(self.screen, title, 22, x, y, "topleft", col=ACCENT)
            y += 22
            for it in items:
                draw_text(self.screen, f"- {it}", 16, x + 12, y, "topleft", col=UI_DIM, bold=False)
                y += 18
            y += 8
        content_height = y - (content_clip.top + 12) - self.help_scroll
        view_h = content_clip.height
        min_offset = min(0, view_h - content_height - 8)
        self.help_scroll = clamp(self.help_scroll, min_offset, 0)
        if content_height > view_h:
            scroll_range = (0 - min_offset) or 1
            bar_h = max(40, int(view_h * (view_h / content_height)))
            rel = abs(self.help_scroll) / scroll_range
            bar_y = content_clip.top + int((view_h - bar_h) * rel)
            bar_x = pr.right - 12
            pg.draw.rect(self.screen, (80, 80, 80), (bar_x, bar_y, 4, bar_h), border_radius=4)

        self.screen.set_clip(prev_clip)
        self.btn_help_back.update(pg.mouse.get_pos())
        self.btn_help_back.draw(self.screen)

    def draw_levels_menu(self):
        t = pg.time.get_ticks()/1000.0
        draw_background(self.screen, t, self.bg_theme_idx)
        panel = make_panel(int(W*0.92), int(H*0.84))
        pr = panel.get_rect(center=(W//2, H//2))
        self.screen.blit(panel, pr.topleft)
        draw_text(self.screen, "Niveaux custom", 42, pr.centerx, pr.top + 12, "midtop", shadow=True, stroke=True)
        draw_text(self.screen, "Entrer: jouer  |  Haut/Bas: selection  |  E: code partage  |  I / Ctrl+V: importer  |  Esc: menu", 16, pr.centerx, pr.top + 52, "midtop", col=UI_DIM, bold=False)

        list_rect = pg.Rect(pr.left + 18, pr.top + 80, pr.width - 36, pr.height - 170)
        levels = self.level_manager.list_levels()
        content_h = len(levels) * 56
        min_offset = min(0, list_rect.height - content_h - 10)
        self.levels_scroll = clamp(self.levels_scroll, min_offset, 0)

        start_y = list_rect.top + self.levels_scroll
        for idx, lv in enumerate(levels):
            y = start_y + idx * 56
            item_rect = pg.Rect(list_rect.left, int(y), list_rect.width, 50)
            if item_rect.bottom < list_rect.top or item_rect.top > list_rect.bottom:
                continue
            active = (idx == self.levels_cursor)
            pg.draw.rect(self.screen, (30, 34, 46) if active else (18, 20, 26), item_rect, border_radius=8)
            pg.draw.rect(self.screen, BTN_BORDER, item_rect, width=1, border_radius=8)
            diff = self.level_manager.current_difficulty(lv)
            name = lv.get("name", "Sans nom")
            author = lv.get("author", {}).get("pseudo", "??")
            size = lv.get("size", "Moyen")
            votes = lv.get("difficulty_votes", {})
            total_votes = sum(votes.values()) if votes else 0
            draw_text(self.screen, f"{name}", 22, item_rect.left + 12, item_rect.top + 6, "topleft", col=FG)
            draw_text(self.screen, f"Auteur: {author}   Taille: {size}   Difficulte: {diff} ({total_votes} votes)", 16, item_rect.left + 12, item_rect.top + 28, "topleft", col=UI_DIM, bold=False)
            draw_text(self.screen, f"{len(lv.get('objects', []))} objets", 16, item_rect.right - 12, item_rect.centery, "topright", col=LINE_COL, bold=False)

        if content_h > list_rect.height:
            bar_h = max(40, int(list_rect.height * (list_rect.height / max(1, content_h))))
            scroll_range = (0 - min_offset) or 1
            rel = abs(self.levels_scroll) / scroll_range
            bar_y = list_rect.top + int((list_rect.height - bar_h) * rel)
            bar_x = list_rect.right - 8
            pg.draw.rect(self.screen, (80,80,80), (bar_x, bar_y, 4, bar_h), border_radius=4)

        info_y = list_rect.bottom + 12
        status = self.levels_status or "Importer un code base64 (I ou Ctrl+V) ou exporter (E)."
        if self.import_mode:
            status = "Import code (Entrer pour valider, Echap pour annuler, Ctrl+V pour coller) : " + self.level_import_buffer
        draw_text(self.screen, status, 16, pr.left + 16, info_y, "topleft", col=ACCENT, bold=False)

    def draw_custom_complete(self):
        self.screen.fill(BG)
        lvl_name = self.current_custom_level.get("name", "Niveau custom") if self.current_custom_level else "Niveau custom"
        draw_text(self.screen, lvl_name, 48, W//2, 120, "midtop", shadow=True, stroke=True)
        res = "TERMINE" if self.custom_finished_success else "ECHEC"
        draw_text(self.screen, res, 36, W//2, 176, "midtop", col=ACCENT if self.custom_finished_success else ACCENT_ALT, shadow=True)
        draw_text(self.screen, f"Score: {int(self.score)}   Longueur: {int(self.world.custom_length)}", 22, W//2, 230, "midtop")
        draw_text(self.screen, "Vote difficulte (1-8) : Facile / Moyen / Dur / Extra / Mega / Insane / Extreme / AUTO", 18, W//2, 280, "midtop", col=UI_DIM, bold=False)
        draw_text(self.screen, "Entrer pour rejouer   |   M pour menu", 18, W//2, 310, "midtop", col=UI_DIM, bold=False)

    def draw_menu(self, dt):
        t = pg.time.get_ticks() / 1000.0
        draw_background(self.screen, t, self.bg_theme_idx)
        self.world.update(1/180.0)
        self.world.draw(self.screen, t, player_y=None)
        cap_h = int(H * 0.10)
        top_mask = pg.Surface((W, cap_h), pg.SRCALPHA)
        for i in range(cap_h):
            alpha = int(210 * (1 - i / max(1, cap_h-1)))
            pg.draw.rect(top_mask, (6, 10, 18, alpha), (0, i, W, 1))
        self.screen.blit(top_mask, (0, 0))

        if self.enable_vignette:
            self.screen.blit(self.vignette, (0, 0))
        lp = self.left_panel
        lp_rect = lp.get_rect(topleft=(int(W*0.06), int(H*0.12)))
        self.screen.blit(lp, lp_rect.topleft)

        # scanlines en dehors du panneau pour laisser le texte clean
        if self.enable_scanlines:
            draw_scanlines(self.screen, spacing=MENU_SCAN_SPACING, alpha=MENU_SCAN_ALPHA,
                           clip_rect=lp_rect.inflate(20,20))

        self._draw_title_block(lp_rect)
        self.settings_hitboxes = {}

        mouse = pg.mouse.get_pos()
        for b in self.buttons:
            b.update(mouse); b.draw(self.screen)

        sp = self.small_panel
        sp_rect = sp.get_rect(topleft=(int(W*0.06), lp_rect.bottom + 20))
        self.screen.blit(sp, sp_rect.topleft)
        self.screen.blit(self.font_sub.render(f"Skin: {SKINS[self.skin_idx]['name']}", True, FG), (sp_rect.left + 12, sp_rect.top + 38))
        self.screen.blit(self.font_sub.render(f"Seed actuel: {self.seed}", True, FG), (sp_rect.left + 12, sp_rect.top + 62))
        # version dans le menu, discret en bas à droite du petit panneau
        ver_txt = self.font_small.render(f"Version {self.version}", True, UI_DIM)
        self.screen.blit(ver_txt, (sp_rect.right - ver_txt.get_width() - 12, sp_rect.bottom - ver_txt.get_height() - 10))
        train_txt = self.font_small.render(f"Mode entrainement: {'ON' if self.training_mode else 'OFF'} (T)", True, (120, 200, 160) if self.training_mode else UI_DIM)
        self.screen.blit(train_txt, (sp_rect.left + 12, sp_rect.bottom - train_txt.get_height() - 10))

        # popups alignes a droite, bien espaces
        popup_x = int(W * 0.62)

        if self.show_tutorial:
            if not self.tutorial_audio_played:
                try:
                    self.tutorial_voice = pg.mixer.Sound(TUTORIAL_VOICE_PATH)
                    self.tutorial_voice.set_volume(min(1.0, self.music_vol + 0.25))
                    self.tutorial_voice.play()
                except Exception:
                    try:
                        random.choice(self.sfx_clicks).play()
                    except Exception:
                        pass
                self.tutorial_audio_played = True
            if not self.disable_tutorial:
                self._draw_tutorial_bubble()
            else:
                self.show_tutorial = False

        if self.show_credits:
            cred = make_panel(int(W*0.34), 180)
            cr_rect = cred.get_rect(topleft=(popup_x, int(H*0.14)))
            self.screen.blit(cred, cr_rect.topleft)
            draw_text(self.screen, "Credits", 28, cr_rect.centerx, cr_rect.top + 12, "midtop")
            draw_text(self.screen, "Jeu par BiblitechLab", 20, cr_rect.centerx, cr_rect.top + 42, "midtop", col=UI_DIM, bold=False)
            draw_text(self.screen, "Plus d'info via le lien ci-dessous", 16, cr_rect.centerx, cr_rect.top + 68, "midtop", col=UI_DIM, bold=False)
            url_y = cr_rect.top + 94
            self._draw_github_icon(self.screen, (cr_rect.left + 26, url_y + 8), main_col=LINE_COL)
            draw_text(self.screen, GITHUB_URL, 16, cr_rect.left + 44, url_y, "topleft", col=LINE_COL, bold=False)
            # bouton copier
            btn_w, btn_h = 180, 30
            btn_rect = pg.Rect(0, 0, btn_w, btn_h)
            btn_rect.center = (cr_rect.centerx, cr_rect.top + 130)
            self.copy_btn_rect = btn_rect
            pg.draw.rect(self.screen, (40, 40, 40), btn_rect, border_radius=8)
            pg.draw.rect(self.screen, FG, btn_rect, width=2, border_radius=8)
            draw_text(self.screen, "Copier le lien", 16, btn_rect.centerx, btn_rect.centery-10, "midtop")
            if self.copy_feedback_t > 0:
                draw_text(self.screen, "Copié !", 14, btn_rect.centerx, btn_rect.bottom + 6, "midtop", col=LINE_COL, bold=False)
        else:
            self.copy_btn_rect = None
        if self.copy_feedback_t > 0:
            self.copy_feedback_t -= dt

        if self.show_skins_panel:
            panel = make_panel(int(W*0.32), 200)
            pr = panel.get_rect(topleft=(popup_x, int(H*0.34)))
            self.screen.blit(panel, pr.topleft)
            draw_text(self.screen, "Skins", 26, pr.centerx, pr.top + 12, "midtop")
            sk = SKINS[self.skin_idx]
            draw_text(self.screen, f"Actif: {sk['name']}", 18, pr.centerx, pr.top + 44, "midtop", col=UI_DIM, bold=False)
            draw_text(self.screen, f"Req: {sk['req']} pts", 16, pr.centerx, pr.top + 66, "midtop", col=UI_DIM, bold=False)
            # preview cercle
            prev_rect = pg.Rect(0, 0, 68, 68)
            prev_rect.center = (pr.centerx, pr.top + 116)
            pg.draw.circle(self.screen, sk["col"], prev_rect.center, 28, 2)
            draw_text(self.screen, "Fleches G/D pour changer", 14, pr.centerx, pr.bottom - 26, "midtop", col=UI_DIM, bold=False)
            draw_text(self.screen, "Fleches G/D pour changer", 14, pr.centerx, pr.top + 90, "midtop", col=UI_DIM, bold=False)

        # ghost player a droite
        bob_lane = int((math.sin(t*1.6) + 1.0) * 0.5 * (len(self.world.corr_centers)-1))
        ghost_y = self.world.corr_centers[bob_lane]
        pg.draw.circle(self.screen, FG, (int(W*0.78), int(ghost_y)), PLAYER_R, 2)
        pg.draw.line(self.screen, FG, (W*0.78 - PLAYER_R - 6, ghost_y), (W*0.78 + PLAYER_R + 6, ghost_y), 1)
        pg.draw.line(self.screen, FG, (W*0.78, ghost_y - PLAYER_R - 6), (W*0.78, ghost_y + PLAYER_R + 6), 1)

        if self.show_notes:
            self.draw_notes_fullscreen()
        if getattr(self, "show_leaderboard", False):
            self.draw_leaderboard_fullscreen()
        if self.show_settings:
            self.draw_settings_fullscreen()
        if self.show_help:
            self.draw_help_fullscreen()

    def draw_dead(self):
        self.screen.fill(BG)
        scr = int(self.score); best = int(self.best_score)
        draw_text(self.screen, "Game Over !", 58, W//2, 210, "midtop", shadow=True, stroke=True)
        draw_text(self.screen, f"Score: {scr}    Record: {best}    Seed: {self.seed}", 26, W//2, 270, "midtop")
        draw_text(self.screen, "R / Entree / Espace / Clic : Recommencer    -    S : seed aleatoire", 20, W//2, 320, "midtop")
        draw_text(self.screen, "M : Retour menu", 18, W//2, 360, "midtop", col=UI_DIM, bold=False)

    def draw_play(self):
        t = pg.time.get_ticks()/1000.0
        draw_background(self.screen, t, self.bg_theme_idx)
        self.world.draw(self.screen, t, player_y=self.player.y)
        self.trail.draw(self.screen)
        if self.death_parts:
            for p in self.death_parts:
                p.draw(self.screen)
        if self.god:
            pg.draw.circle(self.screen, FG, (int(self.player.x), int(self.player.y)), self.player.r + 6, 1)
        self.player.draw(self.screen, t)
        if self.enable_vignette:
            self.screen.blit(self.play_vignette, (0, 0))
        if getattr(self, "fade_timer", 0) > 0:
            ov = pg.Surface((W, H), pg.SRCALPHA)
            a = int(255 * (self.fade_timer / 0.15))
            ov.fill((0, 0, 0, max(0, min(180, a))))
            self.screen.blit(ov, (0, 0))
            self.fade_timer = max(0.0, self.fade_timer - (getattr(self, "last_dt", 0.016)))
        self.draw_hud()

    def draw_pause(self):
        # on réutilise l'état courant sans update
        self.draw_play()
        overlay = pg.Surface((W, H), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        self.screen.blit(overlay, (0, 0))
        draw_text(self.screen, "Pause", 42, W//2, H//2 - 40, "midtop")
        draw_text(self.screen, "P : Reprendre   /   M : Menu", 20, W//2, H//2 + 6, "midtop", col=UI_DIM, bold=False)
    def run(self):
        while True:
            cap = self.fps_cap if self.fps_cap else 240
            dt = self.clock.tick(cap)/1000.0
            self.handle_events()
            if self.state == "menu":
                self.draw_menu(dt)
            elif self.state == "playing":
                self.update(dt); self.draw_play()
            elif self.state == "pause":
                self.draw_pause()
            elif self.state == "dead":
                self.draw_dead()
            elif self.state == "editor":
                self.level_editor.draw(self.screen)
            elif self.state == "levels_menu":
                self.draw_levels_menu()
            elif self.state == "custom_complete":
                self.draw_custom_complete()
            pg.display.flip()

    # ---------- IA ----------
    def _ai_cell_size(self):
        speed = max(140.0, getattr(self.world, "scroll", SCROLL_BASE))
        base = speed * AI_CELL_SCROLL_FAC
        return clamp(base, AI_CELL_X_MIN, AI_CELL_X_MAX)

    def _ai_time_penalty(self, obj, time_to_reach):
        if time_to_reach <= 0:
            return 0.0
        if isinstance(obj, LaserSegment):
            state = obj.state
            timer = obj.timer
            t = time_to_reach
            while t > timer:
                t -= timer
                if state == "tele":
                    state = "active"; timer = LASER_ACTIVE
                elif state == "active":
                    state = "cool"; timer = LASER_COOLDOWN
                else:
                    state = "tele"; timer = LASER_TELE
            if state == "active" or (state == "tele" and t < 0.12):
                return AI_NEAR_COST * 2
        if isinstance(obj, Clapet):
            state = obj.state
            timer = obj.timer
            t = time_to_reach
            while t > timer:
                t -= timer
                if state == "rest":
                    state = "active"; timer = CLAP_ACTIVE
                else:
                    state = "rest"; timer = CLAP_REST
            if state == "active":
                return AI_NEAR_COST * 1.4
        return 0.0

    def _ai_risk_matrix(self, lanes, steps, cell_x):
        p = self.player
        risk = [[0.0 for _ in lanes] for _ in range(steps)]
        safe_run = [0 for _ in lanes]
        backup_y, backup_lane = p.y, p.lane
        max_dist = cell_x * steps + 80
        for o in self.world.obs:
            ox = ob_x(o)
            dx = ox - PLAYER_X
            if dx < -80 or dx > max_dist:
                continue
            step = max(0, min(steps-1, int(dx // cell_x)))
            time_to_reach = dx / max(1.0, self.world.scroll)
            close_weight = 1.0 + ((steps - step) / steps) * (AI_CLOSE_WEIGHT - 1.0)
            for li in lanes:
                p.y = self.world.corr_centers[li]
                p.lane = li
                if o.collide(p):
                    lane_risk = AI_COLL_COST
                elif o.near(p, p.near_mask):
                    lane_risk = AI_NEAR_COST
                else:
                    lane_risk = max(0.0, (cell_x * (step+1) - dx)) * AI_DIST_COST
                lane_risk += self._ai_time_penalty(o, time_to_reach)
                risk[step][li] += lane_risk * close_weight
        p.y, p.lane = backup_y, backup_lane

        for li in lanes:
            streak = 0; best = 0
            for s in range(steps):
                if risk[s][li] < AI_NEAR_COST * 0.6:
                    streak += 1
                else:
                    best = max(best, streak); streak = 0
            safe_run[li] = max(best, streak)
        return risk, safe_run, cell_x

    def ai_decide(self):
        p = self.player
        lanes = list(range(len(self.world.corr_centers)))
        cur_lane = p.lane
        if len(lanes) <= 1:
            return 0
        cell_x = self._ai_cell_size()
        risk, safe_run, _ = self._ai_risk_matrix(lanes, AI_STEPS, cell_x)

        dp = [[1e9 for _ in lanes] for _ in range(AI_STEPS)]
        prev = [[None for _ in lanes] for _ in range(AI_STEPS)]
        for li in lanes:
            dp[0][li] = risk[0][li] + (abs(li - cur_lane) * AI_LANE_CHANGE_COST) - (safe_run[li] * AI_SAFE_LANE_BONUS)
        for s in range(1, AI_STEPS):
            for li in lanes:
                for lj in lanes:
                    cost = dp[s-1][lj] + risk[s][li]
                    if li != lj:
                        cost += AI_LANE_CHANGE_COST * abs(li - lj)
                    else:
                        cost -= AI_SAFE_LANE_BONUS * 0.5
                    if risk[s][li] >= AI_COLL_COST:
                        cost += AI_DEAD_END_PENALTY
                    if cost < dp[s][li]:
                        dp[s][li] = cost
                        prev[s][li] = lj

        end_lane = min(range(len(lanes)), key=lambda l: dp[AI_STEPS-1][l])
        if end_lane < cur_lane: return -1
        if end_lane > cur_lane: return 1
        return 0

    def ai_should_dash(self):
        p = self.player
        if p.invulnerable() or p.dash_cd > 0:
            return False

        lanes = list(range(len(self.world.corr_centers)))
        if not lanes:
            return False

        cell_x = self._ai_cell_size()
        steps = min(AI_DASH_LOOK_STEPS, AI_STEPS)
        risk, _, _ = self._ai_risk_matrix(lanes, steps, cell_x)

        if all(risk[0][li] >= AI_NEAR_COST for li in lanes):
            return True

        lane_totals = [sum(risk[s][li] for s in range(steps)) for li in lanes]
        if min(lane_totals) >= AI_EMERGENCY_THRESHOLD:
            return True

        for s in range(steps):
            collisions = [risk[s][li] >= AI_COLL_COST for li in lanes]
            if all(collisions):
                return True
        return False


if __name__ == "__main__":
    Game().run()
