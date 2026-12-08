# astra

Fase da Lua, signo lunar e um mapa básico do céu em qualquer data, num arquivo
Python que só usa a biblioteca padrão. Sem `pip install`, sem arquivo de
efeméride para baixar.

O cálculo segue o Meeus (*Astronomical Algorithms*): capítulo 49 para as fases,
capítulo 25 para as longitudes da Lua e do Sol.

## Rodando

```bash
git clone https://github.com/talitadeoa/lua
cd lua
./astra.py agora
```

```
🌑 Lua Nova em Sagitário
2026-12-08T00:22-03:00 · 0.7% iluminada · 28.7 dias de idade · Sol em Sagitário
```

Os outros comandos são `fase`, `signo`, `proximas`, `periodo` e `mapa`:

```bash
./astra.py fase 2027-03-04
./astra.py fase 04/03/2027 --hora 22
./astra.py signo 2027-03-04      # lua e sol, com o horário das trocas de signo
./astra.py proximas 6
./astra.py periodo 2027-01-01 2027-12-31
```

`--json` em qualquer comando, antes ou depois do subcomando, e `--tz` aceita
qualquer fuso IANA (`America/Sao_Paulo`, `Europe/Lisbon`, `Asia/Tokyo`). Datas
podem ser `2027-03-04`, `04/03/2027`, `2027-03-04 22:00`, `hoje`, `amanhã`,
`ontem` ou `agora`.

## Mapa

```bash
./astra.py mapa "1995-04-12 08:30" --lat -8.05 --lon -34.88 --tz America/Recife
```

```
🗺️  Mapa — 12/04/1995 08:30 (America/Recife) · lat -8.05, lon -34.88
Sol         Áries 22°05′   · védico: Peixes 28°18′
Lua         Virgem 12°10′   · védico: Leão 18°23′
Ascendente  Gêmeos 06°29′   · védico: Touro 12°42′
MC          Peixes 06°02′
Lagna (védico) Touro · casas por signo inteiro · ayanamsa 23.7911°
Nakshatra Purva Phalguni pada 2
Dasha Vênus: 1987-09-12 → 2007-09-12 (em curso)
```

Ascendente precisa de hora e coordenadas. Sem elas o programa avisa e devolve
`ascendente: null` em vez de chutar um número. Vale saber que quatro minutos de
erro na hora dão perto de um grau no ascendente.

Ao lado do tropical sai a leitura védica: zodíaco sideral Lahiri, casas por
signo inteiro, nakshatra com pada e Vimshottari dasha puxado da posição da Lua.

## O que não tem

Mercúrio a Plutão, retrógrados, aspectos, trânsitos, casas Placidus, mapas
divisionais. Também não tem eclipse, nascer e pôr da Lua, distância ou marés.
Se a pergunta depende disso, a resposta honesta é que esse script não cobre, não
um número inventado.

## Precisão

Comparei cinco mapas contra o Swiss Ephemeris: Sol até 0,8′, Lua até 1,5′,
ascendente até 0,4′, MC até 0,2′, ayanamsa até 0,11″. É por isso que a saída
mostra minuto de arco, e não segundo: segundo ali seria precisão falsa.

Nas fases, a checagem é contra dois eventos de abril de 2024. A lua nova de
08/04 saiu às 15:21 no publicado e 15:22 aqui; a cheia de 23/04 saiu 20:49 e
20:50. Um minuto de diferença, dentro do esperado para a fórmula.

## Como biblioteca

```python
import datetime as dt
from astra import snapshot, phases, next_phases, moon_lon, sun_lon, sign_of, chart

snapshot(dt.datetime.now(dt.timezone.utc))
chart(dt.datetime(1995, 4, 12, 8, 30), lat=-8.05, lon=-34.88)
next_phases(6)          # [Phase(when, name, sign, jd, illumination), ...]
```

## Skill para agentes

`SKILL.md` traz a versão para agente: qual comando responde cada tipo de
pergunta, o contrato do JSON, o que a ferramenta não faz e um checklist antes de
responder. Copie a pasta para o diretório de skills do seu agente.

O repositório ainda se chama `lua`; o projeto é `astra` desde a renomeação.

MIT.
