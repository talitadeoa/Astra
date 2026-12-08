# astra

Uma skill para agentes de código, no formato `SKILL.md`. A pasta traz dois
arquivos que trabalham juntos: `SKILL.md` com as instruções que o agente lê e
`astra.py` com o programa que ele roda. O programa calcula fase da Lua,
iluminação, signo lunar e solar e um mapa básico do céu em qualquer data, usando
só a biblioteca padrão do Python 3.9+, sem `pip install` e sem arquivo de
efeméride.

O cálculo segue o Meeus (*Astronomical Algorithms*): capítulo 49 para as fases,
capítulo 25 para as longitudes da Lua e do Sol.

## O que tem em cada arquivo

| Arquivo | O que é |
|---|---|
| `SKILL.md` | a skill: frontmatter (`name`, `description`, `when`, `tags`) e as instruções que o agente segue, com tabela de "pergunta → comando", campos do JSON e armadilhas |
| `astra.py` | o programa chamado pela skill. Autossuficiente, também serve de biblioteca |
| `LICENSE` | MIT |

O `SKILL.md` é o ponto de entrada: quem instala a skill copia a pasta inteira e
o agente lê o `SKILL.md` antes de rodar qualquer comando.

## Instalando como skill

Copie a pasta para o diretório de skills do seu agente. No Pi, por exemplo:

```bash
git clone https://github.com/talitadeoa/Astra ~/.pi/agent/skills/astra
```

Para atualizar depois, `git -C ~/.pi/agent/skills/astra pull`. O caminho muda
conforme o agente (Claude Code usa `~/.claude/skills/`, outros leem uma pasta
própria); o formato `SKILL.md` com frontmatter YAML é o mesmo.

Teste rápido de que a skill está de pé:

```bash
python3 ~/.pi/agent/skills/astra/astra.py agora
```

## Usando sem agente

O `astra.py` roda sozinho na linha de comando:

```bash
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
./astra.py --help
```

`--json` em qualquer comando, antes ou depois do subcomando, devolve o objeto
cru. `--tz` aceita qualquer fuso IANA (`America/Sao_Paulo`, `Europe/Lisbon`,
`Asia/Tokyo`). Sem ele o programa usa `$ASTRA_TZ`, depois `$LUA_TZ`, depois o
fuso local. Datas podem ser `2027-03-04`, `04/03/2027`, `2027-03-04 22:00`, `hoje`, `amanhã`, `ontem` ou
`agora`.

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
`ascendente: null` em vez de chutar um número. Quatro minutos de erro na hora
dão perto de um grau no ascendente.

Ao lado do tropical sai a leitura védica: zodíaco sideral Lahiri, casas por
signo inteiro, nakshatra com pada e Vimshottari dasha puxado da posição da Lua.

## O que não tem

Mercúrio a Plutão, retrógrados, aspectos, trânsitos, casas Placidus, mapas
divisionais. Também não tem eclipse, nascer e pôr da Lua, distância ou marés.
Se a pergunta depende disso, esse script não cobre.

## Precisão

Comparei cinco mapas contra o Swiss Ephemeris: Sol até 0,8′, Lua até 1,5′,
ascendente até 0,4′, MC até 0,2′, ayanamsa até 0,11″. A saída mostra minuto de
arco porque é essa a precisão real.

Nas fases a checagem é contra dois eventos de abril de 2024. A lua nova de 08/04
saiu às 15:21 no publicado e 15:22 aqui, e a cheia de 23/04 saiu 20:49 e 20:50.
O erro de um minuto é o esperado para a fórmula.

## Como biblioteca

```python
import datetime as dt
from astra import snapshot, phases, next_phases, moon_lon, sun_lon, sign_of, chart

snapshot(dt.datetime.now(dt.timezone.utc))
chart(dt.datetime(1995, 4, 12, 8, 30), lat=-8.05, lon=-34.88)
next_phases(6)          # [Phase(when, name, sign, jd, illumination), ...]
```

MIT.
