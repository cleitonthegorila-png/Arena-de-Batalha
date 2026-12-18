"""
Como usar
---------
1. pip install pygame
2. Deixe este arquivo na mesma pasta da pasta 'sprites'
3. python batalha_pokemon.py

Controles:
Setas = mover | Enter/Z/Espaço = confirmar | Esc/X = voltar | R = voltar à escolha de times (fim)
O mouse também funciona nos menus.
"""
import asyncio
import os
import sys
import json
import math
import copy
import random
import difflib
from collections import deque
from functools import lru_cache

import pygame

LARGURA, ALTURA = 1080, 720
W, H = 960, 640         
E = LARGURA / W
BAR_Y = 500
BASE = os.path.dirname(os.path.abspath(__file__))
FATOR_TAMANHO_POKEMON = 1.30

# Imagem do cenário da batalha
CAMINHO_FUNDO = os.path.join(BASE, "sprites", "backgrounds", "Forest.png")
ARQUIVO_CONFIG_INICIO = os.path.join(BASE, "tela_inicial.json")
MUSICA_MENU = os.path.join(BASE, "sprites", "extras", "menu_music.ogg")
MUSICA_BATALHA = os.path.join(BASE, "sprites", "extras", "battle_music.ogg")
_MUSICA_ATUAL = None
_MUDO = False
_VOLUME_MUSICA = 0.45
BOTAO_SOM = pygame.Rect(W - 54, 14, 40, 40)
FUNDOS_BATALHA = {
    "florest": dict(nome="Forest", arquivo="Forest.png"),
    "golden_gym": dict(nome="Golden Gym", arquivo="Golden Gym.jpg"),
    "gym": dict(nome="Gym", arquivo="Gym.jpg"),
    "snowy_gym": dict(nome="Snowy Gym", arquivo="Snowy Gym.jpg"),
}
FUNDOS_TELA_INICIAL = {
    "templo": dict(
        nome="Templo do Céu",
        arquivo=os.path.join("menu backgrounds", "Zinnia_Mindscape.png"),
    ),
    "solido": dict(nome="Cor sólida", arquivo=None),
}
TEMAS_TELA_INICIAL = {
    "escuro": dict(
        nome="Escuro", fundo=(20, 24, 34), painel=(35, 42, 58),
        borda=(90, 112, 147), destaque=(55, 71, 98), acento=(120, 170, 230),
        texto=(238, 243, 250), suave=(186, 199, 219),
    ),
    "dourado": dict(
        nome="Dourado", fundo=(63, 44, 18), painel=(255, 248, 225),
        borda=(153, 106, 38), destaque=(255, 225, 151), acento=(198, 143, 44),
        texto=(59, 43, 22), suave=(239, 220, 174),
    ),
    "floresta": dict(
        nome="Floresta", fundo=(30, 62, 54), painel=(243, 249, 235),
        borda=(48, 112, 78), destaque=(220, 241, 184), acento=(55, 135, 85),
        texto=(32, 54, 42), suave=(210, 235, 213),
    ),
    "oceano": dict(
        nome="Oceano", fundo=(24, 53, 82), painel=(238, 248, 252),
        borda=(40, 112, 156), destaque=(204, 236, 248), acento=(37, 132, 176),
        texto=(28, 48, 70), suave=(202, 230, 244),
    ),
}
CONFIG_INICIO_PADRAO = {
    "fundo": "templo", "tema": "escuro", "fundo_batalha": "florest",
    "dificuldade": "normal",
}
# conteúdo de tela_inicial.json: vale enquanto o arquivo não existir
CONFIG_INICIO_SALVA = {
    "fundo": "templo",
    "tema": "escuro",
    "fundo_batalha": "golden_gym",
    "dificuldade": "dificil",
}
DIFICULDADES = {
    "normal": dict(nome="Normal"),
    "dificil": dict(nome="Difícil"),
}
_CAMADA_TELA_INICIAL = None

TYPE_COLORS = {
    "Normal": (168, 168, 120), "Fire": (240, 128, 48), "Water": (104, 144, 240),
    "Electric": (248, 208, 48), "Grass": (120, 200, 80), "Ice": (152, 216, 216),
    "Fighting": (192, 48, 40), "Poison": (160, 64, 160), "Ground": (224, 192, 104),
    "Flying": (168, 144, 240), "Psychic": (248, 88, 136), "Bug": (168, 184, 32),
    "Rock": (184, 160, 56), "Ghost": (112, 88, 152), "Dragon": (112, 56, 248),
    "Dark": (112, 88, 72), "Steel": (184, 184, 208), "Fairy": (238, 153, 172),
}
TYPE_BADGE_CELLS = {
    "Normal": (0, 0), "Rock": (1, 0), "Dark": (2, 0), "Flying": (3, 0),
    "Dragon": (4, 0), "Water": (0, 1), "Ground": (1, 1), "Electric": (2, 1),
    "Fighting": (3, 1), "Fairy": (4, 1), "Fire": (0, 2), "Bug": (1, 2),
    "Ghost": (2, 2), "Steel": (3, 2), "Ice": (0, 3), "Psychic": (1, 3),
    "Poison": (2, 3), "Grass": (3, 3),
}
STATUS_SPRITE_RECTS = {
    "poison": pygame.Rect(6, 80, 20, 8),
    "paralysis": pygame.Rect(38, 80, 20, 8),
    "sleep": pygame.Rect(70, 80, 20, 8),
    "freeze": pygame.Rect(102, 80, 20, 8),
    "burn": pygame.Rect(6, 88, 20, 8),
    "fainted": pygame.Rect(70, 88, 20, 8),
}
STATUS_SPRITE_FILES = {
    "poison": "status_poison.png",
    "paralysis": "status_paralysis.png",
    "sleep": "status_sleep.png",
    "burn": "status_burn.png",
    "freeze": "status_freeze.png",
}
STATUS_MESSAGES = {
    "poison": "foi envenenado",
    "paralysis": "ficou paralisado",
    "sleep": "adormeceu",
    "freeze": "foi congelado",
    "burn": "foi queimado",
}
STAT_STAGE_KEYS = (
    "attack", "defense", "special_attack", "special_defense",
    "speed", "accuracy", "evasion",
)
STAT_STAGE_ATTRIBUTES = {
    "attack": "Ataque",
    "defense": "Defesa",
    "special_attack": "Ataque_Especial",
    "special_defense": "Defesa_Especial",
    "speed": "Velocidade",
}
STAT_STAGE_LABELS = {
    "attack": "Ataque",
    "defense": "Defesa",
    "special_attack": "Ataque Especial",
    "special_defense": "Defesa Especial",
    "speed": "Velocidade",
    "accuracy": "Precisão",
    "evasion": "Evasão",
}
TIPOS_PT = {
    "Normal": "Normal", "Fire": "Fogo", "Water": "Água", "Electric": "Elétrico",
    "Grass": "Planta", "Ice": "Gelo", "Fighting": "Lutador", "Poison": "Veneno",
    "Ground": "Terra", "Flying": "Voador", "Psychic": "Psíquico", "Bug": "Inseto",
    "Rock": "Pedra", "Ghost": "Fantasma", "Dragon": "Dragão", "Dark": "Sombrio",
    "Steel": "Aço", "Fairy": "Fada",
} 
CAT_PT = {"Physical": "Físico", "Special": "Especial", "Status": "Status"}

# Para criar um treinador novo, adicione uma linha aqui e coloque as imagens
#     sprites/sprite_<id>_front.png e sprites/sprite_<id>_back.png
# Os nomes dos Pokémon precisam existir em DADOS_POKEDEX (até 6 por time).
TREINADORES = {
    "red": dict(nome="Red", time=["Charizard", "Blastoise", "Venusaur", "Pikachu", "Snorlax", "Lapras"]),
    "blue": dict(nome="Blue", time=["Blastoise", "Pidgeot", "Alakazam", "Exeggutor", "Rhydon", "Moltres"]),
    "leaf": dict(nome="Leaf", time=["Venusaur", "Arcanine", "Vaporeon", "Articuno", "Kabutops", "Beedrill"]),
    "ash": dict(nome="Ash", time=["Ash Pikachu", "Primeape", "Butterfree", "Snorlax", "Squirtle", "Charizard"]),
    "lance": dict(nome="Lance", time=["Dragonite", "Gyarados", "Aerodactyl", "Charizard", "Dragonair", "Dragonite"]),
    "agatha": dict(nome="Agatha", time=["Gengar", "Haunter", "Arbok", "Golbat", "Hypno", "Venomoth"]),
    "giovanni": dict(nome="Giovanni", time=["Mewtwo", "Nidoking", "Nidoqueen", "Exeggutor", "Persian", "Golem"]),
    "koga": dict(nome="Koga", time=["Arbok", "Vileplume", "Weezing", "Muk", "Venomoth", "Golbat"]),
}

MOVESETS = {
    "Bulbasaur": ["Body Slam", "Sleep Powder", "Solar Beam", "Hyper Beam"],
    "Ivysaur": ["Body Slam", "Sleep Powder", "Solar Beam", "Hyper Beam"],
    "Venusaur": ["Body Slam", "Sleep Powder", "Solar Beam", "Hyper Beam"],
    "Charmander": ["Ember", "Scratch", "Growl", "Cut"],
    "Chameleon": ["Flamethrower", "Lick", "Dragon Rage", "Cut"],
    "Charizard": ["Flamethrower", "Earthquake", "Seismic Toss", "Fly"],
    "Squirtle": ["Water Gun", "Bite", "Hydro Pump", "Skull Bash"],
    "Wartortle": ["Water Gun", "Bite", "Hydro Pump", "Skull Bash"],
    "Blastoise": ["Ice Beam", "Crunch", "Hydro Pump", "Skull Bash"],
    "Caterpie": ["Tackle", "String Shot", "Harden", "Bug Bite"],
    "Metapod": ["Tackle", "String Shot", "Harden", "Bug Bite"],
    "Butterfree": ["Confusion", "Stun Spore", "Psychic", "Gust"],
    "Weedle": ["Poison Sting", "String Shot", "Bug Bite", "Harden"],
    "Kakuna": ["Poison Sting", "String Shot", "Bug Bite", "Harden"],
    "Beedrill": ["Twineedle", "Pin Missile", "Agility", "Poison Sting"],
    "Pidgey": ["Gust", "Quick Attack", "Agility", "Wing Attack"],
    "Pidgeotto": ["Gust", "Quick Attack", "Agility", "Wing Attack"],
    "Pidgeot": ["Razor Wind", "Fly", "Agility", "Swift"],
    "Rattata": ["Quick Attack", "Bite", "Hyper Fang", "Body Slam"],
    "Raticate": ["Hyper Fang", "Bite", "Body Slam", "Super Fang"],
    "Spearow": ["Peck", "Fury Attack", "Agility", "Wing Attack"],
    "Fearow": ["Drill Peck", "Agility", "Hyper Beam", "Body Slam"],
    "Ekans": ["Glare", "Acid", "Bite", "Body Slam"],
    "Arbok": ["Glare", "Acid", "Bite", "Body Slam"],
    "Pikachu": ["Thunder", "Quick Attack", "Thunderbolt", "Thunder Wave"],
    "Raichu": ["Thunder", "Thunder Wave", "Thunderbolt", "Body Slam"],
    "Sandshrew": ["Scratch", "Slash", "Body Slam", "Earthquake"],
    "Sandslash": ["Slash", "Body Slam", "Earthquake", "Rock Slide"],
    "Nidoran♀": ["Double Kick", "Body Slam", "Poison Sting", "Horn Attack"],
    "Nidorina": ["Double Kick", "Body Slam", "Poison Sting", "Horn Attack"],
    "Nidoqueen": ["Earthquake", "Body Slam", "Hyper Beam", "Ice Beam"],
    "Nidoran♂": ["Double Kick", "Body Slam", "Poison Sting", "Horn Attack"],
    "Nidorino": ["Double Kick", "Body Slam", "Poison Sting", "Horn Attack"],
    "Nidoking": ["Earthquake", "Horn Drill", "Body Slam", "Fire Punch"],
    "Clefairy": ["Body Slam", "Sing", "Hyper Beam", "Moonblast"],
    "Clefable": ["Body Slam", "Sing", "Hyper Beam", "Moonblast"],
    "Vulpix": ["Ember", "Quick Attack", "Body Slam", "Flamethrower"],
    "Ninetails": ["Flamethrower", "Body Slam", "Hyper Beam", "Fire Blast"],
    "Jigglypuff": ["Body Slam", "Sing", "Hyper Beam", "Double Slap"],
    "Wigglytuff": ["Body Slam", "Sing", "Hyper Beam", "Double Slap"],
    "Zubat": ["Bite", "Gust", "Confuse Ray", "Leech Life"],
    "Golbat": ["Pay Day", "Fly", "Crunch", "Hyper Beam"],
    "Oddish": ["Stun Spore", "Acid", "Body Slam", "Petal Dance"],
    "Gloom": ["Stun Spore", "Acid", "Body Slam", "Petal Dance"],
    "Vileplume": ["Stun Spore", "Petal Dance", "Acid", "Body Slam"],
    "Venonat": ["Stun Spore", "Petal Dance", "Acid", "Body Slam"],
    "Venomoth": ["Confusion", "Stun Spore", "Psychic", "Gust"],
    "Diglett": ["Earthquake", "Slash", "Body Slam", "Rock Slide"],
    "Dugtrio": ["Earthquake", "Slash", "Body Slam", "Rock Slide"],
    "Meowth": ["Scratch", "Bite", "Body Slam", "Hyper Beam"],
    "Persian": ["Slash", "Body Slam", "Hyper Beam", "Agility"],
    "Psyduck": ["Water Gun", "Confusion", "Body Slam", "Hydro Pump"],
    "Golduck": ["Water Gun", "Confusion", "Body Slam", "Hydro Pump"],
    "Mankey": ["Cross Chop", "Seismic Toss", "Body Slam", "Meditate"],
    "Primeape": ["Cross Chop", "Seismic Toss", "Body Slam", "Meditate"],
    "Growlithe": ["Flamethrower", "Body Slam", "Hyper Beam", "Agility"],
    "Arcanine": ["Flamethrower", "Body Slam", "Hyper Beam", "Agility"],
    "Poliwag": ["Water Gun", "Body Slam", "Hypnosis", "Hydro Pump"],
    "Poliwhirl": ["Water Gun", "Body Slam", "Hypnosis", "Hydro Pump"],
    "Poliwrath": ["Water Gun", "Body Slam", "Hypnosis", "Hydro Pump"],
    "Abra": ["Psychic", "Teleport", "Psybeam", "Mega Punch"],
    "Kadabra": ["Psychic", "Teleport", "Psybeam", "Mega Punch"],
    "Alakazam": ["Psychic", "Skull Bash", "Tri Attack", "Mega Kick"],
    "Machop": ["Cross Chop", "Seismic Toss", "Body Slam", "Meditate"],
    "Machoke": ["Cross Chop", "Seismic Toss", "Body Slam", "Meditate"],
    "Machamp": ["Cross Chop", "Seismic Toss", "Body Slam", "Meditate"],
    "Bellsprout": ["Vine Whip", "Body Slam", "Sleep Powder", "Razor Leaf"],
    "Weepinbell": ["Vine Whip", "Body Slam", "Sleep Powder", "Razor Leaf"],
    "Victreebel": ["Vine Whip", "Body Slam", "Sleep Powder", "Razor Leaf"],
    "Tentacool": ["Acid", "Body Slam", "Water Gun", "Hydro Pump"],
    "Tentacruel": ["Acid", "Body Slam", "Water Gun", "Hydro Pump"],
    "Geodude": ["Rock Throw", "Body Slam", "Explosion", "Earthquake"],
    "Graveler": ["Rock Throw", "Body Slam", "Explosion", "Earthquake"],
    "Golem": ["Earthquake", "Explosion", "Body Slam", "Rock Slide"],
    "Ponyta": ["Ember", "Body Slam", "Flamethrower", "Agility"],
    "Rapidash": ["Flamethrower", "Body Slam", "Hyper Beam", "Agility"],
    "Slowpoke": ["Confusion", "Body Slam", "Psychic", "Amnesia"],
    "Slowbro": ["Confusion", "Body Slam", "Psychic", "Amnesia"],
    "Magnemite": ["Thunder Shock", "Body Slam", "Thunderbolt", "Hyper Beam"],
    "Magneton": ["Thunder Shock", "Body Slam", "Thunderbolt", "Hyper Beam"],
    "Farfetch'd": ["Slash", "Body Slam", "Agility", "Hyper Beam"],
    "Doduo": ["Gust", "Body Slam", "Agility", "Hyper Beam"],
    "Dodrio": ["Gust", "Body Slam", "Agility", "Hyper Beam"],
    "Seel": ["Body Slam", "Aurora Beam", "Hyper Beam", "Ice Beam"],
    "Dewgong": ["Body Slam", "Aurora Beam", "Hyper Beam", "Ice Beam"],
    "Grimer": ["Sludge", "Body Slam", "Acid Armor", "Explosion"],
    "Muk": ["Sludge", "Body Slam", "Acid Armor", "Explosion"],
    "Shellder": ["Aurora Beam", "Body Slam", "Ice Beam", "Hyper Beam"],
    "Cloyster": ["Aurora Beam", "Body Slam", "Ice Beam", "Hyper Beam"],
    "Gastly": ["Shadow Ball", "Hypnosis", "Night Shade", "Confuse Ray"],
    "Haunter": ["Shadow Ball", "Hypnosis", "Night Shade", "Confuse Ray"],
    "Gengar": ["Shadow Ball", "Psychic", "Thunder Punch", "Confuse Ray"],
    "Onix": ["Rock Throw", "Body Slam", "Explosion", "Earthquake"],
    "Drowzee": ["Psychic", "Body Slam", "Meditate", "Confuse Ray"],
    "Hypno": ["Psychic", "Body Slam", "Meditate", "Confuse Ray"],
    "Krabby": ["Vice Grip", "Body Slam", "Hyper Beam", "Stomp"],
    "Kingler": ["Vice Grip", "Body Slam", "Hyper Beam", "Stomp"],
    "Voltorb": ["Sonic Boom", "Body Slam", "Explosion", "Hyper Beam"],
    "Electrode": ["Sonic Boom", "Body Slam", "Explosion", "Hyper Beam"],
    "Exeggcute": ["Psychic", "Hyper Beam", "Egg Bomb", "Solar Beam"],
    "Exeggutor": ["Psychic", "Hyper Beam", "Egg Bomb", "Solar Beam"],
    "Cubone": ["Bone Club", "Body Slam", "Bonemerang", "Earthquake"],
    "Marowak": ["Bone Club", "Body Slam", "Bonemerang", "Earthquake"],
    "Hitmonlee": ["High Jump Kick", "Body Slam", "Counter", "Seismic Toss"],
    "Hitmonchan": ["Fire Punch", "Body Slam", "Counter", "Seismic Toss"],
    "Lickitung": ["Body Slam", "Hyper Beam", "Stomp", "Slam"],
    "Koffing": ["Sludge", "Explosion", "Body Slam", "Smokescreen"],
    "Weezing": ["Sludge", "Explosion", "Body Slam", "Smokescreen"],
    "Rhyhorn": ["Earthquake", "Rock Slide", "Horn Drill", "Body Slam"],
    "Rhydon": ["Earthquake", "Rock Slide", "Horn Drill", "Body Slam"],
    "Chansey": ["Body Slam", "Hyper Beam", "Soft-Boiled", "Sing"],
    "Tangela": ["Vine Whip", "Body Slam", "Sleep Powder", "Razor Leaf"],
    "Kangaskhan": ["Body Slam", "Hyper Beam", "Stomp", "Slam"],
    "Horsea": ["Water Gun", "Body Slam", "Hydro Pump", "Agility"],
    "Seadra": ["Water Gun", "Body Slam", "Hydro Pump", "Agility"],
    "Goldeen": ["Horn Attack", "Waterfall", "Agility", "Hyper Beam"],
    "Seaking": ["Horn Attack", "Waterfall", "Agility", "Hyper Beam"],
    "Staryu": ["Water Gun", "Body Slam", "Hydro Pump", "Agility"],
    "Starmie": ["Water Gun", "Body Slam", "Hydro Pump", "Agility"],
    "Mr. Mime": ["Psychic", "Body Slam", "Barrier", "Confuse Ray"],
    "Scyther": ["Slash", "Body Slam", "Agility", "Hyper Beam"],
    "Jynx": ["Ice Beam", "Body Slam", "Psychic", "Lovely Kiss"],
    "Electabuzz": ["Thunder Punch", "Body Slam", "Thunderbolt", "Hyper Beam"],
    "Magmar": ["Flamethrower", "Body Slam", "Hyper Beam", "Fire Blast"],
    "Pinsir": ["Vice Grip", "Body Slam", "Hyper Beam", "Seismic Toss"],
    "Tauros": ["Body Slam", "Hyper Beam", "Earthquake", "Horn Attack"],
    "Magikarp": ["Splash", "Tackle", "Flail", "Struggle"],
    "Gyarados": ["Hydro Pump", "Dragon Claw", "Hyper Beam", "Crunch"],
    "Ditto": ["Transform", "Body Slam", "Hyper Beam", "Double-Edge"],
    "Lapras": ["Ice Beam", "Body Slam", "Thunderbolt", "Hydro Pump"],
    "Eevee": ["Quick Attack", "Body Slam", "Hyper Beam", "Take Down"],
    "Vaporeon": ["Hydro Pump", "Aurora Beam", "Acid Armor", "Hyper Beam"],
    "Jolteon": ["Thunderbolt", "Body Slam", "Hyper Beam", "Quick Attack"],
    "Flareon": ["Flamethrower", "Body Slam", "Hyper Beam", "Quick Attack"],
    "Kabuto": ["Waterfall", "Rock Slide", "Hyper Beam", "Slash"],
    "Kabutops": ["Waterfall", "Rock Slide", "Hyper Beam", "Slash"],
    "Aerodactyl": ["Rock Slide", "Hyper Beam", "Agility", "Wing Attack"],
    "Snorlax": ["Body Slam", "Hyper Beam", "Earthquake", "Rest"],
    "Articuno": ["Ice Beam", "Agility", "Hyper Beam", "Blizzard"],
    "Zapdos": ["Fly", "Agility", "Hyper Beam", "Thunder"],
    "Moltres": ["Flamethrower", "Agility", "Hyper Beam", "Fire Blast"],
    "Dratini": ["Dragon Rage", "Hyper Beam", "Body Slam", "Agility"],
    "Dragonair": ["Dragon Rage", "Hyper Beam", "Body Slam", "Agility"],
    "Dragonite": ["Hyper Beam", "Fly", "Body Slam", "Dragon Claw"],
    "Mewtwo": ["Psychic", "Shadow Ball", "Barrier", "Mega Kick"],
    "Mew": ["Psychic", "Shadow Ball", "Barrier", "Mega Kick"],
    "Ash Pikachu": ["Thunder", "Quick Attack", "Thunderbolt", "Iron Tail"],
}

LEVEL_DMG = {"Dragon Rage": 40, "Sonic Boom": 20, "Night Shade": 80,
             "Seismic Toss": 80, "Psywave": 60}
OHKO = {"Fissure", "Guillotine", "Horn Drill"}
PRIORITY = {"Quick Attack"}
SELF_KO = {"explosion"}


def px(v):
    return round(v * E)


def area(r):
    r = pygame.Rect(r)
    return pygame.Rect(px(r.x), px(r.y), px(r.right) - px(r.x), px(r.bottom) - px(r.y))


def retangulo(surf, cor, r, largura=0, **cantos):
    pygame.draw.rect(surf, cor, area(r), px(largura), **{k: px(v) for k, v in cantos.items()})


def circulo(surf, cor, centro, raio, largura=0):
    pygame.draw.circle(surf, cor, (px(centro[0]), px(centro[1])), px(raio), px(largura))


def elipse(surf, cor, r, largura=0):
    pygame.draw.ellipse(surf, cor, area(r), px(largura))


def poligono(surf, cor, pontos):
    pygame.draw.polygon(surf, cor, [(px(x), px(y)) for x, y in pontos])


@lru_cache(maxsize=2)
def _sprite_icone_mochila(selecionada):
    nome = "mochila_selecionada.png" if selecionada else "mochila.png"
    caminho = os.path.join(BASE, "sprites", "extras", nome)
    imagem = pygame.image.load(caminho).convert_alpha()
    imagem = imagem.subsurface(imagem.get_bounding_rect(min_alpha=128))
    return pygame.transform.scale(imagem, (px(18), px(18)))


@lru_cache(maxsize=2)
def _sprite_icone_fuga(selecionada):
    nome = "fugir_selecionado.png" if selecionada else "fugir.png"
    caminho = os.path.join(BASE, "sprites", "extras", nome)
    imagem = pygame.image.load(caminho).convert_alpha()
    return pygame.transform.scale(imagem, (px(20), px(20)))


@lru_cache(maxsize=2)
def _sprite_icone_pokemon(selecionada):
    nome = "pokemon_selecionado.png" if selecionada else "pokemon.png"
    caminho = os.path.join(BASE, "sprites", "extras", nome)
    imagem = pygame.image.load(caminho).convert_alpha()
    return pygame.transform.scale(imagem, (px(20), px(20)))


