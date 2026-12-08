---
name: lua
description: Calcula fase da Lua, iluminação, idade e signo lunar em qualquer data,
  além do signo solar. Fórmulas de Meeus em Python puro, sem dependências.
when: Quando pedirem fase da lua, lua cheia/nova/crescente/minguante, calendário
  lunar, "em que signo a lua está", signo de alguém, ou lembretes de fase da lua.
tags:
  - lua
  - astronomia
  - astrologia
  - signos
  - calendário
---

# Lua — fase, iluminação e signos

Toolkit de uma função só: `lua.py` (Python 3.9+, **só stdlib**). Não precisa de
`ephem`, `skyfield` nem `swisseph` — o cálculo é a fórmula de Meeus
(*Astronomical Algorithms*, cap. 49 para as fases e cap. 25 para as longitudes
eclípticas da Lua e do Sol), com precisão de ~1 minuto.

Funciona como CLI e como biblioteca. Comandos aceitam `--json`.

## Comandos

```bash
python3 lua.py agora                     # fase + signo agora
python3 lua.py fase 2027-03-04           # fase num dia (default 12:00 local)
python3 lua.py fase 04/03/2027 --hora 22
python3 lua.py signo 2027-03-04          # signo da lua + do sol, e as trocas do dia
python3 lua.py proximas 6                # próximas 4 fases (4 por lunação)
python3 lua.py periodo 2027-01-01 2027-12-31
python3 lua.py lembretes 2027-01-01 2027-12-31 --db agenda.db --dry-run
```

Datas aceitam `2027-03-04`, `04/03/2027`, `hoje`, `amanhã`, `ontem`, `agora`.
Fuso: `America/Sao_Paulo` por padrão (mude com `LUA_TZ`).

## Como responder cada tipo de perguta

| Pergunta | Comando |
|---|---|
| "que lua está hoje?" | `agora` |
| "que lua era no dia X?" / "vai ter lua cheia em X?" | `fase X` |
| "em que signo a lua está?" | `signo X` (mostra troca de signo com horário) |
| "qual o signo de quem nasceu em X?" | `signo X` → campo `signo_sol` |
| "calendário lunar do ano" | `periodo INI FIM` |
| "me avisa 2 dias antes de cada lua cheia" | `lembretes INI FIM` |

## Saída de `agora`

```
🌑 Lua Nova em Sagitário
2026-12-08T00:22-03:00 · 0.7% iluminada · 28.7 dias de idade · Sol em Sagitário
```

`fase` usa **8 nomes** (Nova, Crescente Côncava, Quarto Crescente, Crescente
Gibosa, Cheia, Minguante Gibosa, Quarto Minguante, Minguante Côncava), por bins
de 45° da elongação — é o nome correto para "onde a lua está". `periodo`,
`proximas` e `lembretes` usam as **4 âncoras exatas** (Nova/Crescente/Cheia/
Minguante), que são os instantes que o Meeus resolve.

## Como biblioteca

```python
import datetime as dt
from lua import snapshot, phases, moon_lon, sun_lon, sign_of, next_phases

snapshot(dt.datetime.now(dt.timezone.utc))
# {'quando': ..., 'fase': 'Crescente Côncava', 'signo_lua': 'Aquário',
#  'signo_sol': 'Peixes', 'iluminacao_pct': 12.9, 'idade_dias': 26.1, 'ciclo': 0.883, ...}

sign_of(moon_lon(jd))   # signo da lua num JD
next_phases(6)          # lista de Phase(when, name, sign, jd, illumination)
```

## Lembretes (opcional)

`lembretes` grava numa tabela SQLite qualquer com a forma
`reminders(id, text, due_at, created_at, spoken, cancelled)` — o formato do
banco da Aya/agenda. Se você não usa esse esquema, ignore o comando: os outros
funcionam sozinhos. `due_at` é ISO com offset; o aviso cai `--dias-antes`
(default 2) antes da fase, às `--hora-aviso` (default 9h).

Sempre use `--dry-run` primeiro e `--limpar` ao renovar (senão duplica).

## Armadilhas

- **Não** use `date`/`cal` do sistema para fase da lua — não existe.
- `jde_phase` devolve **JD em Tempo Dinâmico**; a conversão é
  `unix = (jd - 2440587.5) * 86400`. A diferença TT−UT (~70s) é irrelevante aqui.
- O `frac` de `k` precisa de tolerância (`abs(frac) < 1e-9`), senão cai no ramo
  dos quartos e a data sai errada.
- O signo da Lua muda a cada ~2,5 dias: para "signo em tal data" sempre cheque
  também o horário da troca (`signo` faz isso) — senão a resposta vale só parte
  do dia.
- Cerca de 50 fases por ano (49–51). Muito diferente disso = `k0` errado.
- Precisão ~1 min: publicado como 15:21 pode sair 15:22. Não é bug.
