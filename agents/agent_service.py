
import ast
import json
import operator
from datetime import datetime

from groq import Groq
from config.settings import GROQ_API_KEY


# Connect to Groq
client = Groq(api_key=GROQ_API_KEY)

MODEL_NAME = "openai/gpt-oss-120b"


# ==========================================
# TOOL 1: CALCULATOR
# ==========================================

def calculator(expression):
    """Safely evaluate basic mathematical expressions."""

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp):
            operation = allowed_operators.get(type(node.op))
            if operation is None:
                raise ValueError("Unsupported mathematical operation.")

            return operation(
                evaluate(node.left),
                evaluate(node.right)
            )

        if isinstance(node, ast.UnaryOp):
            operation = allowed_operators.get(type(node.op))
            if operation is None:
                raise ValueError("Unsupported mathematical operation.")

            return operation(evaluate(node.operand))

        raise ValueError("Invalid mathematical expression.")

    try:
        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree.body)

        if isinstance(result, complex) or not isinstance(result, (int, float)):
            raise ValueError("Invalid calculation result.")

        return str(result)

    except Exception as error:
        return f"Calculation error: {error}"


# ==========================================
# TOOL 2: CURRENT DATE AND TIME
# ==========================================

def get_current_datetime():
    """Return the computer's current local date and time."""

    return datetime.now().astimezone().strftime(
        "%A, %d %B %Y, %I:%M:%S %p %Z"
    )


# ==========================================
# TOOL 3: WORD COUNTER
# ==========================================

def count_words(text):
    """Count words and characters in supplied text."""

    words = len(text.split())
    characters = len(text)

    return json.dumps({
        "words": words,
        "characters": characters
    })


# ==========================================
# AVAILABLE AGENT TOOLS
# ==========================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Calculate a mathematical expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression, such as 25 * 4"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_datetime",
            "description": "Get the current local date and time.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "count_words",
            "description": "Count words and characters in text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "Text to count"
                    }
                },
                "required": ["text"]
            }
        }
    }
]


# ==========================================
# TOOL EXECUTION
# ==========================================

def execute_tool(name, arguments):
    """Run an approved tool selected by the AI."""

    available_functions = {
        "calculator": calculator,
        "get_current_datetime": get_current_datetime,
        "count_words": count_words
    }

    function = available_functions.get(name)

    if function is None:
        return "Error: This tool is not available."

    try:
        return str(function(**arguments))
    except Exception as error:
        return f"Tool execution error: {error}"


# ==========================================
# MAIN AI AGENT
# ==========================================

def run_agent(task):
    """Let the AI decide when to use available tools."""

    if not task or not task.strip():
        return "Please enter a task for the AI Agent."

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful AI agent. Understand the user's task, "
                "use available tools when needed, and provide a clear final "
                "answer. Never claim a tool was used unless it was actually "
                "executed. Explain calculations clearly."
            )
        },
        {
            "role": "user",
            "content": task.strip()
        }
    ]

    try:
        # Allow up to five rounds of tool calls
        for _ in range(5):

            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                max_completion_tokens=2048
            )

            message = response.choices[0].message

            if not message.tool_calls:
                return message.content or "The agent returned no text."

            messages.append(message)

            for tool_call in message.tool_calls:
                function_name = tool_call.function.name
                arguments = json.loads(
                    tool_call.function.arguments or "{}"
                )

                tool_result = execute_tool(
                    function_name,
                    arguments
                )

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result
                })

        return "The agent reached its tool-call limit. Please try a simpler task."

    except Exception as error:
        return f"AI Agent error: {error}"
