---
name: lua
description: Consulta fase da Lua, iluminação, idade, signo lunar e signo solar em qualquer data. Fórmulas de Meeus em Python puro (stdlib), sem dependências.
when: Quando pedirem fase da lua, lua nova/cheia/crescente/minguante, calendário lunar, fases num período, "que lua é hoje", "em que signo a lua está" ou o signo de uma data de nascimento.
tags:
  - lua
  - astronomia
  - astrologia
  - signos
  - calendário
---

# Lua — fase, iluminação e signos

Um arquivo só: `lua.py` (Python 3.9+, **só stdlib**). Não precisa de `ephem`,
`skyfield` nem `swisseph` — o cálculo é a fórmula de Meeus (*Astronomical
Algorithms*: cap. 49 para as fases, cap. 25 para as longitudes eclípticas), com
precisão de ~1 minuto. Funciona como CLI e como biblioteca; todo comando aceita
`--json`.

## Comandos

```bash
python3 lua.py agora                      # fase + signos neste momento
python3 lua.py fase 2027-03-04            # fase num dia (default 12:00 local)
python3 lua.py fase 04/03/2027 --hora 22
python3 lua.py signo 2027-03-04           # signo da lua + do sol, e as trocas do dia
python3 lua.py proximas 6                 # próximas fases (4 por lunação)
python3 lua.py periodo 2027-01-01 2027-12-31
```

Datas aceitam `2027-03-04`, `04/03/2027`, `hoje`, `amanhã`, `ontem`, `agora`.
Fuso: local do sistema por padrão (mude com `LUA_TZ=Europe/Lisbon`, etc.).

## Que comando usar para cada pergunta

| Pergunta | Comando |
|---|---|
| "que lua está hoje?" | `agora` |
| "que lua era no dia X?" / "vai ter lua cheia em X?" | `fase X` |
| "em que signo a lua está?" | `signo X` (mostra a troca de signo com horário) |
| "qual o signo de quem nasceu em X?" | `signo X` → campo `signo_sol` |
| "calendário lunar do mês/ano" | `periodo INI FIM` |
| "quando é a próxima lua cheia?" | `proximas 4` |

## Saída de `agora`

```
🌑 Lua Nova em Sagitário
2026-12-08T00:22-03:00 · 0.7% iluminada · 28.7 dias de idade · Sol em Sagitário
```

`agora`/`fase` usam **8 nomes** (Nova, Crescente Côncava, Quarto Crescente,
Crescente Gibosa, Cheia, Minguante Gibosa, Quarto Minguante, Minguante Côncava),
por bins de 45° da elongação — é o nome correto para "onde a lua está". Já
`proximas`/`periodo` usam as **4 âncoras exatas** (Nova/Crescente/Cheia/
Minguante), que são os instantes que o Meeus resolve ao minuto.

## Como biblioteca

```python
import datetime as dt
from lua import snapshot, phases, next_phases, moon_lon, sun_lon, sign_of

snapshot(dt.datetime.now(dt.timezone.utc))
# {'quando': ..., 'fase': 'Crescente Côncava', 'signo_lua': 'Aquário',
#  'signo_sol': 'Peixes', 'iluminacao_pct': 12.9, 'idade_dias': 26.1, 'ciclo': 0.883, ...}

sign_of(moon_lon(jd))   # signo da lua num JD
next_phases(6)          # [Phase(when, name, sign, jd, illumination), ...]
phases(inicio, fim)     # todas as fases do intervalo
```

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
