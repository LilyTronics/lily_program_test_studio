"""
Base class for a task of a process.
"""

from abc import ABC
from abc import abstractmethod
from typing import final


class TaskBase(ABC):

    name = ""
    abort_process_on_fail = False

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        # Process name
        if cls.name is TaskBase.name or not cls.name:
            raise ValueError(
                f"(Task) Task name is not set in task {cls.__name__}"
            )
        if not isinstance(cls.name, str):
            raise ValueError(
                f"(Task) Task name is not a string in task {cls.__name__}"
            )
        # Abort process on fail
        if not isinstance(cls.abort_process_on_fail, bool):
            raise ValueError(
                f"(Task) Abort process on fail is not a bool in task {cls.__name__}"
            )

    @abstractmethod
    def run(self, item_data, task_index):
        pass

    ##########
    # Public #
    ##########

    @final
    def fail_if(self, expression, message):
        if expression:
            raise Exception(message)


if __name__ == "__main__":

    from tests.unit_tests.processes_tests.task_base_test import TaskBaseTest

    TaskBaseTest().run()
