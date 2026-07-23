"""
Runs the process for a work order.
- Run the process for every serial number.
- Run sequential or parallel.
The process is run in a separate thread to make sure the GUI is not freezing.
"""

import inspect
import threading
import time
import traceback

import src.models.reports_path as ReportsPath

from src.models.console_redirect import ConsoleRedirect
from src.models.logger import Logger
from src.models.process_registry import ProcessesRegistry
from src.models.serial_number_result import SerialNumberResult
from src.models.work_order_result import WorkOrderResult


class ProcessRunner:

    _thread = None
    _stop_event = threading.Event()
    _start_time = 0

    def __init__(self):
        raise Exception("This class should not be instantiated")

    ###########
    # Private #
    ###########

    @staticmethod
    def _dummy_callback(*args):
        # Dummy callback in case the callback is not defined in the settings
        pass

    @classmethod
    def _check_settings(cls, settings):
        if "work_order" not in settings or not settings["work_order"]:
            raise ValueError("The work order is not defined")
        if not isinstance(settings["work_order"], str):
            raise ValueError("The work order must be a string")
        if "process" not in settings or not settings["process"]:
            raise ValueError("The process is not defined")
        if not isinstance(settings["process"], str):
            raise ValueError("The process must be a string")
        if not ProcessesRegistry.get_process(settings["process"]):
            raise ValueError("The process does not exist")
        if "serial_numbers" not in settings or not settings["serial_numbers"]:
            raise ValueError("The serial numbers are not defined")
        if not isinstance(settings["serial_numbers"], list):
            raise ValueError("The serial numbers must be a list")
        if not all(isinstance(s, str) for s in settings["serial_numbers"]):
            raise ValueError("Not all the serial numbers are strings")
        if "output_folder" not in settings or not settings["output_folder"]:
            raise ValueError("The output folder is not defined")
        if not isinstance(settings["output_folder"], str):
            raise ValueError("The output folder must be a string")
        if settings.get("view_log_handler") is not None:
            log_methods = [("write", 1), ("flush", 0)]
            # Check if logger class instance has the correct methods
            for log_method in log_methods:
                attribute = getattr(settings["view_log_handler"], log_method[0], None)
                if not callable(attribute):
                    raise ValueError(
                        f"The view logger is missing callable method '{log_method[0]}'"
                    )
                sig = inspect.signature(attribute)
                params = sig.parameters
                if len(params) != log_method[1]:
                    raise ValueError(
                        f"Method {log_method[0]} for the view logger "
                        f"must have {log_method[1]} parameters"
                    )

    @classmethod
    def _create_logger(cls, settings, serial_number=None, timestamp=None):
        logger = Logger()
        if settings.get("add_stdout_handler", False):
            logger.add_handler(ConsoleRedirect.org_stdout)
        if settings.get("view_log_handler", None) is not None:
            logger.add_handler(settings["view_log_handler"])
        if serial_number is not None and timestamp is not None:
            base_filename = ReportsPath.create_serial_number_path(
                settings["output_folder"], serial_number, timestamp
            )
            logger.add_handler(open(f"{base_filename}.log", "w", encoding="utf-8"))
        ConsoleRedirect.add_logger(logger)
        return logger

    @classmethod
    def _process_thread(cls, settings):
        cls._start_time = int(time.time())
        test_logger = settings.get("test_logger", None)
        serial_result_callback = settings.get("serial_result_callback", cls._dummy_callback)
        try:
            proc_logger = cls._create_logger(settings) if test_logger is None else test_logger
        except Exception as e:
            print(f"ERROR: could not initialize the logger: {e}")
            return

        try:
            wo_base_filename = ReportsPath.create_work_order_path(
                settings["output_folder"], settings["work_order"], cls._start_time
            )
            if proc_logger is not test_logger:
                proc_logger.add_handler(open(f"{wo_base_filename}.log", "w", encoding="utf-8"))
            process = ProcessesRegistry.get_process(settings["process"])(settings["work_order"])
            work_order_result = WorkOrderResult(
                settings["work_order"], cls._start_time, process.name,
                len(settings["serial_numbers"])
            )
            proc_logger.info(f"Run process: {process.name}")
            proc_logger.info(f"Total serial numbers: {len(settings["serial_numbers"])}")
            proc_logger.debug(f"Output folder: {settings["output_folder"]}")
            # Call run for a batch of serial numbers depending on process
            for i in range(0, len(settings["serial_numbers"]), process.n_serials_parallel):
                serials = settings["serial_numbers"][i:i + process.n_serials_parallel]
                if settings.get("start_batch_callback", None) is not None:
                    if not settings["start_batch_callback"](serials):
                        proc_logger.info("Process is aborted")
                        break
                proc_logger.debug(f"Run tasks for: {", ".join(serials)}")
                timestamp = int(time.time())
                batch = []
                for s in serials:
                    batch.append({
                        "serial_number": s,
                        "logger": cls._create_logger(settings, s, timestamp)
                                if test_logger is None else test_logger,
                        "result": SerialNumberResult(
                            s, settings["work_order"], timestamp, process.name
                        ),
                        "serial_result_callback": serial_result_callback
                    })
                    work_order_result.add_serial_number_result(s)
                process.run(batch, cls._stop_event, settings.get("log_traceback", False))
                # Export results
                for serial in batch:
                    sn_base_filename = ReportsPath.create_serial_number_path(
                        settings["output_folder"], serial["serial_number"], timestamp
                    )
                    serial["result"].export(f"{sn_base_filename}.json")
                    work_order_result.update_serial_number_result(
                        serial["serial_number"], serial["result"].get_end_status()
                    )
                    if serial["logger"] is not test_logger:
                        serial["logger"].remove_handler(ConsoleRedirect.org_stdout)
                        ConsoleRedirect.remove_logger(serial["logger"])
                if cls._stop_event.is_set():
                    proc_logger.info("Process is aborted")
                    break
            proc_logger.info("Process ended")
        except Exception:
            proc_logger.error(f"Exception when running process:\n{traceback.format_exc().strip()}")
        work_order_result.update_end_result(int(time.time() - cls._start_time))
        work_order_result.export(f"{wo_base_filename}.json")

    ##########
    # Public #
    ##########

    @classmethod
    def run_process(cls, settings):
        if cls.is_running():
            raise Exception("A process is already running")
        cls._check_settings(settings)
        cls._stop_event.clear()
        cls._thread = threading.Thread(target=cls._process_thread, args=(settings, ))
        cls._thread.daemon = True
        cls._thread.start()

    @classmethod
    def abort(cls):
        cls._stop_event.set()

    @classmethod
    def is_running(cls):
        return cls._thread is not None and cls._thread.is_alive()

    @classmethod
    def get_duration_time(cls):
        if cls._start_time > 0:
            return int(time.time()) - cls._start_time
        return 0


if __name__ == "__main__":

    from tests.unit_tests.model_tests.process_runner_test import ProcessRunnerTest

    ProcessRunnerTest().run()
