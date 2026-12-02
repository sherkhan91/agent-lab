# Agent Lab

A small Gemini tool-calling agent. You chat in the terminal; the model can call local tools for weather, currency conversion, and math.

## Requirements

- Python 3.12+
- A [Gemini API key](https://aistudio.google.com/apikey)

## Setup

```bash
cd agent_lab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

## Run

```bash
source .venv/bin/activate
python main.py
```

Type a message at the `You:` prompt. Type `exit` to quit.

Examples:

- `What's the weather in Amsterdam?`
- `Convert 30 USD to EUR`
- `What is (12 + 8) * 3?`

## Tools

| Tool | Description |
| --- | --- |
| `get_weather` | Mock weather for Amsterdam, London, and Karachi |
| `convert_currency` | Fixed-rate conversion for a small set of EUR / USD / GBP pairs |
| `calculate` | Safe arithmetic evaluator (`+`, `-`, `*`, `/`, `**`) |

Weather and currency data are hardcoded for learning — not live APIs.

## Project layout

```text
agent_lab/
├── main.py              # Agent loop + Gemini tool declarations
├── tools/
│   ├── weather.py
│   ├── currency.py
│   └── calculator.py
├── requirements.txt
└── .env                 # Local secrets (not committed)
```


