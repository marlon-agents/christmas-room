# Sala de Natal em pixel art

Uma cena de Natal animada, feita 100% em codigo (Python + numpy), inspirada
naqueles videos de arvores e cenas de Natal geradas por programacao.

A cena tem:

- arvore de Natal com neve, guirlanda, luzes piscando e estrela pulsante
- lareira com fogo animado, meias, velas e relogio digital com a hora local
- janela com lua, neve caindo e pinheiros la fora
- tapete com um gatinho dormindo (com "Zzz" subindo)
- presentes, guirlanda na parede e luzinhas no teto

![cena](cena.png)

## Como rodar

Precisa de Python 3.9+ e pip. Entao:

```bash
pip install -r requirements.txt
python christmas_room.py
```

Uma janela abre com a cena animada. Aperte `S` para salvar um print
(`screenshot.png`) e `ESC` ou `Q` para sair.

## Salvar GIF ou PNG sem abrir janela

```bash
python christmas_room.py --gif cena.gif --seconds 8   # grava um GIF animado
python christmas_room.py --png cena.png               # salva um quadro
```

## Como funciona

Tudo e desenhado num unico array numpy de 192x108 pixels (a "tela logica"),
que depois e ampliado 6x para dar o visual pixel art. A cada quadro o codigo
recompoe a cena: o fogo e ruido suavizado ao longo do tempo com uma paleta
de chamas, a neve e uma lista de particulas caindo dentro da janela, e as
luzes piscam com senos defasados. A janela usa pygame so para mostrar o
resultado; todo o desenho e numpy puro.

Codigo original, feito com ajuda do meu agente (Instinct).
