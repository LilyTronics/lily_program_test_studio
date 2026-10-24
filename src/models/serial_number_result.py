"""
Results for a serial number.
"""

import json

from src.models.time_converter import TimeConverter


class SerialNumberResult:

    def __init__(self, serial_number, work_order, timestamp, process):
        timestamp = TimeConverter.get_time_string(timestamp)
        self._data = {
            "serial_number": serial_number,
            "work_order": work_order,
            "timestamp": timestamp,
            "process": process,
            "end_result": {
                "status": "not run",
                "duration": "00:00:00",
                "total_tasks": 0,
                "tasks_passed": 0,
                "tasks_failed": 0,
                "tasks_not_run": 0,
                "passed_percentage": 0
            },
            "tasks": [],
            "measurements": []
        }

        self._task_data = {
            "name": "",
            "duration": "00:00:00",
            "status": "not run",
            "message": "task not run",
            "measurements": []
        }

        self._measurement_data = {
            "param_name": "",
            "limit_min": 0,
            "limit_max": 0,
            "actual_value": 0,
            "result": "failed"
        }

    ###########
    # Private #
    ###########

    def _add_measurement(self, index, param_name, limit_min, limit_max, actual_value, result):
        measurement = self._measurement_data.copy()
        measurement["param_name"] = param_name
        measurement["limit_min"] = limit_min
        measurement["limit_max"] = limit_max
        measurement["actual_value"] = actual_value
        measurement["result"] = result
        if index is None:
            self._data["measurements"].append(measurement)
        elif 0 <= index < len(self._data["tasks"]):
            self._data["tasks"][index]["measurements"].append(measurement)

    ##########
    # Public #
    ##########

    def export(self, filename):
        with open(filename, "w", encoding="utf-8") as fp:
            json.dump(self._data, fp, indent=2)

    def init_end_result(self, total_tasks):
        self._data["end_result"]["status"] = "in progress"
        self._data["end_result"]["total_tasks"] = total_tasks
        self._data["end_result"]["tasks_not_run"] = total_tasks

    def update_end_result(self, status, duration, tasks_passed, tasks_failed, tasks_not_run):
        duration = TimeConverter.create_duration_time_string(duration)
        self._data["end_result"]["status"] = status
        self._data["end_result"]["duration"] = duration
        self._data["end_result"]["tasks_passed"] = tasks_passed
        self._data["end_result"]["tasks_failed"] = tasks_failed
        self._data["end_result"]["tasks_not_run"] = tasks_not_run
        self._data["end_result"]["passed_percentage"] = (
            round(100 * tasks_passed / self._data["end_result"]["total_tasks"], 1)
        )

    def add_general_measurement(self, param_name, limit_min, limit_max, actual_value, result):
        self._add_measurement(None, param_name, limit_min, limit_max, actual_value, result)

    def add_task_result(self, name):
        task = self._task_data.copy()
        task["name"] = name
        task["status"] = "in progress"
        task["message"] = ""
        self._data["tasks"].append(task)
        return len(self._data["tasks"]) - 1

    def update_task_result(self, index, status, duration, message):
        if 0 <= index < len(self._data["tasks"]):
            duration = TimeConverter.create_duration_time_string(duration)
            self._data["tasks"][index]["status"] = status
            self._data["tasks"][index]["duration"] = duration
            self._data["tasks"][index]["message"] = message

    def add_task_measurement(self, index, param_name, limit_min, limit_max, actual_value, result):
        self._add_measurement(index, param_name, limit_min, limit_max, actual_value, result)

    def get_serial_number(self):
        return self._data["serial_number"]

    def get_tasks_results(self):
        return self._data["tasks"].copy()

    def get_end_status(self):
        return self._data["end_result"]["status"]

    def get_summary(self):
        return {
            "Serial number": self._data["serial_number"],
            "Work order": self._data["work_order"],
            "Timestamp": self._data["timestamp"],
            "Process": self._data["process"]
        }

        # "serial_number": serial_number,
        #     "work_order": work_order,
        #     "timestamp": timestamp,
        #     "process_name": process_name,
        #     "end_result": {
        #         "status": "not run",
        #         "duration": "00:00:00",
        #         "total_tasks": 0,
        #         "tasks_passed": 0,
        #         "tasks_failed": 0,
        #         "tasks_not_run": 0,
        #         "passed_percentage": 0
        #     },

if __name__ == "__main__":

    from tests.unit_tests.model_tests.serial_number_result_test import SerialNumberResultTest

    SerialNumberResultTest().run()
