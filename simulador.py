import random

def simular_jogo():

    gols = [
        (0,0),(1,0),(0,1),
        (1,1),(2,1),(1,2),
        (2,0),(0,2),(2,2),
        (3,1),(1,3)
    ]

    return random.choice(gols)