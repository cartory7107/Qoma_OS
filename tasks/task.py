class Task:

    def __init__(
        self,
        task_type,
        action="",
        source="",
        destination="",
        target="",
        keyword="",
        description=""
    ):

        self.task_type = task_type
        self.action = action
        self.source = source
        self.destination = destination
        self.target = target
        self.keyword = keyword
        self.description = description

    def __repr__(self):

        return (
            f"Task("
            f"type={self.task_type}, "
            f"action={self.action}, "
            f"source={self.source}, "
            f"destination={self.destination}, "
            f"target={self.target}, "
            f"keyword={self.keyword}"
            f")"
        )