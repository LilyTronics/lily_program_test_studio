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
            "duration": "00:00:00"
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

    def test_serial_number_result(self):
        self.log.debug("Add serial number result")
        self._work_order_result.add_serial_number_result("SNR001")
        json_data = self._export_and_read_back()
        results = json_data["serial_results"]
        self.fail_if(len(results) != 1, "Serial number not added")
        self.fail_if(results[0]["serial_number"] != "SNR001", "Wrong serial number in result")
        self.fail_if(results[0]["status"] != "in progress", "Wrong status in result")

        self.log.debug("Update serial number result")
        self._work_order_result.update_serial_number_result("SNR001", "passed")
        json_data = self._export_and_read_back()
        results = json_data["serial_results"]
        self.fail_if(results[0]["status"] != "passed", "Wrong status in result")

        end_result = json_data["end_result"]
        self.fail_if(end_result["serial_numbers_passed"] != 1, "Serial numbers passed not correct")
        self.fail_if(end_result["serial_numbers_not_run"] != 4,
                     "Serial numbers not run not correct")
        self.fail_if(end_result["passed_percentage"] != 20, "Passed percentage not correct")

        self.log.debug("Update serial number result")
        self._work_order_result.update_serial_number_result("SNR001", "failed")
        json_data = self._export_and_read_back()
        results = json_data["serial_results"]
        self.fail_if(results[0]["status"] != "failed", "Wrong status in result")

        end_result = json_data["end_result"]
        self.fail_if(end_result["serial_numbers_failed"] != 1, "Serial numbers failed not correct")
        self.fail_if(end_result["serial_numbers_not_run"] != 4,
                     "Serial numbers not run not correct")
        self.fail_if(end_result["passed_percentage"] != 0, "Passed percentage not correct")


    def test_update_end_result(self):
        self.log.debug("Update end result")
        self._work_order_result.update_end_result(90)
        json_data = self._export_and_read_back()
        end_result = json_data["end_result"]
        self.fail_if(end_result["status"] != "failed", "Wrong status in end result")
        self.fail_if(end_result["duration"] != "00:01:30", "Wrong duration in end result")


if __name__ == "__main__":

    WorkOrderResultTest().run()
