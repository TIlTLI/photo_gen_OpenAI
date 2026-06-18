import requests
import json
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
import database
from os import getenv
from dotenv import load_dotenv


load_dotenv()
CRYPTO_BOT_API = getenv("CRYPTO_BOT_API")  # Get API token from .env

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
                    database.mark_payment_as_processed(payment_id, user_id, amount_purchased)

                    # ✅ Add the purchased generations
                    database.add_generation(user_id, amount_purchased)

                    keyboard = InlineKeyboardMarkup(
                        inline_keyboard=[[InlineKeyboardButton(text="🔙 Back to Menu", callback_data="menu")]]
                    )
                    await callback.message.answer(f"✅ Payment received! {amount_purchased} generations added!", reply_markup=keyboard)
                    return

    await callback.message.answer("❌ No completed payments found for you.")


