import requests
import asyncio
import logging
import sys
import open_ai
import database
import json

from dotenv import load_dotenv
from os import getenv

from aiogram import Bot, Dispatcher, F, html, types
from aiogram import Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.client.default import DefaultBotProperties

# Load environment variables
load_dotenv()
TOKEN = getenv("TOKEN")
CRYPTO_BOT_API = getenv("CRYPTO_BOT_API")

# Payment Prices Mapping (in USD)
PAYMENT_PRICES = {
    10: 1.50,  # 10 generations → 
    20: 2.70,  # 20 generations → 
    30: 3.60   # 30 generations → 
}

# Initialize bot and dispatcher
bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN))
dp = Dispatcher()
router = Router()

# ================================
# 🤖 BOT START HANDLER
# ================================
@router.message(CommandStart())
async def command_start_handler(message: types.Message) -> None:
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🚀 Start")]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    await message.answer("👋 Welcome! Click the button below to get started:", reply_markup=keyboard)

# ================================
# 🚀 START BUTTON HANDLER
# ================================
@router.message(lambda message: message.text == "🚀 Start")
async def handle_start_button(message: types.Message):
    telegram_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name

    await message.answer(f"Hello, {html.bold(message.from_user.full_name)}!")

    # Check if user exists in database
    if telegram_id != database.find_user(telegram_id):
        database.insert_new_user(telegram_id, username, first_name)
        # if telegram_id == database.find_user(telegram_id):
        #     await message.answer("✅ You have been added to the database.")
        # else:
        #     logging.error(f"Failed to add user {telegram_id} to the database.")
        #     await message.answer("❌ Failed to add you to the database.")
    # else:
    #     await message.answer("✅ You are already in the database.")

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎨 Generate Image", callback_data="generate")],
            [InlineKeyboardButton(text="💰 Add Generations", callback_data="pay_for_generation")],
            [InlineKeyboardButton(text="❓ Help", callback_data="help")]
        ]
    )
    await message.answer("✅ You are now in the main menu. Choose an option:", reply_markup=keyboard)

# ================================
# 🔙 MENU HANDLER
# ================================
@router.callback_query(F.data == "menu")
async def command_menu_handler(callback: CallbackQuery):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎨 Generate Image", callback_data="generate")],
            [InlineKeyboardButton(text="💰 Add Generations", callback_data="pay_for_generation")],
            [InlineKeyboardButton(text="❓ Help", callback_data="help")]
        ]
    )
    await callback.message.answer("Welcome! Choose an option below:", reply_markup=keyboard)

# ================================
# ❓ HELP COMMAND HANDLER
# ================================
@router.callback_query(F.data == "help")
async def command_help_handler(callback: CallbackQuery):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🔙 Back to Menu", callback_data="menu")]]
    )
    await callback.message.answer("ℹ️ This is a help message. Click below to return to the menu:", reply_markup=keyboard)

# ================================
# 🎨 IMAGE GENERATION HANDLER
# ================================
class GenerateState(StatesGroup):
    waiting_for_prompt = State()

@router.callback_query(F.data == "generate")
async def prompt_gen(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id

    if database.check_number_of_generation(user_id) == 0:
        await callback.message.answer("You have no more generations left")
        keyboard = InlineKeyboardMarkup([[InlineKeyboardButton(text="💰 Add Generations", callback_data="pay_for_generation")]])
        await callback.message.answer("You can buy more generations below:", reply_markup=keyboard)
        return

    await callback.message.answer("📩 Send me your prompt:")
    await state.set_state(GenerateState.waiting_for_prompt)

@router.message(GenerateState.waiting_for_prompt)
async def receive_prompt(message: types.Message, state: FSMContext):
    prompt = message.text.strip()
    if not prompt:
        await message.answer("Please send a valid text prompt.")
        return

    await message.answer(f'Generating an image based on your request:\n\n{prompt}')
    image_urls = open_ai.main(prompt)

    if isinstance(image_urls, list):
        for img_url in image_urls:
            await message.answer_photo(img_url, caption=f'Here is your generated image based on:\n\n{prompt}')
        database.add_generation(message.from_user.id, -1)

    await state.clear()

# ================================
# 💰 PAYMENT SELECTION MENU
# ================================
@router.callback_query(F.data == "pay_for_generation")
async def show_payment_options(callback: CallbackQuery):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔟 10 Generations - $0.15 each", callback_data="pay_10")],
            [InlineKeyboardButton(text="💰 20 Generations - $0.13 each", callback_data="pay_20")],
            [InlineKeyboardButton(text="💎 30 Generations - $0.12 each", callback_data="pay_30")]
        ]
    )
    await callback.message.answer("💰 Choose how many generations you want to purchase:", reply_markup=keyboard)

