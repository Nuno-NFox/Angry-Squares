"""BYTECODE: Guarda as intruções para o layout de um nivel num ficheiro .json;
"code" é o tipo de objecto;
obstaculo: {"code": "OBSTACLE", "x": coordenadas x, "y": coordenadas y, "w": largura, 
            "h": altura, "material": [ice, wood, stone, grass]};
inimigo: {"code": "ENEMY", "x": coordenadas x, "y": coordenadas y, "type": [small, medium, big]};
fila de quadrados: {"code": "SHOT_QUEUE", "shots": [normal, heavy, boost, small]}."""
import json
import os
from datetime import datetime
from settings import ENEMY_TYPES

LEVELS_DIR = "levels"
FORMAT_VERSION = 1

# Tipos de objectos no bytecode
OBSTACLE_CODE = "OBSTACLE"
ENEMY_CODE = "ENEMY"
S_QUEUE_CODE = "SHOT_QUEUE"


def _enemy_type_name(enemy_type):
    """EnemyType não guarda o nome, então é preciso defení-lo pelas propriedades."""
    for name, data in ENEMY_TYPES.items():
        if data["radius"] == enemy_type.radius and data["color"] == enemy_type.color:
            return name
    raise ValueError("Unknown enemy type")


def level_to_bytecode(enemies, colliders, shot_queue):
    """Guarda as instruções do nivel num dicionário para ser convertido em json."""
    instructions = []

    for collider in colliders:
        obstacle = collider.obstacle
        instructions.append({
            "code": OBSTACLE_CODE,
            "x": round(obstacle.x, 2), "y": round(obstacle.y, 2),
            "w": round(obstacle.w, 2), "h": round(obstacle.h, 2),
            "material": obstacle.material.name,
        })

    for enemy in enemies:
        instructions.append({
            "code": ENEMY_CODE,
            "x": round(enemy.x, 2), "y": round(enemy.y, 2),
            "type": _enemy_type_name(enemy.type),
        })

    instructions.append({"code": S_QUEUE_CODE, "shots": list(shot_queue)})

    return {"version": FORMAT_VERSION, "instructions": instructions}


def save_level(enemies, colliders, shot_queue, directory=LEVELS_DIR, name=None):
    """Guarda o nivel em levels/<name>.json e retorna o caminho."""
    os.makedirs(directory, exist_ok=True)
    if name is None:
        name = "level_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = os.path.join(directory, f"{name}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(level_to_bytecode(enemies, colliders, shot_queue), f, indent=2)
    return path
