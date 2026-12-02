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
            "from_currency",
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


agent_tools = types.Tool(
    function_declarations=[
        weather_function,
        currency_function,
        calculator_function
    ]
)

available_functions = {
    "get_weather": get_weather,
    "convert_currency": convert_currency,
    "calculate": calculate
}

def execute_tool(name, arguments):
    function = available_functions.get(name)

    if function is None:
        raise ValueError(f"Unknown function: {name}")
    try:
        print(f"\n [TOOL] {name}")
        print(f"[ARGS] {arguments}")

        result = function(**arguments)

        print(f"[RESULT]: {result}")
        return result
    except Exception as exc:
        return {
            "success": False,
            "error": str(exc)
        } 
        

def ask_agent(user_message):

    conversation = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=user_message)
            ]
        )
    ]

    max_iterations = 6
    
    for iteration in range(max_iterations):
        print(f"\n --- Agent iteration {iteration + 1} ---")
        response = client.models.generate_content(
            model=MODEL,
            contents=conversation,
            config=types.GenerateContentConfig(
                tools=[agent_tools],
                system_instruction="""
                You are a helpful IT assistant.

                You have access to weather, currency
                conversion and calculator tools.

                Use the appropriate tool when needed.

                Use the calculator for arithmetic rather
                than doing calculations mentally.

                When a task depends on a previous tool
                result, use that actual result.

                Never invent tool execution results.
                Clearly explain when a tool fails.
                """
            )
        )

        function_calls =  response.function_calls or []
        # No more tools requested.
        # Agent has completed its response.

        if not function_calls:
            print("\n [AGENT FINISHED]")
            return response.text

        # Preserve agent's function call response.
        conversation.append(
            response.candidates[0].content
        )

        # Execute all requested functions.
        function_response_parts = []
        for function_call in function_calls:
            result = execute_tool(
                function_call.name,
                dict(function_call.args)
            )

            function_response_parts.append(
                types.Part.from_function_response(
                    name=function_call.name,
                    response={
                        "result": result
                    }
                )
            )

        # Send tool results back as a user turn (Gemini rejects role="tool").
        conversation.append(
            types.Content(
                role="user",
                parts=function_response_parts
            )
        )

    return "Agent stopped: maximum iterations reached."

if __name__ == "__main__":
    while True:
        message = input("\n You:  ")
        if message.lower() == "exit":
            break

        response = ask_agent(message)
        print("\n Gemini: ", response)