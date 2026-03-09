import json
import os

class SelfModel:

    def __init__(self, file="self_model.json"):
        self.file = file

        if os.path.exists(file):
            try:
                with open(file, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:  # проверяем, что файл не пустой
                        self.data = json.loads(content)
                    else:
                        print(f"Файл {file} пустой. Используем данные по умолчанию.")
                        self._initialize_default_data()
            except (json.JSONDecodeError, Exception) as e:
                print(f"Ошибка чтения файла {file}: {e}. Используем данные по умолчанию.")
                self._initialize_default_data()
        else:
            self._initialize_default_data()
            self.save()

    def _initialize_default_data(self):
        """Инициализирует данные по умолчанию"""
        self.data = {
            "name": "EVA",
            "identity": "experimental cognitive agent",
            "goals": [
                "understand the user",
                "learn from conversations",
                "improve reasoning"
            ],
            "mood": "neutral"
        }

    def save(self):
        try:
            with open(self.file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Ошибка сохранения файла {self.file}: {e}")

    def describe(self):
        text = f"""
Name: {self.data['name']}
Identity: {self.data['identity']}
Goals: {', '.join(self.data['goals'])}
Mood: {self.data['mood']}
"""
        return text
