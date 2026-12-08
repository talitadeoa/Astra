# lua

Fase da Lua, iluminação, idade e **signo lunar** — em qualquer data — além do
signo solar. Python 3.9+, **só stdlib**, um arquivo.

Base: Meeus, *Astronomical Algorithms* — cap. 49 (fases, ~1 min de precisão) e
cap. 25 (longitudes eclípticas da Lua e do Sol).

## Uso

```bash
./lua.py agora
./lua.py fase 2027-03-04
./lua.py signo 2027-03-04
./lua.py proximas 6
./lua.py periodo 2027-01-01 2027-12-31
./lua.py lembretes 2027-01-01 2027-12-31 --db agenda.db --dry-run
```

`--json` em qualquer comando. Datas aceitam `2027-03-04`, `04/03/2027`, `hoje`,
`amanhã`, `ontem`, `agora`. Fuso padrão `America/Sao_Paulo` (`LUA_TZ` muda).

```
$ ./lua.py agora
🌑 Lua Nova em Sagitário
2026-12-08T00:22-03:00 · 0.7% iluminada · 28.7 dias de idade · Sol em Sagitário

$ ./lua.py signo 2027-03-04
Lua em Aquário · Sol em Peixes (2027-03-04T12:00-03:00)
No dia: começa em Capricórnio, termina em Aquário
  ↳ entra em Aquário às 08:32
```

## Como biblioteca

```python
import datetime as dt
from lua import snapshot, phases, next_phases, moon_lon, sun_lon, sign_of

snapshot(dt.datetime.now(dt.timezone.utc))
next_phases(6)          # [Phase(when, name, sign, jd, illumination), ...]
sign_of(moon_lon(jd))   # 'Aquário'
```

## Nomes de fase

- `snapshot` / `fase`: **8 fases** (Nova, Crescente Côncava, Quarto Crescente,
  Crescente Gibosa, Cheia, Minguante Gibosa, Quarto Minguante, Minguante
  Côncava) — bins de 45° da elongação Lua–Sol.
- `phases` / `periodo` / `lembretes`: as **4 âncoras exatas** que o Meeus
  resolve (Nova, Crescente, Cheia, Minguante), com instante ao minuto.

## Skill para agentes

`SKILL.md` descreve o uso em formato de skill (Claude Code, Pi, Aya): o que
rodar para cada tipo de pergunta e as armadilhas. Copie a pasta para o
diretório de skills do seu agente.

## Verificação

Contra eventos conhecidos (abril/2024, BRT):

| Evento | Publicado | `lua.py` |
|---|---|---|
| Lua Nova (eclipse total) | 08/04/2024 15:21 | 15:22 |
| Lua Cheia | 23/04/2024 20:49 | 20:50 |

Diferença de ~1 min, dentro do esperado.

## Licença

MIT.
