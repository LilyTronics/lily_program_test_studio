"""
Test for sequential process.
"""

import time
import shutil

from src.models.process_registry import ProcessesRegistry
from src.models.process_runner import ProcessRunner


options = {
    "work_order": "WO_TEST",
    "process": "Process simulate sequential",
    "serial_numbers": ["SNR001", "SNR002"],
    "output_folder": "temp\\reports",
    "add_stdout_handler": True,
    "log_traceback": False
}

shutil.rmtree(options["output_folder"], ignore_errors=True)
time.sleep(1)
ProcessesRegistry.load()
ProcessRunner.run_process(options)

while ProcessRunner.is_running(): time.sleep(1)