def desenhar_icone_acao(surf, acao, centro, ativo=False):
    x, y = centro
    if acao == "Lutar":
        retangulo(surf, (115, 50, 45), (x - 6, y + 2, 12, 6), border_radius=2)
        retangulo(surf, (225, 85, 58), (x - 5, y + 3, 10, 4), border_radius=2)
        retangulo(surf, (166, 91, 42), (x - 5, y - 5, 10, 9), border_radius=3)
        retangulo(surf, (255, 195, 83), (x - 4, y - 4, 8, 7), border_radius=3)
        for dx in (-3, 0, 3):
            circulo(surf, (255, 224, 139), (x + dx, y - 4), 1)
        retangulo(surf, (255, 242, 195), (x - 3, y + 1, 6, 1))
    elif acao == "Mochila":
        colar(surf, _sprite_icone_mochila(ativo), "center", centro)
    elif acao == "Pokémon":
        colar(surf, _sprite_icone_pokemon(ativo), "center", centro)
    elif acao == "Fugir":
        colar(surf, _sprite_icone_fuga(ativo), "center", centro)


def camada(w, h):
    """Superfície transparente de w x h (em coordenadas do jogo)."""
    return pygame.Surface((px(w), px(h)), pygame.SRCALPHA)


def colar(surf, img, ancora, pos):
    """Desenha img com o ponto "ancora" (center, topleft, midbottom) em pos."""
    surf.blit(img, img.get_rect(**{ancora: (px(pos[0]), px(pos[1]))}))


def abrir_janela():
    """Abre a janela em 1080x720 e devolve a superfície de desenho."""
    return pygame.display.set_mode((LARGURA, ALTURA))


def tocar_musica(caminho, volume=0.45):
    """Reproduz uma faixa em loop, trocando somente quando o arquivo mudar."""
    global _MUSICA_ATUAL, _VOLUME_MUSICA
    _VOLUME_MUSICA = volume
    if not os.path.isfile(caminho):
        print(f"Música não encontrada: {caminho}")
        return
    try:
        if _MUSICA_ATUAL != caminho:
            pygame.mixer.music.load(caminho)
            pygame.mixer.music.set_volume(0 if _MUDO else _VOLUME_MUSICA)
            pygame.mixer.music.play(-1)
            _MUSICA_ATUAL = caminho
        elif not pygame.mixer.music.get_busy():
            pygame.mixer.music.set_volume(0 if _MUDO else _VOLUME_MUSICA)
            pygame.mixer.music.play(-1)
    except pygame.error as erro:
        print(f"Não foi possível reproduzir a música {caminho}: {erro}")


def tocar_musica_menu():
    tocar_musica(MUSICA_MENU)


def tocar_musica_batalha():
    tocar_musica(MUSICA_BATALHA)


def alternar_mudo():
    global _MUDO
    _MUDO = not _MUDO
    pygame.mixer.music.set_volume(0 if _MUDO else _VOLUME_MUSICA)


