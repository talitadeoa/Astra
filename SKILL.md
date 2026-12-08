---
name: astra
description: Fase da Lua, iluminação, signo lunar/solar e mapa básico (ascendente, nakshatra, dasha) em qualquer data. Meeus em Python puro, sem dependências.
when: Quando pedirem fase da lua ("que lua é hoje"), calendário lunar, signo lunar/solar, ascendente, mapa astral básico, ou termos védicos como nakshatra, rashi e dasha.
tags:
  - lua
  - astronomia
  - astrologia
  - signos
  - calendário
---

# Astra — fase, iluminação, signos e mapa básico

**TL;DR:** é só um arquivo, `astra.py` (Python 3.9+, stdlib, zero dependências).
Rode `python3 "$SKILL_DIR/astra.py" <comando>` — `agora`, `fase`, `signo`,
`proximas`, `periodo`, `mapa` — e adicione `--json` para parsear. Nada de `ephem`:
o cálculo é a fórmula de Meeus (*Astronomical Algorithms*, cap. 49 para as
fases, cap. 25 para as longitudes eclípticas), com precisão de ~1 minuto.

## Setup

```bash
python3 --version          # precisa de 3.9+
python3 astra.py agora     # sanity check
```

O script é autossuficiente: basta ter `astra.py` na pasta da skill. Não há
`pip install`. Se preferir clonar:

```bash
git clone https://github.com/talitadeoa/lua astra
```

Sempre invoque **pelo caminho do script** (`python3 "$SKILL_DIR/astra.py" …`),
não por `./astra.py`: o cwd do agente costuma ser outro.

## Comandos

```bash
python3 astra.py agora                      # fase + signos neste momento
python3 astra.py fase 2027-03-04            # fase num dia (default 12:00 local)
python3 astra.py fase 04/03/2027 --hora 22
python3 astra.py signo 2027-03-04           # signo da lua + do sol, e as trocas do dia
python3 astra.py proximas 6                 # próximas fases (4 por lunação)
python3 astra.py periodo 2027-01-01 2027-12-31
python3 astra.py mapa "1995-04-12 08:30" --lat -8.05 --lon -34.88 --tz America/Recife
```

Datas aceitam `2027-03-04`, `04/03/2027`, `2027-03-04 22:00`, `hoje`, `amanhã`,
`ontem`, `agora`. `--json` e `--tz` valem em qualquer posição.

## Que comando usar para cada pergunta

| Pergunta | Comando |
|---|---|
| "que lua está hoje?" | `agora` |
| "que lua era/vai ser no dia X?" | `fase X` |
| "vai ter lua cheia em março?" | `periodo 2027-03-01 2027-03-31` e filtre `name` |
| "quando é a próxima lua cheia?" | `proximas 4` |
| "que lua no meu aniversário em 2030?" | `fase 2030-05-12` |
| "em que signo a lua está?" | `signo X` (mostra a troca, com horário) |
| "a lua fica em Peixes o dia todo?" | `signo X` → ler `dia.trocas` |
| "qual o signo de quem nasceu em X?" | `signo X` → campo `signo_sol` |
| "calendário lunar do ano" | `periodo 2027-01-01 2027-12-31` |
| "qual meu ascendente / mapa astral?" | `mapa "AAAA-MM-DD HH:MM" --lat --lon` |
| "meu ascendente/rashi/nakshatra/dasha" | `mapa …` → campos `ascendente`, `lua.vedico`, `dasha` |

## Saída

```
$ python3 astra.py agora
🌑 Lua Nova em Sagitário
2026-12-08T00:22-03:00 · 0.7% iluminada · 28.7 dias de idade · Sol em Sagitário
```

- `agora` / `fase` usam **8 nomes**, bins de 45° da elongação Lua–Sol, centrados
  nas âncoras: `Nova` (0°), `Crescente Côncava` (45°), `Quarto Crescente` (90°),
  `Crescente Gibosa` (135°), `Cheia` (180°), `Minguante Gibosa` (225°),
  `Quarto Minguante` (270°), `Minguante Côncava` (315°).
- `proximas` / `periodo` usam as **4 âncoras exatas** que o Meeus resolve ao
  minuto (Nova, Crescente, Cheia, Minguante).

**Fala leiga → nome técnico:** "lua crescente" pode ser Côncava, Quarto
Crescente ou Gibosa — resolva pelo `ciclo` (0–0,25–0,5–0,75–1) ou perguntando.
`iluminacao_pct` alto não significa "quarto crescente": quarto é ~50%.
No hemisfério sul a metade iluminada aparece do lado oposto ao do hemisfério
norte (a imagem é "de cabeça para baixo") — não descreva a orientação
baseando-se no norte.

## Mapa (Sol, Lua, ascendente, MC)

