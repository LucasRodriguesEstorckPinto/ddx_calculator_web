<div align="center">

# DDX

### A conta inteira, não só a resposta.

Calculadora de **Cálculo 1** e **Álgebra Linear** que resolve de forma simbólica,
mostra cada passo até o resultado e desenha o gráfico da função.

<br />

![Next.js](https://img.shields.io/badge/Next.js-16-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-19-005EB8?style=for-the-badge&logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-005EB8?style=for-the-badge&logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind-4-005EB8?style=for-the-badge&logo=tailwindcss&logoColor=white)
<br />
![Python](https://img.shields.io/badge/Python-3-005EB8?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005EB8?style=for-the-badge&logo=fastapi&logoColor=white)
![SymPy](https://img.shields.io/badge/SymPy-005EB8?style=for-the-badge&logo=sympy&logoColor=white)
![three.js](https://img.shields.io/badge/three.js-000000?style=for-the-badge&logo=threedotjs&logoColor=white)

[**Funcionalidades**](#-funcionalidades) ·
[**Arquitetura**](#-arquitetura) ·
[**Como rodar**](#-como-rodar) ·
[**API**](#-api) ·
[**Testes**](#-testes)

</div>

---

## ✦ Sobre

O DDX nasceu durante a graduação em Engenharia da Computação, da vontade de ter uma
ferramenta que mostrasse **o caminho até a resposta**, e não só o número final.

Você digita uma expressão como `x**2*sin(x)`, escolhe a operação e recebe:

```text
1. Regra do produto        d/dx [u·v] = u'·v + u·v'
2. Identificar as partes   u = x²,  v = sin x   ⇒   u' = 2x,  v' = cos x
3. Substituir              f'(x) = 2x·sin x + x²·cos x
```

…junto com o gráfico interativo da função e do resultado.

---

## ◆ Funcionalidades

<table>
<tr>
<td valign="top" width="50%">

### Álgebra Linear · 11 operações

| Operação | Notação |
| --- | --- |
| Determinante | `det(A)` |
| Matriz inversa | `A⁻¹` |
| Escalonamento | `rref(A)` |
| Sistema linear | `Ax = b` |
| Posto | `rank(A)` |
| Núcleo | `ker(A)` |
| Transposta | `Aᵀ` |
| Traço | `tr(A)` |
| Decomposição LU | `A = LU` |
| Autovalores e autovetores | `Av = λv` |
| Diagonalização | `A = PDP⁻¹` |

</td>
<td valign="top" width="50%">

### Cálculo 1 · 6 operações

| Operação | Notação |
| --- | --- |
| Derivada (de ordem n) | `dⁿf/dxⁿ` |
| Integral (definida ou não) | `∫ f(x) dx` |
| Limite (com direção) | `lim f(x)` |
| Estudo de função | `f'(x), f''(x)` |
| Raízes | `f(x) = 0` |
| Reta tangente | `y = f(a) + f'(a)(x − a)` |

</td>
</tr>
</table>

| | |
| --- | --- |
| 🧮 **Passo a passo** | As regras aplicadas aparecem na ordem em que foram usadas, renderizadas em LaTeX com KaTeX. |
| 📈 **Gráficos interativos** | Função, derivada ou antiderivada calculada, tangente e extremos, com Plotly; intervalo ajustável e zoom. |
| 🤖 **Explicação com IA** | Um assistente (via Groq) explica o resultado e o conceito por trás dele. |
| 🕘 **Histórico local** | Os últimos 30 cálculos ficam salvos no navegador. |
| 🛡️ **Backend resiliente** | Cada cálculo roda em um processo isolado, com limite de tempo, memória e fila. |
| 🌊 **Landing em 3D** | Superfícies em wireframe com three.js que reagem ao movimento do mouse. |

---

## ⬡ Arquitetura

```mermaid
flowchart LR
    U([Navegador]) --> F

    subgraph F[ddx-frontend · Next.js]
        L[Landing<br/>three.js]
        C[Calculadora<br/>KaTeX · Plotly]
        G["/api/groq"]
    end

    C -- POST /calculate --> A
    G -- explicação --> Q[(Groq)]

    subgraph A[ddx-math-api · FastAPI]
        E[CalculationExecutor<br/>fila + timeout]
        E --> W1[worker]
        E --> W2[worker]
        W1 & W2 --> S[SymPy]
    end
```

```text
ddx_calculator_web/
├── ddx-frontend/            # Next.js 16 · React 19 · Tailwind 4
│   ├── app/                 # rotas: "/" (landing), "/app" (calculadora), "/api/groq"
│   ├── components/
│   │   ├── calculator/      # painéis de entrada, resultado, passos, gráfico, IA, histórico
│   │   ├── sections/        # seções da landing
│   │   └── three/           # superfícies 3D (ripple e sela)
│   └── lib/                 # cliente da API, histórico, utilitários
│
└── ddx-math-api/            # FastAPI · SymPy · Pebble
    ├── main.py              # app e rotas
    ├── executor.py          # pool de processos com limites de recursos
    ├── solver.py            # despacho das operações
    ├── calculus.py          # Cálculo 1
    ├── study.py             # estudo de função
    ├── numeric.py           # raízes aproximadas
    ├── linear_algebra.py    # Álgebra Linear
    ├── parsing.py           # leitura segura das expressões
    └── tests/
```

---

## ▶ Como rodar

### Pré-requisitos

- **Node.js** 20+ e npm
- **Python** 3.12+ com `pip`
- *(opcional)* uma chave da [Groq](https://console.groq.com) para o assistente de IA

### 1 · API de cálculo

```bash
cd ddx-math-api
python -m venv .venv

# Linux / macOS
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
uvicorn main:app --reload
```

A API sobe em `http://127.0.0.1:8000`.

### 2 · Frontend

```bash
cd ddx-frontend
npm install
npm run dev
```

Abra `http://localhost:3000`. A calculadora fica em `/app`.

### Variáveis de ambiente

<details>
<summary><b>Frontend</b> · <code>ddx-frontend/.env.local</code></summary>

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `NEXT_PUBLIC_MATH_API_URL` | `http://127.0.0.1:8000` | Endereço da API de cálculo |
| `GROQ_API_KEY` | — | Chave da Groq, usada pela rota `/api/groq` |

</details>

<details>
<summary><b>API</b> · variáveis do servidor</summary>

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `DDX_WORKERS` | nº de CPUs (1 a 4) | Processos de cálculo em paralelo |
| `DDX_CALC_TIMEOUT` | `8.0` | Tempo máximo por cálculo, em segundos |
| `DDX_QUEUE_SIZE` | `2 × workers` | Pedidos que podem esperar na fila |
| `DDX_MEMORY_LIMIT_MB` | `1024` | Limite de memória por worker (aplicado em Linux/macOS) |
| `DDX_TASKS_PER_WORKER` | `200` | Cálculos antes de reciclar um worker |
| `DDX_ALLOWED_ORIGINS` | `localhost` e `127.0.0.1`, portas 3000 e 5173 | Origens aceitas pelo CORS, separadas por vírgula |

</details>

---

## ⇄ API

### `POST /calculate`

```json
{
  "mode": "calc1",
  "operation": "Derivada",
  "expression": "x**2*sin(x)",
  "variable": "x",
  "order": 1
}
```

| Campo | Tipo | Uso |
| --- | --- | --- |
| `mode` | `"calc1"` \| `"alglin"` | Área do cálculo |
| `operation` | `string` | Nome da operação, como aparece na interface |
| `expression` | `string` | Expressão ou matriz |
| `variable` | `string` | Variável (padrão `x`) |
| `order` | `int` | Ordem da derivada |
| `point`, `direction` | `string` | Ponto do limite ou da tangente e direção do limite (`+`, `-` ou `both`) |
| `definite_integral`, `lower_bound`, `upper_bound` | `bool`, `string` | Integral definida |

**Respostas de erro:** tempo esgotado e excesso de memória voltam como erro amigável;
com a fila cheia, a API responde `503` com o cabeçalho `Retry-After`.

`GET /` retorna `{"message": "DDX Math API online"}` como verificação de saúde.

---

## ✓ Testes

```bash
# Frontend · Vitest + Testing Library
cd ddx-frontend
npm test

# API · pytest
cd ddx-math-api
pip install -r requirements-dev.txt
pytest                 # suíte completa
pytest -m "not slow"   # pula os testes que esperam timeouts reais
```

O GitHub Actions roda as duas suítes, o lint, os tipos e o build em cada push na `main` e em cada pull request.

---

<div align="center">

Feito por [Lucas Rodrigues](https://github.com/LucasRodriguesEstorckPinto) ·
encontrou um resultado errado? [abra uma issue](https://github.com/LucasRodriguesEstorckPinto/ddx_calculator_web/issues)

</div>
