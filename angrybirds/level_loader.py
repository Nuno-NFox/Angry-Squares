"""BYTECODE: Interpretador das instruções do layout de um nivel guardadas num ficheiro .json;"""
import json
import os
from enemy import Enemy, EnemyTypeFactory
from obstacle import MaterialFactory
from collision import ObstacleCollision
from settings import OBSTACLE_CODE, ENEMY_CODE, SHOT_QUEUE_CODE


def load_level(path):
    """Executa as instruções e retorna (inimigos, colisores, fila_de_tiros)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    return build_level(data)


def build_level(data):
    """Constroi objetos novos sem alterar as instrucoes do nivel."""
    enemies, colliders, queue = [], [], []
    for ins in data["instructions"]:
        code = ins["code"]
        if code == OBSTACLE_CODE:
            colliders.append(ObstacleCollision(ins["x"], ins["y"], ins["w"], ins["h"],
                                               MaterialFactory.get(ins["material"])))
        elif code == ENEMY_CODE:
            enemies.append(Enemy(ins["x"], ins["y"], EnemyTypeFactory.get(ins["type"])))
        elif code == SHOT_QUEUE_CODE:
            queue = list(ins["shots"])
        else:
            raise ValueError(f"Unknown code: {code}")
    return enemies, colliders, queue


def list_levels(directory="levels"):
    """Lista os ficheiros de níveis guardados, do mais antigo para o mais recente (os nomes começam com uma timestamp)."""
    if not os.path.isdir(directory):
        return []
    return [os.path.join(directory, f)
            for f in sorted(os.listdir(directory)) if f.endswith(".json")]
