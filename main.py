import os
from unittest import result
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tools import calculator
from tools.weather import get_weather
from tools.currency import convert_currency
from tools.calculator import calculate
import json

load_dotenv()

client =  genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)
MODEL = "gemini-3.5-flash-lite"

weather_function = types.FunctionDeclaration(
    name="get_weather",
    description="Get weather information for a city",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "city": {"type": "string"}
        },
        "required": ["city"]
    }
)

currency_function = types.FunctionDeclaration(
    name="convert_currency",
    description="Convert an amount between currencies using the configured exchange rates.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "amount": {"type": "number"},
            "from_currency": {"type": "string"},
            "to_currency": {"type": "string"}
        },
        "required": [
            "amount",
            "from_frequency",
            "to_currency"
        ]
    }
)


calculator_function = types.FunctionDeclaration(
    name="calculate",
    description="Evaluate a mathematical expression.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "expression": {"type": "string"}
        },
        "required": ["expression"]
    }
)


available_functions = {
    "get_weather": get_weather,
    "convert_currency": convert_currency,
    "calculate": calculate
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