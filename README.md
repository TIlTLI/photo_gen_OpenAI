# AI Image Generator Telegram Bot

Telegram bot for AI-powered image generation using OpenAI image models. The bot includes a user management system, cryptocurrency payments via CryptoBot, generation credits, and MySQL database integration.

---

## Features

* Telegram bot built with Aiogram
* AI image generation via OpenAI
* User registration and management
* Credit-based generation system
* CryptoBot payment integration
* MySQL database storage
* Automatic credit deduction
* Payment verification and processing
* Interactive Telegram menus
* Environment variable configuration

---

## Technology Stack

* Python 3.10+
* Aiogram 3
* OpenAI API
* MySQL
* CryptoBot API
* dotenv

---

## Project Structure

```text
.
├── tg_bot.py
├── open_ai.py
├── crypto_payment.py
├── database.py
├── create_db.py
│
├── .env
├── requirements.txt
└── README.md
```

---

## Features Overview

### AI Image Generation

Users can generate images by providing text prompts.

Workflow:

```text
User Prompt
      ↓
Telegram Bot
      ↓
OpenAI Image API
      ↓
Generated Image
      ↓
User Receives Result
```

Each image generation consumes one generation credit.

---

### User Management

The bot automatically registers new users in the database.

Stored information:

* Telegram ID
* Username
* First Name
* Available Generations
* Registration Date

---

### Credit System

Users must have available generations before generating images.

Example packages:

| Generations | Price |
| ----------- | ----- |
| 10          | $1.50 |
| 20          | $2.70 |
| 30          | $3.60 |

---

### Crypto Payments

Payments are processed through CryptoBot.

Supported payment asset:

```text
USDT
```

Workflow:

```text
Select Package
      ↓
Create Invoice
      ↓
User Pays
      ↓
Payment Verification
      ↓
Credits Added
```

---

## Database Schema

### Users

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    chat_id BIGINT NOT NULL UNIQUE,
    username VARCHAR(50) NOT NULL UNIQUE,
    first_name VARCHAR(50) NOT NULL,
    generation_number INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Processed Payments

```sql
CREATE TABLE processed_payments (
    payment_id TEXT PRIMARY KEY,
    user_id INTEGER,
    amount REAL
);
```

---

## Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/telegram-ai-image-bot.git

cd telegram-ai-image-bot
```

### Create Virtual Environment

```bash
python -m venv venv
```

Linux / macOS:

```bash
source venv/bin/activate
```

Windows:

```cmd
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install aiogram
pip install openai
pip install python-dotenv
pip install mysql-connector-python
pip install requests
```

or

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file:

```env
TOKEN=YOUR_TELEGRAM_BOT_TOKEN

OPENAI_API=YOUR_OPENAI_API_KEY

CRYPTO_BOT_API=YOUR_CRYPTOBOT_API_KEY

user=DATABASE_USER
passwordd=DATABASE_PASSWORD
db_name=DATABASE_NAME
```

---

## OpenAI Configuration

The bot uses OpenAI image generation models.

Example request:

```python
response = client.images.generate(
    model="dall-e-3",
    prompt=prompt,
    size="1024x1024",
    quality="standard",
    n=1
)
```

---

## Running the Bot

Start the bot:

```bash
python tg_bot.py
```

Bot startup flow:

1. Load environment variables
2. Connect to MySQL
3. Initialize Telegram bot
4. Start polling
5. Wait for user requests

---

## User Workflow

### New User

```text
/start
    ↓
Registration
    ↓
Main Menu
```

### Generate Image

```text
Generate Image
       ↓
Enter Prompt
       ↓
OpenAI Request
       ↓
Image Generated
       ↓
1 Credit Removed
```

### Buy Credits

```text
Add Generations
        ↓
Select Package
        ↓
CryptoBot Invoice
        ↓
Payment
        ↓
Verify Payment
        ↓
Credits Added
```

---

## Security Features

### Duplicate Payment Protection

Each payment is stored and verified before credits are added.

This prevents:

* Double processing
* Multiple credit additions
* Replayed payment confirmations

### Environment Variables

Sensitive information is stored outside the source code:

* Telegram token
* OpenAI API key
* CryptoBot API key
* Database credentials

---

## Future Improvements

* GPT-powered prompt enhancement
* Multiple image sizes
* Image history
* User dashboard
* Referral system
* Admin panel
* Usage analytics
* Stripe support
* Web interface
* Image moderation

---

## Disclaimer

This project is intended for educational and commercial use.

The owner is responsible for:

* OpenAI API costs
* Telegram Bot usage
* CryptoBot account management
* Compliance with local laws and regulations

---

## License

MIT License

> ⚠️ **Project Status: MVP (Minimum Viable Product)**
>
> This project is currently in the MVP stage and is under active development.
>
> Core functionality is operational, including:
>
> - User registration
> - AI image generation
> - Generation credit management
> - CryptoBot payment integration
> - Payment verification
> - MySQL data storage
>
> However, the project is not yet production-ready. Some components may change significantly, APIs may be updated, and additional security, validation, monitoring, and administrative features are still being developed.
>
> Contributions, feedback, and feature suggestions are welcome.