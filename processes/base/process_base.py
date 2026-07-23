"""
Base class for a process.
"""

import math
import threading
import time
import traceback

from abc import ABC
from typing import final

from processes.base.task_base import TaskBase


class ProcessBase(ABC):

    # Properties to set in the derived class
    name = ""
    n_serials_parallel = 1
    tasks = []

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        # Process name
        if cls.name is ProcessBase.name or not cls.name:
            raise ValueError(
                f"(Process) Process name is not set in process {cls.__name__}"
            )
        if not isinstance(cls.name, str):
            raise ValueError(
                f"(Process) Process name is not a string in process {cls.__name__}"
            )
        # Number of serials in parallel
        if not isinstance(cls.n_serials_parallel, int):
            raise ValueError(
                f"(Process) Number of serials parallel is not an integer in process {cls.__name__}"
            )
        # Number of serials in parallel
        if cls.n_serials_parallel < 1:
            raise ValueError(
                "(Process) Number of serials parallel is not greater or equal to 1 "
                f"in process {cls.__name__}"
            )
        # Tasks
        if not isinstance(cls.tasks, list):
            raise ValueError(
                f"(Process) Tasks is not a list in process {cls.__name__}"
            )
        if len(cls.tasks) == 0:
            raise ValueError(
                f"(Process) No tasks for process {cls.__name__}"
            )
        if not all(isinstance(x, TaskBase) for x in cls.tasks):
            raise ValueError(
                f"(Process) Not all tasks are derived from TaskBase for process {cls.__name__}"
            )

    def __init__(self, work_order):
        self.work_order = work_order

    ###########
    # Private #
    ###########

    def _run_tasks(self, item, stop_event, log_traceback):
        logger = item["logger"]
        logger.info(f"Run process: {self.name}")
        logger.info(f"Run tasks for: {item["serial_number"]}")
        process_duration = 0
        n_tasks_passed = 0
        n_tasks_failed = 0
        abort = False
        n_tasks_not_run = len(self.tasks)
        item["result"].init_end_result(n_tasks_not_run)
        for task in self.tasks:
            index = item["result"].add_task_result(task.name)
            task_start = time.time()
            status = "not run"
            message = ""
            item["serial_result_callback"](item["result"])
            logger.info(f"Run task: {task.name}")
            try:
                task.run(item, index)
                logger.info("Task passed")
                status = "passed"
                n_tasks_passed += 1
                logger.info(f"Task {task.name}: {status}")
            except Exception as e:
                status = "failed"
                n_tasks_failed += 1
                message = str(e)
                logger.error(f"Task {task.name}: {status}")
                logger.error(f"Error: {message}")
                if log_traceback:
                    logger.error(traceback.format_exc().strip())
                abort = task.abort_process_on_fail
            task_duration = math.ceil(time.time() - task_start)
            process_duration += task_duration
            item["result"].update_task_result(index, status, task_duration, message)
            n_tasks_not_run -= 1
            item["result"].update_end_result(
                "in progress", process_duration, n_tasks_passed, n_tasks_failed, n_tasks_not_run
            )
            item["serial_result_callback"](item["result"])
            if stop_event.is_set() or abort:
                break
        end_result = "passed" if n_tasks_passed == len(self.tasks) else "failed"
        item["result"].update_end_result(
            end_result, process_duration, n_tasks_passed, n_tasks_failed, n_tasks_not_run
        )
        item["serial_result_callback"](item["result"])

    ##########
    # Public #
    ##########

    @final
    def get_class_name(self):
        return self.__class__.__name__

    @final
    def run(self, batch, stop_event, log_traceback=False):
        threads = []
        for item in batch:
            t = threading.Thread(
                target=self._run_tasks, args=(item, stop_event, log_traceback), daemon=True
            )
            t.start()
            threads.append(t)

        while len([t for t in threads if t.is_alive()]) > 0:
            if stop_event.is_set():
                break
            time.sleep(0.1)


if __name__ == "__main__":

    from tests.unit_tests.processes_tests.process_base_test import ProcessBaseTest

    ProcessBaseTest().run()
