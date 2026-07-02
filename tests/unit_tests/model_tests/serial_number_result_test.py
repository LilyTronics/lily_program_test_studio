"""
Unit test for the serial number result.
"""

import json
import os
import time

from src.models.serial_number_result import SerialNumberResult
from tests.lib.test_suite import TestSuite


class SerialNumberResultTest(TestSuite):

    def test_serial_number_results(self):
        output_filename = os.path.join(self.temp_folder, "result.json")
        timestamp = int(time.time())

        general_data = {
            "serial_number": "SNR001",
            "work_order": "WO-0001",
            "timestamp": timestamp,
            "process_name": "unit test"
        }

        self.log.debug("Generate some results")
        result = SerialNumberResult(general_data["serial_number"], general_data["work_order"],
                                    timestamp, general_data["process_name"])

        self.log.debug("Export results and read back from the file")
        result.export(output_filename)
        json_data = json.load(open(output_filename, "r", encoding="utf-8"))
        os.remove(output_filename)

        self.log.debug("Check generic data")
        for key, value in general_data.items():
            self.log.debug(f"{key}: {json_data[key]}")
            self.fail_if(json_data[key] != value, "Invalid JSON data, expected {value}")


if __name__ == "__main__":

    SerialNumberResultTest().run(True)
