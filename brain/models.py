from enum import Enum


class AIModel(Enum):
    GLM_5_1 = "glm-5.1"

    @classmethod
    def default(cls):
        return cls.GLM_5_1