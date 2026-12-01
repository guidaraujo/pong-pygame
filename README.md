# Riscplay Pong para Pygame

Marque cinco pontos para vencer. Jogue contra a CPU ou divida o teclado com outra pessoa. Quando a bola acerta a caixa **?**, quem deu a última rebatida recebe um dos cinco poderes. A bola pode acelerar, sua raquete pode crescer ou a raquete adversária pode encolher, congelar ou ter os comandos invertidos.

## Jogar no Windows

Com o ambiente instalado, abra **jogar.bat**. Para instalar em outro computador com Python 3.10 ou superior, abra o PowerShell nesta pasta e execute:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\jogar.bat
```

No Linux ou macOS, crie o ambiente com `python3 -m venv .venv`, instale com `.venv/bin/python -m pip install -r requirements.txt` e execute `.venv/bin/python main.py`.

## Controles

| Ação | Teclado | Controle compatível com SDL |
| --- | --- | --- |
| Iniciar ou voltar ao título após a vitória | Enter, Espaço ou Z | Botão inferior (A / cruz) |
| Mover P1 | W / S | Direcional ↑ / ↓ |
| Mover P2 | ↑ / ↓ | Botão superior / inferior (triângulo / cruz) |
| Sair | Esc | |

Pressione ↑ ou o botão superior durante o saque ou a disputa para assumir P2 até o fim da partida.

## Implementação

`game.py` contém a física e as regras, atualizadas a cada 10 ms. `main.py` cuida dos controles, do áudio e da exibição. A arena e os sprites usam a resolução original de 320 × 180, ampliada três vezes. As duas músicas e os efeitos em `assets/audio` foram sintetizados a partir das notas do projeto Riscplay.
