"""
Task for the simulation process
"""

import processes.simulation.common.simulator as Simulator

from processes.base.task_base import TaskBase


class TaskSimulateProgramming(TaskBase):

    name = "Simulate programming"
    # If programming fails, no need to run the other tasks
    abort_process_on_fail = True

    def run(self, item_data, task_index):
        logger = item_data["logger"]
        results = item_data["result"]
        logger.debug("Connect to device")
        Simulator.random_delay(1, 1.5)
        self.fail_if(not Simulator.random_bool(), "Could not connect to the device")
        logger.debug("Erase device")
        Simulator.random_delay(1, 1.5)
        logger.debug("Program device")
        Simulator.random_delay(2.5, 3)
        logger.debug("Reboot device")
        Simulator.random_delay(1.5, 2)
        logger.debug("Connect to device")
        Simulator.random_delay(1, 1.5)
        self.fail_if(not Simulator.random_bool(), "Could not connect to the device")
        logger.debug("Check if new firmware is running")
        if Simulator.random_bool():
            version = "1.0.0"
            result = "passed"
        else:
            version = "0.9.3"
            result = "failed"
        results.add_general_measurement("Firmware version", None, None, version, result)
        self.fail_if(result == "failed", "Wrong firmware is detected")


if __name__ == "__main__":

    from processes.simulation.run_simulation_process import run_process
    from processes.simulation.process.simulate_sequential import ProcessSimulateSequential

    run_process(ProcessSimulateSequential)
