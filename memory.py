import os
import json
from datetime import datetime
from ollama_client import ask_ollama  # используем Ollama для извлечения фактов


class Memory:

    def __init__(self, file="memory.json"):
        self.file = file
        self.facts = []
        self.load_memory()

    def load_memory(self):
        """Загружаем память из файла"""
        if os.path.exists(self.file):
            try:
                with open(self.file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        self.facts = data
                    else:
                        print(f"Внимание: файл {self.file} содержит не список. Инициализируем пустым списком.")
                        self.facts = []
            except json.JSONDecodeError:
                print(f"Ошибка чтения файла {self.file}. Инициализируем пустым списком.")
                self.facts = []
        else:
            self.facts = []

    def add_fact(self, text, tag="FACT"):
        """Добавляем факт с тегом и временем"""
        timestamp = datetime.now().isoformat()

        # Пробуем извлечь только факты через ИИ
        try:
            prompt = f"Извлеки ключевые факты из следующего текста в краткой форме:\n{text}"
            facts_text = ask_ollama(prompt)  # Ollama возвращает текст с фактами
            if not facts_text:
                facts_text = text  # если ничего не выделилось — сохраняем как есть
        except Exception as e:
            print(f"Ошибка извлечения фактов: {e}")
            facts_text = text

        self.facts.append({
            "tag": tag,
            "content": facts_text,
            "timestamp": timestamp
        })
        self._save()

    def recall(self, n=10, tags=None):
        """Возвращаем последние n фактов, можно фильтровать по тегам"""
        if tags is not None:
            if isinstance(tags, str):
                tags = [tags]
            elif not isinstance(tags, list):
                print(f"Внимание: tags должен быть строкой или списком. Получен: {type(tags)}")
                tags = None

        filtered = [f for f in self.facts if tags is None or f.get("tag") in tags]

        # Используем .get('timestamp', 'нет времени'), чтобы не было KeyError
        return "\n".join(f"{f.get('timestamp', 'нет времени')}: {f.get('content', '')}" for f in filtered[-n:])

    def _save(self):
        """Сохраняем факты в файл"""
        try:
            with open(self.file, "w", encoding="utf-8") as f:
                json.dump(self.facts, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Ошибка сохранения файла: {e}")

    def debug_info(self):
        """Выводит отладочную информацию о памяти"""
        print(f"Всего фактов: {len(self.facts)}")
        for i, fact in enumerate(self.facts):
            print(f"{i}: {fact}")

    def add_user_profile(self, key, value):
        self.add_fact(f"{key}: {value}", tag="USER_PROFILE")