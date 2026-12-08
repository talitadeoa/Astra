# astra

Fase da Lua, iluminação, idade e **signo lunar** — em qualquer data ou período —
além do signo solar, e um **mapa básico**: ascendente, MC, nakshatra, pada e
Vimshottari dasha (védico Lahiri). Python 3.9+, **só stdlib**, um arquivo.

Base: Meeus, *Astronomical Algorithms* — cap. 49 (fases, ~1 min de precisão) e
cap. 25 (longitudes eclípticas da Lua e do Sol). (Antes chamado `lua`.)

## Uso

```bash
./astra.py agora
./astra.py fase 2027-03-04
./astra.py signo 2027-03-04
./astra.py proximas 6
./astra.py periodo 2027-01-01 2027-12-31
./astra.py mapa "1995-04-12 08:30" --lat -8.05 --lon -34.88 --tz America/Recife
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

## Mapa

```
$ ./astra.py mapa "1995-04-12 08:30" --lat -8.05 --lon -34.88 --tz America/Recife
🗺️  Mapa — 12/04/1995 08:30 (America/Recife) · lat -8.05, lon -34.88
Sol         Áries 22°05′   · védico: Peixes 28°18′
Lua         Virgem 12°10′   · védico: Leão 18°23′
Ascendente  Gêmeos 06°29′   · védico: Touro 12°42′
MC          Peixes 06°02′
Lagna (védico) Touro · casas por signo inteiro · ayanamsa 23.7911°
Nakshatra Purva Phalguni pada 2
Dasha Vênus: 1987-09-12 → 2007-09-12 (em curso)
```

Ascendente exige hora + `--lat/--lon`. O védico usa zodíaco sideral **Lahiri**
(ayaṇāṃśa por fórmula quadrática, < 0,01″ de erro contra Swiss Ephemeris entre
1900 e 2100), casas por signo inteiro e Vimshottari derivado da Lua.

Precisão contra Swiss Ephemeris (5 mapas de teste, 1900–2100): Sol ≤ 0,8′,
Lua ≤ 1,5′, ascendente ≤ 0,4′, MC ≤ 0,2′.

## O que não faz

Mercúrio…Plutão, retrógrados, aspectos, trânsitos, mapas divisionais (D9),
casas Placidus; eclipses, nascer e pôr da Lua, distância/perigeu, marés.
Signos tropicais por padrão (o védico sai ao lado, em sideral).

## Skill para agentes

`SKILL.md` é a skill (Claude Code, Pi, etc.): setup, o comando para cada tipo de
pergunta, contrato do JSON, fuso, limites e armadilhas. Copie a pasta para o
diretório de skills do seu agente, ou clone:

```bash
git clone <url-do-repo> astra   # ou copie astra.py para a pasta da skill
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
