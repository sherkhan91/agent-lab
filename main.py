import os
from unittest import result
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tools.weather import get_weather
from tools.currency import convert_currency
import json

load_dotenv()

client =  genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# response = client.models.generate_content(
#     model="gemini-3.5-flash-lite",
#     contents=""" 
#     Explain the difference between:
#     1. Conventional Python programming
#     2. An LLM
#     3. An AI agent

#     Use examples from Django backend development.
#     """,
#     config=types.GenerateContentConfig(
#         system_instruction="""
#         You are a senior Python software architect.

#         Explain technical concepts to experienced backend developers.
#         Use practical python examples.
#         Avoid unnecessary theoretical explanations.
#         """
#     )
    
# )
# print(response.text)

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)
MODEL = "gemini-3.5-flash-lite"

weather_tool = {
    "type": "function",
    "name": "get_weather",
    "description": "Get the current weather information for a given city",
    "parameters": {
        "type": "object",
        "properties": {
            "city": {
                "type": "string",
                "description": "Name of city"
            }
        },
        "required": ["city"]
    }
}


currency_tool = {
    "type": "function",
    "name": "convert_currency",
    "description": "give the amount and conversion rate and it gives back converted amount.",
    "parameters": {
        "type": "object",
        "properties": {
            "amount": {
                "type": "number",
                "description": "original amount"
            },
            "rate":{
                "type": "number",
                "description": "conversion rate"
            }
        },
        "required":["amount", "rate"]
    }
}


available_functions = {
    "get_weather": get_weather,
    "convert_currency": convert_currency
}

def execute_function(name, arguments):
    function = available_functions.get(name)

    if function is None:
        raise ValueError(f"Unknown function: {name}")
    
    return function(**arguments)


def ask_agent(user_message):
    interaction = client.interactions.create(
        model=MODEL,
        input=user_message,
        tools=[weather_tool, currency_tool]
    )
    for step in interaction.steps:
        if step.type == "function_call":
            print(f"\n Gemini requested a function: ")
            print("Function: ", step.name)
            print("Arguments: ", step.arguments)

            # Execute the function
            result = execute_function(
                step.name,
                step.arguments
            )
            print("\n Python function result")
            print(result)

            # send results to Gemini
            function_result = {
                "type": "function_result",
                "name": step.name,
                "call_id": step.id,
                "result": [
                    {
                        "type": "text",
                        "text": json.dumps(result)
                    }
                ]
            }

            # ask Gemini for processing the results
            final_interaction = client.interactions.create(
                model = MODEL,
                previous_interaction_id=interaction.id,
                input=[function_result],
                tools = [weather_tool, currency_tool]
            )

            return final_interaction.output_text

        
    return interaction.output_text

if __name__ == "__main__":
    while True:
        message = input("\n You")
        if message.lower() == "exit":
            break

        response = ask_agent(message)
        print("\n Gemini: ", response)