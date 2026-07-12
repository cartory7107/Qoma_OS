class TaskQueue:

    def __init__(self):
        self.tasks = []

    def add(self, task):
        self.tasks.append(task)

    def get_next(self):
        if self.tasks:
            return self.tasks.pop(0)
        return None

    def is_empty(self):
        return len(self.tasks) == 0