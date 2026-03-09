from datetime import datetime
from ollama_client import ask_ollama

class Domovod:
    """
    Модуль "Бытовые Задачи и Рецепты" для агента.
    Хранит задачи, списки покупок и позволяет искать рецепты через ИИ.
    Интегрирован с памятью агента.
    """

    def __init__(self, memory):
        self.memory = memory
        # Загружаем прошлые задачи и покупки из памяти
        self.tasks = self._load_from_memory(tag="TASK")
        self.shopping_list = self._load_from_memory(tag="SHOPPING")

    def _load_from_memory(self, tag):
        """Загружает список элементов из памяти по тегу"""
        facts_text = self.memory.recall(n=1000, tags=tag)  # большой n, чтобы взять все
        items = []
        for line in facts_text.split("\n"):
            # line формат: timestamp: content
            parts = line.split(": ", 1)
            if len(parts) == 2:
                items.append(parts[1])
        return items

    # --- Задачи ---
    def add_task(self, task, due=None):
        timestamp = datetime.now().isoformat()
        entry = f"{task}" + (f" (к сроку {due})" if due else "")
        self.tasks.append(entry)
        self.memory.add_fact(entry, tag="TASK")
        return f"Задача добавлена: {entry}"

    def list_tasks(self):
        return self.tasks.copy()

    def complete_task(self, index):
        if 0 <= index < len(self.tasks):
            task = self.tasks.pop(index)
            self.memory.add_fact(f"Выполнена задача: {task}", tag="TASK")
            return f"Задача выполнена: {task}"
        return "Некорректный индекс задачи"

    # --- Список покупок ---
    def add_shopping_item(self, item):
        self.shopping_list.append(item)
        self.memory.add_fact(item, tag="SHOPPING")
        return f"Товар добавлен в список покупок: {item}"

    def list_shopping(self):
        return self.shopping_list.copy()

    # --- Рецепты ---
    def find_recipes(self, ingredients=None, max_calories=None, max_time=None):
        """
        Подбирает рецепты через Ollama по ингредиентам, калориям и времени приготовления.
        """
        prompt_parts = []
        if ingredients:
            prompt_parts.append(f"Ингредиенты: {', '.join(ingredients) if isinstance(ingredients, list) else ingredients}")
        if max_calories:
            prompt_parts.append(f"Максимум калорий: {max_calories}")
        if max_time:
            prompt_parts.append(f"Максимальное время приготовления: {max_time} минут")
        prompt = "Подбери рецепты по параметрам: " + "; ".join(prompt_parts)
        try:
            recipes = ask_ollama(prompt)
            return recipes if recipes else "Не удалось найти рецепты"
        except Exception as e:
            return f"Ошибка при поиске рецептов: {e}"