from dotenv import load_dotenv
from openai import OpenAI
import os
import gradio as gr
import json
import chat_tools

load_dotenv()

pushover_user = os.getenv("PUSHOVER_USER")
pushover_token = os.getenv("PUSHOVER_TOKEN")
pushover_url = "https://api.pushover.net/1/messages.json"
openrouter_base_url = "https://openrouter.ai/api/v1"
openrouter_api_key = os.getenv("OPENROUTER_API_KEY")


open_router_client = OpenAI(base_url= openrouter_base_url, api_key= openrouter_api_key)



def handle_tool_calls(tool_calls):
    results = []
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        print(f"Tool called: {tool_name}", flush=True)
        tool = getattr(chat_tools, tool_name, None)
        result = tool(**arguments) if tool else "No tool found"
        results.append({"role": "tool","content": json.dumps(result),"tool_call_id": tool_call.id})
    return results

def chat(message, history):
    messages = [{"role": "system", "content": "You are a chat app with tools"}] + history + [{"role": "user", "content": message}]
    response = open_router_client.chat.completions.create(model="openai/gpt-4o-mini", messages=messages, tools=chat_tools.tools, max_tokens=2024)
    while response.choices[0].finish_reason=="tool_calls":
        message = response.choices[0].message
        tool_calls = message.tool_calls
        results = handle_tool_calls(tool_calls)
        messages.append(message)
        messages.extend(results)
        response = open_router_client.chat.completions.create(model="openai/gpt-4o-mini", messages=messages, tools=chat_tools.tools, max_tokens=2024)
    return response.choices[0].message.content

if __name__ == "__main__":
    gr.ChatInterface(chat).launch(inbrowser=True)