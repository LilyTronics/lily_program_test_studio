"""
Unit test for the process result.
"""

import json
import os
import time

from src.models.time_converter import TimeConverter
from src.models.work_order_result import WorkOrderResult
from tests.lib.test_suite import TestSuite


class WorkOrderResultTest(TestSuite):

    _work_order_result = None

    def _export_and_read_back(self):
        output_filename = os.path.join(self.temp_folder, "result.json")
        self.log.debug("Export results and read back from the file")
        self._work_order_result.export(output_filename)
        json_data = json.load(open(output_filename, "r", encoding="utf-8"))
        os.remove(output_filename)
        return json_data

    def test_initial_results(self):
        timestamp = int(time.time())

        general_data = {
            "work_order": "WO-TEST",
            "timestamp": TimeConverter.get_time_string(timestamp),
            "process": "Test process",
            "serial_results": []
        }

        end_result = {
            "total_serial_numbers": 5,
            "serial_numbers_passed": 0,
            "serial_numbers_failed": 0,
            "serial_numbers_not_run": 5,
            "passed_percentage": 0,
            "status": "in progress",
            "duration": ""
        }

        self.log.debug("Initialize results")
        self._work_order_result = WorkOrderResult(
            general_data["work_order"], timestamp, general_data["process"],
            end_result["total_serial_numbers"]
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

        self.log.debug(f"Serial results: {json_data["serial_results"]}")
        self.fail_if(json_data["serial_results"] != [], "Serial results must be an empty list")


if __name__ == "__main__":

    WorkOrderResultTest().run()
