# Gemma 3 Tool Calling & Chat

A Python-based demonstration of tool-calling (function calling) and general chat capabilities using the **Gemma 3 (1B)** model via Ollama. This project enables a local LLM to interact with the real world by fetching weather data, current time across timezones, and currency conversion rates through external APIs, while still maintaining conversational abilities.

## Project Overview

The project provides a CLI interface where users can ask questions that require real-time information or just engage in general conversation. The system identifies when a tool is needed (even for models that don't natively support the Ollama Tools API), executes the corresponding Python function, and feeds the result back to the model to generate a final informed response.

### Key Technologies
- **Language:** Python 3 (Standard Library only, no `pip install` required).
- **LLM Runner:** [Ollama](https://ollama.com/) with a custom **Gemma 3 (1B)** Modelfile.
- **External APIs:**
    - [Open-Meteo](https://open-meteo.com/) for weather data.
    - [TimeAPI.io](https://timeapi.io/) for timezone-aware time.
    - [Exchangerate-API](https://www.exchangerate-api.com/) for currency conversion.

## Project Structure

- `main.py`: The central orchestrator. Handles chat history, robust tool-call parsing (native + manual), and execution flow visualization.
- `ollama.py`: A lightweight wrapper around `urllib.request` to communicate with the local Ollama API.
- `schemas.py`: JSON Schema definitions for the available tools.
- `tools.py`: Python implementations of the functions (`get_current_weather`, `get_current_time`, `convert_currency`).
- `Gemma3-1b-ToolModelfile`: Custom Modelfile to enable tool-calling logic for the Gemma 3 model.

## Building and Running

### Prerequisites
1.  **Ollama:** Install Ollama from [ollama.com](https://ollama.com/).
2.  **Base Model:** Pull Gemma 3 1B:
    ```bash
    ollama pull gemma3:1b
    ```
3.  **Create Custom Model:** Build the tool-enabled version:
    ```bash
    ollama create gemma3-1b-tools -f Gemma3-1b-ToolModelfile
    ```

### Running the Project
Execute the main script followed by your query in quotes:

**Tool Calling:**
```bash
python3 main.py "What is the weather in Tokyo and the current time in London?"
```

**General Chat:**
```bash
python3 main.py "Tell me a short joke about robots."
```

## Development Conventions

- **Zero Dependencies:** The project avoids external Python packages, opting for built-in modules like `urllib.request`, `re`, and `json` to ensure portability.
- **Robust Parsing:** `main.py` includes a regex-based parser to handle models that output tool calls as tags (`<tool_call>`) or raw JSON blocks.
- **Execution Visualization:** Uses ASCII branching to visualize the tool calling process in the terminal.