def desenhar_botao_som(tela, tema=None):
    """Desenha o controle persistente de áudio no canto superior direito."""
    tema = tema or {}
    fundo = tema.get("painel", (24, 34, 54))
    borda = tema.get("acento", (215, 187, 124))
    icone = tema.get("texto", (245, 242, 226))
    circulo(tela, fundo, BOTAO_SOM.center, BOTAO_SOM.w // 2)
    circulo(tela, borda, BOTAO_SOM.center, BOTAO_SOM.w // 2, 2)
    poligono(tela, icone, [
        (BOTAO_SOM.centerx - 11, BOTAO_SOM.centery - 5),
        (BOTAO_SOM.centerx - 6, BOTAO_SOM.centery - 5),
        (BOTAO_SOM.centerx + 1, BOTAO_SOM.centery - 10),
        (BOTAO_SOM.centerx + 1, BOTAO_SOM.centery + 10),
        (BOTAO_SOM.centerx - 6, BOTAO_SOM.centery + 5),
        (BOTAO_SOM.centerx - 11, BOTAO_SOM.centery + 5),
    ])
    if _MUDO:
        pygame.draw.line(
            tela, borda,
            (px(BOTAO_SOM.centerx + 5), px(BOTAO_SOM.centery - 7)),
            (px(BOTAO_SOM.centerx + 13), px(BOTAO_SOM.centery + 7)),
            px(3),
        )
        pygame.draw.line(
            tela, borda,
            (px(BOTAO_SOM.centerx + 13), px(BOTAO_SOM.centery - 7)),
            (px(BOTAO_SOM.centerx + 5), px(BOTAO_SOM.centery + 7)),
            px(3),
        )
    else:
        pygame.draw.arc(
            tela, icone,
            area(pygame.Rect(BOTAO_SOM.centerx - 7, BOTAO_SOM.centery - 8, 15, 16)),
            -0.9, 0.9, px(2),
        )


def apresentar(tela, tema=None):
    desenhar_botao_som(tela, tema)
    pygame.display.flip()


def eventos():
    """Como pygame.event.get(), mas com o mouse nas coordenadas do jogo."""
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if ev.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            pos = (ev.pos[0] / E, ev.pos[1] / E)
            ev = pygame.event.Event(ev.type, {**ev.dict, "pos": pos})
            if (
                ev.type == pygame.MOUSEBUTTONDOWN
                and ev.button == 1
                and BOTAO_SOM.collidepoint(ev.pos)
            ):
                alternar_mudo()
                continue
        yield ev


ARQUIVO_CUSTOM = os.path.join(BASE, "treinador_custom.json")
VAGAS = 6


def listar_pares_sprites():
    """Devolve IDs que possuem imagens front e back correspondentes."""
    arquivos = set()
    pasta = os.path.join(BASE, "sprites")
    for raiz, _, nomes in os.walk(pasta):
        arquivos.update(nome.lower() for nome in nomes)

    prefixo, sufixo_front, sufixo_back = "sprite_", "_front.png", "_back.png"
    frentes = {
        nome[len(prefixo):-len(sufixo_front)]
        for nome in arquivos
        if nome.startswith(prefixo) and nome.endswith(sufixo_front)
    }
    costas = {
        nome[len(prefixo):-len(sufixo_back)]
        for nome in arquivos
        if nome.startswith(prefixo) and nome.endswith(sufixo_back)
    }
    return sorted(frentes & costas)


def carregar_custom():
    """Lê o treinador salvo. Devolve None se não existir ou estiver inválido."""
    try:
        with open(ARQUIVO_CUSTOM, encoding="utf-8") as f:
            d = json.load(f)
        nomes = {pokemon["nome"].casefold(): pokemon["nome"]
                 for pokemon in carregar_pokedex().values()}
        time = [nomes[n.casefold()] for n in d["time"]
                if isinstance(n, str) and n.casefold() in nomes][:VAGAS]
        sprites = listar_pares_sprites()
        sprite = d.get("sprite")
        if sprite not in sprites:
            sprite = "red" if "red" in sprites else (sprites[0] if sprites else "custom")
        return dict(nome=str(d["nome"])[:12], time=time, sprite=sprite) if time else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def salvar_custom(dados):
    try:
        with open(ARQUIVO_CUSTOM, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
    except OSError as erro:
        print(f"Não foi possível salvar o treinador: {erro}")


def filtrar_pokemon(nomes, consulta, indice=None):
    consulta = consulta.strip().casefold()
    indice = indice or tuple((nome, nome.casefold()) for nome in nomes)
    if not consulta:
        return [nome for nome, _ in indice]
    iniciados = [nome for nome, normalizado in indice if normalizado.startswith(consulta)]
    if iniciados:
        return iniciados
    if len(consulta) >= 4:
        parecidos = difflib.get_close_matches(
            consulta, [normalizado for _, normalizado in indice], n=10, cutoff=0.75
        )
        if parecidos:
            por_nome = {normalizado: nome for nome, normalizado in indice}
            return [por_nome[nome] for nome in parecidos]
    return [nome for nome, normalizado in indice if consulta in normalizado]


async def tela_selecionar_pokemon(tela, clock, nomes, atual, previas):
    """Pesquisa na Pokédex e devolve o Pokémon escolhido ou None."""
    consulta = ""
    indice_pokemon = tuple((nome, nome.casefold()) for nome in nomes)

    @lru_cache(maxsize=64)
    def buscar(termo):
        return filtrar_pokemon(nomes, termo, indice_pokemon)

    resultados = buscar(consulta)
    selecionado = resultados.index(atual) if atual in resultados else 0
    altura_linha, altura_caixa, visiveis = 32, 28, 12
    lista_x, lista_y, lista_largura = 90, 176, 780
    campo_busca = pygame.Rect(60, 96, 840, 48)
    botao_limpar = pygame.Rect(824, 103, 64, 34)

    def retangulo_resultado(posicao):
        return pygame.Rect(
            lista_x, lista_y + posicao * altura_linha, lista_largura, altura_caixa
        )

    pygame.key.start_text_input()
    try:
        while True:
            for ev in eventos():
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        return None
                    if ev.key == pygame.K_BACKSPACE:
                        consulta = consulta[:-1]
                        resultados = buscar(consulta)
                        selecionado = 0
                    elif ev.key == pygame.K_DELETE:
                        consulta = ""
                        resultados = buscar(consulta)
                        selecionado = 0
                    elif ev.key == pygame.K_UP and resultados:
                        selecionado = (selecionado - 1) % len(resultados)
                    elif ev.key == pygame.K_DOWN and resultados:
                        selecionado = (selecionado + 1) % len(resultados)
                    elif ev.key == pygame.K_PAGEUP and resultados:
                        selecionado = max(0, selecionado - visiveis)
                    elif ev.key == pygame.K_PAGEDOWN and resultados:
                        selecionado = min(len(resultados) - 1, selecionado + visiveis)
                    elif ev.key == pygame.K_RETURN and resultados:
                        return resultados[selecionado]
                elif ev.type == pygame.TEXTINPUT:
                    consulta = (consulta + ev.text)[:24]
                    resultados = buscar(consulta)
                    selecionado = 0
                elif ev.type == pygame.MOUSEWHEEL and resultados:
                    selecionado = max(
                        0, min(len(resultados) - 1, selecionado - int(ev.y * 3))
                    )
                elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    if botao_limpar.collidepoint(ev.pos):
                        consulta = ""
                        resultados = buscar(consulta)
                        selecionado = 0
                        continue
                    inicio = max(0, min(
                        selecionado - visiveis // 2,
                        max(0, len(resultados) - visiveis),
                    ))
                    for i in range(visiveis):
                        indice = inicio + i
                        rect = retangulo_resultado(i)
                        if indice < len(resultados) and rect.collidepoint(ev.pos):
                            return resultados[indice]

            inicio = max(0, min(
                selecionado - visiveis // 2,
                max(0, len(resultados) - visiveis),
            ))
            tela.fill((36, 52, 96))
            texto(tela, "Escolha um Pokémon", 28, (255, 255, 255), (60, 28), True)
            texto(tela, "Digite para filtrar; ↑/↓ ou roda rolam; Page Up/Down avança; Enter confirma; Esc volta",
                  16, (200, 210, 240), (60, 66), False, False)
            painel(tela, campo_busca, (240, 240, 248))
            texto(tela, "Buscar Pokémon:", 17, (30, 30, 60), (78, 111), True, False)
            entrada = consulta + "|" if consulta else "Digite para filtrar..."
            cor_entrada = (30, 30, 60) if consulta else (125, 125, 140)
            texto(tela, entrada, 17, cor_entrada, (215, 111), False, False)
            painel(tela, botao_limpar, (220, 225, 238), raio=7)
            texto(tela, "Limpar", 14, (30, 30, 60), botao_limpar.center, True, False, True)
            texto(tela, f"{len(resultados)} resultado(s)", 15, (200, 210, 240), (60, 153), False, False)

            for i, indice in enumerate(range(inicio, min(inicio + visiveis, len(resultados)))):
                rect = retangulo_resultado(i)
                painel(tela, rect, (255, 245, 200) if indice == selecionado else (240, 240, 248), raio=8)
                colar(tela, sprite(previas[resultados[indice]], False, 24),
                      "center", (rect.x + 24, rect.centery))
                texto(tela, resultados[indice], 17, (30, 30, 60),
                      (rect.x + 46, rect.y + 5), True, False)
            if not resultados:
                texto(tela, "Nenhum Pokémon encontrado. Tente outro nome.",
                      18, (255, 220, 80), (480, 340), True, False, True)
            elif len(resultados) > visiveis:
                trilho = pygame.Rect(lista_x + lista_largura + 10, lista_y, 8,
                                     visiveis * altura_linha - 4)
                altura_indicador = max(
                    24, round(trilho.h * visiveis / len(resultados))
                )
                max_inicio = len(resultados) - visiveis
                y_indicador = trilho.y + round(
                    (trilho.h - altura_indicador) * inicio / max_inicio
                )
                retangulo(tela, (70, 80, 110), trilho, border_radius=4)
                retangulo(tela, (210, 220, 240),
                          (trilho.x, y_indicador, trilho.w, altura_indicador),
                          border_radius=4)
            apresentar(tela)
            clock.tick(60)
            await asyncio.sleep(0)
    finally:
        pygame.key.stop_text_input()


async def tela_customizar(tela, clock):
    """Monta o treinador. Devolve True se salvou e False se cancelou."""
    atual = TREINADORES.get("custom") or dict(
        nome="Meu Heroi", time=["Charizard"], sprite="red")
    nome = atual["nome"]
    movs, dex = carregar_movimentos(), carregar_pokedex()
    opcoes = [None] + listar_pokemon(dex)  # None = vaga vazia
    time = [opcoes.index(n) for n in atual["time"]]
    time += [0] * (VAGAS - len(time))
    sprites = listar_pares_sprites()
    sprite_atual = atual.get("sprite", "red")
    if sprite_atual not in sprites:
        sprite_atual = "red" if "red" in sprites else (sprites[0] if sprites else "custom")
    sprite_indice = sprites.index(sprite_atual) if sprites else -1

    rotulos = (["Nome"] + [f"Pokémon {i + 1}" for i in range(VAGAS)]
               + ["Par de sprites", "Salvar"])
    rects = [pygame.Rect(40, 76 + i * 39, 520, 35) for i in range(len(rotulos))]
    ultimo = len(rotulos) - 1
    linha_sprite = ultimo - 1
    sel = 0
    previas = {n: criar_mon(n, movs, dex) for n in opcoes[1:]}

    async def selecionar(linha):
        escolhido = await tela_selecionar_pokemon(
            tela, clock, opcoes[1:], opcoes[time[linha - 1]], previas
        )
        if escolhido is not None:
            time[linha - 1] = opcoes.index(escolhido)

    while True:
        salvar = False
        for ev in eventos():
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    return False
                elif ev.key == pygame.K_UP:
                    sel = (sel - 1) % len(rotulos)
                elif ev.key in (pygame.K_DOWN, pygame.K_TAB):
                    sel = (sel + 1) % len(rotulos)
                elif ev.key == pygame.K_LEFT:
                    if sel == linha_sprite and sprites:
                        sprite_indice = (sprite_indice - 1) % len(sprites)
                elif ev.key == pygame.K_RIGHT:
                    if sel == linha_sprite and sprites:
                        sprite_indice = (sprite_indice + 1) % len(sprites)
                elif ev.key == pygame.K_BACKSPACE and sel == 0:
                    nome = nome[:-1]
                elif ev.key == pygame.K_RETURN:
                    if 0 < sel < linha_sprite:
                        await selecionar(sel)
                    else:
                        salvar = True
            elif ev.type == pygame.TEXTINPUT and sel == 0:
                nome = (nome + ev.text)[:12]
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for i, r in enumerate(rects):
                    if r.collidepoint(ev.pos):
                        sel = i
                        if i == ultimo:
                            salvar = True
                        elif 0 < i < linha_sprite:
                            await selecionar(i)
                        elif i == linha_sprite and sprites:
                            passo = -1 if ev.pos[0] < r.centerx else 1
                            if sprites:
                                sprite_indice = (sprite_indice + passo) % len(sprites)

        escolhidos = [opcoes[i] for i in time if opcoes[i]]
        if salvar and escolhidos:
            dados = dict(
                nome=nome.strip() or "Treinador",
                time=escolhidos,
                sprite=sprites[sprite_indice] if sprites else "custom",
            )
            TREINADORES["custom"] = dados
            salvar_custom(dados)
            _img_treinador.clear()  # apaga as imagens antigas guardadas
            return True

        tela.fill((36, 52, 96))
        texto(tela, "Crie seu treinador", 28, (255, 255, 255), (40, 16), True)
        texto(tela, "Cima/Baixo: linha | Enter/clique: buscar | Selecione Salvar para concluir | Esc: voltar", 15,
              (200, 210, 240), (40, 52), False, False)
        for i, (rot, r) in enumerate(zip(rotulos, rects)):
            painel(tela, r, (255, 245, 200) if i == sel else (240, 240, 248), raio=10)
            texto(tela, rot, 19, (30, 30, 60), (r.x + 20, r.y + 9), True, False)
            if i == 0:
                cursor = "_" if i == sel else ""
                texto(tela, nome + cursor, 19, (30, 30, 60), (r.x + 200, r.y + 9), False, False)
            elif i < linha_sprite:
                escolha = opcoes[time[i - 1]] or "(vazio)"
                texto(tela, escolha, 19, (30, 30, 60), (r.x + 295, r.centery), True, False, True)
            elif i == linha_sprite:
                escolha = (
                    TREINADORES.get(sprites[sprite_indice], {}).get(
                        "nome", sprites[sprite_indice].replace("_", " ").title()
                    )
                    if sprites else "(nenhum par disponível)"
                )
                texto(tela, f"<  {escolha}  >", 19, (30, 30, 60),
                      (r.x + 295, r.centery), False, False, True)
        # pré-visualização: um card por vaga
        for i, indice in enumerate(time):
            card = pygame.Rect(584, 76 + i * 87, 350, 84)
            mon = previas.get(opcoes[indice])
            if mon:
                desenhar_card(tela, card, mon, "selecao", ativo=sel == i + 1)
            else:
                painel(tela, card)
                texto(tela, "(vaga vazia)", 18, (60, 60, 90), card.center, True, False, True)
        # treinador, abaixo do formulário
        topo = rects[-1].bottom + 10
        altura = min(220, H - topo - 34)
        for x, costas, legenda in ((200, False, "front"), (400, True, "back")):
            desenhar_treinador(
                tela, x, topo + altura, altura / 212, costas,
                sprites[sprite_indice] if sprites else "custom",
            )
            texto(tela, legenda, 16, (200, 210, 240), (x, topo + altura + 18), True, False, True)
        if not escolhidos:
            texto(tela, "Escolha pelo menos 1 Pokémon", 18, (255, 220, 80), (584, 600), True)
        apresentar(tela)
        clock.tick(60)
        await asyncio.sleep(0)


# --------------------------------------------------------------------------
# Dados
# --------------------------------------------------------------------------
class Movimento:
    def __init__(self, nome, tipo, categoria, poder, precisao, pp, efeito):
        self.nome, self.tipo, self.categoria = nome, tipo, categoria
        self.poder, self.precisao, self.pp, self.efeito = poder, precisao, pp, efeito
        self.pp_max = pp


class Mon:
    def __init__(self, nome, base, t1, t2, dex, moveset):
        self.nome = nome
        (self.PS, self.Ataque, self.Defesa, self.Ataque_Especial,
         self.Defesa_Especial, self.Velocidade) = base
        self.Tipo1, self.Tipo2, self.Pokedex, self.moveset = t1, t2, dex, moveset
        self.HPtotal = int((2 * self.PS + 31 + 64) * 80 / 100) + 80 + 10
        self.HP = self.HPtotal
        self.status = None
        self.status_turnos = 0
        self.confusao_turnos = 0
        self.movimento_travado = None
        self.turnos_movimento_travado = 0
        self.oculto = False
        self.recarregar = False
        self.estagio_critico = 0
        self.toxico = False
        self.veneno_progressivo = 0
        self.semeado_por = None
        self.estagios = dict.fromkeys(STAT_STAGE_KEYS, 0)

    def vivo(self):
        return self.HP > 0


def numero(v):
    try:
        return int(v)
    except ValueError:
        return None


@lru_cache(maxsize=1)
def carregar_movimentos():
    movs = {}
    for linha in DADOS_MOVIMENTOS.split("\n"):
        p = [x.strip() for x in linha.replace("\t", ";").split(";") if x.strip()]
        if len(p) < 6:
            continue
        movs[p[0].lower()] = Movimento(p[0], p[1], p[2], numero(p[3]), numero(p[4]),
                                       numero(p[5]), " ".join(p[6:]))
    return movs


@lru_cache(maxsize=1)
def carregar_pokedex():
    dex = {}
    for linha in DADOS_POKEDEX.split("\n"):
        p = [x.strip() for x in linha.replace("\t", ";").split(";") if x.strip()]
        if len(p) < 8:
            continue
        resto = p[1:]
        ints = [int(x) for x in resto if x.isdigit()]
        tipos = [("Electric" if x == "Eletric" else x) for x in resto if not x.isdigit()]
        if len(ints) < 8 or not tipos:
            continue
        dex[p[0].lower()] = dict(nome=p[0], base=tuple(ints[:6]), t1=tipos[0],
                                 t2=tipos[1] if len(tipos) > 1 else None, dex=ints[-1])
    return dex


@lru_cache(maxsize=None)
def pool_movimentos(tipo):
    """Movimentos reutilizáveis para Pokémon sem moveset específico."""
    movs = carregar_movimentos()
    return tuple(
        movimento for movimento in movs.values()
        if movimento.poder and movimento.tipo in (tipo, "Normal")
    )


def listar_pokemon(dex=None):
    """Devolve os nomes da Pokédex na ordem dos números nacionais."""
    dex = carregar_pokedex() if dex is None else dex
    return [pokemon["nome"] for pokemon in sorted(dex.values(), key=lambda p: p["dex"])]


# --------------------------------------------------------------------------
# Desenho
# --------------------------------------------------------------------------
_fonts = {}


def font(size, bold=False):
    k = (size, bold)
    if k not in _fonts:
        _fonts[k] = pygame.font.SysFont("segoeui,arial,dejavusans", px(size), bold=bold)
    return _fonts[k]


def texto(surf, s, size, cor, pos, bold=False, sombra=True, center=False, right=False):
    f = font(size, bold)
    ancora = "center" if center else "topright" if right else "topleft"
    if sombra:
        colar(surf, f.render(s, True, (40, 40, 50)), ancora, (pos[0] + 1, pos[1] + 1))
    colar(surf, f.render(s, True, cor), ancora, pos)


def limitar_texto(s, size, largura, bold=False):
    """Encurta uma linha ao espaço disponível, preservando palavras inteiras."""
    f = font(size, bold)
    if f.size(s)[0] <= px(largura):
        return s

    palavras = s.split()
    while palavras and f.size(" ".join(palavras) + "...")[0] > px(largura):
        palavras.pop()
    prefixo = " ".join(palavras).rstrip(", ")
    if not prefixo:
        prefixo = s
        while prefixo and f.size(prefixo + "...")[0] > px(largura):
            prefixo = prefixo[:-1]
    return prefixo.rstrip(", ") + "..."


def quebrar(s, size, largura, bold=False):
    f = font(size, bold)
    linhas, atual = [], ""
    for palavra in s.split(" "):
        teste = (atual + " " + palavra).strip()
        if f.size(teste)[0] <= px(largura):
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    linhas.append(atual)
    return linhas


def painel(surf, rect, fill=(248, 248, 252), borda=(48, 72, 128), raio=14):
    retangulo(surf, borda, rect, border_radius=raio)
    retangulo(surf, fill, rect.inflate(-8, -8), border_radius=max(4, raio - 4))


def seta(surf, x, y, cor=(30, 30, 60)):
    poligono(surf, cor, [(x, y - 8), (x, y + 8), (x + 13, y)])


def cor_hp(f):
    return (24, 195, 32) if f > .5 else (235, 170, 0) if f > .2 else (251, 65, 16)


def barra_hp(surf, x, y, w, frac):
    w = max(1, int(w))
    frac = max(0.0, min(1.0, frac))
    cor = cor_hp(frac)
    altura = 12
    retangulo(surf, (38, 48, 65), (x, y, w, altura), border_radius=6)
    largura_interior = max(0, w - 4)
    largura_preenchida = round(largura_interior * frac)
    if largura_preenchida:
        retangulo(
            surf, cor,
            (x + 2, y + 2, largura_preenchida, altura - 4),
            border_radius=4,
        )


def lerp(a, b, t):
    return a + (b - a) * t


def achar_imagem(arquivo):
    """Procura o PNG em sprites/ e suas subpastas."""
    pasta_sprites = os.path.join(BASE, "sprites")

    # Primeiro verifica o arquivo diretamente na pasta sprites/.
    caminho = os.path.join(pasta_sprites, arquivo)
    if os.path.exists(caminho):
        return caminho

    # Depois procura recursivamente em todas as subpastas.
    for raiz, _, nomes_arquivos in os.walk(pasta_sprites):
        if arquivo in nomes_arquivos:
            return os.path.join(raiz, arquivo)

    print(f"Imagem não encontrada: sprites/{arquivo}")
    return None


def desenhar_plataformas(surf):
    """Desenha os lugares em que os Pokémon ficam, por cima do cenário."""
    plataformas = [((700, 340), 170, 42), ((250, 524), 215, 52)]  # (centro, rx, ry)
    for (cx, cy), rx, ry in plataformas:
        elipse(surf, (45, 95, 45), (cx - rx - 12, cy - ry + 8, 2 * rx + 24, 2 * ry + 6))
        elipse(surf, (150, 120, 80), (cx - rx, cy - ry + 12, 2 * rx, 2 * ry))
        elipse(surf, (200, 170, 120), (cx - rx, cy - ry, 2 * rx, 2 * ry))
        elipse(surf, (222, 196, 146), (cx - rx + 18, cy - ry + 8, 2 * rx - 36, 2 * ry - 16))


def carregar_fundo(identificador="florest"):
    """Carrega o cenário de batalha selecionado e ajusta para o tamanho do jogo."""
    if identificador not in FUNDOS_BATALHA:
        print(f"Fundo de batalha desconhecido: {identificador}. Usando Forest.")
        identificador = "florest"
    caminho = (
        CAMINHO_FUNDO if identificador == "florest" else
        os.path.join(BASE, "sprites", "backgrounds", FUNDOS_BATALHA[identificador]["arquivo"])
    )
    try:
        imagem = pygame.image.load(caminho).convert()
        if imagem.get_size() == (LARGURA, ALTURA):
            return imagem
        # Mantém a proporção e corta o que sobrar.
        w, h = imagem.get_size()
        escala = max(LARGURA / w, ALTURA / h)
        imagem = pygame.transform.smoothscale(
            imagem, (math.ceil(w * escala), math.ceil(h * escala))
        )
        fundo = pygame.Surface((LARGURA, ALTURA))
        fundo.blit(imagem, imagem.get_rect(center=(LARGURA // 2, ALTURA // 2)))
        return fundo
    except (OSError, pygame.error) as erro:
        print(f"Não foi possível abrir o fundo de batalha {caminho}: {erro}")
    fundo = pygame.Surface((LARGURA, ALTURA))
    fundo.fill((90, 150, 90))
    return fundo


_img_treinador = {}


def imagem_treinador(tid, back, altura):
    """PNG do treinador (sprite_<id>_front/back.png) na altura pedida."""
    k = (tid, back, altura)
    if k in _img_treinador:
        return _img_treinador[k]
    img = None
    caminho = achar_imagem(f"sprite_{tid}_{'back' if back else 'front'}.png")
    if caminho:
        try:
            orig = pygame.image.load(caminho).convert_alpha()
            w, h = orig.get_size()
            alt = px(altura)
            tam = (max(1, round(w * alt / h)), alt)
            img = pygame.transform.smoothscale(orig, tam) if alt < h else pygame.transform.scale(orig, tam)
        except pygame.error as erro:
            print(f"Não foi possível abrir {caminho}: {erro}")
    if img is None:  # marcador para indicar que a imagem está faltando
        img = camada(altura / 2, altura)
        retangulo(img, (120, 120, 140), (0, 0, altura / 2, altura), border_radius=10)
        texto(img, "?", max(12, altura // 3), (255, 255, 255), (altura / 4, altura / 2), True, False, True)
    _img_treinador[k] = img
    return img


def desenhar_treinador(surf, x, y, s, back, tid):
    """(x, y) = pés do treinador; s = escala (1.0 ~ 212 px de altura)."""
    if tid == "custom":
        tid = TREINADORES.get("custom", {}).get("sprite", "custom")
    img = imagem_treinador(tid, back, int(212 * s))
    colar(surf, img, "midbottom", (x, y + int(2 * s)))

_sprites = {}


def sprite(mon, costas, tam):
    tam = round(tam * FATOR_TAMANHO_POKEMON)
    k = (mon.Pokedex, costas, tam)
    if k in _sprites:
        return _sprites[k]
    img = None

    bases_sprites = (BASE, os.path.join(BASE, "resenhex- SPRT"))
    for base in bases_sprites:
        for rel in (os.path.join("sprites", "back" if costas else "front", f"{mon.Pokedex}.png"),
                    os.path.join("sprites", f"{mon.Pokedex}.png")):
            caminho = os.path.join(base, rel)
            if os.path.exists(caminho):
                img = pygame.image.load(caminho).convert_alpha()
                w, h = img.get_size()
                k2 = px(tam) / max(w, h)
                img = pygame.transform.scale(img, (int(w * k2), int(h * k2)))
                break
        if img is not None:
            break

    if img is None:
        img = boneco(mon, costas, tam)
    _sprites[k] = img
    return img


@lru_cache(maxsize=4)
def sprite_pokebola(tam, aberta=False):
    caminho = os.path.join(BASE, "sprites", "extras", "poeballs.jpg")
    folha = pygame.image.load(caminho)
    # Recorta as versões frontal fechada e aberta da folha de Extras.
    recorte = folha.subsurface(
        pygame.Rect(435 if aberta else 95, 115, 285, 370)
    )
    largura, altura = recorte.get_size()
    transparentes = bytearray(largura * altura)
    fila = deque(
        [(x, y) for x in range(largura) for y in (0, altura - 1)]
        + [(x, y) for y in range(altura) for x in (0, largura - 1)]
    )
    while fila:
        x, y = fila.popleft()
        indice = y * largura + x
        if transparentes[indice]:
            continue
        r, g, b = recorte.get_at((x, y))[:3]
        if min(r, g, b) < 235 or max(r, g, b) - min(r, g, b) > 24:
            continue
        transparentes[indice] = 1
        fila.extend(
            (nx, ny) for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if 0 <= nx < largura and 0 <= ny < altura
        )

    imagem = pygame.Surface((largura, altura), pygame.SRCALPHA)
    for y in range(altura):
        for x in range(largura):
            cor = recorte.get_at((x, y))
            alpha = 0 if transparentes[y * largura + x] else 255
            imagem.set_at((x, y), (cor.r, cor.g, cor.b, alpha))

    altura_px = round(px(tam) * altura / largura)
    imagem = pygame.transform.scale(imagem, (px(tam), altura_px))
    limites = imagem.get_bounding_rect()
    conteudo = imagem.subsurface(limites)
    tamanho_visivel = max(1, round(px(tam) * .9))
    conteudo = pygame.transform.scale(
        conteudo, (tamanho_visivel, tamanho_visivel)
    )
    normalizada = pygame.Surface(imagem.get_size(), pygame.SRCALPHA)
    normalizada.blit(
        conteudo,
        (
            (normalizada.get_width() - tamanho_visivel) // 2,
            (normalizada.get_height() - tamanho_visivel) // 2,
        ),
    )
    imagem = normalizada
    imagem.set_alpha(160)
    return imagem


@lru_cache(maxsize=24)
def sprite_pokebola_estado(estado, tam):
    arquivos = {
        "vazia": "pokebola_vazia.png",
        "viva": "pokebola_viva.png",
        "morta": "pokebola_morta.png",
        "status": "pokebola_status.png",
    }
    caminho = os.path.join(BASE, "sprites", "extras", arquivos[estado])
    imagem = pygame.image.load(caminho).convert_alpha()
    return pygame.transform.scale(imagem, (px(tam), px(tam)))


@lru_cache(maxsize=1)
def _folha_tipos():
    return pygame.image.load(os.path.join(BASE, "sprites", "extras", "typing.png"))


@lru_cache(maxsize=1)
def _folha_status():
    caminho = os.path.join(BASE, "sprites", "extras", "64370.png")
    return pygame.image.load(caminho).convert_alpha()


@lru_cache(maxsize=6)
def sprite_status(status, largura=28):
    arquivo = STATUS_SPRITE_FILES.get(status)
    if arquivo:
        recorte = pygame.image.load(
            os.path.join(BASE, "sprites", "extras", arquivo)
        ).convert_alpha()
        largura_origem, altura_origem = recorte.get_size()
    else:
        recorte_rect = STATUS_SPRITE_RECTS.get(status)
        if recorte_rect is None:
            return None
        recorte = _folha_status().subsurface(recorte_rect)
        largura_origem, altura_origem = recorte_rect.size
    largura_px = px(largura)
    altura_px = max(1, round(largura_px * altura_origem / largura_origem))
    return pygame.transform.scale(recorte, (largura_px, altura_px))


@lru_cache(maxsize=64)
def sprite_tipo(tipo, largura, altura):
    coluna, linha = TYPE_BADGE_CELLS.get(tipo, (5, 0))
    recorte = _folha_tipos().subsurface(
        pygame.Rect(coluna * 42, linha * 14, 41, 13)
    )
    largura_origem, altura_origem = recorte.get_size()
    transparentes = bytearray(largura_origem * altura_origem)
    fila = deque(
        [(x, y) for x in range(largura_origem) for y in (0, altura_origem - 1)]
        + [(x, y) for y in range(altura_origem) for x in (0, largura_origem - 1)]
    )
    while fila:
        x, y = fila.popleft()
        indice = y * largura_origem + x
        if transparentes[indice]:
            continue
        r, g, b = recorte.get_at((x, y))[:3]
        if min(r, g, b) < 245 or max(r, g, b) - min(r, g, b) > 10:
            continue
        transparentes[indice] = 1
        fila.extend(
            (nx, ny) for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if 0 <= nx < largura_origem and 0 <= ny < altura_origem
        )

    molde = pygame.Surface((largura_origem, altura_origem), pygame.SRCALPHA)
    for y in range(altura_origem):
        for x in range(largura_origem):
            cor = recorte.get_at((x, y))
            alpha = 0 if transparentes[y * largura_origem + x] else 255
            molde.set_at((x, y), (cor.r, cor.g, cor.b, alpha))
    return pygame.transform.scale(molde, (px(largura), px(altura)))


def boneco(mon, costas, tam):
    nome_tam = max(12, tam // 11)
    tam = px(tam)  # daqui em diante, em pixels
    s = pygame.Surface((tam, tam), pygame.SRCALPHA)
    c1 = TYPE_COLORS.get(mon.Tipo1, (150, 150, 150))
    c2 = TYPE_COLORS.get(mon.Tipo2, c1) if mon.Tipo2 else c1
    esc = tuple(int(v * .65) for v in c1)
    if costas:
        c1 = tuple(int(v * .85) for v in c1)
    for ex in (.18, .62):  # orelhas/chifres
        pygame.draw.polygon(s, c2, [(tam * ex, tam * .32), (tam * (ex + .2), tam * .32), (tam * (ex + .1), tam * .05)])
        pygame.draw.polygon(s, esc, [(tam * ex, tam * .32), (tam * (ex + .2), tam * .32), (tam * (ex + .1), tam * .05)], 3)
    corpo = pygame.Rect(int(tam * .1), int(tam * .22), int(tam * .8), int(tam * .74))
    pygame.draw.ellipse(s, c1, corpo)
    pygame.draw.ellipse(s, esc, corpo, 4)
    if not costas:
        pygame.draw.ellipse(s, tuple(min(255, v + 60) for v in c1),
                            (int(tam * .28), int(tam * .52), int(tam * .44), int(tam * .38)))
        for ex in (.33, .60):
            pygame.draw.circle(s, (255, 255, 255), (int(tam * ex), int(tam * .42)), int(tam * .07))
            pygame.draw.circle(s, (20, 20, 30), (int(tam * ex), int(tam * .42)), int(tam * .035))
    else:
        pygame.draw.ellipse(s, c2, (int(tam * .3), int(tam * .45), int(tam * .4), int(tam * .3)))
    f = font(nome_tam, True)
    t = f.render(mon.nome, True, (255, 255, 255))
    s.blit(t, t.get_rect(center=(tam // 2, int(tam * .86))))
    return s


# --------------------------------------------------------------------------
# Batalha
# --------------------------------------------------------------------------
class Batalha:
    CENTRO = {"e": (700, 215), "p": (250, 352)}
    PLATAFORMA_Y = {"e": 290, "p": 462}
    DESLOCAMENTO_Y_POKEMON = {"e": 50, "p": 62}
    TAM = {"e": 170, "p": 170 * 1.25}

    def __init__(
        self, tela, id_jogador, id_rival, fundo_batalha="florest",
        tema="escuro", dificuldade="normal",
    ):
        self.tela = tela
        self.dificuldade = (
            dificuldade if dificuldade in DIFICULDADES else "normal"
        )
        self.tema_menu = TEMAS_TELA_INICIAL.get(
            tema, TEMAS_TELA_INICIAL["escuro"]
        )
        self._camada_transicao_vitoria = pygame.Surface(
            (LARGURA, ALTURA), pygame.SRCALPHA
        )
        self.id_jogador, self.id_rival = id_jogador, id_rival
        self.nome_jogador = TREINADORES[id_jogador]["nome"]
        self.nome_rival = TREINADORES[id_rival]["nome"]
        self.reiniciar = False  # vira True ao apertar R no fim da batalha
        self.fundo = carregar_fundo(fundo_batalha)
        if fundo_batalha == "florest" or fundo_batalha not in FUNDOS_BATALHA:
            desenhar_plataformas(self.fundo)
        movs, dex = carregar_movimentos(), carregar_pokedex()
        self.struggle = Movimento("Struggle", "Normal", "Physical", 50, None, None, "")
        self.pt = [self.criar(n, movs, dex) for n in TREINADORES[id_jogador]["time"]]
        self.et = [self.criar(n, movs, dex) for n in TREINADORES[id_rival]["time"]]
        self.cur = {"p": self.pt[0], "e": self.et[0]}
        self.dp, self.de = float(self.cur["p"].HP), float(self.cur["e"].HP)
        self.scale = {"p": 0.0, "e": 0.0}
        self.scale_t = {"p": 0.0, "e": 0.0}
        self.faint = {"p": 0.0, "e": 0.0}
        self.faint_t = {"p": 0.0, "e": 0.0}
        self.tr = {"p": 0.0, "e": 0.0}  # 0 = treinador em campo, 1 = saiu
        self.tr_t = {"p": 0.0, "e": 0.0}
        self.shake = {"p": 0, "e": 0}
        self.fx = []
        self.tick = 0
        self.state = "msg"
        self.sel = 0
        self.hovered_team = None
        self.hovered_menu = None
        self.menu_equipe_aberto = False
        self.tela_sumario_aberta = False
        self.team_message = None
        self.team_message_until = None
        self.forced = False
        self.over = None
        self.transicao_vitoria = None
        self.text, self.chars, self.hold = "", 0.0, 0
        self.queue = deque()
        self.push([
            (f"{self.nome_rival} quer batalhar!", None),
            (f"{self.nome_rival} enviou {self.cur['e'].nome}!", lambda: self.enviar("e", self.cur["e"])),
            (f"Vai, {self.cur['p'].nome}!", lambda: self.enviar("p", self.cur["p"])),
        ])
        self.avancar()

    # ---------- montagem ----------
    def criar(self, nome, movs, dex):
        return criar_mon(nome, movs, dex)

    # ---------- fila de mensagens ----------
    def push(self, itens):
        for it in reversed(itens):
            self.queue.appendleft(it)

    def avancar(self):
        while self.queue:
            txt, fn = self.queue.popleft()
            if txt is None:
                if fn:
                    fn()
                if self.state != "msg":
                    return
                continue
            self.state, self.text, self.chars, self.hold = "msg", txt, 0.0, 0
            if fn:
                fn()
            return
        if self.over:
            if self.over == "win":
                self.state = "transicao_vitoria"
                self.transicao_vitoria = 0
            else:
                self.state = "over"
        elif (
            self.cur["p"].movimento_travado is not None
            and self.cur["p"].movimento_travado.nome.casefold() in {"fly", "dig"}
        ):
            self.iniciar_turno(("move", self.cur["p"].movimento_travado))
        else:
            self.state, self.sel = "main", 0

    def ocupado(self):
        if self.fx:
            return True
        if abs(self.dp - self.cur["p"].HP) > .6 or abs(self.de - self.cur["e"].HP) > .6:
            return True
        return any(abs(self.scale[k] - self.scale_t[k]) > .05 or abs(self.faint[k] - self.faint_t[k]) > .05
                   or abs(self.tr[k] - self.tr_t[k]) > .05 for k in "pe")

    # ---------- eventos da batalha ----------
    def enviar(self, lado, mon):
        mon.estagios = dict.fromkeys(STAT_STAGE_KEYS, 0)
        mon.confusao_turnos = 0
        mon.semeado_por = None
        mon.movimento_travado = None
        mon.turnos_movimento_travado = 0
        mon.oculto = False
        mon.recarregar = False
        mon.estagio_critico = 0
        self.cur[lado] = mon
        self.scale[lado], self.scale_t[lado] = 0.0, 1.0
        self.faint[lado] = self.faint_t[lado] = 0.0
        self.tr_t[lado] = 1.0
        self.shake[lado] = 0
        if lado == "p":
            self.dp = float(mon.HP)
        else:
            self.de = float(mon.HP)

    def guardar(self, lado):
        self.cur[lado].estagios = dict.fromkeys(STAT_STAGE_KEYS, 0)
        self.cur[lado].confusao_turnos = 0
        self.cur[lado].semeado_por = None
        self.cur[lado].movimento_travado = None
        self.cur[lado].turnos_movimento_travado = 0
        self.cur[lado].oculto = False
        self.cur[lado].recarregar = False
        self.cur[lado].estagio_critico = 0
        self.scale_t[lado] = 0.0

    def desmaiar(self, lado):
        self.cur[lado].oculto = False
        self.faint_t[lado] = 1.0

    def apos_desmaio(self, lado):
        if lado == "e":
            vivos = [m for m in self.et if m.vivo()]
            if vivos:
                n = vivos[0]
                self.push([(f"{self.nome_rival} enviou {n.nome}!", lambda: self.enviar("e", n))])
            else:
                self.over = "win"
                self.push([(f"Você derrotou {self.nome_rival}! Vitória!", None)])
        else:
            vivos = [m for m in self.pt if m.vivo()]
            if vivos:
                self.state, self.forced = "team", True
                self.sel = self.pt.index(vivos[0])
                self.hovered_team = None
                self.hovered_menu = None
                self.menu_equipe_aberto = False
                self.team_message = None
                self.team_message_until = None
            else:
                self.over = "lose"
                self.push([(f"{self.nome_jogador} não tem mais Pokémon... Derrota!", None)])

    def tipo_mod(self, m, a, d):
        if modificador_de_dano:
            try:
                mod, ef = modificador_de_dano(m, a, d)
                msg = mensagem_efetividade(ef) if mensagem_efetividade else ""
                return mod, msg or ""
            except Exception:
                pass
        return (1.5 if m.tipo in (a.Tipo1, a.Tipo2) else 1.0), ""

    def efeitos_estagio(self, movimento):
        efeito = movimento.efeito.casefold()
        if "resets all stat changes" in efeito:
            return (("both", "reset", 0, 1.0),)
        if "when hit" in efeito or "on first turn" in efeito:
            return ()

        alvo = "user" if "user" in efeito else (
            "opponent" if "opponent" in efeito else None
        )
        if alvo is None:
            return ()
        if "raises" in efeito or "increases" in efeito:
            delta = 2 if "sharply" in efeito else 1
        elif "lowers" in efeito:
            delta = -2 if "sharply" in efeito else -1
        else:
            return ()

        stats = []
        if "special attack" in efeito:
            stats.append("special_attack")
        if "special defense" in efeito:
            stats.append("special_defense")
        efeito_simples = efeito.replace("special attack", "").replace(
            "special defense", ""
        )
        for nome, chave in (
            ("attack", "attack"), ("defense", "defense"),
            ("speed", "speed"), ("accuracy", "accuracy"),
        ):
            if nome in efeito_simples:
                stats.append(chave)
        if "evasion" in efeito_simples or "evasiveness" in efeito:
            stats.append("evasion")
        chance_secundaria = {
            "acid": .33, "bubble beam": .33, "constrict": .33,
            "psychic": .33,
        }
        chance = (
            chance_secundaria.get(movimento.nome.casefold(), .10)
            if "may " in efeito else 1.0
        )
        return tuple((alvo, stat, delta, chance) for stat in stats)

    @staticmethod
    def multiplicador_estagio(estagio):
        if estagio >= 0:
            return (estagio + 2) / 2
        return 2 / (abs(estagio) + 2)

    def valor_estatistica(self, mon, estatistica):
        base = getattr(mon, STAT_STAGE_ATTRIBUTES[estatistica])
        return base * self.multiplicador_estagio(mon.estagios[estatistica])

    def valor_estatistica_critica(self, mon, estatistica, critico, ofensiva):
        estagio = mon.estagios[estatistica]
        if critico:
            estagio = max(0, estagio) if ofensiva else min(0, estagio)
        base = getattr(mon, STAT_STAGE_ATTRIBUTES[estatistica])
        return base * self.multiplicador_estagio(estagio)

    @staticmethod
    def chance_critico(mon, movimento):
        estagio = mon.estagio_critico
        if "high critical hit ratio" in movimento.efeito.casefold():
            estagio += 1
        return (1 / 16, 1 / 8, 1 / 2, 1.0)[min(estagio, 3)]

    @staticmethod
    def alterar_estagio(mon, estatistica, delta):
        anterior = mon.estagios[estatistica]
        mon.estagios[estatistica] = max(-6, min(6, anterior + delta))
        return mon.estagios[estatistica] - anterior

    @staticmethod
    def quantidade_ataques(movimento):
        efeito = movimento.efeito.casefold()
        if "hits twice in one turn" in efeito:
            return 2
        if "hits 2-5 times in one turn" in efeito:
            return random.choices((2, 3, 4, 5), weights=(3, 3, 1, 1))[0]
        return 1

    def aplicar_efeitos_estagio(self, att, dfn, efeitos):
        mensagens = []
        for alvo, estatistica, delta, chance in efeitos:
            if random.random() >= chance:
                continue
            if alvo == "both":
                mudou = any(
                    any(mon.estagios.values()) for mon in self.cur.values()
                )
                for mon in self.cur.values():
                    mon.estagios = dict.fromkeys(STAT_STAGE_KEYS, 0)
                mensagens.append(
                    "As alterações de atributos foram anuladas!"
                    if mudou else "Os atributos já estavam no nível normal."
                )
                continue

            mon = att if alvo == "user" else dfn
            aplicado = self.alterar_estagio(mon, estatistica, delta)
            nome = STAT_STAGE_LABELS[estatistica]
            if aplicado == 0:
                verbo = "subir" if delta > 0 else "cair"
                mensagens.append(f"{nome} de {mon.nome} não pode {verbo} mais!")
                continue
            verbo = "subiu" if aplicado > 0 else "caiu"
            quantidade = "1 nível" if abs(aplicado) == 1 else f"{abs(aplicado)} níveis"
            mensagens.append(f"{nome} de {mon.nome} {verbo} {quantidade}!")
        return mensagens

    def efeito_status(self, movimento):
        efeito = movimento.efeito.casefold()
        nome = movimento.nome.casefold()
        chances = {
            "body slam": .30, "lick": .30, "poison sting": .50,
            "sludge": .30, "smog": .40, "twineedle": .20,
            "fire blast": .30,
        }
        chance_secundaria = chances.get(nome, .10)
        if "may paralyze, burn or freeze opponent" in efeito:
            return "multiple", .20, False
        if "badly poisons opponent" in efeito:
            return "poison", 1.0, True
        if "poisons opponent" in efeito:
            return "poison", 1.0, False
        if "paralyzes opponent" in efeito:
            return "paralysis", 1.0, False
        if "puts opponent to sleep" in efeito:
            return "sleep", 1.0, False
        if "may poison opponent" in efeito or "may poison the opponent" in efeito:
            return "poison", chance_secundaria, False
        if "may paralyze opponent" in efeito:
            return "paralysis", chance_secundaria, False
        if "may burn opponent" in efeito:
            return "burn", chance_secundaria, False
        if "may freeze opponent" in efeito:
            return "freeze", chance_secundaria, False
        return None

    @staticmethod
    def efeito_confusao(movimento):
        efeito = movimento.efeito.casefold()
        if movimento.nome.casefold() in {"confuse ray", "supersonic"}:
            return "opponent", 1.0
        if "confuses opponent" in efeito:
            return "opponent", 1.0
        if "may confuse opponent" in efeito:
            chance = .20 if movimento.nome.casefold() == "dizzy punch" else .10
            return "opponent", chance
        return None

    @staticmethod
    def movimento_com_confusao_ao_final(movimento):
        efeito = movimento.efeito.casefold()
        return "attacks for 2-3 turns" in efeito and "becomes confused" in efeito

    def finalizar_movimento_travado(self, mon, movimento):
        if mon.movimento_travado is not movimento:
            return None
        mon.turnos_movimento_travado -= 1
        if mon.turnos_movimento_travado > 0:
            return None
        mon.movimento_travado = None
        mon.turnos_movimento_travado = 0
        return self.tentar_aplicar_confusao(mon, 1.0)

    def tentar_aplicar_confusao(self, mon, chance):
        if (
            not mon.vivo()
            or mon.confusao_turnos > 0
            or (chance < 1.0 and random.random() >= chance)
        ):
            return None
        mon.confusao_turnos = 1
        return f"{mon.nome} ficou confuso!"

    def processar_confusao(self, lado, mon, acao):
        if mon.confusao_turnos <= 0:
            return False

        chance_sair = (
            1.0 if mon.confusao_turnos >= 5
            else mon.confusao_turnos * .125
        )
        if random.random() < chance_sair:
            mon.confusao_turnos = 0
            self.push([
                (f"{mon.nome} saiu da confusão!", None),
                (None, lambda: self.fazer_acao(lado, mon, acao)),
            ])
            return True

        mon.confusao_turnos = min(mon.confusao_turnos + 1, 5)
        if random.random() < .5:
            ataque = self.valor_estatistica(mon, "attack")
            defesa = self.valor_estatistica(mon, "defense")
            base = int(34 * 40 * ataque / defesa / 50) + 2
            dano = min(mon.HP, max(1, int(base * random.uniform(.85, 1.0))))
            mon.HP = max(0, mon.HP - dano)
            self.shake[lado] = 18
            itens = [(f"{mon.nome} se machucou na confusão!", None)]
            movimento = mon.movimento_travado
            if movimento is not None and movimento.nome.casefold() in {"fly", "dig"}:
                mon.movimento_travado = None
                mon.turnos_movimento_travado = 0
                mon.oculto = False
                itens.append((f"{movimento.nome} foi cancelado pela confusão!", None))
            if not mon.vivo():
                self.desmaiar(lado)
                itens.extend([
                    (f"{mon.nome} desmaiou!", None),
                    (None, lambda: self.apos_desmaio(lado)),
                ])
            self.push(itens)
            return True

        return False

    def aplicar_status(self, mon, status, movimento=None, toxico=False):
        if mon.status is not None or not mon.vivo():
            return False
        tipos = {mon.Tipo1, mon.Tipo2}
        imunidades = {
            "poison": {"Poison", "Steel"},
            "paralysis": {"Electric"},
            "burn": {"Fire"},
            "freeze": {"Ice"},
        }
        if tipos.intersection(imunidades.get(status, set())):
            return False
        nome_movimento = movimento.nome.casefold() if movimento else ""
        if "Grass" in tipos and (
            "powder" in nome_movimento or "spore" in nome_movimento
        ):
            return False

        mon.status = status
        mon.status_turnos = random.randint(1, 3) if status == "sleep" else 0
        mon.toxico = toxico
        mon.veneno_progressivo = 0
        return True

    def tentar_aplicar_status(self, mon, movimento, efeito):
        status, chance, toxico = efeito
        if status == "multiple":
            if random.random() >= chance:
                return None
            status = random.choice(("paralysis", "burn", "freeze"))
        elif random.random() >= chance:
            return None
        if self.aplicar_status(mon, status, movimento, toxico):
            return f"{mon.nome} {STATUS_MESSAGES[status]}!"
        return None

    @staticmethod
    def limpar_status(mon):
        mon.status = None
        mon.status_turnos = 0
        mon.toxico = False
        mon.veneno_progressivo = 0

    def fazer_acao(self, lado, mon, acao):
        if self.cur[lado] is not mon or not mon.vivo():
            return
        if acao[0] == "recharge" or (acao[0] == "move" and mon.recarregar):
            mon.recarregar = False
            self.push([(f"{mon.nome} precisa recarregar e não atacou!", None)])
            return
        if acao[0] == "move":
            if mon.status == "sleep":
                mon.status_turnos -= 1
                if mon.status_turnos <= 0:
                    self.limpar_status(mon)
                    mensagem = f"{mon.nome} acordou!"
                else:
                    mensagem = f"{mon.nome} está dormindo."
                self.push([(mensagem, None)])
                return
            if mon.status == "freeze":
                if random.random() < .20:
                    self.limpar_status(mon)
                    mensagem = f"{mon.nome} descongelou, mas perdeu o turno!"
                else:
                    mensagem = f"{mon.nome} está congelado."
                self.push([(mensagem, None)])
                return
            if self.processar_confusao(lado, mon, acao):
                return
            if mon.status == "paralysis" and random.random() < .25:
                self.push([(f"{mon.nome} está paralisado e não conseguiu se mover!", None)])
                return
        tipo, val = acao
        if tipo == "switch":
            self.push([(f"{mon.nome}, volte!", lambda: self.guardar(lado)),
                       (f"Vai, {val.nome}!", lambda: self.enviar(lado, val))])
        else:
            self.push([(f"{mon.nome} usou {val.nome}!", lambda: self.resolver(lado, mon, val))])

    def resolver(self, lado, att, m):
        alvo_l = "e" if lado == "p" else "p"
        dfn = self.cur[alvo_l]
        nome_movimento = m.nome.casefold()
        skull_bash = m.nome.casefold() == "skull bash"
        preparando_skull_bash = skull_bash and att.movimento_travado is m
        movimento_de_esquiva = nome_movimento in {"fly", "dig"}
        preparando_esquiva = movimento_de_esquiva and att.movimento_travado is m
        if m.pp is not None:
            if att.movimento_travado is not m:
                m.pp -= 1
        if skull_bash and not preparando_skull_bash:
            att.movimento_travado = m
            att.turnos_movimento_travado = 1
            aplicado = self.alterar_estagio(att, "defense", 1)
            mensagens = [f"{att.nome} preparou um ataque com Skull Bash!"]
            if aplicado:
                mensagens.append(f"A Defesa de {att.nome} subiu 1 nível!")
            else:
                mensagens.append(f"A Defesa de {att.nome} não pode subir mais!")
            self.push([(mensagem, None) for mensagem in mensagens])
            return
        if movimento_de_esquiva and not preparando_esquiva:
            att.movimento_travado = m
            att.turnos_movimento_travado = 1
            att.oculto = True
            mensagem = (
                f"{att.nome} voou para o alto e sumiu de vista!"
                if nome_movimento == "fly"
                else f"{att.nome} cavou para baixo e sumiu de vista!"
            )
            self.push([(mensagem, None)])
            return
        if preparando_esquiva:
            att.oculto = False
        if nome_movimento == "focus energy":
            estagio_anterior = att.estagio_critico
            att.estagio_critico = min(3, estagio_anterior + 2)
            mensagem = (
                f"A chance de crítico de {att.nome} aumentou!"
                if att.estagio_critico > estagio_anterior
                else f"A chance de crítico de {att.nome} já está no máximo!"
            )
            self.push([(mensagem, None)])
            return
        terremoto_contra_dig = (
            nome_movimento == "earthquake"
            and dfn.oculto
            and dfn.movimento_travado is not None
            and dfn.movimento_travado.nome.casefold() == "dig"
        )
        requer_oponente_visivel = (
            m.categoria != "Status" or "opponent" in m.efeito.casefold()
        )
        if dfn.oculto and not terremoto_contra_dig and requer_oponente_visivel:
            self.push([(f"O ataque de {att.nome} não alcançou {dfn.nome}!", None)])
            if preparando_skull_bash or preparando_esquiva:
                self.finalizar_movimento_travado(att, m)
            return
        movimento_com_confusao = self.movimento_com_confusao_ao_final(m)
        if movimento_com_confusao and att.movimento_travado is None:
            att.movimento_travado = m
            att.turnos_movimento_travado = random.randint(2, 3)
        cor = TYPE_COLORS.get(m.tipo, (255, 255, 255))
        efeitos_estagio = self.efeitos_estagio(m)
        precisao = m.precisao
        if precisao is not None:
            precisao *= self.multiplicador_estagio(att.estagios["accuracy"])
            precisao /= self.multiplicador_estagio(dfn.estagios["evasion"])
            precisao = min(100, max(0, precisao))
        if precisao is not None and random.random() * 100 >= precisao:
            itens = [(f"O ataque de {att.nome} errou!", None)]
            if preparando_skull_bash or preparando_esquiva:
                self.finalizar_movimento_travado(att, m)
            else:
                mensagem_confusao = self.finalizar_movimento_travado(att, m)
                if mensagem_confusao:
                    itens.append((mensagem_confusao, None))
            self.push(itens)
            return
        if nome_movimento == "hyper beam":
            att.recarregar = True
        efeito_status = self.efeito_status(m)
        efeito_confusao = self.efeito_confusao(m)
        if nome_movimento == "leech seed":
            tipos_alvo = {dfn.Tipo1, dfn.Tipo2}
            if "Grass" in tipos_alvo:
                self.fx.append(dict(kind="ring", lado=lado, alvo=alvo_l, t=0, dur=30, cor=cor, hit=None))
                self.push([("Não surtiram efeito!", None)])
            elif dfn.semeado_por is not None:
                self.fx.append(dict(kind="ring", lado=lado, alvo=alvo_l, t=0, dur=30, cor=cor, hit=None))
                self.push([("A semente já está plantada!", None)])
            else:
                dfn.semeado_por = att
                self.fx.append(dict(kind="ring", lado=lado, alvo=alvo_l, t=0, dur=30, cor=cor, hit=None))
                self.push([(f"Semente de {att.nome} foi plantada em {dfn.nome}!", None)])
            return
        if nome_movimento in {"recover", "soft-boiled"}:
            self.fx.append(dict(kind="ring", lado=lado, alvo=lado, t=0, dur=30, cor=cor, hit=None))
            if att.HP >= att.HPtotal:
                self.push([("Mas não surtiu efeito!", None)])
            else:
                recuperado = min(att.HPtotal - att.HP, max(1, att.HPtotal // 2))
                att.HP += recuperado
                setattr(self, "dp" if lado == "p" else "de", float(att.HP))
                self.push([(f"{att.nome} recuperou {recuperado} PS!", None)])
            return
        if nome_movimento == "dream eater":
            if dfn.status != "sleep":
                self.push([("Mas não surtiu efeito!", None)])
                return
        if m.nome.casefold() == "rest" and m.poder is None:
            self.fx.append(dict(kind="ring", lado=lado, alvo=lado, t=0, dur=30, cor=cor, hit=None))
            if att.HP >= att.HPtotal:
                self.push([("Mas não surtiu efeito!", None)])
            else:
                self.limpar_status(att)
                att.HP = att.HPtotal
                att.status = "sleep"
                att.status_turnos = 2
                setattr(self, "dp" if lado == "p" else "de", float(att.HP))
                self.push([(f"{att.nome} dormiu e recuperou todos os PS!", None)])
            return
        if m.poder is None and m.nome not in LEVEL_DMG and m.nome not in OHKO and m.nome != "Super Fang":
            if efeito_status or efeito_confusao or efeitos_estagio:
                self.fx.append(dict(kind="ring", lado=alvo_l, alvo=alvo_l, t=0, dur=30, cor=cor, hit=None))
                mensagens = []
                if efeito_status:
                    mensagem = self.tentar_aplicar_status(dfn, m, efeito_status)
                    if mensagem:
                        mensagens.append(mensagem)
                if efeito_confusao and efeito_confusao[0] == "opponent":
                    mensagem = self.tentar_aplicar_confusao(
                        dfn, efeito_confusao[1]
                    )
                    if mensagem:
                        mensagens.append(mensagem)
                mensagens.extend(self.aplicar_efeitos_estagio(att, dfn, efeitos_estagio))
                self.push([(mensagem, None) for mensagem in mensagens]
                          or [("Mas não surtiu efeito!", None)])
            else:
                self.fx.append(dict(kind="ring", lado=lado, alvo=lado, t=0, dur=30, cor=cor, hit=None))
                self.push([("Mas não surtiu efeito! (efeito ainda não implementado)", None)])
            return
        extras = []
        if terremoto_contra_dig:
            dmg = dfn.HP
            extras.append(f"Earthquake atingiu {dfn.nome} enquanto cavava!")
        elif m.nome in LEVEL_DMG:
            dmg = LEVEL_DMG[m.nome]
        elif m.nome in OHKO:
            dmg = dfn.HP
            extras.append("Foi um golpe fatal!")
        elif m.nome == "Super Fang":
            dmg = max(1, dfn.HP // 2)
        else:
            estatistica_ataque, estatistica_defesa = (
                ("attack", "defense") if m.categoria == "Physical"
                else ("special_attack", "special_defense")
            )
            mod, msg = self.tipo_mod(m, att, dfn)
            quantidade_ataques = self.quantidade_ataques(m)
            dano_total = 0
            critico = False
            ataques_acertados = 0
            for _ in range(quantidade_ataques):
                crit = random.random() < self.chance_critico(att, m)
                atk = self.valor_estatistica_critica(
                    att, estatistica_ataque, crit, True
                )
                df = self.valor_estatistica_critica(
                    dfn, estatistica_defesa, crit, False
                )
                if m.categoria == "Physical" and att.status == "burn":
                    atk = max(1, atk // 2)
                base = int(34 * (m.poder or 50) * atk / df / 50) + 2
                dano = int(base * mod * random.uniform(.85, 1.0) * (1.5 if crit else 1))
                if mod > 0:
                    dano = max(1, dano)
                dano_total += dano
                ataques_acertados += 1
                critico = critico or (crit and dano > 0)
                if dano_total >= dfn.HP:
                    break
            dmg = dano_total
            if ataques_acertados > 1:
                extras.append(f"Atingiu {ataques_acertados} vezes!")
            if critico:
                extras.append("Foi um golpe crítico!")
            if msg:
                extras.append(msg)
        dmg = min(dmg, dfn.HP)
        recuperacao_por_dano = (
            "recovers half the hp inflicted" in m.efeito.casefold()
        )
        if recuperacao_por_dano and dmg > 0:
            recuperado = max(1, dmg // 2)
            antes = att.HP
            att.HP = min(att.HPtotal, att.HP + recuperado)
            recuperado = att.HP - antes
            setattr(self, "dp" if lado == "p" else "de", float(att.HP))
            if recuperado > 0:
                extras.append(f"{att.nome} recuperou {recuperado} PS!")
        if efeito_status and dfn.HP > dmg:
            mensagem_status = self.tentar_aplicar_status(dfn, m, efeito_status)
            if mensagem_status:
                extras.append(mensagem_status)
        if efeito_confusao and dfn.HP > dmg:
            mensagem_confusao = self.tentar_aplicar_confusao(
                dfn, efeito_confusao[1]
            )
            if mensagem_confusao:
                extras.append(mensagem_confusao)
        extras.extend(self.aplicar_efeitos_estagio(att, dfn, efeitos_estagio))
        if movimento_com_confusao:
            mensagem_confusao = self.finalizar_movimento_travado(att, m)
            if mensagem_confusao:
                extras.append(mensagem_confusao)
        if preparando_skull_bash or preparando_esquiva:
            self.finalizar_movimento_travado(att, m)

        def acertou():
            dfn.HP = max(0, dfn.HP - dmg)
            if nome_movimento in SELF_KO:
                att.HP = 0
            if dmg > 0:
                self.shake[alvo_l] = 26

        kind = "lunge" if m.categoria == "Physical" else "orb"
        self.fx.append(dict(kind=kind, lado=lado, alvo=alvo_l, t=0, dur=22 if kind == "lunge" else 30,
                            cor=cor, hit=acertou))
        itens = [(t, None) for t in extras]
        if dmg >= dfn.HP:
            itens += [(f"{dfn.nome} desmaiou!", lambda: self.desmaiar(alvo_l)),
                      (None, lambda: self.apos_desmaio(alvo_l))]
        if nome_movimento in SELF_KO:
            def apos_explosion():
                if getattr(self, "over", None) is not None:
                    return
                self.apos_desmaio(lado)

            itens += [(f"{att.nome} desmaiou após usar {m.nome}!", lambda: self.desmaiar(lado)),
                      (None, apos_explosion)]
        self.push(itens)

    def escolher_ia(self):
        mon = self.cur["e"]
        if mon.movimento_travado is not None:
            return mon.movimento_travado
        usaveis = [
            m for m in mon.moveset
            if (m.pp is None or m.pp > 0) and (
                m.poder or self.efeito_status(m) or self.efeito_confusao(m)
                or self.efeitos_estagio(m)
                or m.nome.casefold() == "focus energy"
                or (m.nome.casefold() == "rest" and mon.HP < mon.HPtotal)
                or m.nome.casefold() in {"leech seed", "recover", "soft-boiled", "dream eater"}
            )
        ]
        if self.dificuldade == "dificil":
            ataques = [
                (m, self.dano_estimado(m, mon, self.cur["p"]))
                for m in usaveis
                if m.poder or m.nome in LEVEL_DMG or m.nome in OHKO
                or m.nome == "Super Fang"
            ]
            if ataques:
                maior_dano = max(dano for _, dano in ataques)
                melhores = [
                    m for m, dano in ataques if dano == maior_dano
                ]
                return random.choice(melhores)
        return random.choice(usaveis) if usaveis else self.struggle

    def dano_estimado(self, movimento, atacante, defensor):
        """Estima o dano esperado do golpe usando as regras da batalha."""
        nome = movimento.nome
        if nome in LEVEL_DMG:
            dano = LEVEL_DMG[nome]
        elif nome in OHKO:
            dano = defensor.HP
        elif nome == "Super Fang":
            dano = max(1, defensor.HP // 2)
        else:
            estatistica_ataque, estatistica_defesa = (
                ("attack", "defense") if movimento.categoria == "Physical"
                else ("special_attack", "special_defense")
            )
            ataque = self.valor_estatistica(atacante, estatistica_ataque)
            defesa = self.valor_estatistica(defensor, estatistica_defesa)
            if movimento.categoria == "Physical" and atacante.status == "burn":
                ataque = max(1, ataque // 2)
            base = int(
                34 * (movimento.poder or 50) * ataque / defesa / 50
            ) + 2
            modificador, _ = self.tipo_mod(movimento, atacante, defensor)
            dano = base * modificador * 0.925
            dano *= 1 + self.chance_critico(atacante, movimento) * 0.5
            efeito = movimento.efeito.casefold()
            if "hits twice in one turn" in efeito:
                dano *= 2
            elif "hits 2-5 times in one turn" in efeito:
                dano *= 3

        precisao = movimento.precisao
        if precisao is not None:
            precisao *= self.multiplicador_estagio(
                atacante.estagios["accuracy"]
            )
            precisao /= self.multiplicador_estagio(
                defensor.estagios["evasion"]
            )
            dano *= min(100, max(0, precisao)) / 100
        return min(defensor.HP, dano)

    def encerrar_turno(self):
        if self.over:
            return
        itens, desmaiados = [], []
        for lado in ("e", "p"):
            mon = self.cur[lado]
            fonte = mon.semeado_por
            if fonte is None or not mon.vivo():
                continue
            fonte_lado = "p" if self.cur["p"] is fonte else "e" if self.cur["e"] is fonte else None
            dano = max(1, mon.HPtotal // 8)
            mon.HP = max(0, mon.HP - dano)
            self.shake[lado] = 18
            itens.append((f"A semente drenou {dano} PS de {mon.nome}!", None))
            if fonte_lado is not None and fonte.vivo():
                recuperado = min(dano, fonte.HPtotal - fonte.HP)
                fonte.HP = min(fonte.HPtotal, fonte.HP + dano)
                setattr(self, "dp" if fonte_lado == "p" else "de", float(fonte.HP))
                if recuperado > 0:
                    itens.append((f"{fonte.nome} recuperou {recuperado} PS!", None))
            if not mon.vivo():
                mon.semeado_por = None
                self.desmaiar(lado)
                itens.append((f"{mon.nome} desmaiou!", None))
                desmaiados.append(lado)
        for lado in ("e", "p"):
            mon = self.cur[lado]
            if mon.status not in ("poison", "burn") or not mon.vivo():
                continue
            if mon.status == "poison" and mon.toxico:
                mon.veneno_progressivo = min(15, mon.veneno_progressivo + 1)
                dano = max(1, mon.HPtotal * mon.veneno_progressivo // 16)
                causa = "veneno"
            else:
                dano = max(1, mon.HPtotal // 16)
                causa = "veneno" if mon.status == "poison" else "queimadura"
            mon.HP = max(0, mon.HP - dano)
            self.shake[lado] = 18
            itens.append((f"{mon.nome} sofreu dano de {causa}!", None))
            if not mon.vivo():
                self.desmaiar(lado)
                itens.append((f"{mon.nome} desmaiou!", None))
                desmaiados.append(lado)
        itens.extend(
            (None, lambda lado=lado: self.apos_desmaio(lado))
            for lado in desmaiados
        )
        if itens:
            self.push(itens)

    def iniciar_turno(self, acao_jogador):
        p, e = self.cur["p"], self.cur["e"]
        if p.recarregar:
            acao_jogador = ("recharge", None)
        elif p.movimento_travado is not None:
            acao_jogador = ("move", p.movimento_travado)
        acoes = [("e", e, ("move", self.escolher_ia()))]
        if acao_jogador[0] == "switch":
            ordem = [("p", p, acao_jogador)] + acoes
        else:
            acoes.append(("p", p, acao_jogador))

            def chave(a):
                lado, mon, (_, mv) = a
                velocidade = self.valor_estatistica(mon, "speed") * (
                    .25 if mon.status == "paralysis" else 1
                )
                prioridade = 1 if mv is not None and mv.nome in PRIORITY else 0
                return (prioridade, velocidade, random.random())

            ordem = sorted(acoes, key=chave, reverse=True)
        self.queue.clear()
        itens = [(None, (lambda a=a: self.fazer_acao(*a))) for a in ordem]
        itens.append((None, self.encerrar_turno))
        self.push(itens)
        self.state = "msg"
        self.text, self.chars = "", 0.0
        self.avancar()

    # ---------- entrada ----------
    def rects_main(self):
        return [pygame.Rect(570 + (i % 2) * 190, BAR_Y + 18 + (i // 2) * 58, 180, 50) for i in range(4)]

    def rects_moves(self):
        return [pygame.Rect(24 + (i % 2) * 290, BAR_Y + 18 + (i // 2) * 58, 280, 50) for i in range(4)]

    def rects_team(self):
        return [pygame.Rect(60, 70 + i * 82, 840, 74) for i in range(len(self.pt))]

    def rect_sumario_voltar(self):
        return pygame.Rect(18, H - 58, 58, 58)

    def trocar_sumario(self, passo):
        self.sel = (self.sel + passo) % len(self.pt)

    def rects_atuais(self):
        return {"main": self.rects_main, "moves": self.rects_moves, "team": self.rects_team}.get(self.state, lambda: [])()

    def evento(self, ev):
        if ev.type == pygame.KEYDOWN:
            k = ev.key
            if self.tela_sumario_aberta:
                if k in (pygame.K_UP, pygame.K_DOWN):
                    self.trocar_sumario(-1 if k == pygame.K_UP else 1)
                elif k in (pygame.K_ESCAPE, pygame.K_x, pygame.K_BACKSPACE,
                          pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                    self.tela_sumario_aberta = False
                    self.state = "team"
                return
            if self.state == "team" and self.team_message is not None:
                return
            if k == pygame.K_r and self.state == "over":
                self.reiniciar = True
                return
            if self.state in ("main", "moves"):
                n = 4 if self.state == "main" else len(self.cur["p"].moveset)
                if k == pygame.K_LEFT or k == pygame.K_RIGHT:
                    novo = self.sel ^ 1
                    self.sel = novo if novo < n else self.sel
                elif k == pygame.K_UP or k == pygame.K_DOWN:
                    novo = self.sel ^ 2
                    self.sel = novo if novo < n else self.sel
            if k in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                self.confirmar()
            elif k in (pygame.K_ESCAPE, pygame.K_x):
                self.voltar()
        elif ev.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            if self.tela_sumario_aberta:
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    if self.rect_sumario_voltar().collidepoint(ev.pos):
                        self.tela_sumario_aberta = False
                        self.state = "team"
                    elif SETA_CIMA.collidepoint(ev.pos):
                        self.trocar_sumario(-1)
                    elif SETA_BAIXO.collidepoint(ev.pos):
                        self.trocar_sumario(1)
                return
            if self.state == "team" and self.team_message is not None:
                return
            self.hovered_team = None
            self.hovered_menu = None
            if self.state == "team":
                for i, card in enumerate(self.rects_team()):
                    if card.collidepoint(ev.pos):
                        self.hovered_team = i
                        break
                if not self.forced and self.menu_equipe_aberto:
                    for i, rect in enumerate(self.rects_menu_equipe()):
                        if rect.inflate(8, 6).collidepoint(ev.pos):
                            self.hovered_menu = i
                            break
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    if not self.forced and self.menu_equipe_aberto:
                        for i, rect in enumerate(self.rects_menu_equipe()):
                            if rect.inflate(8, 6).collidepoint(ev.pos):
                                if i == 0:
                                    self.tela_sumario_aberta = True
                                elif i == 1:
                                    self.confirmar()
                                elif i == 2:
                                    self.aviso_equipe(
                                        "Não há itens equipados no Pokémon."
                                    )
                                elif i == 3:
                                    self.menu_equipe_aberto = False
                                    self.hovered_menu = None
                                return
                    for i, card in enumerate(self.rects_team()):
                        if card.collidepoint(ev.pos):
                            self.sel = i
                            if self.forced:
                                self.confirmar()
                            else:
                                self.menu_equipe_aberto = True
                                self.hovered_menu = None
                            return
                    return
                return
            for i, r in enumerate(self.rects_atuais()):
                if self.state == "moves" and i >= len(self.cur["p"].moveset):
                    break
                if r.collidepoint(ev.pos):
                    self.sel = i
                    if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                        self.confirmar()
                    break
            else:
                if ev.type == pygame.MOUSEBUTTONDOWN and self.state == "msg":
                    self.confirmar()

    def voltar(self):
        if self.state == "moves":
            self.state, self.sel = "main", 1 - 1
        elif self.state == "team" and not self.forced:
            self.state, self.sel = "main", 2
            self.hovered_team = None
            self.hovered_menu = None
            self.menu_equipe_aberto = False
            self.team_message = None
            self.team_message_until = None

    def confirmar(self):
        p = self.cur["p"]
        if self.state == "msg":
            if self.chars < len(self.text):
                self.chars = len(self.text)
            elif not self.ocupado():
                self.avancar()
        elif self.state == "main":
            if self.sel == 0:
                if all(m.pp is not None and m.pp <= 0 for m in p.moveset):
                    self.iniciar_turno(("move", self.struggle))
                else:
                    self.state, self.sel = "moves", 0
            elif self.sel == 1:
                self.mensagem_simples("Sua mochila está vazia!")
            elif self.sel == 2:
                self.state = "team"
                self.forced = False
                self.sel = self.pt.index(p)
                self.hovered_team = None
                self.hovered_menu = None
                self.menu_equipe_aberto = False
                self.team_message = None
                self.team_message_until = None
            else:
                self.mensagem_simples("Não dá para fugir de uma batalha de treinador!")
        elif self.state == "moves":
            if self.sel < len(p.moveset):
                m = p.moveset[self.sel]
                if m.pp is None or m.pp > 0:
                    self.iniciar_turno(("move", m))
        elif self.state == "team":
            novo = self.pt[self.sel]
            if not novo.vivo():
                return
            if novo is p:
                self.aviso_equipe("Já está em campo. Escolha outro Pokémon.")
                return
            self.hovered_team = None
            self.hovered_menu = None
            self.menu_equipe_aberto = False
            self.team_message = None
            self.team_message_until = None
            if self.forced:
                self.forced = False
                self.state = "msg"
                self.push([(f"Vai, {novo.nome}!", lambda: self.enviar("p", novo))])
                self.avancar()
            else:
                e = self.cur["e"]
                movimento_ia = self.escolher_ia()
                self.queue.clear()
                self.push([(None, lambda: self.fazer_acao("p", p, ("switch", novo))),
                           (None, lambda: self.fazer_acao("e", e, ("move", movimento_ia)))])
                self.state = "msg"
                self.avancar()

    def mensagem_simples(self, s):
        self.queue.clear()
        self.push([(s, None)])
        self.avancar()

    def aviso_equipe(self, s):
        self.team_message = s
        self.team_message_until = pygame.time.get_ticks() + 3000

    # ---------- atualização ----------
    def posicao(self, lado):
        x, y = self.CENTRO[lado]
        ox = oy = 0.0
        for f in self.fx:
            if f["kind"] == "lunge" and f["lado"] == lado:
                d = math.sin(math.pi * f["t"] / f["dur"]) * 55
                ox += d * (1 if lado == "p" else -1)
                oy += d * (-.6 if lado == "p" else .6)
        oy += math.sin(self.tick * .12 + (math.pi if lado == "p" else 0)) * 4
        if self.shake[lado] > 0:
            ox += math.sin(self.shake[lado] * 1.6) * 9
        return x + ox, y + oy

    def atualizar(self):
        self.tick += 1
        if (
            self.team_message is not None
            and self.team_message_until is not None
            and pygame.time.get_ticks() >= self.team_message_until
        ):
            self.team_message = None
            self.team_message_until = None
        if self.state == "transicao_vitoria":
            self.transicao_vitoria = min(255, self.transicao_vitoria + 15)
            if self.transicao_vitoria == 255:
                self.state = "over"
        elif self.state == "over" and self.over == "win" and self.transicao_vitoria is not None:
            self.transicao_vitoria = max(0, self.transicao_vitoria - 15)
            if self.transicao_vitoria == 0:
                self.transicao_vitoria = None
        for k in "pe":
            self.scale[k] += (self.scale_t[k] - self.scale[k]) * .12
            self.faint[k] += (self.faint_t[k] - self.faint[k]) * .10
            self.tr[k] += (self.tr_t[k] - self.tr[k]) * .07
            if self.shake[k] > 0:
                self.shake[k] -= 1
        for f in self.fx[:]:
            f["t"] += 1
            meio = f["dur"] * (.5 if f["kind"] == "lunge" else 1)
            if f.get("hit") and f["t"] >= meio:
                f["hit"]()
                f["hit"] = None
            if f["t"] >= f["dur"]:
                self.fx.remove(f)
        for attr, mon in (("dp", self.cur["p"]), ("de", self.cur["e"])):
            v = getattr(self, attr)
            passo = max(.5, mon.HPtotal * .012)
            if abs(v - mon.HP) <= passo:
                v = float(mon.HP)
            else:
                v += passo if mon.HP > v else -passo
            setattr(self, attr, v)
        if self.state == "msg":
            if self.chars < len(self.text):
                self.chars += 1.4
            elif not self.ocupado():
                self.hold += 1
                if self.hold > 55:
                    self.avancar()

    # ---------- desenho ----------
    def desenhar_mon(self, lado):
        mon, sc = self.cur[lado], self.scale[lado]
        if sc < .03 or mon.oculto:
            return
        if self.shake[lado] > 0 and (self.shake[lado] // 3) % 2:
            return  # piscar ao levar dano
        base = sprite(mon, lado == "p", self.TAM[lado])
        img = base
        if sc < .99:
            img = pygame.transform.smoothscale(base, (max(1, int(base.get_width() * sc)), max(1, int(base.get_height() * sc))))
        x, y = self.posicao(lado)
        deslocamento_y = y - self.CENTRO[lado][1]
        y = self.PLATAFORMA_Y[lado] + deslocamento_y + self.DESLOCAMENTO_Y_POKEMON[lado]
        y += self.faint[lado] * 55
        if self.faint[lado] > .01:
            img = img.copy()
            img.set_alpha(int(255 * (1 - self.faint[lado])))
        limites_visiveis = img.get_bounding_rect()
        if limites_visiveis.width and limites_visiveis.height:
            rect = img.get_rect()
            rect.topleft = (
                px(x) - limites_visiveis.centerx,
                px(y) - limites_visiveis.bottom,
            )
            self.tela.blit(img, rect)

    def desenhar_fx(self):
        for f in self.fx:
            p = f["t"] / f["dur"]
            if f["kind"] == "orb":
                a, b = self.CENTRO[f["lado"]], self.CENTRO[f["alvo"]]
                x, y = lerp(a[0], b[0], p), lerp(a[1], b[1], p) - math.sin(math.pi * p) * 40
                for r, al in ((26, 70), (18, 130), (10, 255)):
                    g = camada(r * 2, r * 2)
                    circulo(g, (*f["cor"], al), (r, r), r)
                    colar(self.tela, g, "center", (x, y))
            elif f["kind"] == "ring":
                x, y = self.CENTRO[f["lado"]]
                r = int(30 + p * 110)
                g = camada(r * 2 + 8, r * 2 + 8)
                circulo(g, (*f["cor"], int(220 * (1 - p))), (r + 4, r + 4), r, 5)
                colar(self.tela, g, "center", (x, y))
            elif f["kind"] == "lunge" and f["t"] > f["dur"] * .5:
                x, y = self.CENTRO[f["alvo"]]
                q = (f["t"] - f["dur"] * .5) / (f["dur"] * .5)
                g = camada(160, 160)
                circulo(g, (255, 255, 255, int(200 * (1 - q))), (80, 80), int(20 + q * 55), 4)
                colar(self.tela, g, "center", (x, y))

    def hud(self, lado):
        if self.scale[lado] < .3:
            return
        ps, equipe = (self.dp, self.pt) if lado == "p" else (self.de, self.et)
        card_batalha(self.tela, lado, self.cur[lado], ps, equipe)

    def caixa_texto(self, s, rect, rodape=None, centralizar=False, paleta=None):
        fundo = paleta.get("painel", (248, 248, 252)) if paleta else (248, 248, 252)
        borda = paleta.get("borda", (48, 72, 128)) if paleta else (48, 72, 128)
        cor_texto = paleta.get("texto", (30, 30, 50)) if paleta else (30, 30, 50)
        painel(self.tela, rect, fundo, borda)
        linhas = quebrar(s, 24, rect.w - 50, True)[:3]
        for i, linha in enumerate(linhas):
            if centralizar:
                pos = (
                    rect.centerx,
                    rect.centery - (len(linhas) - 1) * 17 + i * 34,
                )
            else:
                pos = (rect.x + 24, rect.y + 18 + i * 34)
            texto(
                self.tela, linha, 24, cor_texto, pos,
                True, False, centralizar,
            )
        if rodape:
            texto(self.tela, rodape, 15, (90, 90, 120), (rect.x + 24, rect.bottom - 30), False, False)

    def botao(self, rect, rotulo, ativo, cor=None, desabilitado=False):
        retangulo(self.tela, (48, 72, 128), rect, border_radius=10)
        retangulo(self.tela, (255, 245, 200) if ativo else (240, 240, 248), rect.inflate(-6, -6), border_radius=8)
        if cor:
            retangulo(self.tela, cor, (rect.x + 3, rect.y + 3, 10, rect.h - 6), border_top_left_radius=8, border_bottom_left_radius=8)
        if ativo:
            seta(self.tela, rect.x + 18, rect.centery)
        texto(self.tela, rotulo, 20, (150, 150, 160) if desabilitado else (30, 30, 60), (rect.x + 40, rect.centery - 12), True, False)

    def rects_menu_equipe(self):
        x, y, largura, altura = W - 190, H - 180, 164, 35
        return [
            pygame.Rect(x, y + i * 42, largura, altura)
            for i in range(4)
        ]

    def desenhar_menu_equipe(self):
        opcoes = ("Sumário", "Substituir", "Item", "Fechar")
        tema = self.tema_menu
        for i, (rotulo, cor, rect) in enumerate(
            zip(opcoes, (tema["destaque"],) * 4, self.rects_menu_equipe())
        ):
            sobre = self.hovered_menu == i
            area = rect.inflate(8, 6) if sobre else rect
            retangulo(self.tela, tema["borda"], area, border_radius=6)
            retangulo(
                self.tela, tema["acento"] if sobre else cor,
                area.inflate(-4, -4), border_radius=4,
            )
            texto(
                self.tela, rotulo, 17,
                tema["painel"] if sobre else tema["texto"],
                area.center, True, False, True,
            )

    def botao_acao(self, rect, rotulo, descricao, ativo, cor, indice):
        t = self.tela
        area = rect.inflate(8, 6) if ativo else rect
        esquerda, cima = indice % 2 == 0, indice < 2
        recuo = 15

        def forma(area):
            x, y, direita, baixo = area.x, area.y, area.right, area.bottom
            canto = 6
            if esquerda and cima:
                pontos = [
                    (x, y + canto), (x + canto, y), (direita - canto, y),
                    (direita, y + canto), (direita, baixo - recuo),
                    (direita - recuo, baixo), (x + canto, baixo),
                    (x, baixo - canto),
                ]
            elif esquerda:
                pontos = [
                    (x, y + canto), (x + canto, y), (direita - recuo, y),
                    (direita, y + recuo), (direita, baixo - canto),
                    (direita - canto, baixo), (x + canto, baixo),
                    (x, baixo - canto),
                ]
            elif cima:
                pontos = [
                    (x + canto, y), (direita - canto, y), (direita, y + canto),
                    (direita, baixo - canto), (direita - canto, baixo),
                    (x + recuo, baixo), (x, baixo - recuo), (x, y + canto),
                ]
            else:
                pontos = [
                    (x + recuo, y), (direita - canto, y), (direita, y + canto),
                    (direita, baixo - canto), (direita - canto, baixo),
                    (x + canto, baixo), (x, baixo - canto), (x, y + recuo),
                ]
            return pontos

        borda = (255, 225, 133) if ativo else tuple(max(0, canal - 95) for canal in cor)
        fundo = cor if ativo else tuple(round(canal * .86) for canal in cor)
        poligono(t, (15, 24, 48), [(x, y + 4) for x, y in forma(area)])
        poligono(t, borda, forma(area))
        poligono(t, fundo, forma(area.inflate(-3, -3)))
        centro = (area.right - 27, area.centery)
        cor_borda_icone = tuple(max(0, canal - 100) for canal in cor)
        cor_icone = tuple(min(255, canal + 22) for canal in fundo)
        circulo(t, cor_borda_icone, centro, 15)
        circulo(t, cor_icone, centro, 12)
        desenhar_icone_acao(t, rotulo, centro, ativo)

        largura_texto = area.w - 60
        rotulo = limitar_texto(rotulo.upper(), 16, largura_texto, True)
        descricao = limitar_texto(descricao, 10, largura_texto)
        texto(t, rotulo, 16, (255, 255, 255), (area.x + 16, area.y + 6), True, True)
        texto(t, descricao, 10, (235, 239, 248), (area.x + 16, area.y + 29), False, True)
        if ativo:
            poligono(t, (178, 135, 57), [
                (area.right - 15, area.centery - 5),
                (area.right - 9, area.centery),
                (area.right - 15, area.centery + 5),
            ])

    def desenhar_vitoria(self):
        t = self.tela
        t.fill((18, 29, 61))
        retangulo(t, (27, 41, 79), (18, 18, W - 36, H - 36), border_radius=24)
        for raio, cor in ((210, (36, 53, 96)), (166, (33, 49, 90)), (122, (30, 45, 84))):
            circulo(t, cor, (W // 2, 334), raio, 1)

        retangulo(t, (191, 157, 83), (304, 16, 352, 48), border_radius=16)
        retangulo(t, (35, 52, 94), (308, 20, 344, 40), border_radius=13)
        circulo(t, (232, 199, 119), (326, 40), 3)
        circulo(t, (232, 199, 119), (634, 40), 3)
        texto(t, "VITÓRIA!", 36, (255, 224, 142), (W // 2, 40), True, True, True)
        texto(t, f"{self.nome_jogador} derrotou {self.nome_rival}!",
              19, (240, 244, 255), (W // 2, 78), True, False, True)
        retangulo(t, (191, 157, 83), (260, 96, 130, 2), border_radius=1)
        retangulo(t, (191, 157, 83), (570, 96, 130, 2), border_radius=1)
        circulo(t, (232, 199, 119), (W // 2, 97), 3)

        largura, altura = 236, 100
        xs = (42, 362, 682)
        ys = (112, 430)
        equipe = self.pt[:6]
        for i in range(6):
            x, y = xs[i % 3], ys[i // 3]
            rect = pygame.Rect(x, y, largura, altura)
            mon = equipe[i] if i < len(equipe) else None
            painel(t, rect, (249, 248, 241) if mon else (221, 224, 231),
                   (191, 157, 83), 13)
            if mon:
                cor_tipo = TYPE_COLORS.get(mon.Tipo1, (120, 130, 150))
                retangulo(t, cor_tipo, (x + 8, y + 13, 4, altura - 26), border_radius=2)

            centro_numero = (x + 24, y + 23)
            circulo(t, (191, 157, 83), centro_numero, 15)
            circulo(t, (38, 56, 98), centro_numero, 12)
            texto(t, str(i + 1), 15, (255, 232, 164), centro_numero, True, False, True)
            if mon:
                situacao = "OK" if mon.HP > 0 else "K.O."
                cor_situacao = (73, 151, 92) if mon.HP > 0 else (135, 135, 145)
                texto(t, situacao, 10, cor_situacao, (x + largura - 28, y + 20),
                      True, False, True)
                colar(t, sprite(mon, False, 55), "center", (x + largura // 2, y + 38))
                texto(t, mon.nome, 15, (30, 42, 70), (x + largura // 2, y + 85),
                      True, False, True)
            else:
                texto(t, "VAGA LIVRE", 13, (100, 105, 120), rect.center, True, False, True)

        circulo(t, (191, 157, 83), (W // 2, 334), 74)
        circulo(t, (35, 52, 94), (W // 2, 334), 68)
        elipse(t, (44, 63, 109), (W // 2 - 48, 270, 96, 128))
        for angulo in range(0, 360, 45):
            rad = math.radians(angulo)
            ponto = (
                round(W // 2 + math.cos(rad) * 80),
                round(334 + math.sin(rad) * 80),
            )
            circulo(t, (232, 199, 119), ponto, 2)
        retangulo(t, (232, 199, 119), (426, 235, 40, 1))
        retangulo(t, (232, 199, 119), (494, 235, 40, 1))
        poligono(t, (232, 199, 119), [(480, 229), (486, 235), (480, 241), (474, 235)])
        desenhar_treinador(t, W // 2, 414, .76, False, self.id_jogador)
        retangulo(t, (191, 157, 83), (322, 574, 316, 38), border_radius=13)
        retangulo(t, (35, 52, 94), (325, 577, 310, 32), border_radius=11)
        texto(t, "R  |  ESCOLHER TIMES NOVAMENTE", 13, (240, 228, 198),
              (W // 2, 593), True, False, True)

    def desenhar(self):
        t = self.tela
        if self.tela_sumario_aberta:
            tema = self.tema_menu
            t.fill(tema["fundo"])
            painel(
                t, pygame.Rect(18, 12, W - 36, H - 24),
                tema["painel"], tema["borda"], 20,
            )
            retangulo(
                t, tema["destaque"],
                (32, 18, W - 64, 44), border_radius=11,
            )
            retangulo(
                t, tema["acento"],
                (32, 27, 4, 26), border_radius=2,
            )
            texto(
                t, "SUMÁRIO", 20, tema["texto"],
                (48, 20), True, False,
            )
            seta_voltar = self.rect_sumario_voltar()
            retangulo(
                t, tema["borda"], seta_voltar.inflate(12, 12),
                border_radius=8,
            )
            retangulo(
                t, tema["destaque"], seta_voltar.inflate(4, 4),
                border_radius=6,
            )
            poligono(t, tema["acento"], [
                (seta_voltar.x + 38, seta_voltar.y + 12),
                (seta_voltar.x + 38, seta_voltar.y + 46),
                (seta_voltar.x + 12, seta_voltar.y + 29),
            ])
            desenhar_sumario(sys.modules[__name__], t, self.pt[self.sel], tema)
            return
        if self.state == "over" and self.over == "win":
            self.desenhar_vitoria()
            if self.transicao_vitoria is not None:
                self._camada_transicao_vitoria.fill(
                    (0, 0, 0, self.transicao_vitoria)
                )
                t.blit(self._camada_transicao_vitoria, (0, 0))
            return
        t.blit(self.fundo, (0, 0))
        if self.tr["e"] < .98:  # treinador rival
            desenhar_treinador(t, int(700 + self.tr["e"] * 260), self.PLATAFORMA_Y["e"], .835, False, self.id_rival)
        self.desenhar_mon("e")
        self.desenhar_mon("p")
        if self.tr["p"] < .98:  # treinador do jogador, de back
            desenhar_treinador(t, int(250 - self.tr["p"] * 420), self.PLATAFORMA_Y["p"] + 100, 1.25, True, self.id_jogador)
        self.desenhar_fx()
        self.hud("e")
        self.hud("p")
        if self.state not in ("main", "moves"):
            barra = pygame.Rect(0, BAR_Y, W, H - BAR_Y)
            retangulo(t, (36, 52, 96), barra)

        if self.state in ("msg", "over"):
            s = self.text[:int(self.chars)]
            self.caixa_texto(s, pygame.Rect(10, BAR_Y + 10, W - 20, H - BAR_Y - 20),
                             "Pressione R para escolher os times de novo" if self.state == "over" else None)
            if self.state == "msg" and self.chars >= len(self.text) and (self.tick // 20) % 2 == 0:
                poligono(t, (200, 60, 60), [(W - 50, H - 50), (W - 30, H - 50), (W - 40, H - 38)])
        elif self.state == "main":
            acoes = [
                ("Lutar", "Escolher golpe", (225, 80, 60)),
                ("Mochila", "Inventário vazio", (230, 170, 50)),
                ("Pokémon", "Trocar Pokémon", (80, 180, 90)),
                ("Fugir", "Fuga não permitida", (90, 140, 230)),
            ]
            rects = self.rects_main()
            for i, (rotulo, descricao, cor) in enumerate(acoes):
                self.botao_acao(rects[i], rotulo, descricao, i == self.sel, cor, i)
        elif self.state == "moves":
            p = self.cur["p"]
            for i, r in enumerate(self.rects_moves()):
                if i < len(p.moveset):
                    m = p.moveset[i]
                    sem_pp = m.pp is not None and m.pp <= 0
                    self.botao(r, m.nome, i == self.sel, TYPE_COLORS.get(m.tipo), sem_pp)
                else:
                    retangulo(t, (60, 80, 130), r, border_radius=10)
            m = p.moveset[min(self.sel, len(p.moveset) - 1)]
            info = pygame.Rect(612, BAR_Y + 10, 338, H - BAR_Y - 20)
            painel(t, info)
            pp = "∞" if m.pp is None else f"{m.pp}/{m.pp_max}"
            texto(t, f"PP {pp}", 22, (30, 30, 60), (info.x + 20, info.y + 12), True, False)
            colar(t, sprite_tipo(m.tipo, 90, 22), "topleft",
                  (info.x + 150, info.y + 14))
            texto(t, CAT_PT.get(m.categoria, m.categoria), 14, (60, 60, 90), (info.x + 250, info.y + 16), True, False)
            texto(t, f"Poder: {m.poder if m.poder else '—'}   Precisão: {m.precisao if m.precisao else '—'}", 15,
                  (60, 60, 90), (info.x + 20, info.y + 48), False, False)
            for i, linha in enumerate(quebrar(m.efeito or "", 13, info.w - 36)[:3]):
                texto(t, linha, 13, (90, 90, 120), (info.x + 20, info.y + 72 + i * 17), False, False)
        elif self.state == "team":
            tema = self.tema_menu
            t.fill(tema["fundo"])
            painel(t, pygame.Rect(18, 12, W - 36, H - 24),
                   tema["painel"], tema["borda"], 20)
            retangulo(t, tema["destaque"], (32, 18, W - 64, 44), border_radius=11)
            retangulo(t, tema["acento"], (32, 27, 4, 26), border_radius=2)
            titulo = "ESCOLHA QUEM VAI ENTRAR" if self.forced else "TROCAR POKÉMON"
            texto(t, titulo, 20, tema["texto"], (48, 20), True, False)
            instrucao = (
                f"{self.cur['p'].nome} não pode continuar."
                if self.forced else
                f"{self.cur['p'].nome} está em campo. Escolha um substituto."
            )
            texto(t, instrucao, 13, tema["borda"], (48, 43), False, False)
            disponiveis = sum(mon.vivo() for mon in self.pt)
            texto(t, f"{disponiveis}/{len(self.pt)} disponíveis", 14,
                  tema["texto"], (W - 110, 40), True, False, True)

            for i, (m, r) in enumerate(zip(self.pt, self.rects_team())):
                desenhar_card(t, r, m, "equipe", ativo=i == self.sel,
                                  em_campo=m is self.cur["p"],
                                  hovered=i == self.hovered_team, paleta=tema)
                if i == self.sel:
                    seta(t, r.x - 2, r.centery, tema["acento"])

            selecionado = self.pt[self.sel]
            if not selecionado.vivo():
                status, cor_status = "Nocauteado: não pode entrar em campo.", tema["acento"]
            elif selecionado is self.cur["p"]:
                status, cor_status = "Já está em campo. Escolha outro Pokémon.", tema["borda"]
            else:
                status, cor_status = "Pronto para entrar em campo.", tema["acento"]
            if self.team_message is None:
                painel(t, pygame.Rect(32, 568, W - 64, 54),
                       tema["painel"], tema["borda"], 12)
                texto(t, f"Selecionado: {selecionado.nome}", 15,
                      tema["texto"], (48, 573), True, False)
                texto(t, status, 13, cor_status, (48, 597), False, False)
                if not self.menu_equipe_aberto:
                    controles = "Setas: navegar  |  Enter: confirmar"
                    if not self.forced:
                        controles += "  |  Esc: voltar"
                    texto(t, controles, 13, (205, 216, 238), (690, 594),
                          False, False, True)
            if not self.forced and self.menu_equipe_aberto:
                self.desenhar_menu_equipe()
            if self.team_message is not None:
                self.caixa_texto(
                    self.team_message, pygame.Rect(32, 568, W - 64, 54),
                    centralizar=True, paleta=tema,
                )
        if self.state == "transicao_vitoria":
            self._camada_transicao_vitoria.fill(
                (0, 0, 0, self.transicao_vitoria)
            )
            t.blit(self._camada_transicao_vitoria, (0, 0))


def criar_mon(nome, movs, dex):
    d = dex[nome.lower()]
    ms = [copy.copy(movs[m.lower()]) for m in MOVESETS.get(nome, []) if m.lower() in movs]
    if not ms:
        pool = pool_movimentos(d["t1"])
        ms = [copy.copy(m) for m in random.sample(pool, min(4, len(pool)))]
    return Mon(nome, d["base"], d["t1"], d["t2"], d["dex"], ms)


# --------------------------------------------------------------------------
# Escolha de times
# --------------------------------------------------------------------------
async def menu_time(tela, clock, titulo, ids, mons, extras=(), voltar=False, config=None):
    """Lista os treinadores (sprite de front + time) e devolve o índice escolhido.
    extras = lista de (rótulo, descrição) para opções adicionais no fim.
    Se voltar=True, Esc ou Backspace cancela a escolha e devolve None."""
    config = config or CONFIG_INICIO_PADRAO
    n = len(ids) + len(extras)
    passo = min(100, 530 // n)  # aperta as linhas quando há muitas opções
    rects = [pygame.Rect(30, 100 + i * passo, 530, passo - 6) for i in range(n)]
    sel = 0
    while True:
        for ev in eventos():
            escolheu = False
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_UP:
                    sel = (sel - 1) % n
                elif ev.key == pygame.K_DOWN:
                    sel = (sel + 1) % n
                elif voltar and ev.key in (pygame.K_BACKSPACE, pygame.K_ESCAPE):
                    return None
                elif ev.key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                    escolheu = True
            elif ev.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
                for i, r in enumerate(rects):
                    if r.collidepoint(ev.pos):
                        sel = i
                        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                            escolheu = True
                        break
            if escolheu:
                return sel

        tema = dict(desenhar_fundo_inicio(tela, config))
        tema["texto_secundario"] = (
            tema["suave"] if sum(tema["texto"]) > 3 * 127 else tema["borda"]
        )
        texto(tela, limitar_texto(titulo, 28, W - 120, True), 28,
              tema["acento"], (60, 24), True)
        instrucao = "Setas + Enter (ou mouse)"
        if voltar:
            instrucao += " | Esc/Backspace = voltar"
        texto(tela, limitar_texto(instrucao, 16, W - 120), 16,
              (235, 240, 248), (60, 68), False, False)
        for i, r in enumerate(rects):
            ativo = i == sel
            retangulo(tela, tema["borda"], r, border_radius=12)
            retangulo(tela, tema["destaque"] if ativo else tema["painel"],
                      r.inflate(-6, -6), border_radius=10)
            if i < len(ids):
                tid = ids[i]
                img = imagem_treinador(tid, False, min(82, r.h - 6))  # sprite_<id>_front.png
                if img.get_width() > px(76):
                    img = pygame.transform.smoothscale(img, (px(76), max(1, int(img.get_height() * px(76) / img.get_width()))))
                colar(tela, img, "center", (r.x + 52, r.centery))
                x0 = r.x + 98
                x_txt = x0
                rotulo = f"Time {TREINADORES[tid]['nome']}"
                sub_txt = ", ".join(m.nome for m in mons[tid])
            else:
                texto(tela, "?", 44, (60, 60, 90), (r.x + 52, r.centery), True, False, True)
                x_txt = r.x + 98
                rotulo, sub_txt = extras[i - len(ids)]
            largura_txt = r.right - x_txt - 14
            rotulo = limitar_texto(rotulo, 19, largura_txt, True)
            sub_txt = limitar_texto(sub_txt, 13, largura_txt)
            texto(tela, rotulo, 19, tema["texto"], (x_txt, r.centery - 20), True, False)
            texto(tela, sub_txt, 13, tema["texto_secundario"],
                  (x_txt, r.centery + 2), False, False)
            if ativo:
                seta(tela, r.x - 2, r.centery, tema["acento"])
        if sel < len(ids):  # cards do time destacado
            for j, m in enumerate(mons[ids[sel]][:6]):
                desenhar_card(
                    tela, (584, 100 + j * 87, 350, 84), m, "selecao",
                    paleta=tema,
                )
        apresentar(tela)
        clock.tick(60)
        await asyncio.sleep(0)


async def escolher_times(tela, clock, config=None):
    """Escolha do treinador do jogador e do rival (escolhido ou aleatório).
    Devolve os ids ou None para retornar à tela inicial."""
    config = config or CONFIG_INICIO_PADRAO
    movs, dex = carregar_movimentos(), carregar_pokedex()
    while True:
        # recalculado a cada volta porque o treinador customizado pode mudar
        mons = {tid: [criar_mon(n, movs, dex) for n in t["time"]] for tid, t in TREINADORES.items()}
        ids = list(TREINADORES)
        i = await menu_time(tela, clock, "Escolha seu treinador", ids, mons,
                      extras=[
                          ("Aleatório", "Sorteia um dos times disponíveis"),
                          ("Customizar", "Crie ou edite o seu próprio treinador"),
                      ], voltar=True, config=config)
        if i is None:
            return None
        if i < len(ids):
            id_jogador = ids[i]
        elif i == len(ids):
            id_jogador = random.choice(ids)
        elif await tela_customizar(tela, clock):
            id_jogador = "custom"
        else:
            continue
        outros = [t for t in ids if t != id_jogador]
        j = await menu_time(tela, clock, "Escolha o treinador rival", outros, mons,
                      extras=[("Aleatório", "Sorteia um dos outros treinadores")],
                      voltar=True, config=config)
        if j is None:
            continue
        id_rival = random.choice(outros) if j == len(outros) else outros[j]
        return id_jogador, id_rival


def carregar_config_inicio():
    try:
        with open(ARQUIVO_CONFIG_INICIO, encoding="utf-8") as f:
            dados = json.load(f)
    except FileNotFoundError:
        return dict(CONFIG_INICIO_SALVA)
    except (OSError, json.JSONDecodeError, UnicodeError) as erro:
        print(f"Não foi possível carregar as preferências da tela inicial: {erro}")
        return dict(CONFIG_INICIO_PADRAO)
    if not isinstance(dados, dict):
        print("Preferências da tela inicial inválidas; usando os valores padrão.")
        return dict(CONFIG_INICIO_PADRAO)

    fundo = dados.get("fundo")
    tema = dados.get("tema")
    fundo_batalha = dados.get("fundo_batalha")
    dificuldade = dados.get("dificuldade")
    return {
        "fundo": fundo if isinstance(fundo, str) and fundo in FUNDOS_TELA_INICIAL
        else CONFIG_INICIO_PADRAO["fundo"],
        "tema": tema if isinstance(tema, str) and tema in TEMAS_TELA_INICIAL
        else CONFIG_INICIO_PADRAO["tema"],
        "fundo_batalha": fundo_batalha
        if isinstance(fundo_batalha, str) and fundo_batalha in FUNDOS_BATALHA
        else CONFIG_INICIO_PADRAO["fundo_batalha"],
        "dificuldade": dificuldade
        if isinstance(dificuldade, str) and dificuldade in DIFICULDADES
        else CONFIG_INICIO_PADRAO["dificuldade"],
    }


def salvar_config_inicio(config):
    try:
        with open(ARQUIVO_CONFIG_INICIO, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    except OSError as erro:
        print(f"Não foi possível salvar as preferências da tela inicial: {erro}")
        return False
    return True


@lru_cache(maxsize=3)
def carregar_fundo_inicio(identificador):
    arquivo = FUNDOS_TELA_INICIAL[identificador]["arquivo"]
    if arquivo is None:
        return None
    caminho = os.path.join(BASE, "sprites", arquivo)
    try:
        imagem = pygame.image.load(caminho).convert()
    except (OSError, pygame.error) as erro:
        print(f"Não foi possível carregar o fundo {caminho}: {erro}")
        return None
    largura, altura = imagem.get_size()
    escala = max(LARGURA / largura, ALTURA / altura)
    imagem = pygame.transform.smoothscale(
        imagem, (math.ceil(largura * escala), math.ceil(altura * escala))
    )
    fundo = pygame.Surface((LARGURA, ALTURA))
    fundo.blit(imagem, imagem.get_rect(center=(LARGURA // 2, ALTURA // 2)))
    return fundo


def desenhar_fundo_inicio(tela, config):
    global _CAMADA_TELA_INICIAL
    tema = TEMAS_TELA_INICIAL[config["tema"]]
    fundo = carregar_fundo_inicio(config["fundo"])
    if fundo is None:
        tela.fill(tema["fundo"])
    else:
        tela.blit(fundo, (0, 0))
    if _CAMADA_TELA_INICIAL is None:
        _CAMADA_TELA_INICIAL = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        _CAMADA_TELA_INICIAL.fill((12, 20, 34, 105))
    tela.blit(_CAMADA_TELA_INICIAL, (0, 0))
    return tema


async def tela_inicial(tela, clock, config):
    """Menu principal. Devolve jogar, personalizar ou sair."""
    opcoes = [
        ("Batalhar", "jogar"),
        ("Configurações", "personalizar"),
        ("Sair", "sair"),
    ]
    painel_menu = pygame.Rect(564, 174, 334, 390)
    rects = [pygame.Rect(588, 266 + i * 78, 286, 62) for i in range(len(opcoes))]
    selecionado = 0
    ultimo_selecionado = None
    inicio_animacao = 0

    while True:
        for ev in eventos():
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_UP:
                    selecionado = (selecionado - 1) % len(opcoes)
                elif ev.key == pygame.K_DOWN:
                    selecionado = (selecionado + 1) % len(opcoes)
                elif ev.key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                    return opcoes[selecionado][1]
                elif ev.key in (pygame.K_ESCAPE, pygame.K_x):
                    return "sair"
            elif ev.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
                for i, rect in enumerate(rects):
                    if rect.collidepoint(ev.pos):
                        selecionado = i
                        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                            return opcoes[i][1]
                        break

        tema = desenhar_fundo_inicio(tela, config)
        texto(tela, "ARENA DE TREINADORES", 15, (226, 235, 247),
              (92, 178), True, False)
        retangulo(tela, tema["acento"], (92, 207, 48, 4), border_radius=2)
        texto(tela, "BATALHA", 48, (250, 252, 255), (88, 232), True)
        texto(tela, "POKÉMON", 32, tema["acento"], (92, 294), True)
        texto(tela, "Monte seu time.", 17, (235, 240, 248), (92, 357), False)
        texto(tela, "Escolha seu Rival.", 17, (235, 240, 248), (92, 383), False)
        texto(tela, "Entre na arena.", 17, (235, 240, 248), (92, 409), False)
        retangulo(tela, (235, 240, 248), (92, 442, 280, 1))
        texto(tela, "151 Pokémon", 15, (235, 240, 248), (92, 460), True)
        texto(tela, "Batalhas clássicas da primeira geração", 13,
              (206, 216, 231), (92, 485), False)

        painel(tela, painel_menu, tema["painel"], tema["borda"], raio=20)
        texto(tela, "MENU PRINCIPAL", 17, tema["texto"],
              (painel_menu.centerx, 224), True, False, True)

        agora = pygame.time.get_ticks()
        if selecionado != ultimo_selecionado:
            ultimo_selecionado = selecionado
            inicio_animacao = agora
        progresso = min(1.0, (agora - inicio_animacao) / 180)
        suavizacao = 1 - (1 - progresso) ** 3
        for i, (rotulo, _) in enumerate(opcoes):
            ativo = i == selecionado
            rect = rects[i]
            escala = 1 + 0.05 * suavizacao if ativo else 1.0
            visual = pygame.Rect(
                0, 0, round(rect.w * escala), round(rect.h * escala)
            )
            visual.center = rect.center
            retangulo(tela, tema["fundo"], visual.move(0, 3), border_radius=12)
            painel(tela, visual, tema["destaque"] if ativo else tema["painel"],
                   tema["acento"] if ativo else tema["borda"], raio=12)
            if ativo:
                seta(tela, visual.x + round(17 * escala),
                     visual.centery, tema["acento"])
            texto(tela, rotulo, round(18 * escala), tema["texto"],
                  visual.center, True, False, True)

        texto(tela, "↑ / ↓ navegar     ENTER selecionar", 13, tema["texto"],
              (painel_menu.centerx, 526), False, False, True)
        texto(tela, "ESC sair", 12, tema["texto"], (painel_menu.centerx, 548),
              False, False, True)
        apresentar(tela)
        clock.tick(60)
        await asyncio.sleep(0)


async def personalizar_tela_inicial(tela, clock, config):
    """Permite ajustar preferências visuais e a dificuldade das batalhas."""
    novo = dict(config)
    fundos = list(FUNDOS_TELA_INICIAL)
    temas = list(TEMAS_TELA_INICIAL)
    fundos_batalha = list(FUNDOS_BATALHA)
    linhas = [pygame.Rect(160, 164 + i * 70, 640, 58) for i in range(4)]
    setas = [
        (
            pygame.Rect(r.centerx + 47, r.y + (r.h - 32) // 2, 44, 32),
            pygame.Rect(r.centerx + 235, r.y + (r.h - 32) // 2, 44, 32),
        )
        for r in linhas
    ]
    botoes = [pygame.Rect(275 + i * 215, 454, 190, 50) for i in range(2)]
    selecionado = 0
    mensagem = ""

    def alterar(linha, passo):
        opcoes, chave = (
            (fundos, "fundo") if linha == 0 else
            (temas, "tema") if linha == 1 else
            (fundos_batalha, "fundo_batalha") if linha == 2 else
            (list(DIFICULDADES), "dificuldade")
        )
        atual = opcoes.index(novo[chave])
        novo[chave] = opcoes[(atual + passo) % len(opcoes)]

    while True:
        for ev in eventos():
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_x):
                    return config
                elif ev.key == pygame.K_UP:
                    selecionado = (selecionado - 1) % 6
                elif ev.key == pygame.K_DOWN:
                    selecionado = (selecionado + 1) % 6
                elif ev.key == pygame.K_LEFT and selecionado < 4:
                    alterar(selecionado, -1)
                elif ev.key == pygame.K_RIGHT and selecionado < 4:
                    alterar(selecionado, 1)
                elif ev.key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                    if selecionado < 4:
                        alterar(selecionado, 1)
                    elif selecionado == 4:
                        if salvar_config_inicio(novo):
                            return novo
                        mensagem = "Falha ao salvar; confira o terminal."
                    else:
                        return config
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for i, rect in enumerate(linhas):
                    if rect.collidepoint(ev.pos):
                        selecionado = i
                        if setas[i][0].collidepoint(ev.pos):
                            alterar(i, -1)
                        elif setas[i][1].collidepoint(ev.pos):
                            alterar(i, 1)
                        break
                else:
                    for i, rect in enumerate(botoes):
                        if rect.collidepoint(ev.pos):
                            selecionado = i + 4
                            if i == 0:
                                if salvar_config_inicio(novo):
                                    return novo
                                mensagem = "Falha ao salvar; confira o terminal."
                            else:
                                return config
                            break

        tema = desenhar_fundo_inicio(tela, novo)
        painel(tela, pygame.Rect(105, 68, 750, 510), tema["painel"], tema["borda"], raio=22)
        texto(tela, "Configurações", 28, tema["texto"], (480, 105), True, False, True)
        texto(tela, "Ajuste o visual e as regras das batalhas", 16,
              tema["texto"], (480, 140), False, False, True)

        for i, (rotulo, chave, opcoes) in enumerate((
            ("Fundo", "fundo", FUNDOS_TELA_INICIAL),
            ("Paleta", "tema", TEMAS_TELA_INICIAL),
            ("Fundo da batalha", "fundo_batalha", FUNDOS_BATALHA),
            ("Dificuldade", "dificuldade", DIFICULDADES),
        )):
            rect = linhas[i]
            painel(tela, rect, tema["destaque"] if selecionado == i else tema["painel"],
                   tema["borda"], raio=12)
            texto(tela, rotulo, 17, tema["texto"],
                  (rect.x + 24, rect.centery - 9), True, False)
            for seta_rect, simbolo in zip(setas[i], ("‹", "›")):
                painel(tela, seta_rect, tema["suave"], tema["borda"], raio=7)
                texto(tela, simbolo, 22, tema["texto"], seta_rect.center, True, False, True)
            texto(tela, opcoes[novo[chave]]["nome"], 18, tema["texto"],
                  (rect.centerx + 163, rect.centery), True, False, True)

        for i, (rotulo, rect) in enumerate(zip(("Salvar", "Voltar"), botoes)):
            ativo = selecionado == i + 4
            painel(tela, rect, tema["destaque"] if ativo else tema["suave"],
                   tema["borda"], raio=10)
            texto(tela, rotulo, 18, tema["texto"], rect.center, True, False, True)
        instrucao = mensagem or "↑/↓ navega • ←/→ altera • Enter confirma • Esc cancela"
        texto(tela, instrucao, 14, tema["texto"], (480, 540), False, False, True)
        apresentar(tela)
        clock.tick(60)
        await asyncio.sleep(0)


# ======================================================================
# TIPAGENS (antigo tipos.py)
# ======================================================================
# Para cada tipo ATACANTE: (super efetivo, pouco efetivo, sem efeito).
# O que não aparece vale 1x, então não precisamos escrever as 324 combinações.
_RELACOES = {
    "Normal":   ("",                              "Rock Steel",                               "Ghost"),
    "Fire":     ("Grass Ice Bug Steel",           "Fire Water Rock Dragon",                   ""),
    "Water":    ("Fire Ground Rock",              "Water Grass Dragon",                       ""),
    "Electric": ("Water Flying",                  "Electric Grass Dragon",                    "Ground"),
    "Grass":    ("Water Ground Rock",             "Fire Grass Poison Flying Bug Dragon Steel", ""),
    "Ice":      ("Grass Ground Flying Dragon",    "Fire Water Ice Steel",                     ""),
    "Fighting": ("Normal Ice Rock Dark Steel",    "Poison Flying Psychic Bug Fairy",          "Ghost"),
    "Poison":   ("Grass Fairy",                   "Poison Ground Rock Ghost",                 "Steel"),
    "Ground":   ("Fire Electric Poison Rock Steel", "Grass Bug",                              "Flying"),
    "Flying":   ("Grass Fighting Bug",            "Electric Rock Steel",                      ""),
    "Psychic":  ("Fighting Poison",               "Psychic Steel",                            "Dark"),
    "Bug":      ("Grass Psychic Dark",            "Fire Fighting Poison Flying Ghost Steel Fairy", ""),
    "Rock":     ("Fire Ice Flying Bug",           "Fighting Ground Steel",                    ""),
    "Ghost":    ("Psychic Ghost",                 "Dark",                                     "Normal"),
    "Dragon":   ("Dragon",                        "Steel",                                    "Fairy"),
    "Dark":     ("Psychic Ghost",                 "Fighting Dark Fairy",                      ""),
    "Steel":    ("Ice Rock Fairy",                "Fire Water Electric Steel",                ""),
    "Fairy":    ("Fighting Dragon Dark",          "Fire Poison Steel",                        ""),
}

# Monta uma única vez: TABELA[atacante][defensor] -> multiplicador
TABELA = {
    atacante: {
        defensor: multiplicador
        for grupo, multiplicador in zip(grupos, (2.0, 0.5, 0.0))
        for defensor in grupo.split()
    }
    for atacante, grupos in _RELACOES.items()
}

# Permite usar também os nomes em português (como em batalha2.py).
_PORTUGUES = {
    "fogo": "Fire", "água": "Water", "agua": "Water", "elétrico": "Electric",
    "eletrico": "Electric", "grama": "Grass", "planta": "Grass", "gelo": "Ice",
    "lutador": "Fighting", "venenoso": "Poison", "veneno": "Poison",
    "terra": "Ground", "terrestre": "Ground", "voador": "Flying",
    "psíquico": "Psychic", "psiquico": "Psychic", "inseto": "Bug",
    "pedra": "Rock", "fantasma": "Ghost", "dragão": "Dragon", "dragao": "Dragon",
    "sombrio": "Dark", "noturno": "Dark", "aço": "Steel", "aco": "Steel",
    "metálico": "Steel", "fada": "Fairy",
}


def normalizar(tipo):
    """'fogo', 'FIRE' e ' Fire ' viram 'Fire'. None continua None."""
    if tipo is None:
        return None
    chave = tipo.strip().lower()
    nome = _PORTUGUES.get(chave, chave.capitalize())
    if nome not in TABELA:
        # Melhor avisar do que causar dano neutro por um erro de digitação.
        raise ValueError(f"Tipo desconhecido: {tipo!r}")
    return nome


def _tipos_de(pokemon):
    return [normalizar(t) for t in (pokemon.Tipo1, pokemon.Tipo2) if t]


def efetividade(tipo_golpe, defensor):
    """0, 0.25, 0.5, 1, 2 ou 4. Com dois tipos, os valores se multiplicam."""
    ataque = normalizar(tipo_golpe)
    total = 1.0
    for tipo in _tipos_de(defensor):
        total *= TABELA[ataque].get(tipo, 1.0)
    return total


def modificador_de_dano(movimento, atacante, defensor):
    """Retorna (modificador_total, efetividade).

    modificador_total = efetividade x STAB
    STAB: bônus de 1.5x quando o golpe é do mesmo tipo de quem ataca.
    """
    # Struggle não tem tipo: sempre neutro e sem STAB.
    if movimento.nome == "Struggle":
        return 1.0, 1.0

    stab = 1.5 if normalizar(movimento.tipo) in _tipos_de(atacante) else 1.0
    efeito = efetividade(movimento.tipo, defensor)
    return efeito * stab, efeito


def mensagem_efetividade(efeito):
    if efeito == 0:
        return "Não teve efeito..."
    if efeito > 1:
        return "É super efetivo!"
    if efeito < 1:
        return "Não é muito efetivo..."
    return ""


def fraquezas(pokemon):
    """Dicionário {tipo atacante: multiplicador} só com o que causa mais de 1x."""
    return {t: m for t in TABELA if (m := efetividade(t, pokemon)) > 1}


# ======================================================================
# HUD DOS POKÉMON (antigo hud.py)
# ======================================================================
# ---------------------------------------------------------------- aparência
TEMA = dict(
    fundo=(248, 248, 252),
    fundo_rival=(248, 244, 252),
    fundo_selecionado=(255, 245, 200),
    fundo_desmaiado=(200, 190, 195),
    borda=(48, 72, 128),
    borda_rival=(112, 72, 128),
    acento_rival=(184, 84, 140),
    raio=12,
    texto=(30, 30, 60),
    texto_fraco=(60, 60, 90),
    rotulo_ps=(200, 120, 40),
    barra_stat=(90, 140, 230),
    bola_viva=(225, 60, 50),
    bola_desmaiada=(120, 120, 130),
    aumento=(55, 155, 85),
    reducao=(190, 65, 65),
)

NIVEL = 80

# Onde os cards aparecem durante a batalha (x, y, largura, altura)
POSICAO_BATALHA = {
    "batalha_rival": (26, 26, 354, 98),
    "batalha_jogador": (580, 372, 354, 98),
}

# ---------------------------------------------------------------- layouts
LAYOUTS = {
    "batalha_rival": {
        "fundo": {},
        "nome": dict(x=18, y=10, tamanho=24, sombra=True),
        "nivel": dict(x=-74, y=14, tamanho=15, negrito=False, sombra=True),
        "status": dict(x=200, y=16, largura=28),
        "tipos": dict(x=18, y=42),
        "ps": dict(x=18, y=62, largura=-18),
        "ps_numeros": dict(x=-14, y=76, tamanho=14),
        "bolas": dict(x=26, y=86, raio=6),
        "sprite": dict(x=-80, y=8, tam=48, visivel=False),
        "estagios": dict(x=10, y=102),
    },
    "batalha_jogador": {
        "fundo": {},
        "nome": dict(x=18, y=10, tamanho=24, sombra=True),
        "nivel": dict(x=-74, y=14, tamanho=15, negrito=False, sombra=True),
        "status": dict(x=200, y=16, largura=28),
        "tipos": dict(x=18, y=42),
        "ps": dict(x=18, y=62, largura=-18),
        "ps_numeros": dict(x=-14, y=76, tamanho=14),
        "bolas": dict(x=26, y=86, raio=6),
        "sprite": dict(x=-80, y=8, tam=48, visivel=False),
        "estagios": dict(x=10, y=102),
    },
    # tela de troca de Pokémon
    "equipe": {
        "fundo": {},
        "pokebola": dict(x=18, y=8, tam=58),
        "sprite": dict(x=12, y=2, tam=54),
        "nome": dict(x=96, y=8),
        "status": dict(x=760, y=8, largura=28),
        "tipos": dict(x=96, y=44),
        "nivel": dict(x=270, y=44),
        "ps": dict(x=340, y=30, largura=330),
        "ps_numeros": dict(x=682, y=24, tamanho=17, right=False),
        "em_campo": dict(x=340, y=48),
    },
    # escolha de treinador e customização (card 350 x 84)
    "selecao": {
        "fundo": {},
        "sprite": dict(x=8, y=7, tam=54),
        "nome": dict(x=86, y=8, tamanho=18),
        "tipos": dict(x=86, y=36, largura=52, espaco=4),
        "nivel": dict(x=86, y=58, tamanho=13),
        "stats": dict(x=-146, y=8),
    },
}

# ---------------------------------------------------------------- motor
g = None          # módulo do jogo (funções de desenho)
CORPOS = {}


def iniciar_hud(jogo):
    global g
    g = jogo


def corpo(nome):
    def registrar(funcao):
        CORPOS[nome] = funcao
        return funcao
    return registrar


def desenhar_card(surf, rect, mon, layout, **estado):
    """estado aceita: ps (PS exibido), equipe, ativo, em_campo e hovered."""
    rect = pygame.Rect(rect)
    estado["layout"] = layout
    for nome, cfg in LAYOUTS[layout].items():
        if not cfg.get("visivel", True):
            continue
        x, y = cfg.get("x", 0), cfg.get("y", 0)
        x = rect.right + x if x < 0 else rect.x + x
        y = rect.bottom + y if y < 0 else rect.y + y
        CORPOS[nome](surf, rect, x, y, mon, cfg, estado)


def card_batalha(surf, lado, mon, ps, equipe):
    layout = "batalha_jogador" if lado == "p" else "batalha_rival"
    desenhar_card(surf, POSICAO_BATALHA[layout], mon, layout, ps=ps, equipe=equipe)


# ---------------------------------------------------------------- corpos
@corpo("fundo")
def corpo_fundo(surf, rect, x, y, mon, cfg, estado):
    rival = estado.get("layout") == "batalha_rival"
    paleta = estado.get("paleta")
    if paleta:
        cor = paleta["destaque"] if estado.get("ativo") else paleta["painel"]
        borda = paleta["borda"]
    else:
        cor = TEMA["fundo_rival"] if rival else TEMA["fundo"]
        if estado.get("ativo"):
            cor = TEMA["fundo_selecionado"]
        elif not mon.vivo() and "ps" not in estado:
            cor = TEMA["fundo_desmaiado"]
        borda = TEMA["borda_rival"] if rival else TEMA["borda"]
    g.painel(surf, rect, cor, borda, TEMA["raio"])
    if rival:
        g.retangulo(surf, TEMA["acento_rival"], (rect.x, rect.y + 8, 5, rect.h - 16),
                    border_top_right_radius=3, border_bottom_right_radius=3)


@corpo("pokebola")
def corpo_pokebola(surf, rect, x, y, mon, cfg, estado):
    tam = cfg.get("tam", 58)
    imagem = g.sprite_pokebola(
        tam, estado.get("ativo", False) or estado.get("hovered", False)
    )
    g.colar(surf, imagem, "center", (x + tam / 2, y + tam / 2))


@corpo("sprite")
def corpo_sprite(surf, rect, x, y, mon, cfg, estado):
    g.colar(surf, g.sprite(mon, False, cfg.get("tam", 54)), "topleft", (x, y))


@corpo("nome")
def corpo_nome(surf, rect, x, y, mon, cfg, estado):
    paleta = estado.get("paleta", {})
    g.texto(
        surf, mon.nome, cfg.get("tamanho", 22),
        paleta.get("texto", TEMA["texto"]), (x, y),
        cfg.get("negrito", True), cfg.get("sombra", False),
    )


@corpo("nivel")
def corpo_nivel(surf, rect, x, y, mon, cfg, estado):
    paleta = estado.get("paleta", {})
    g.texto(
        surf, f"Nv. {NIVEL}", cfg.get("tamanho", 16),
        paleta.get("borda", TEMA["texto_fraco"]), (x, y),
        cfg.get("negrito", True), cfg.get("sombra", False),
    )


@corpo("status")
def corpo_status(surf, rect, x, y, mon, cfg, estado):
    status = "fainted" if not mon.vivo() else mon.status
    if status:
        imagem = g.sprite_status(status, cfg.get("largura", 28))
        if imagem is not None:
            g.colar(surf, imagem, "topleft", (x, y))


@corpo("tipos")
def corpo_tipos(surf, rect, x, y, mon, cfg, estado):
    largura, espaco = cfg.get("largura", 68), cfg.get("espaco", 6)
    altura = cfg.get("altura", 16)
    for i, t in enumerate(filter(None, (mon.Tipo1, mon.Tipo2))):
        icone = g.sprite_tipo(t, largura, altura)
        g.colar(surf, icone, "topleft", (x + i * (largura + espaco), y))


@corpo("ps")
def corpo_ps(surf, rect, x, y, mon, cfg, estado):
    largura = cfg.get("largura", 200)
    if largura < 0:  # negativo = vai até essa distância da borda direita
        largura = rect.right + largura - x
    cor = estado.get("paleta", {}).get("borda", TEMA["rotulo_ps"])
    g.texto(surf, "PS", 13, cor, (x, y), True, False)
    g.barra_hp(surf, x + 26, y + 1, largura - 26, estado.get("ps", mon.HP) / mon.HPtotal)


@corpo("ps_numeros")
def corpo_ps_numeros(surf, rect, x, y, mon, cfg, estado):
    ps = int(round(estado.get("ps", mon.HP)))
    cor = estado.get("paleta", {}).get("texto", TEMA["texto"])
    g.texto(
        surf, f"{ps} / {mon.HPtotal}", cfg.get("tamanho", 15),
        cor, (x, y), True, False, right=cfg.get("right", True),
    )


@corpo("ps_porcentagem")
def corpo_ps_porcentagem(surf, rect, x, y, mon, cfg, estado):
    ps = max(0.0, min(mon.HPtotal, estado.get("ps", mon.HP)))
    porcentagem = int(round(ps / mon.HPtotal * 100))
    g.texto(surf, f"{porcentagem}%", cfg.get("tamanho", 13), TEMA["texto_fraco"], (x, y), True, False)


@corpo("bolas")
def corpo_bolas(surf, rect, x, y, mon, cfg, estado):
    equipe = estado.get("equipe", [])
    tam = cfg.get("tam", cfg.get("raio", 6) * 2)
    espaco = cfg.get("espaco", 18)
    for i in range(6):
        pokemon = equipe[i] if i < len(equipe) else None
        if pokemon is None:
            estado_pokebola = "vazia"
        elif not pokemon.vivo():
            estado_pokebola = "morta"
        elif pokemon.status:
            estado_pokebola = "status"
        else:
            estado_pokebola = "viva"
        imagem = g.sprite_pokebola_estado(estado_pokebola, tam)
        g.colar(surf, imagem, "center", (x + i * espaco, y))


@corpo("estagios")
def corpo_estagios(surf, rect, x, y, mon, cfg, estado):
    rotulos = {
        "attack": "ATK",
        "defense": "DEF",
        "special_attack": "ATK.E",
        "special_defense": "DEF.E",
        "speed": "VEL",
        "accuracy": "PRE",
        "evasion": "EVA",
    }
    estagios = getattr(mon, "estagios", {})
    ativos = [(chave, estagios.get(chave, 0)) for chave in rotulos
              if estagios.get(chave, 0) != 0]
    if not ativos:
        return

    largura_aba = 44
    altura_aba = 24
    espacamento = 4
    for indice, (chave, nivel) in enumerate(ativos):
        aba_x = x + indice * (largura_aba + espacamento)
        cor = TEMA["aumento"] if nivel > 0 else TEMA["reducao"]
        multiplicador = (
            (nivel + 2) / 2 if nivel >= 0 else 2 / (abs(nivel) + 2)
        )
        valor = f"{multiplicador:.2f}".rstrip("0").rstrip(".")
        g.retangulo(
            surf,
            cor,
            (aba_x, y, largura_aba, altura_aba),
            border_radius=5,
        )
        g.texto(
            surf,
            rotulos[chave],
            8,
            (255, 255, 255),
            (aba_x + largura_aba // 2, y + 7),
            True,
            False,
            True,
        )
        g.texto(
            surf,
            f"x{valor}",
            9,
            (255, 255, 255),
            (aba_x + largura_aba // 2, y + 17),
            True,
            False,
            True,
        )


@corpo("em_campo")
def corpo_em_campo(surf, rect, x, y, mon, cfg, estado):
    if estado.get("em_campo"):
        cor = estado.get("paleta", {}).get("borda", TEMA["texto_fraco"])
        g.texto(surf, "Em campo", 13, cor, (x, y), True, False)


@corpo("stats")
def corpo_stats(surf, rect, x, y, mon, cfg, estado):
    paleta = estado.get("paleta", {})
    cor_texto = paleta.get("texto", TEMA["texto"])
    cor_secundaria = paleta.get(
        "texto_secundario", paleta.get("borda", TEMA["texto_fraco"])
    )
    cor_barra = paleta.get("acento", TEMA["barra_stat"])
    stats = (("PS", mon.PS), ("Atq", mon.Ataque), ("Def", mon.Defesa),
             ("AtE", mon.Ataque_Especial), ("DfE", mon.Defesa_Especial),
             ("Vel", mon.Velocidade))
    for i, (rotulo, valor) in enumerate(stats):
        ly = y + i * 11
        g.texto(surf, rotulo, 10, cor_secundaria, (x, ly - 2), True, False)
        g.retangulo(surf, (215, 215, 225), (x + 28, ly + 2, 76, 6), border_radius=3)
        g.retangulo(surf, cor_barra, (x + 28, ly + 2, max(3, min(76, valor * 76 // 160)), 6),
                    border_radius=3)
        g.texto(surf, str(valor), 10, cor_texto, (x + 110, ly - 2), False, False)


# ======================================================================
# TELA DE SUMÁRIO (antigo sumario.py)
# ======================================================================
# Sentido horário a partir do topo, na mesma ordem dos jogos
STATS = (
    ("PS", "PS"), ("Ataque", "Ataque"), ("Defesa", "Defesa"),
    ("Velocidade", "Velocidade"), ("Def. Esp.", "Defesa_Especial"),
    ("Atq. Esp.", "Ataque_Especial"),
)
STAT_MAXIMO = 160          # valor que encosta na borda do hexágono
CENTRO, RAIO = (267, 246), 105

# Setas para trocar de Pokémon sem sair da tela
SETA_CIMA = pygame.Rect(526, 76, 26, 20)
SETA_BAIXO = pygame.Rect(526, 98, 26, 20)

_sprites_sumario = {}


def _vertices(g, raios):
    cx, cy = CENTRO
    pontos = []
    for i, r in enumerate(raios):
        ang = math.radians(-90 + 60 * i)
        pontos.append((g.px(cx + r * math.cos(ang)), g.px(cy + r * math.sin(ang))))
    return pontos


def _hexagono(g, surf, mon, tema):
    centro = (g.px(CENTRO[0]), g.px(CENTRO[1]))
    contorno = _vertices(g, [RAIO] * 6)
    pygame.draw.polygon(surf, tema["painel"], contorno)
    for ponto in contorno:
        pygame.draw.line(surf, tema["destaque"], centro, ponto, g.px(2))

    raios = [RAIO * max(8, min(STAT_MAXIMO, getattr(mon, a))) / STAT_MAXIMO
             for _, a in STATS]
    valores = _vertices(g, raios)
    camada = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(camada, (*tema["acento"], 150), valores)
    surf.blit(camada, (0, 0))
    pygame.draw.polygon(surf, tema["acento"], valores, g.px(2))
    pygame.draw.polygon(surf, tema["borda"], contorno, g.px(5))

    cx, cy = CENTRO
    posicoes = ((cx, cy - 136), (cx + 147, cy - 58), (cx + 147, cy + 58),
                (cx, cy + 122), (cx - 147, cy + 58), (cx - 147, cy - 58))
    for (rotulo, atributo), (x, y) in zip(STATS, posicoes):
        valor = (f"{mon.HP}/{mon.HPtotal}" if atributo == "PS"
                 else str(getattr(mon, atributo)))
        g.texto(surf, rotulo, 16, tema["texto"], (x, y), True, False, True)
        g.texto(surf, valor, 16, tema["texto"], (x, y + 21), False, False, True)


def _golpes(g, surf, mon, tema):
    caixa = pygame.Rect(32, 428, 470, 140)
    g.painel(surf, caixa, tema["painel"], tema["borda"], 14)
    g.retangulo(surf, tema["destaque"], (40, 436, 454, 26), border_radius=7)
    g.texto(surf, "Golpes", 15, tema["texto"], (267, 449), True, False, True)
    for i, m in enumerate(mon.moveset[:4]):
        x, y = 46 + (i % 2) * 228, 468 + (i // 2) * 47
        g.texto(surf, g.limitar_texto(m.nome, 15, 214, True), 15,
                tema["texto"], (x, y), True, False)
        g.colar(surf, g.sprite_tipo(m.tipo, 62, 16), "topleft", (x, y + 23))
        pp = "∞" if m.pp is None else f"{m.pp}/{m.pp_max}"
        g.texto(surf, f"PP {pp}", 13, tema["texto"], (x + 72, y + 22), False, False)


def _sprite_frente(g, mon, largura, altura):
    """Sprite de frente (pelo número da Pokédex) ajustado à área."""
    chave = (mon.Pokedex, largura, altura)
    if chave not in _sprites_sumario:
        img = g.sprite(mon, False, 240)  # sprites/front/<pokedex>.png
        recorte = img.get_bounding_rect()  # ignora a margem transparente
        if recorte.width and recorte.height:
            img = img.subsurface(recorte)
        w, h = img.get_size()
        k = min(g.px(largura) / w, g.px(altura) / h)
        _sprites_sumario[chave] = pygame.transform.scale(
            img, (max(1, round(w * k)), max(1, round(h * k))))
    return _sprites_sumario[chave]


def _lado_direito(g, surf, mon, tema):
    barra = pygame.Rect(516, 72, 412, 50)
    g.painel(surf, barra, tema["destaque"], tema["borda"], 12)
    x = SETA_CIMA.centerx
    g.poligono(surf, tema["acento"], [(x - 10, 92), (x + 10, 92), (x, 80)])
    g.poligono(surf, tema["acento"], [(x - 10, 102), (x + 10, 102), (x, 114)])

    estado = "morta" if not mon.vivo() else "status" if mon.status else "viva"
    g.colar(surf, g.sprite_pokebola_estado(estado, 24), "center", (574, 97))
    g.texto(surf, mon.nome, 24, tema["texto"], (594, 80), True, False)
    g.texto(surf, "Nv. 80", 18, tema["texto"], (912, 85), True, False, right=True)

    g.texto(surf, f"Nº {mon.Pokedex:03d}", 16, tema["texto"], (524, 132), True, False)
    for i, tipo in enumerate(filter(None, (mon.Tipo1, mon.Tipo2))):
        g.colar(surf, g.sprite_tipo(tipo, 80, 20), "topleft", (600 + i * 88, 134))

    status = "fainted" if not mon.vivo() else mon.status
    if status:
        imagem = g.sprite_status(status, 40)
        if imagem is not None:
            g.colar(surf, imagem, "topright", (920, 134))

    # plataforma e sprite apoiado nela
    g.elipse(surf, tema["borda"], (572, 500, 300, 62))
    g.elipse(surf, tema["destaque"], (582, 503, 280, 50))
    g.colar(surf, _sprite_frente(g, mon, 360, 340), "midbottom", (722, 532))


def desenhar_sumario(g, surf, mon, tema):
    g.painel(surf, pygame.Rect(32, 72, 470, 348), tema["painel"], tema["borda"], 14)
    _hexagono(g, surf, mon, tema)
    _golpes(g, surf, mon, tema)
    _lado_direito(g, surf, mon, tema)


# ======================================================================
# DADOS (antigos Movezz.txt e pokeeee.txt)
# ======================================================================
# conteúdo de Movezz.txt
DADOS_MOVIMENTOS = r"""Absorb	;	Grass	;	Special	;	20		100		25	;	User recovers half the HP inflicted on opponent.
Acid	;	Poison	;	Special	;	40		100	;	30	;	May lower opponent's Special Defense.
Acid Armor	;	Poison	;	Status	;	—		—	;	20	;	Sharply raises user's Defense.
Agility	;	Psychic	;	Status	;	—		—	;	30	;	Sharply raises user's Speed.
Amnesia	;	Psychic	;	Status	;	—		—	;	20	;	Sharply raises user's Special Defense.
Aurora Beam	;	Ice	;	Special	;	65		100	;	20	;	May lower opponent's Attack.
Barrage	;	Normal	;	Physical	;	15		85	;	20	;	Hits 2-5 times in one turn.
Barrier	;	Psychic	;	Status	;	—		—	;	20	;	Sharply raises user's Defense.
Bide	;	Normal	;	Physical	;	—		—	;	10	;	User takes damage for two turns then strikes back double.
Bind	;	Normal	;	Physical	;	15		85	;	20	;	Traps opponent, damaging them for 4-5 turns.
Bite	;	Dark	;	Physical	;	60		100	;	25	;	May cause flinching.
Blizzard	;	Ice	;	Special	;	110		70	;	5	;	May freeze opponent.
Body Slam	;	Normal	;	Physical	;	85		100	;	15	;	May paralyze opponent.
Bone Club	;	Ground	;	Physical	;	65		85	;	20	;	May cause flinching.
Bonemerang	;	Ground	;	Physical	;	50		90	;	10	;	Hits twice in one turn.
Bubble	;	Water	;	Special	;	40		100	;	30	;	May lower opponent's Speed.
Bubble Beam	;	Water	;	Special	;	65		100	;	20	;	May lower opponent's Speed.
Clamp	;	Water	;	Physical	;	35		85	;	15	;	Traps opponent, damaging them for 4-5 turns.
Comet Punch	;	Normal	;	Physical	;	18		85	;	15	;	Hits 2-5 times in one turn.
Confuse Ray	;	Ghost	;	Status	;	—	;	100	;	10	;	Confuses opponent.
Confusion	;	Psychic	;	Special	;	50	;	100	;	25	;	May confuse opponent.
Constrict	;	Normal	;	Physical	;	10	;	100	;	35	;	May lower opponent's Speed by one stage.
Conversion	;	Normal	;	Status	;	—	;	—	;	30	;	Changes user's type to that of its first move.
Counter	;	Fighting	;	Physical	;	—	;	100	;	20	;	When hit by a Physical Attack, user strikes back with 2x power.
Crabhammer	;	Water	;	Physical	;	100	;	90	;	10	;	High critical hit ratio.
Cut	;	Normal	;	Physical	;	50	;	95	;	30	;	
Defense Curl	;	Normal	;	Status	;	—	;	—	;	40	;	Raises user's Defense.
Dig	;	Ground	;	Physical	;	80	;	100	;	10	;	Digs underground on first turn, attacks on second. Can also escape from caves.
Disable	;	Normal	;	Status	;	—	;	100	;	20	;	Opponent can't use its last attack for a few turns.
Dizzy Punch	;	Normal	;	Physical	;	70	;	100	;	10	;	May confuse opponent.
Double Kick	;	Fighting	;	Physical	;	30	;	100	;	30	;	Hits twice in one turn.
Double Slap	;	Normal	;	Physical	;	15	;	85	;	10	;	Hits 2-5 times in one turn.
Double Team	;	Normal	;	Status	;	—	;	—	;	15	;	Raises user's Evasiveness.
Double-Edge	;	Normal	;	Physical	;	120	;	100	;	15	;	User receives recoil damage.
Dragon Rage	;	Dragon	;	Special	;	—	;	100	;	10	;	Always inflicts 40 HP.
Dream Eater	;	Psychic	;	Special	;	100	;	100	;	15	;	User recovers half the HP inflicted on a sleeping opponent.
Drill Peck	;	Flying	;	Physical	;	80	;	100	;	20	;	
Earthquake	;	Ground	;	Physical	;	100	;	100	;	10	;	Power is doubled if opponent is underground from using Dig.
Egg Bomb	;	Normal	;	Physical	;	100	;	75	;	10	;	
Ember	;	Fire	;	Special	;	40	;	100	;	25	;	May burn opponent.
Explosion	;	Normal	;	Physical	;	250	;	100	;	5	;	User faints.
Fire Blast	;	Fire	;	Special	;	110	;	85	;	5	;	May burn opponent.
Fire Punch	;	Fire	;	Physical	;	75	;	100	;	15	;	May burn opponent.
Fire Spin	;	Fire	;	Special	;	35	;	85	;	15	;	Traps opponent, damaging them for 4-5 turns.
Fissure	;	Ground	;	Physical	;	—	;	30	;	5	;	One-Hit-KO, if it hits.
Flamethrower	;	Fire	;	Special	;	90	;	100	;	15	;	May burn opponent.
Flash	;	Normal	;	Status	;	—	;	100	;	20	;	Lowers opponent's Accuracy.
Fly	;	Flying	;	Physical	;	90	;	95	;	15	;	Flies up on first turn, attacks on second turn.
Focus Energy	;	Normal	;	Status	;	—	;	—	;	30	;	Increases critical hit ratio.
Fury Attack	;	Normal	;	Physical	;	15	;	85	;	20	;	Hits 2-5 times in one turn.
Fury Swipes	;	Normal	;	Physical	;	18	;	80	;	15	;	Hits 2-5 times in one turn.
Glare	;	Normal	;	Status	;	—	;	100	;	30	;	Paralyzes opponent.
Growl	;	Normal	;	Status	;	—	;	100	;	40	;	Lowers opponent's Attack.
Growth	;	Normal	;	Status	;	—	;	—	;	20	;	Raises user's Attack and Special Attack.
Guillotine	;	Normal	;	Physical	;	—	;	30	;	5	;	One-Hit-KO, if it hits.
Gust	;	Flying	;	Special	;	40	;	100	;	35	;	Hits Pokémon using Fly/Bounce/Sky Drop with double power.
Harden	;	Normal	;	Status	;	—	;	—	;	30	;	Raises user's Defense.
Haze	;	Ice	;	Status	;	—	;	—	;	30	;	Resets all stat changes.
Headbutt	;	Normal	;	Physical	;	70	;	100	;	15	;	May cause flinching.
High Jump Kick	;	Fighting	;	Physical	;	130	;	90	;	10	;	If it misses, the user loses half their HP.
Horn Attack	;	Normal	;	Physical	;	65	;	100	;	25	;	
Horn Drill	;	Normal	;	Physical	;	—	;	30	;	5	;	One-Hit-KO, if it hits.
Hydro Pump	;	Water	;	Special	;	110	;	80	;	5	;	
Hyper Beam	;	Normal	;	Special	;	150	;	90	;	5	;	User must recharge next turn.
Hyper Fang	;	Normal	;	Physical	;	80	;	90	;	15	;	May cause flinching.
Hypnosis	;	Psychic	;	Status	;	—	;	60	;	20	;	Puts opponent to sleep.
Ice Beam	;	Ice	;	Special	;	90	;	100	;	10	;	May freeze opponent.
Ice Punch	;	Ice	;	Physical	;	75	;	100	;	15	;	May freeze opponent.
Jump Kick	;	Fighting	;	Physical	;	100	;	95	;	10	;	If it misses, the user loses half their HP.
Karate Chop	;	Fighting	;	Physical	;	50	;	100	;	25	;	High critical hit ratio.
Kinesis	;	Psychic	;	Status	;	—	;	80	;	15	;	Lowers opponent's Accuracy.
Leech Life	;	Bug	;	Physical	;	80	;	100	;	10	;	User recovers half the HP inflicted on opponent.
Leech Seed	;	Grass	;	Status	;	—	;	90	;	10	;	Drains HP from opponent each turn.
Leer	;	Normal	;	Status	;	—	;	100	;	30	;	Lowers opponent's Defense.
Lick	;	Ghost	;	Physical	;	30	;	100	;	30	;	May paralyze opponent.
Light Screen	;	Psychic	;	Status	;	—	;	—	;	30	;	Halves damage from Special attacks for 5 turns.
Lovely Kiss	;	Normal	;	Status	;	—	;	75	;	10	;	Puts opponent to sleep.
Low Kick	;	Fighting	;	Physical	;	—	;	100	;	20	;	The heavier the opponent, the stronger the attack.
Meditate	;	Psychic	;	Status	;	—	;	—	;	40	;	Raises user's Attack.
Mega Drain	;	Grass	;	Special	;	40	;	100	;	15	;	User recovers half the HP inflicted on opponent.
Mega Kick	;	Normal	;	Physical	;	120	;	75	;	5	;	
Mega Punch	;	Normal	;	Physical	;	80	;	85	;	20	;	
Metronome	;	Normal	;	Status	;	—	;	—	;	10	;	User performs almost any move in the game at random.
Mimic	;	Normal	;	Status	;	—	;	—	;	10	;	Copies the opponent's last move.
Minimize	;	Normal	;	Status	;	—	;	—	;	10	;	Sharply raises user's Evasiveness.
Mirror Move	;	Flying	;	Status	;	—	;	—	;	20	;	User performs the opponent's last move.
Mist	;	Ice	;	Status	;	—	;	—	;	30	;	User's stats cannot be changed for a period of time.
Night Shade	;	Ghost	;	Special	;	—	;	100	;	15	;	Inflicts damage equal to user's level.
Pay Day	;	Normal	;	Physical	;	40	;	100	;	20	;	Money is earned after the battle.
Peck	;	Flying	;	Physical	;	35	;	100	;	35	;	
Petal Dance	;	Grass	;	Special	;	120	;	100	;	10	;	User attacks for 2-3 turns but then becomes confused.
Pin Missile	;	Bug	;	Physical	;	25	;	95	;	20	;	Hits 2-5 times in one turn.
Poison Gas	;	Poison	;	Status	;	—	;	90	;	40	;	Poisons opponent.
Poison Powder	;	Poison	;	Status	;	—	;	75	;	35	;	Poisons opponent.
Poison Sting	;	Poison	;	Physical	;	15	;	100	;	35	;	May poison the opponent.
Pound	;	Normal	;	Physical	;	40	;	100	;	35	;	
Psybeam	;	Psychic	;	Special	;	65	;	100	;	20	;	May confuse opponent.
Psychic	;	Psychic	;	Special	;	90	;	100	;	10	;	May lower opponent's Special Defense.
Psywave	;	Psychic	;	Special	;	—	;	100	;	15	;	Inflicts damage 50-150% of user's level.
Quick Attack	;	Normal	;	Physical	;	40	;	100	;	30	;	User attacks first.
Rage	;	Normal	;	Physical	;	20	;	100	;	20	;	Raises user's Attack when hit.
Razor Leaf	;	Grass	;	Physical	;	55	;	95	;	25	;	High critical hit ratio.
Razor Wind	;	Normal	;	Special	;	80	;	100	;	10	;	Charges on first turn, attacks on second. High critical hit ratio.
Recover	;	Normal	;	Status	;	—	;	—	;	5	;	User recovers half its max HP.
Reflect	;	Psychic	;	Status	;	—	;	—	;	20	;	Halves damage from Physical attacks for 5 turns.
Rest	;	Psychic	;	Status	;	—	;	—	;	5	;	User sleeps for 2 turns, but user is fully healed.
Roar	;	Normal	;	Status	;	—	;	—	;	20	;	In battles, the opponent switches. In the wild, the Pokémon runs.
Rock Slide	;	Rock	;	Physical	;	75	;	90	;	10	;	May cause flinching.
Rock Throw	;	Rock	;	Physical	;	50	;	90	;	15	;	
Rolling Kick	;	Fighting	;	Physical	;	60	;	85	;	15	;	May cause flinching.
Sand Attack	;	Ground	;	Status	;	—	;	100	;	15	;	Lowers opponent's Accuracy.
Scratch	;	Normal	;	Physical	;	40	;	100	;	35	;	
Screech	;	Normal	;	Status	;	—	;	85	;	40	;	Sharply lowers opponent's Defense.
Seismic Toss	;	Fighting	;	Physical	;	—	;	100	;	20	;	Inflicts damage equal to user's level.
Self-Destruct	;	Normal	;	Physical	;	200	;	100	;	5	;	User faints.
Sharpen	;	Normal	;	Status	;	—	;	—	;	30	;	Raises user's Attack.
Sing	;	Normal	;	Status	;	—	;	55	;	15	;	Puts opponent to sleep.
Skull Bash	;	Normal	;	Physical	;	130	;	100	;	10	;	Raises Defense on first turn, attacks on second.
Sky Attack	;	Flying	;	Physical	;	140	;	90	;	5	;	Charges on first turn, attacks on second. May cause flinching. High critical hit ratio.
Slam	;	Normal	;	Physical	;	80	;	75	;	20	;	
Slash	;	Normal	;	Physical	;	70	;	100	;	20	;	High critical hit ratio.
Sleep Powder	;	Grass	;	Status	;	—	;	75	;	15	;	Puts opponent to sleep.
Sludge	;	Poison	;	Special	;	65	;	100	;	20	;	May poison opponent.
Smog	;	Poison	;	Special	;	30	;	70	;	20	;	May poison opponent.
Smokescreen	;	Normal	;	Status	;	—	;	100	;	20	;	Lowers opponent's Accuracy.
Soft-Boiled	;	Normal	;	Status	;	—	;	—	;	5	;	User recovers half its max HP.
Solar Beam	;	Grass	;	Special	;	120	;	100	;	10	;	Charges on first turn, attacks on second.
Sonic Boom	;	Normal	;	Special	;	—	;	90	;	20	;	Always inflicts 20 HP.
Spike Cannon	;	Normal	;	Physical	;	20	;	100	;	15	;	Hits 2-5 times in one turn.
Splash	;	Normal	;	Status	;	—	;	—	;	40	;	Doesn't do ANYTHING.
Spore	;	Grass	;	Status	;	—	;	100	;	15	;	Puts opponent to sleep.
Stomp	;	Normal	;	Physical	;	65	;	100	;	20	;	May cause flinching.
Strength	;	Normal	;	Physical	;	80	;	100	;	15	;	
String Shot	;	Bug	;	Status	;	—	;	95	;	40	;	Sharply lowers opponent's Speed.
Struggle	;	Normal	;	Physical	;	50	;	—	;	—	;	Only usable when all PP are gone. Hurts the user.
Stun Spore	;	Grass	;	Status	;	—	;	75	;	30	;	Paralyzes opponent.
Submission	;	Fighting	;	Physical	;	80	;	80	;	20	;	User receives recoil damage.
Substitute	;	Normal	;	Status	;	—	;	—	;	10	;	Uses HP to creates a decoy that takes hits.
Super Fang	;	Normal	;	Physical	;	—	;	90	;	10	;	Always takes off half of the opponent's HP.
Supersonic	;	Normal	;	Status	;	—	;	55	;	20	;	Confuses opponent.
Surf	;	Water	;	Special	;	90	;	100	;	15	;	Hits all adjacent Pokémon.
Swift	;	Normal	;	Special	;	60	;	∞	;	20	;	Ignores Accuracy and Evasiveness.
Swords Dance	;	Normal	;	Status	;	—	;	—	;	20	;	Sharply raises user's Attack.
Tackle	;	Normal	;	Physical	;	40	;	100	;	35	;	
Tail Whip	;	Normal	;	Status	;	—	;	100	;	30	;	Lowers opponent's Defense.
Take Down	;	Normal	;	Physical	;	90	;	85	;	20	;	User receives recoil damage.
Teleport	;	Psychic	;	Status	;	—	;	—	;	20	;	Allows user to flee wild battles; also warps player to last PokéCenter.
Thrash	;	Normal	;	Physical	;	120	;	100	;	10	;	User attacks for 2-3 turns but then becomes confused.
Thunder	;	Electric	;	Special	;	110	;	70	;	10	;	May paralyze opponent.
Thunder Punch	;	Electric	;	Physical	;	75	;	100	;	15	;	May paralyze opponent.
Thunder Shock	;	Electric	;	Special	;	40	;	100	;	30	;	May paralyze opponent.
Thunder Wave	;	Electric	;	Status	;	—	;	90	;	20	;	Paralyzes opponent.
Thunderbolt	;	Electric	;	Special	;	90	;	100	;	15	;	May paralyze opponent.
Toxic	;	Poison	;	Status	;	—	;	90	;	10	;	Badly poisons opponent.
Transform	;	Normal	;	Status	;	—	;	—	;	10	;	User takes on the form and attacks of the opponent.
Tri Attack	;	Normal	;	Special	;	80	;	100	;	10	;	May paralyze, burn or freeze opponent.
Twineedle	;	Bug	;	Physical	;	25	;	100	;	20	;	Hits twice in one turn. May poison opponent.
Vine Whip	;	Grass	;	Physical	;	45	;	100	;	25	;	
Vise Grip	;	Normal	;	Physical	;	55	;	100	;	30	;	
Water Gun	;	Water	;	Special	;	40	;	100	;	25	;	
Waterfall	;	Water	;	Physical	;	80	;	100	;	15	;	May cause flinching.
Whirlwind	;	Normal	;	Status	;	—	;	—	;	20	;	In battles, the opponent switches. In the wild, the Pokémon runs.
Wing Attack	;	Flying	;	Physical	;	60	;	100	;	35	;	
Withdraw	;	Water	;	Status	;	—	;	—	;	40	;	Raises user's Defense.
Wrap	;	Normal	;	Physical	;	15	;	90	;	20	;	Traps opponent, damaging them for 4-5 turns.
Dragon Claw ; Dragon ; Physical ; 80 ; 100 ; 15; Dragon Claw deals damage with no additional effect.
Iron Tail	;	Steel	;	Physical;	100	;	75	;	15	;	May lower opponent's Defense.
Shadow Ball	;	Ghost	;	Special		;	80;	100	;	15	;	May lower opponent's Special Defense.
Crunch	;	Dark	;	Physical	;	80	;	100	;	15	;	May lower opponent's Defense.
Dragon Claw	; Dragon ;	Physical ;	80	;	 100		;	15	
"""

# conteúdo de pokeeee.txt
DADOS_POKEDEX = r"""Bulbasaur;	;	45	;	49	;	49	;	65	;	65	;	45	;	318	;	Grass	;	Poison	;	1
Ivysaur	;	60	;	62	;	63	;	80	;	80	;	60	;	405	;	Grass	;	Poison	;	2
Venusaur	;	80	;	82	;	83	;	100	;	100	;	80	;	525	;	Grass	;	Poison	;	3
Charmander	;	39	;	52	;	43	;	60	;	50	;	65	;	309	;	Fire	;		;	4
Charmeleon	;	58	;	64	;	58	;	80	;	65	;	80	;	405	;	Fire	;		;	5
Charizard	;	78	;	84	;	78	;	109	;	85	;	100	;	534	;	Fire	;	Flying	;	6
Squirtle	;	44	;	48	;	65	;	50	;	64	;	43	;	314	;	Water	;		;	7
Wartortle	;	59	;	63	;	80	;	65	;	80	;	58	;	405	;	Water	;		;	8
Blastoise	;	79	;	83	;	100	;	85	;	105	;	78	;	530	;	Water	;		;	9
Caterpie	;	45	;	30	;	35	;	20	;	20	;	45	;	195	;	Bug	;		;	10
Metapod	;	50	;	20	;	55	;	25	;	25	;	30	;	205	;	Bug	;		;	11
Butterfree	;	60	;	45	;	50	;	90	;	80	;	70	;	395	;	Bug	;	Flying	;	12
Weedle	;	40	;	35	;	30	;	20	;	20	;	50	;	195	;	Bug	;	Poison	;	13
Kakuna	;	45	;	25	;	50	;	25	;	25	;	35	;	205	;	Bug	;	Poison	;	14
Beedrill	;	65	;	90	;	40	;	45	;	80	;	75	;	395	;	Bug	;	Poison	;	15
Pidgey	;	40	;	45	;	40	;	35	;	35	;	56	;	251	;	Normal	;	Flying	;	16
Pidgeotto	;	63	;	60	;	55	;	50	;	50	;	71	;	349	;	Normal	;	Flying	;	17
Pidgeot	;	83	;	80	;	75	;	70	;	70	;	101	;	479	;	Normal	;	Flying	;	18
Rattata	;	30	;	56	;	35	;	25	;	35	;	72	;	253	;	Normal	;		;	19
Raticate	;	55	;	81	;	60	;	50	;	70	;	97	;	413	;	Normal	;		;	20
Spearow	;	40	;	60	;	30	;	31	;	31	;	70	;	262	;	Normal	;		;	21
Fearow	;	65	;	90	;	65	;	61	;	61	;	100	;	442	;	Normal	;	Flying	;	22
Ekans	;	35	;	60	;	44	;	40	;	54	;	55	;	288	;	Poison	;		;	23
Arbok	;	60	;	85	;	69	;	65	;	79	;	80	;	438	;	Poison	;		;	24
Pikachu	;	35	;	55	;	40	;	50	;	50	;	90	;	320	;	Eletric	;		;	25
Raichu	;	60	;	90	;	55	;	90	;	80	;	110	;	485	;	Eletric	;		;	26
Sandshrew	;	50	;	75	;	85	;	20	;	30	;	40	;	300	;	Ground	;		;	27
Sandslash	;	75	;	100	;	110	;	45	;	55	;	65	;	450	;	Ground	;		;	28
Nidoran (F)	;	55	;	47	;	52	;	40	;	40	;	41	;	275	;	Poison	;		;	29
Nidorina	;	70	;	62	;	67	;	55	;	55	;	56	;	365	;	Poison	;		;	30
Nidoqueen	;	90	;	92	;	87	;	75	;	85	;	76	;	505	;	Poison	;		;	31
Nidoran(M)	;	46	;	57	;	40	;	40	;	40	;	50	;	273	;	Poison	;		;	32
Nidoran	;	61	;	72	;	57	;	55	;	55	;	65	;	365	;	Poison	;		;	33
Nidoking	;	81	;	102	;	77	;	85	;	75	;	85	;	505	;	Poison	;		;	34
Clefairy	;	70	;	45	;	48	;	60	;	65	;	35	;	323	;	Fairy	;		;	35
Clefable	;	95	;	70	;	73	;	95	;	90	;	60	;	483	;	Fairy	;		;	36
Vulpix	;	38	;	41	;	40	;	50	;	65	;	65	;	299	;	Fire	;		;	37
Ninetales	;	73	;	76	;	75	;	81	;	100	;	100	;	505	;	Fire	;		;	38
Jigglypuff	;	115	;	45	;	20	;	45	;	25	;	20	;	270	;	Normal	;	Fairy	;	39
Wigglytuff	;	140	;	70	;	45	;	85	;	50	;	45	;	435	;	Normal	;	Fairy	;	40
Zubat	;	40	;	45	;	35	;	30	;	40	;	55	;	245	;	Poison	;	Flying	;	41
Golbat	;	75	;	80	;	70	;	65	;	75	;	90	;	455	;	Poison	;	Flying	;	42
Oddish	;	45	;	50	;	55	;	75	;	65	;	30	;	320	;	Grass	;	Poison	;	43
Gloom	;	60	;	65	;	70	;	85	;	75	;	40	;	395	;	Grass	;	Poison	;	44
Vileplume	;	75	;	80	;	85	;	110	;	90	;	50	;	490	;	Grass	;	Poison	;	45
Paras	;	35	;	70	;	55	;	45	;	55	;	25	;	285	;	Bug	;	Grass	;	46
Parasect	;	60	;	95	;	80	;	60	;	80	;	30	;	405	;	Bug	;	Grass	;	47
Venonat	;	60	;	55	;	50	;	40	;	55	;	45	;	305	;	Bug	;	Poison	;	48
Venomoth	;	70	;	65	;	60	;	90	;	75	;	90	;	450	;	Bug	;	Poison	;	49
Diglett	;	10	;	55	;	25	;	35	;	45	;	95	;	265	;	Ground	;		;	50
Dugtrio	;	35	;	80	;	50	;	50	;	70	;	120	;	405	;	Ground	;		;	51
Meowth	;	40	;	45	;	35	;	40	;	40	;	90	;	290	;	Normal	;		;	52
Persian	;	65	;	70	;	60	;	65	;	65	;	115	;	440	;	Normal	;		;	53
Psyduck	;	50	;	52	;	48	;	65	;	50	;	55	;	320	;	Water	;		;	54
Golduck	;	80	;	82	;	78	;	95	;	80	;	85	;	500	;	Water	;	Psychic	;	55
Mankey	;	40	;	80	;	35	;	35	;	45	;	70	;	305	;	Fighting	;		;	56
Primeape	;	65	;	105	;	60	;	60	;	70	;	95	;	455	;	Fighting	;		;	57
Growlithe	;	55	;	70	;	45	;	70	;	50	;	60	;	350	;	Fire	;		;	58
Arcanine	;	90	;	110	;	80	;	100	;	80	;	95	;	555	;	Fire	;		;	59
Poliwag	;	40	;	50	;	40	;	40	;	40	;	90	;	300	;	Water	;		;	60
Poliwhirl	;	65	;	65	;	65	;	50	;	50	;	90	;	385	;	Water	;		;	61
Poliwrath	;	90	;	95	;	95	;	70	;	90	;	70	;	510	;	Water	;	Fighting	;	62
Abra	;	25	;	20	;	15	;	105	;	55	;	90	;	310	;	Psychic	;		;	63
Kadabra	;	40	;	35	;	30	;	120	;	70	;	105	;	400	;	Psychic	;		;	64
Alakazam	;	55	;	50	;	45	;	135	;	95	;	120	;	500	;	Psychic	;		;	65
Machop	;	70	;	80	;	50	;	35	;	35	;	35	;	305	;	Fighting	;		;	66
Machoke	;	80	;	100	;	70	;	50	;	60	;	45	;	405	;	Fighting	;		;	67
Machamp	;	90	;	130	;	80	;	65	;	85	;	55	;	505	;	Fighting	;		;	68
Bellsprout	;	50	;	75	;	35	;	70	;	30	;	40	;	300	;	Grass	;	Poison	;	69
Weepinbell	;	65	;	90	;	50	;	85	;	45	;	55	;	390	;	Grass	;	Poison	;	70
Victreebel	;	80	;	105	;	65	;	100	;	70	;	70	;	490	;	Grass	;	Poison	;	71
Tentacool	;	40	;	40	;	35	;	50	;	100	;	70	;	335	;	Water	;	Poison	;	72
Tentacruel	;	80	;	70	;	65	;	80	;	120	;	100	;	515	;	Water	;	Poison	;	73
Geodude	;	40	;	80	;	100	;	30	;	30	;	20	;	300	;	Rock	;	Ground	;	74
Graveler	;	55	;	95	;	115	;	45	;	45	;	35	;	390	;	Rock	;	Ground	;	75
Golem	;	80	;	120	;	130	;	55	;	65	;	45	;	495	;	Rock	;	Ground	;	76
Ponyta	;	50	;	85	;	55	;	65	;	65	;	90	;	410	;	Fire	;		;	77
Rapidash	;	65	;	100	;	70	;	80	;	80	;	105	;	500	;	Fire	;		;	78
Slowpoke	;	90	;	65	;	65	;	40	;	40	;	15	;	315	;	Water	;	Psychic	;	79
Slowbro	;	95	;	75	;	110	;	100	;	80	;	30	;	490	;	Water	;	Psychic	;	80
Magnemite	;	25	;	35	;	70	;	95	;	55	;	45	;	325	;	Eletric	;	Steel	;	81
Magneton	;	50	;	60	;	95	;	120	;	70	;	70	;	465	;	Eletric	;	Steel	;	82
Farfetch’d	;	52	;	65	;	55	;	58	;	62	;	60	;	352	;	Normal	;	Flying	;	83
Doduo	;	35	;	85	;	45	;	35	;	35	;	75	;	310	;	Normal	;	Flying	;	84
Dodrio	;	60	;	110	;	70	;	60	;	60	;	100	;	460	;	Normal	;	Flying	;	85
Seel	;	65	;	45	;	55	;	45	;	70	;	45	;	325	;	Water	;		;	86
Dewgong	;	90	;	70	;	80	;	70	;	95	;	70	;	475	;	Water	;	Ice	;	87
Grimer	;	80	;	80	;	50	;	40	;	50	;	25	;	325	;	Poison	;		;	88
Muk	;	105	;	105	;	75	;	65	;	100	;	50	;	500	;	Poison	;		;	89
Shellder	;	30	;	65	;	100	;	45	;	25	;	40	;	305	;	Water	;		;	90
Cloyster	;	50	;	95	;	180	;	85	;	45	;	70	;	525	;	Water	;	Ice	;	91
Gastly	;	30	;	35	;	30	;	100	;	35	;	80	;	310	;	Ghost	;	Poison	;	92
Haunter	;	45	;	50	;	45	;	115	;	55	;	95	;	405	;	Ghost	;	Poison	;	93
Gengar	;	60	;	65	;	60	;	130	;	75	;	110	;	500	;	Ghost	;	Poison	;	94
Onix	;	35	;	45	;	160	;	30	;	45	;	70	;	385	;	Rock	;	Ground	;	95
Drowzee	;	60	;	48	;	45	;	43	;	90	;	42	;	328	;	Psychic	;		;	96
Hypno	;	85	;	73	;	70	;	73	;	115	;	67	;	483	;	Psychic	;		;	97
Krabby	;	30	;	105	;	90	;	25	;	25	;	50	;	325	;	Water	;		;	98
Kingler	;	55	;	130	;	115	;	50	;	50	;	75	;	475	;	Water	;		;	99
Voltorb	;	40	;	30	;	50	;	55	;	55	;	100	;	330	;	Eletric	;		;	100
Electrode	;	60	;	50	;	70	;	80	;	80	;	140	;	480	;	Eletric	;		;	101
Exeggcute	;	60	;	40	;	80	;	60	;	45	;	40	;	325	;	Grass	;	Psychic	;	102
Exeggutor	;	95	;	95	;	85	;	125	;	65	;	55	;	520	;	Grass	;	Psychic	;	103
Cubone	;	50	;	50	;	95	;	40	;	50	;	35	;	320	;	Ground	;		;	104
Marowak	;	60	;	80	;	110	;	50	;	80	;	45	;	425	;	Ground	;		;	105
Hitmonlee	;	50	;	120	;	53	;	35	;	110	;	87	;	455	;	Fighting	;		;	106
Hitmonchan	;	50	;	105	;	79	;	35	;	110	;	76	;	455	;	Fighting	;		;	107
Lickitung	;	90	;	55	;	75	;	60	;	75	;	30	;	385	;	Normal	;		;	108
Koffing	;	40	;	65	;	95	;	60	;	45	;	35	;	340	;	Grass	;		;	109
Weezing	;	65	;	90	;	120	;	85	;	70	;	60	;	490	;	Normal	;		;	110
Rhyhorn	;	80	;	85	;	95	;	30	;	30	;	25	;	345	;	Ground	;	Rock	;	111
Rhydon	;	105	;	130	;	120	;	45	;	45	;	40	;	485	;	Ground	;	Rock	;	112
Chansey	;	250	;	5	;	5	;	35	;	105	;	50	;	450	;	Normal	;		;	113
Tangela	;	65	;	55	;	115	;	100	;	40	;	60	;	435	;	Grass	;		;	114
Kangaskhan	;	105	;	95	;	80	;	40	;	80	;	90	;	490	;	Normal	;		;	115
Horsea	;	30	;	40	;	70	;	70	;	25	;	60	;	295	;	Water	;		;	116
Seadra	;	55	;	65	;	95	;	95	;	45	;	85	;	440	;	Water	;		;	117
Goldeen	;	45	;	67	;	60	;	35	;	50	;	63	;	320	;	Water	;		;	118
Seaking	;	80	;	92	;	65	;	65	;	80	;	68	;	450	;	Water	;		;	119
Staryu	;	30	;	45	;	55	;	70	;	55	;	85	;	340	;	Water	;		;	120
Starmie	;	60	;	75	;	85	;	100	;	85	;	115	;	520	;	Water	;	Psychic	;	121
Mr. Mime	;	40	;	45	;	65	;	100	;	120	;	90	;	460	;	Psychic	;	Fairy	;	122
Scyther	;	70	;	110	;	80	;	55	;	80	;	105	;	500	;	Bug	;	Flying	;	123
Jynx	;	65	;	50	;	35	;	115	;	95	;	95	;	455	;	Ice	;	Psychic	;	124
Electabuzz	;	65	;	83	;	57	;	95	;	85	;	105	;	490	;	Eletric	;		;	125
Magmar	;	65	;	95	;	57	;	100	;	85	;	93	;	495	;	Fire	;		;	126
Pinsir	;	65	;	125	;	100	;	55	;	70	;	85	;	500	;	Bug	;		;	127
Tauros	;	75	;	100	;	95	;	40	;	70	;	110	;	490	;	Normal	;		;	128
Magikarp	;	20	;	10	;	55	;	15	;	20	;	80	;	200	;	Water	;		;	129
Gyarados	;	95	;	125	;	79	;	60	;	100	;	81	;	540	;	Water	;	Flying	;	130
Lapras	;	130	;	85	;	80	;	85	;	95	;	60	;	535	;	Water	;	Ice	;	131
Ditto	;	48	;	48	;	48	;	48	;	48	;	48	;	288	;	Normal	;		;	132
Eevee	;	55	;	55	;	50	;	45	;	65	;	55	;	325	;	Normal	;		;	133
Vaporeon	;	130	;	65	;	60	;	110	;	95	;	65	;	525	;	Water	;		;	134
Jolteon	;	65	;	65	;	60	;	110	;	95	;	130	;	525	;	Eletric	;		;	135
Flareon	;	65	;	130	;	60	;	95	;	110	;	65	;	525	;	Fire	;		;	136
Porygon	;	65	;	60	;	70	;	85	;	75	;	40	;	395	;	Normal	;		;	137
Omanyte	;	35	;	40	;	100	;	90	;	55	;	35	;	355	;	Rock	;	Water	;	138
Omastar	;	70	;	60	;	125	;	115	;	70	;	55	;	495	;	Rock	;	Water	;	139
Kabuto	;	30	;	80	;	90	;	55	;	45	;	55	;	355	;	Rock	;	Water	;	140
Kabutops	;	60	;	115	;	105	;	65	;	70	;	80	;	495	;	Rock	;	Water	;	141
Aerodactyl	;	80	;	105	;	65	;	60	;	75	;	130	;	515	;	Rock	;	Flying	;	142
Snorlax	;	160	;	110	;	65	;	65	;	110	;	30	;	540	;	Normal	;		;	143
Articuno	;	90	;	85	;	100	;	95	;	125	;	85	;	580	;	Ice	;	Flying	;	144
Zapdos	;	90	;	90	;	85	;	125	;	90	;	100	;	580	;	Eletric	;	Flying	;	145
Moltres	;	90	;	100	;	90	;	125	;	85	;	90	;	580	;	Fire	;	Flying	;	146
Dratini	;	41	;	64	;	45	;	50	;	50	;	50	;	300	;	Dragon	;		;	147
Dragonair	;	61	;	84	;	65	;	70	;	70	;	70	;	420	;	Dragon	;		;	148
Dragonite	;	91	;	134	;	95	;	100	;	100	;	80	;	600	;	Dragon	;	Flying	;	149
Mewtwo	;	106	;	110	;	90	;	154	;	90	;	130	;	680	;	Psychic	;		;	150
Mew	;	100	;	100	;	100	;	100	;	100	;	100	;	600	;	Psychic	;		;	151
Ash Pikachu ; 100	;	100	;	100	;	100	;	100	;	100	;	600	; Eletric	;	152												 						

"""

# ======================================================================
# INÍCIO DO JOGO
# ======================================================================
async def main():
    if sys.platform == "win32":  # evita que o Windows estique a janela (zoom de 125%, 150%...)
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    pygame.display.set_caption("Batalha Pokémon")
    tela = abrir_janela()
    iniciar_hud(sys.modules[__name__])
    salvo = carregar_custom()
    if salvo:
        TREINADORES["custom"] = salvo
    clock = pygame.time.Clock()
    config_inicio = carregar_config_inicio()
    tocar_musica_menu()
    while True:
        escolha = await tela_inicial(tela, clock, config_inicio)
        if escolha == "sair":
            break
        if escolha == "personalizar":
            config_inicio = await personalizar_tela_inicial(tela, clock, config_inicio)
            continue
        times = await escolher_times(tela, clock, config_inicio)
        if times is None:
            continue
        id_jogador, id_rival = times
        tocar_musica_batalha()
        jogo = Batalha(
            tela, id_jogador, id_rival, config_inicio["fundo_batalha"],
            tema=config_inicio["tema"],
            dificuldade=config_inicio["dificuldade"],
        )
        while not jogo.reiniciar:
            for ev in eventos():
                jogo.evento(ev)
            jogo.atualizar()
            jogo.desenhar()
            apresentar(tela, jogo.tema_menu)
            clock.tick(60)
            await asyncio.sleep(0)
        tocar_musica_menu()
    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
