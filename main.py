from ollama import call_ollama
from tools import TOOL_FUNCTIONS
from schemas import tools_schemas
import sys

import re
import json

def main():

    if len(sys.argv) > 1:
            user_query = " ".join(sys.argv[1:])
    else:
        print("Please try again and provide a prompt to use.\n")
        sys.exit(1)

    print("\n[SYSTEM]")

    for tool in TOOL_FUNCTIONS.keys():
        print(f"  ○ {('Tool: ' + tool).ljust(45, '.')} [LOADED]")
    print()

    print(f'[PROMPT]\n{user_query}\n')
    messages = [{'role' : 'user' , 'content' : user_query}]

    # initial payload
    payload = {
        "model" : "gemma3-1b-tools",
        "messages" :  messages,
        'tools' : tools_schemas,
        'stream' : False
    }

    print("[EXECUTION]")
    print("  ● Querying model...\n")

    try:
        response_data = call_ollama(payload)
    except Exception as e:
        print(f"    └─ [ERROR] Error calling Ollama API: {e}")
        return
        
    message = response_data.get('message', {})
    content = message.get("content", "")
    
    # Check for manual tool calls in tags like <tool_call>...</tool_call>
    tool_calls = message.get("tool_calls", [])
    
    if not tool_calls:
        # 1. Try to find content inside <tool_call> tags
        matches = re.findall(r'<tool_call>(.*?)</tool_call>', content, re.DOTALL)
        if not matches and "<tool_call>" in content:
             # Try without closing tag if model is lazy
             matches = re.findall(r'<tool_call>(.*)', content, re.DOTALL)
        
        # 2. If no tags found, try to find JSON blocks (common in smaller models)
        if not matches:
            matches = re.findall(r'```json\s*(.*?)\s*```', content, re.DOTALL)
            
        # 3. If still no matches, try to find any raw JSON-like structure
        if not matches:
             matches = re.findall(r'(\{\s*"name":\s*".*?"\s*,\s*"arguments":\s*\{.*?\}\s*\})', content, re.DOTALL)
             
        for match in matches:
            try:
                # Clean up the match (remove any trailing markdown tags if present)
                clean_match = re.sub(r'</tool_call>.*', '', match, flags=re.DOTALL).strip()
                call_data = json.loads(clean_match)
                
                # Normalize function names (hallucination correction)
                fname = call_data.get("name")
                if fname == "get_weather": fname = "get_current_weather"
                if fname == "get_time": fname = "get_current_time"
                
                tool_calls.append({
                    "function": {
                        "name": fname,
                        "arguments": call_data.get("arguments")
                    }
                })
            except:
                pass

    # Check if the model decided to call tools
    if tool_calls:
        print("[TOOL EXECUTION]")

        # Add the model's tool calls to the chat history if it was native
        if "tool_calls" in message:
            messages.append(message)
        else:
            # If manual, we simulate the assistant's message with tool calls
            messages.append({"role": "assistant", "content": content, "tool_calls": tool_calls})

        # Execute each tool call
        num_tools = len(tool_calls)
        for i, tool_call in enumerate(tool_calls):
            function_name = tool_call["function"]["name"]
            arguments = tool_call["function"]["arguments"]

            # Formatting variables for the ASCII tree
            is_first = (i == 0)
            is_last = (i == num_tools - 1)

            if num_tools == 1:
                branch_char = "└──"
                child_pipe = "    "
            elif is_first:
                branch_char = "┌──"
                child_pipe = "│   "
            elif is_last:
                branch_char = "└──"
                child_pipe = "    "
            else:
                branch_char = "├──"
                child_pipe = "│   "

            # Format arguments safely for display
            args_str = ", ".join(f"{k}='{v}'" if isinstance(v, str) else f"{k}={v}" for k, v in arguments.items())

            print(f"  {branch_char} Calling: {function_name}")
            print(f"  {child_pipe}├─ Args: {args_str}")

            if function_name in TOOL_FUNCTIONS:
                func = TOOL_FUNCTIONS[function_name]
                try:
                    # Call the actual Python function with the provided arguments
                    result = func(**arguments)

                    # Clean up multi-line returns so they indent nicely within the tree
                    formatted_result = str(result).replace('\n', f'\n  {child_pipe}   ')
                    print(f"  {child_pipe}└─ Result: {formatted_result}")

                    # Add the tool response to messages history
                    messages.append({
                        "role": "tool",
                        "content": str(result),
                        "name": function_name
                    })
                except TypeError as e:
                    print(f"  {child_pipe}└─ [ERROR] calling function: {e}")
            else:
                print(f"  {child_pipe}└─ [ERROR] Unknown function: {function_name}")

            if not is_last:
                print("  │")

        # Send the tool results back to the model to get the final answer
        print("\n[EXECUTION]")
        print("  ● Synthesizing results...\n")
        payload["messages"] = messages

        try:
            final_response_data = call_ollama(payload)
            print("[RESPONSE]")
            print(final_response_data.get("message", {}).get("content", "")+"\n")
        except Exception as e:
            print(f"    └─ [ERROR] Error calling Ollama API for final response: {e}")

    else:
        # The model answered directly without using any tools
        print("[RESPONSE]")
        print(content+"\n")

if __name__ == "__main__":
    main()