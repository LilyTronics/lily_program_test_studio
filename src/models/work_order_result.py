"""
Results for a work order.
"""

import json

from src.models.time_converter import TimeConverter


class WorkOrderResult:

    def __init__(self, work_order, timestamp, process, total_serial_numbers):
        self._data = {
            "work_order": work_order,
            "timestamp": TimeConverter.get_time_string(timestamp),
            "process": process,
            "end_result": {
                "total_serial_numbers": total_serial_numbers,
                "serial_numbers_passed": 0,
                "serial_numbers_failed": 0,
                "serial_numbers_not_run": total_serial_numbers,
                "passed_percentage": 0,
                "status": "in progress",
                "duration": "00:00:00"
            },
            "serial_results": []
        }

        self._serial_result = {
            "serial_number": "",
            "status": ""
        }

    ###########
    # Private #
    ###########

    def _update_end_result(self):
        self._data["end_result"]["serial_numbers_passed"] = len(
            [r for r in self._data["serial_results"] if r["status"] == "passed"]
        )
        self._data["end_result"]["serial_numbers_failed"] = len(
            [r for r in self._data["serial_results"] if r["status"] == "failed"]
        )
        self._data["end_result"]["serial_numbers_not_run"] = (
            self._data["end_result"]["total_serial_numbers"] -
            self._data["end_result"]["serial_numbers_passed"] -
            self._data["end_result"]["serial_numbers_failed"]
        )
        self._data["end_result"]["passed_percentage"] = (round(
            100 * self._data["end_result"]["serial_numbers_passed"] /
            self._data["end_result"]["total_serial_numbers"], 1
        ))

    ##########
    # Public #
    ##########

    def export(self, filename):
        with open(filename, "w", encoding="utf-8") as fp:
            json.dump(self._data, fp, indent=2)

    def update_end_result(self, duration):
        self._data["end_result"]["status"] = (
            "passed" if self._data["end_result"]["serial_numbers_passed"] ==
            self._data["end_result"]["total_serial_numbers"] else "failed"
        )
        self._data["end_result"]["duration"] = TimeConverter.create_duration_time_string(duration)

    def add_serial_number_result(self, serial_number):
        result = self._serial_result.copy()
        result["serial_number"] = serial_number
        result["status"] = "in progress"
        self._data["serial_results"].append(result)

    def update_serial_number_result(self, serial_number, status):
        matches = [r for r in self._data["serial_results"] if r["serial_number"] == serial_number]
        if len(matches) == 1:
            matches[0]["status"] = status
        self._update_end_result()

    def get_work_order(self):
        return self._data["work_order"]

    def get_summary(self):
        return {
            "Work order": self._data["work_order"],
            "Timestamp": self._data["timestamp"],
            "Process": self._data["process"]
        }

        # {
        #     "work_order": work_order,
        #     "timestamp": TimeConverter.get_time_string(timestamp),
        #     "process": process,
        #     "end_result": {
        #         "total_serial_numbers": total_serial_numbers,
        #         "serial_numbers_passed": 0,
        #         "serial_numbers_failed": 0,
        #         "serial_numbers_not_run": total_serial_numbers,
        #         "passed_percentage": 0,
        #         "status": "in progress",
        #         "duration": "00:00:00"
        #     },
        #     "serial_results": []
        # }


if __name__ == "__main__":

    from tests.unit_tests.model_tests.work_order_result_test import WorkOrderResultTest

    WorkOrderResultTest().run()
