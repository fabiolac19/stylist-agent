# stylist-agent

Local Python MVP foundation for an AI personal stylist app using Gemini Vision, SQLite, SQLAlchemy, and a CLI.

## What It Does

- Loads a clothing image from a local folder.
- Sends the image to Gemini Vision through the `google-genai` SDK.
- Requests structured clothing metadata as JSON.
- Validates the JSON schema locally.
- Saves wardrobe items in a local SQLite database.
- Lists stored wardrobe items.
- Generates simple rule-based outfit suggestions.

## Project Structure

```text
stylist-agent/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── agents/
│   └── stylist_agent.py
├── database/
│   ├── db.py
│   └── models.py
├── services/
│   ├── gemini_service.py
│   └── outfit_service.py
├── tools/
│   └── wardrobe_tools.py
├── prompts/
│   └── clothing_prompt.txt
├── images/
└── tests/
```

## Setup on Linux Pop!_OS

1. Install Python 3.11 and virtual environment support:

```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

2. Create and activate a virtual environment:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. Create your environment file:

```bash
cp .env.example .env
```

5. Edit `.env` and add your Gemini API key.

The app prefers `GEMINI_API_KEY`, but also accepts `GOOGLE_API_KEY` if you
already use that name for Google AI Studio examples:

```text
GEMINI_API_KEY=your_real_key_here
GEMINI_MODEL=gemini-2.5-flash
DATABASE_URL=sqlite:///wardrobe.db
```

6. Put clothing images in `images/`.

## CLI Usage

Analyze an image:

```bash
python main.py analyze images/jacket.jpg
```

Analyze and save an item:

```bash
python main.py analyze images/jacket.jpg --save
```

Analyze every supported image in a folder:

```bash
python main.py analyze images --all
```

Analyze and save every supported image in a folder:

```bash
python main.py analyze images --all --save
```

View wardrobe:

```bash
python main.py wardrobe
```

Generate outfit suggestions:

```bash
python main.py outfits
```

Filter outfit suggestions:

```bash
python main.py outfits --occasion casual --season autumn --limit 3
```

## Expected Gemini JSON

Gemini is instructed to return only this shape:

```json
{
  "item_type": "",
  "primary_color": "",
  "style": "",
  "occasion": "",
  "season": ""
}
```

The app also validates this structure locally before saving anything.

## Sample Prompts

The active image prompt lives in `prompts/clothing_prompt.txt`.

Examples you can adapt:

```text
Analyze this clothing item for a wardrobe app. Return only JSON with item_type, primary_color, style, occasion, and season.
```

```text
Identify the dominant clothing category, color, styling mood, likely occasion, and most suitable season. Return exactly one JSON object.
```

## Architecture Notes

- `main.py` is the CLI entrypoint.
- `agents/stylist_agent.py` orchestrates app workflows.
- `services/gemini_service.py` owns Gemini Vision calls and JSON validation.
- `services/outfit_service.py` owns outfit recommendation rules.
- `database/db.py` owns SQLAlchemy engine/session setup.
- `database/models.py` defines ORM tables.
- `tools/wardrobe_tools.py` provides CRUD helpers over the ORM.

This keeps vendor API calls, persistence, business logic, and user interface code separate.