```bash
python3 astra.py mapa "1995-04-12 08:30" --lat -8.05 --lon -34.88 --tz America/Recife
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

- **Precisa de data + hora + local.** Sem `--lat/--lon` sai só Sol/Lua/védico, com
  `ascendente: null`; sem hora no argumento ele usa 12:00 e marca `aviso_hora`.
  Peça a cidade ao usuário e converta você mesmo, mas **confirme** as
  coordenadas: 4 min de erro na hora ≈ 1° no ascendente, e o ascendente muda de
  signo a cada ~2 h.
- O védico sai sempre junto (rótulo `védico`): zodíaco sideral **Lahiri**,
  `lagna` = ascendente sideral, casas por **signo inteiro** (padrão védico),
  `nakshatra`+`pada` e Vimshottari `dasha` derivados da Lua.
- **Só Sol e Lua.** Não há Mercúrio…Plutão, então não é um mapa completo nem
  serve para "onde está Marte". O campo `aviso` repete isso.
- Precisão real medida contra Swiss Ephemeris (1900–2100): Sol ≤ 0,8′,
  Lua ≤ 1,5′, ascendente ≤ 0,4′, MC ≤ 0,2′, ayanamsa ≤ 0,11″. Por isso a
  saída mostra arco-minuto, não segundo.

## JSON

Todo comando aceita `--json`. Campos que interessam:

| Comando | Campos |
|---|---|
| `agora` / `fase` | `quando`, `fase`, `emoji`, `signo_lua`, `signo_sol`, `iluminacao_pct`, `idade_dias`, `ciclo`, `longitude_lua`, `longitude_sol` |
| `proximas` / `periodo` | lista de `{when, name, sign, jd, illumination}` |
| `signo` | `instante`, `signo_lua`, `signo_sol`, `dia{signo_inicio, signo_fim, trocas[{quando, para}]}` |
| `mapa` | `sol{tropical, vedico}`, `lua{tropical, vedico{nakshatra, pada}}`, `ascendente`, `mc`, `lagna`, `ayanamsa`, `dasha[{senhor, inicio, fim, corrente}]`, `local`, `aviso`, `aviso_hora` |

Filtre (`jq`, `python -c`) em vez de despejar o JSON na resposta.

## Fuso

`--tz` aceita nome IANA (`America/Sao_Paulo`, `Europe/Lisbon`, `Asia/Tokyo`).
Sem `--tz`, vale `$ASTRA_TZ`, depois `$LUA_TZ`, depois o fuso local do sistema.
O fuso afeta **datas de entrada e horários de saída** — `fase 2027-03-04` às
23h de Tóquio não é o mesmo instante que às 23h de São Paulo. Nome inválido
falha com mensagem clara (não tente adivinhar offsets).

## Zodíaco e limites

Signos são do **zodíaco tropical** (0° Áries = equinócio de março). Não é o
sideral/jyotish — a diferença é de ~24°.

**Não faz** (não invente, diga que não cobre):

- planetas além de Sol e Lua (Mercúrio…Plutão), retrógrados, aspectos,
  trânsitos, mapas divisionais (D9 etc.), casas Placidus;
- eclipses, nascer/pôr da Lua, visibilidade, distância/perigeu, marés;
- ascendente **sem** hora + local.

## Formato de resposta

Uma ou duas linhas, com o **fuso explícito** e sem JSON cru:

> 🌕 Lua Cheia em Câncer — 23/12/2026 22:29 (America/Sao_Paulo)

Se o dia tiver troca de signo, diga o horário ("entra em Aquário às 08:32"),
nunca "lua em Aquário o dia todo".

## Armadilhas

- **Não** use `date`/`cal` do sistema para fase da lua — não existe.
- O signo da Lua muda a cada ~2,5 dias (~13,2°/dia): sempre cheque `dia.trocas`.
- Cerca de 50 fases por ano (49–51). Muito diferente disso = `k0` errado.
- Precisão ~1 min: publicado como 15:21 pode sair 15:22. Não é bug.
- `jde_phase` devolve **JD em Tempo Dinâmico**; `unix = (jd - 2440587.5) * 86400`.
  A diferença TT−UT (~70s) é irrelevante para uso civil.
- O `frac` de `k` precisa de tolerância (`abs(frac) < 1e-9`), senão cai no ramo
  dos quartos e a data sai errada.
- `data inválida` → use um dos formatos acima; `hora inválida` → `--hora` vai de
  0 a 23.
- `mapa` com `--lat/--lon` fora do intervalo (-90..90 / -180..180) aborta com erro.
- Ascendente perto dos polos (|lat| > 66°) fica mal condicionado: avise em vez de
  dar um número com confiança.
- Não instale `ephem`/`skyfield` para "melhorar" — desnecessário.

## Checklist antes de responder

1. A pergunta é de **fase** (`agora`, `fase`, `proximas`, `periodo`) ou de
   **signo/mapa** (`signo`, `mapa`)? Comando certo logo de cara.
2. Rodei o comando ou estou lembrando de cor? Rode — números mudam de ano a ano.
3. O fuso de quem perguntou é o mesmo que usei? Se não, passe `--tz`.
4. Tem troca de signo no dia? Cheque `dia.trocas` antes de dizer "o dia todo".
5. Se é mapa: tenho **hora** e **local** confirmados? Sem isso, diga o que falta.
6. Estou inventando planeta, aspecto ou eclipse que a ferramenta não dá? Corte.
7. A resposta tem o horário e o fuso, e **não** tem JSON cru?

## Verificação

Eventos conhecidos (abril/2024, BRT). Divergência > 2 min = algo quebrado:

| Evento | Publicado | `astra.py` |
|---|---|---|
| Lua Nova (eclipse total) | 08/04/2024 15:21 | 15:22 |
| Lua Cheia | 23/04/2024 20:49 | 20:50 |

## Licença

MIT.