# ================================
# 🛒 PROCESS PAYMENT
# ================================
@router.callback_query(F.data.startswith("pay_"))
async def process_payment(callback: CallbackQuery):
    data = callback.data.split("_")
    amount = int(data[1])  # Extract amount from callback

    if amount not in PAYMENT_PRICES:
        await callback.message.answer("❌ Invalid selection. Please try again.")
        return

    cost = PAYMENT_PRICES[amount]
    await create_crypto_payment(callback, amount, cost)

# ================================
# 💳 CREATE CRYPTO PAYMENT INVOICE
# ================================
async def create_crypto_payment(callback: CallbackQuery, amount, cost):
    user_id = callback.from_user.id
    currency = "USDT"

    url = "https://pay.crypt.bot/api/createInvoice"
    headers = {"Crypto-Pay-API-Token": CRYPTO_BOT_API}
    data = {
        "asset": currency,
        "amount": cost,
        "description": f"Payment for {amount} generations",
        "payload": str(user_id),
        "allow_comments": False,
        "allow_anonymous": False
    }

    response = requests.post(url, json=data, headers=headers)
    result = response.json()

    print("🔴 CryptoBot API Response:", json.dumps(result, indent=4))  # Debugging

    if result.get("ok"):
        pay_url = result["result"]["pay_url"]
        message = await callback.message.answer(
            f"✅ Click below to pay **${cost}** for **{amount} generations**:\n\n[💰 Pay with Crypto]({pay_url})",
            parse_mode="Markdown"
        )

        # ✅ Store message ID for deletion later
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Check Payment Status", callback_data=f"check_payment_{message.message_id}")]
            ]
        )
        await message.edit_reply_markup(reply_markup=keyboard)  # Update message with button

    else:
        error_message = result.get("error", "Unknown error")
        await callback.message.answer(f"❌ Failed to create payment. Reason: {error_message}")


# ================================
# 🔄 CHECK PAYMENT STATUS
# ================================
@router.callback_query(F.data.startswith("check_payment_"))
async def check_payment_status(callback: CallbackQuery):
    message_id = int(callback.data.split("_")[-1])  # Extract original message ID to delete it
    url = "https://pay.crypt.bot/api/getInvoices"
    headers = {"Crypto-Pay-API-Token": CRYPTO_BOT_API}

    response = requests.get(url, headers=headers)
    result = response.json()

    if result.get("ok"):
        invoices = result["result"]["items"]
        for invoice in invoices:
            payment_id = invoice["invoice_id"]  # Unique payment ID
            user_id = callback.from_user.id

            # 🔴 Prevent duplicate processing
            if database.is_payment_processed(payment_id):
                await callback.message.answer("⚠ This payment has already been processed.")
                return

            if invoice["status"] == "paid" and invoice["payload"] == str(user_id):
                try:
                    paid_amount = float(invoice["amount"])
                    amount_purchased = next((k for k, v in PAYMENT_PRICES.items() if v == paid_amount), 0)
                except ValueError:
                    amount_purchased = 0

                if amount_purchased:
                    # ✅ Delete the old "Check Payment" message
                    await callback.message.bot.delete_message(callback.message.chat.id, message_id)

                    # ✅ Mark the payment as processed before adding generation
                    database.insert_processed_payment(payment_id, user_id, amount_purchased)

                    # ✅ Add the purchased generations
                    database.add_generation(user_id, amount_purchased)
                    
                    # ✅ Delete the pending payment record
                    database.delete_pending_payment(payment_id)
                    
                    keyboard = InlineKeyboardMarkup(
                        inline_keyboard=[[InlineKeyboardButton(text="🔙 Back to Menu", callback_data="menu")]]
                    )
                    await callback.message.answer(f"✅ Payment received! {amount_purchased} generations added!", reply_markup=keyboard)
                    return

    await callback.message.answer("❌ No completed payments found for you.")

# ================================
# 🚀 BOT START
# ================================
async def main():
    dp.include_router(router)


    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
