"""
Results for a serial number.
"""

import json


class SerialNumberResult:

    def __init__(self, serial_number, work_order, timestamp, process_name):
        self._data = {
            "serial_number": serial_number,
            "work_order": work_order,
            "timestamp": timestamp,
            "process_name": process_name
        }

    ##########
    # Public #
    ##########

    def export(self, filename):
        with open(filename, "w", encoding="utf-8") as fp:
            json.dump(self._data, fp, indent=2)


if __name__ == "__main__":

    from tests.unit_tests.model_tests.serial_number_result_test import SerialNumberResultTest

    SerialNumberResultTest().run()
