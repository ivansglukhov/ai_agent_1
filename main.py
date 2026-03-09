from self_model import SelfModel
from memory import Memory
from brain import Brain
from domovod import Domovod

def main():
    self_model = SelfModel()
    memory = Memory()
    brain = Brain(self_model, memory)

    print("Agent started. Пиши 'exit' для выхода.")
    print("Команды: /analyze - анализ кода")

    while True:
        user_input = input("You: ")
        if user_input.lower() == "exit":
            break

        # Обработка выбора файла для анализа
        if hasattr(brain, '_available_files') and user_input.strip().isdigit() or user_input.lower() == 'all':
            answer = brain.analyze_specific_file(user_input)
            print("Agent:", answer)
            # Сбрасываем состояние после анализа
            if hasattr(brain, '_available_files'):
                delattr(brain, '_available_files')
            continue

        answer = brain.think(user_input)
        print("Agent:", answer)

        reflection = brain.reflect()
        print("\n[Reflection]:", reflection, "\n")

if __name__ == "__main__":
    main()
