class Tool:

    name = "tool"
    description = ""

    def execute(self, **kwargs):
        raise NotImplementedError(
            "Tool must implement execute()"
        )