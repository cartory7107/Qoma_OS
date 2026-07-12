from tasks.queue import TaskQueue
from tasks.task import Task

queue = TaskQueue()

queue.add(
    Task(
        task_type="chat",
        description="Hello"
    )
)

print(queue.get_next())