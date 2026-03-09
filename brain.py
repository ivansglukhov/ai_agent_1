from ollama_client import ask_ollama
from code_analyzer import CodeAnalyzer
import os


class EmotionalAnalyzer:
    def analyze_mood(self, text):
        """Анализ эмоциональной окраски текста"""
        prompt = f"""
        Проанализируй эмоциональный тон этого текста. Верни краткое описание:
        Текст: {text}
        """
        return ask_ollama(prompt)


class Brain:
    def __init__(self, self_model, memory):
        self.self_model = self_model
        self.memory = memory
        self.emotional_analyzer = EmotionalAnalyzer()
        self.code_analyzer = CodeAnalyzer()

    def think(self, user_input):
        # Проверяем команды анализа кода
        if user_input.lower() in ['/analyze', '/code', 'оцени код']:
            return self.analyze_code_interactive()

        # извлекаем ключевой факт
        fact = self.extract_fact(user_input)
        self.memory.add_fact(fact, tag="FACT")
        self.memory.add_fact(user_input, tag="USER")

        context = self.memory.recall(tags=["FACT", "USER"])

        prompt = f"""
Ты ИИ-агент с самосознанием.

САМОСОЗНАНИЕ:
{self.self_model.describe()}

ИЗВЛЕЧЁННЫЕ ФАКТЫ ИЗ ПАМЯТИ:
{context}

СООБЩЕНИЕ ПОЛЬЗОВАТЕЛЯ:
{user_input}

Думай только на русском, извлекай важные факты и отвечай содержательно.
"""
        answer = ask_ollama(prompt)

        # Анализ настроения ответа
        try:
            mood_analysis = self.emotional_analyzer.analyze_mood(answer)
            self.memory.add_fact(f"Настроение ответа: {mood_analysis}", tag="MOOD")
        except Exception as e:
            print(f"Ошибка анализа настроения: {e}")

        self.memory.add_fact(answer, tag="AGENT")
        return answer

    def reflect(self):
        memory = self.memory.recall(tags=["FACT", "USER", "AGENT"])

        prompt = f"""
Ты ИИ-агент. Проанализируй свою память:

SELF
{self.self_model.describe()}

RECENT MEMORY
{memory}

Что нового ты узнал? Как это может повлиять на твои цели или настроение?
Дай короткий вывод на русском.
"""
        reflection = ask_ollama(prompt)
        self.memory.add_fact(reflection, tag="REFLECTION")

        # обновляем состояние агента
        if "настроение" in reflection.lower():
            self.self_model.data["mood"] = reflection
            self.self_model.save()

        return reflection

    def extract_fact(self, user_input):
        """Извлекает ключевые факты из сообщения пользователя"""
        prompt = f"""
Сообщение пользователя: {user_input}

Извлеки ключевые факты, кратко, на русском, одну мысль на строку.
"""
        fact = ask_ollama(prompt)
        return fact

    def analyze_code_interactive(self):
        """Интерактивный анализ кода"""
        files = self.code_analyzer.list_files()

        if not files:
            return "В проекте не найдено Python файлов."

        # Формируем список файлов для показа
        file_list = "\n".join([f"{i + 1}. {file}" for i, file in enumerate(files)])

        # Сохраняем список файлов для последующего выбора
        self._available_files = files

        return f"""
🏗️ **Анализатор кода активирован**

Найденные Python файлы:
{file_list}

Введи номер файла для анализа (1-{len(files)}) или 'all' для анализа всей структуры проекта.
Пример: '3' или 'all'
"""

    def analyze_specific_file(self, file_index):
        """Анализирует конкретный файл"""
        if not hasattr(self, '_available_files'):
            return "Сначала запустите команду /analyze"

        try:
            if file_index.lower() == 'all':
                return self.code_analyzer.analyze_project_structure()

            index = int(file_index) - 1
            if 0 <= index < len(self._available_files):
                filepath = self._available_files[index]

                # Добавляем отладочную информацию
                print(f"Пытаюсь прочитать файл: {filepath}")
                print(f"Текущая директория: {os.getcwd()}")
                print(f"Полный путь: {os.path.abspath(filepath)}")

                code_content = self.code_analyzer.read_file(filepath)

                print(f"Результат чтения: {len(code_content)} символов")

                if "Ошибка чтения" in code_content:
                    return f"❌ Не могу прочитать файл {filepath}: {code_content}"

                analysis = self.code_analyzer.analyze_code(filepath, code_content)
                return f"📊 **Анализ файла {filepath}:**\n\n{analysis}"
            else:
                return f"❌ Неверный номер файла. Доступно: 1-{len(self._available_files)}"
        except ValueError:
            return "❌ Введи число или 'all'"

        user_input = "Добавь задачу: купить хлеб"

        if "добавь задачу" in user_input.lower():
            task = user_input.split(":", 1)[1].strip()
            response = domovod.add_task(task)
        elif "список задач" in user_input.lower():
            response = domovod.list_tasks()
        elif "добавь в покупки" in user_input.lower():
            item = user_input.split(":", 1)[1].strip()
            response = domovod.add_shopping_item(item)
        elif "рецепт" in user_input.lower():
            # пример: "найди рецепт с молоком и яйцами"
            ingredients = [i.strip() for i in user_input.lower().replace("найди рецепт с", "").split("и")]
            response = domovod.find_recipes(ingredients=ingredients)
        else:
            response = "Не знаю такой команды"

        return ask_ollama(prompt)
