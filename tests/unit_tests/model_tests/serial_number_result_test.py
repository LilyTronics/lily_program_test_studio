"""
Unit test for the serial number result.
"""

import json
import os
import time

from src.models.serial_number_result import SerialNumberResult
from src.models.time_converter import TimeConverter
from tests.lib.test_suite import TestSuite


class SerialNumberResultTest(TestSuite):

    _serial_result = None

    def _export_and_read_back(self):
        output_filename = os.path.join(self.temp_folder, "result.json")
        self.log.debug("Export results and read back from the file")
        self._serial_result.export(output_filename)
        json_data = json.load(open(output_filename, "r", encoding="utf-8"))
        os.remove(output_filename)
        return json_data

    def test_initial_results(self):
        timestamp = int(time.time())

        general_data = {
            "serial_number": "SNR001",
            "work_order": "WO-0001",
            "timestamp": TimeConverter.get_time_string(timestamp),
            "process_name": "unit test"
        }

        end_result = {
            "status": "not run",
            "duration": "00:00:00",
            "total_tasks": 0,
            "tasks_passed": 0,
            "tasks_failed": 0,
            "tasks_not_run": 0,
            "passed_percentage": 0,
        }

        self.log.debug("Initialize results")
        self._serial_result = SerialNumberResult(
            general_data["serial_number"],general_data["work_order"],
            timestamp, general_data["process_name"]
        )
        json_data = self._export_and_read_back()

        self.log.debug("Check generic data")
        for key, value in general_data.items():
            self.log.debug(f"{key}: {json_data[key]}")
            self.fail_if(json_data[key] != value, f"Invalid JSON data, expected {value}")

        self.log.debug("Check end result")
        for key, value in end_result.items():
            self.log.debug(f"{key}: {json_data["end_result"][key]}")
            self.fail_if(json_data["end_result"][key] != value,
                         f"Invalid JSON data, expected {value}")

        self.log.debug(f"Tasks: {json_data["tasks"]}")
        self.fail_if(json_data["tasks"] != [], "Tasks must be an empty list")

        self.log.debug(f"Measurements: {json_data["measurements"]}")
        self.fail_if(json_data["measurements"] != [], "Measurements must be an empty list")

    def test_end_result(self):
        end_result = {
            "status": "in progress",
            "duration": "00:00:00",
            "total_tasks": 5,
            "tasks_passed": 0,
            "tasks_failed": 0,
            "tasks_not_run": 5,
            "passed_percentage": 0,
        }

        self._serial_result.init_end_result(5)
        json_data = self._export_and_read_back()

        self.log.debug("Init end result")
        for key, value in end_result.items():
            self.log.debug(f"{key}: {json_data["end_result"][key]}")
            self.fail_if(json_data["end_result"][key] != value,
                         f"Invalid JSON data, expected {value}")

        self.log.debug("Update end result")
        duration = 210
        end_result["status"] = "failed"
        end_result["duration"] = TimeConverter.create_duration_time_string(duration)
        end_result["tasks_passed"] = 3
        end_result["tasks_failed"] = 1
        end_result["tasks_not_run"] = 1
        end_result["passed_percentage"] = 100 * 3 / 5
        self._serial_result.update_end_result(
            end_result["status"], duration, end_result["tasks_passed"],
            end_result["tasks_failed"], end_result["tasks_not_run"]
        )
        json_data = self._export_and_read_back()
        for key, value in end_result.items():
            self.log.debug(f"{key}: {json_data["end_result"][key]}")
            self.fail_if(json_data["end_result"][key] != value,
                         f"Invalid JSON data, expected {value}")

    def test_general_measurement(self):
        measurement = {
            "param_name": "voltage",
            "limit_min": 4.5,
            "limit_max": 5.5,
            "actual_value": 5.1,
            "result": "passed"
        }
        self.log.debug("Add general measurement")
        self._serial_result.add_general_measurement(
            measurement["param_name"], measurement["limit_min"], measurement["limit_max"],
            measurement["actual_value"], measurement["result"]
        )
        json_data = self._export_and_read_back()
        self.fail_if(len(json_data["measurements"]) != 1, "Measurement was not added")
        for key, value in measurement.items():
            self.log.debug(f"{key}: {json_data["measurements"][0][key]}")
            self.fail_if(json_data["measurements"][0][key] != value,
                         f"Invalid JSON data, expected {value}")

    def test_task_result(self):
        task_result = {
            "name": "Program device",
            "duration": "00:00:00",
            "status": "in progress",
            "message": "",
            "measurements": []
        }
        self.log.debug("Add task result")
        index = self._serial_result.add_task_result(task_result["name"])
        self.fail_if(index != 0, "Task result was not added")
        json_data = self._export_and_read_back()
        for key, value in task_result.items():
            self.log.debug(f"{key}: {json_data["tasks"][index][key]}")
            self.fail_if(json_data["tasks"][index][key] != value,
                         f"Invalid JSON data, expected {value}")

        self.log.debug("Update task result")
        duration = 90
        task_result["status"] = "failed"
        task_result["duration"] = TimeConverter.create_duration_time_string(duration)
        task_result["message"] = "Uploading frimware failed"
        self._serial_result.update_task_result(
            index, task_result["status"], duration, task_result["message"]
        )
        json_data = self._export_and_read_back()
        for key, value in task_result.items():
            self.log.debug(f"{key}: {json_data["tasks"][index][key]}")
            self.fail_if(json_data["tasks"][index][key] != value,
                         f"Invalid JSON data, expected {value}")

        self.log.debug("Add task measurement")
        measurement = {
            "param_name": "programming time",
            "limit_min": 30,
            "limit_max": 90,
            "actual_value": 70,
            "result": "passed"
        }
        self._serial_result.add_task_measurement(
            index, measurement["param_name"], measurement["limit_min"], measurement["limit_max"],
            measurement["actual_value"], measurement["result"]
        )
        json_data = self._export_and_read_back()
        self.fail_if(len(json_data["tasks"][index]["measurements"]) != 1,
                     "Measurement was not added")
        for key, value in measurement.items():
            self.log.debug(f"{key}: {json_data["tasks"][index]["measurements"][0][key]}")
            self.fail_if(json_data["tasks"][index]["measurements"][0][key] != value,
                         f"Invalid JSON data, expected {value}")


if __name__ == "__main__":

    SerialNumberResultTest().run()
