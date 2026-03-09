import os
import json
from ollama_client import ask_ollama


class CodeAnalyzer:
    def __init__(self, project_root="."):
        self.project_root = project_root

    def list_files(self):
        """Возвращает список Python файлов в проекте"""
        python_files = []
        for root, dirs, files in os.walk(self.project_root):
            for file in files:
                if file.endswith('.py'):
                    relative_path = os.path.relpath(os.path.join(root, file), self.project_root)
                    python_files.append(relative_path)
        return python_files

    def read_file(self, filepath):
        """Читает содержимое файла"""
        # Используем абсолютный путь для надежности
        if not os.path.isabs(filepath):
            full_path = os.path.join(self.project_root, filepath)
        else:
            full_path = filepath

        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return f"Ошибка чтения файла: файл {full_path} не найден"
        except Exception as e:
            return f"Ошибка чтения файла {full_path}: {e}"

    def analyze_code(self, filepath, code_content):
        """Анализирует код с помощью ИИ"""
        prompt = f"""Проанализируй этот Python код:

    Файл: {filepath}
    Код:
    ```python
    {code_content}
    ```"""

        # Вызов Ollama через функцию ask_ollama
        try:
            result = ask_ollama(prompt)
            return result  # Возвращаем текст анализа
        except Exception as e:
            return f"Ошибка анализа кода: {e}"