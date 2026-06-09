# main.py
import os
import sys

from agent import Agent
from prompts import SYSTEM_PROMPT

# Modèle Ollama : llama4 par défaut, surchargé par la variable d'env OLLAMA_MODEL
# ou par le 1er argument CLI (ex. `python main.py mistral`).
MODEL = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("OLLAMA_MODEL", "llama4")


def main():
    agent = Agent(model=MODEL, system_prompt=SYSTEM_PROMPT)
    print(f"Assistant local prêt (modèle : {MODEL}). Tape 'exit' pour quitter.")

    while True:
        try:
            user_input = input("\n> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if user_input.lower() in {"exit", "quit"}:
            break
        response = agent.run(user_input)
        print(f"\n🤖 {response}")


if __name__ == "__main__":
    main()
