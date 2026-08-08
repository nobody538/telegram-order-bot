# Telegram Order Bot

A bot for small businesses: collects client orders step by step,
saves them to a database, and instantly notifies the owner of each new order.

## Features

- Step-by-step client dialog: name → service → preferred time → phone
- Stores all orders in a SQLite database
- Instant notification to the owner on every new order
- Command to view the latest orders (owner only)
- Safe error handling to prevent data loss

## Tech Stack

- Python 3
- python-telegram-bot
- SQLite
- python-dotenv (secret management via .env)

## Installation

1. Clone the repository:

```
git clone https://github.com/your-username/telegram-order-bot.git
cd telegram-order-bot
```

2. Install dependencies:

```
pip install -r requirements.txt
```

3. Create a `.env` file based on `.env.example` and fill in your values:

```
BOT_TOKEN=your_botfather_token
OWNER_ID=your_telegram_id
```

4. Run the bot:

```
python bot.py
```

## Project Structure

- `bot.py` — bot logic and client dialog flow
- `database.py` — database operations (create, save, read orders)
- `requirements.txt` — project dependencies
- `.env.example` — template for environment variables
