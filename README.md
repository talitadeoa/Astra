# astra

Fase da Lua, iluminação, idade e **signo lunar** — em qualquer data ou período —
além do signo solar. Python 3.9+, **só stdlib**, um arquivo.

Base: Meeus, *Astronomical Algorithms* — cap. 49 (fases, ~1 min de precisão) e
cap. 25 (longitudes eclípticas da Lua e do Sol). (Antes chamado `lua`.)

## Uso

```bash
./astra.py agora
./astra.py fase 2027-03-04
./astra.py signo 2027-03-04
./astra.py proximas 6
./astra.py periodo 2027-01-01 2027-12-31
```

`--json` e `--tz` em qualquer comando, antes ou depois do subcomando. Datas
aceitam `2027-03-04`, `04/03/2027`, `2027-03-04 22:00`, `hoje`, `amanhã`,
`ontem`, `agora`. Fuso padrão: `$ASTRA_TZ`, depois `$LUA_TZ`, depois o local do
sistema.

```
$ ./astra.py agora
🌑 Lua Nova em Sagitário
2026-12-08T00:22-03:00 · 0.7% iluminada · 28.7 dias de idade · Sol em Sagitário

$ ./astra.py signo 2027-03-04
Lua em Aquário · Sol em Peixes (2027-03-04T12:00-03:00)
No dia: começa em Capricórnio, termina em Aquário
  ↳ entra em Aquário às 08:32

$ ./astra.py --tz Europe/Lisbon agora
```

## Como biblioteca

```python
import datetime as dt
from astra import snapshot, phases, next_phases, moon_lon, sun_lon, sign_of

snapshot(dt.datetime.now(dt.timezone.utc))
next_phases(6)          # [Phase(when, name, sign, jd, illumination), ...]
phases(inicio, fim)     # todas as fases do intervalo
sign_of(moon_lon(jd))   # 'Aquário'
```

## Nomes de fase

- `snapshot` / `fase`: **8 fases** (Nova, Crescente Côncava, Quarto Crescente,
  Crescente Gibosa, Cheia, Minguante Gibosa, Quarto Minguante, Minguante
  Côncava) — bins de 45° da elongação Lua–Sol.
- `phases` / `periodo` / `proximas`: as **4 âncoras exatas** que o Meeus
  resolve (Nova, Crescente, Cheia, Minguante), com instante ao minuto.

## O que não faz

Eclipses, retrogradação, aspectos, ascendente/casas/mapa astral, nascer e pôr da
Lua, distância/perigeu, marés, outros planetas. Signos são do zodíaco
**tropical** (não sideral/jyotish).

## Skill para agentes

`SKILL.md` é a skill (Claude Code, Pi, etc.): setup, o comando para cada tipo de
pergunta, contrato do JSON, fuso, limites e armadilhas. Copie a pasta para o
diretório de skills do seu agente, ou clone:

```bash
git clone https://github.com/talitadeoa/astra
```

## Verificação

Contra eventos conhecidos (abril/2024, BRT):

| Evento | Publicado | `astra.py` |
|---|---|---|
| Lua Nova (eclipse total) | 08/04/2024 15:21 | 15:22 |
| Lua Cheia | 23/04/2024 20:49 | 20:50 |

Diferença de ~1 min, dentro do esperado.

## Licença

MIT.
