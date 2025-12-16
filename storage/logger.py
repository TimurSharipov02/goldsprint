import time


class Logger:
    def __init__(self, file_path=None):
        self.file_path = file_path

    def log(self, level, message):
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] {level.upper():6} | {message}"
        print(line)

        if self.file_path:
            with open(self.file_path, "a", encoding="utf-8") as f:
                f.write(line + "\n")
