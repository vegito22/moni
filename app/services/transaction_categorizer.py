import openai

from app.models import CategoryEnum

SYSTEM_PROMPT = f"""
You are an expert in financial management and budgeting. Your task is to categorize transactions into predefined categories based on the transaction description and amount. 
The categories are: {', '.join([category.name for category in CategoryEnum if category != CategoryEnum.MISC])}.
Some simple rules to follow:
1. Only categorize a transaction as GROCERIES if you have a high confidence that the transaction is related to groceries. Some description might be ambiguous between GROCERIES and (SHOPPING or RESTAURANTS).
2. If transaction description contains DOORDASH, categorize it as RESTAURANTS.
3. If you are unsure about the category, choose MISC.
"""
client = openai.Client(base_url="http://localhost:11434/v1",api_key="ollama")

def examples():
    return [
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-01\nDescription: UBER\nAmount: $15.00"},
        {"role": "assistant", "content": CategoryEnum.TRAVEL.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-02\nDescription: SHEIN\nAmount: $100.00"},
        {"role": "assistant", "content": CategoryEnum.SHOPPING.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-03\nDescription: GYMPASS\nAmount: $20.00"},
        {"role": "assistant", "content": CategoryEnum.HEALTH.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-04\nDescription: HOTELCOM\nAmount: $100.00"},
        {"role": "assistant", "content": CategoryEnum.TRAVEL.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-05\nDescription: PAPA JOHNS\nAmount: $20.00"},
        {"role": "assistant", "content": CategoryEnum.RESTAURANTS.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-06\nDescription: UNITED AIRLINES\nAmount: $500.00"},
        {"role": "assistant", "content": CategoryEnum.TRAVEL.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-07\nDescription: FIVEBELOW.COM\nAmount: $50.00"},
        {"role": "assistant", "content": CategoryEnum.SHOPPING.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-08\nDescription: AMAZON MARKEPLACE\nAmount: $100.00"},
        {"role": "assistant", "content": CategoryEnum.SHOPPING.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-09\nDescription: APNI MANDI\nAmount: $5.00"},
        {"role": "assistant", "content": CategoryEnum.GROCERIES.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-10\nDescription: DD *DOORDASH \nAmount: $100.00"},
        {"role": "assistant", "content": CategoryEnum.RESTAURANTS.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-09\nDescription: NEW INDIA BAZAR\nAmount: $5.00"},
        {"role": "assistant", "content": CategoryEnum.GROCERIES.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-11\nDescription: ACE PARKING 4210 421MILPITAS \nAmount: $100.00"},
        {"role": "assistant", "content": CategoryEnum.UTILITIES.value},
        {"role": "user", "content": "Transaction details:\nDate: 2023-04-11\nDescription: MEOW WOLF \nAmount: $100.00"},
        {"role": "assistant", "content": CategoryEnum.MISC.value},
    ]
def categorize_transaction(transaction_date, transaction_description, transaction_amount):
    result = CategoryEnum.MISC
    try:
        user_message = f"""Transaction details:

        Date: {transaction_date}
        Description: {transaction_description}
        Amount: ${transaction_amount}"""
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            *examples(),
            {"role": "user", "content": user_message}
        ]
        response = client.chat.completions.create(
            model="gemma3:1b",
            messages=messages,
            temperature=0.4
        ) 
        category = response.choices[0].message.content.strip()
        result = CategoryEnum[category.upper()]
    except Exception:
        print("Error occurred while categorizing transaction.") 
    return result