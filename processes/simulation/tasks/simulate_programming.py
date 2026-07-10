"""
Task for the simulation process
"""


import processes.simulation.common.simulator as Simulator

from processes.base.task_base import TaskBase


class TaskSimulateProgramming(TaskBase):

    name = "Simulate programming"
    # If programming fails, no need to run the other tasks
    abort_process_on_fail = True

    def run(self, serial_number, logger):
        logger.info(f"Run: {self.name} for {serial_number}")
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
        self.fail_if(not Simulator.random_bool(), "Wrong firmware is detected")


if __name__ == "__main__":

    from processes.simulation.run_simulation_process import run_process
    from processes.simulation.process.simulate_sequential import ProcessSimulateSequential

    run_process(ProcessSimulateSequential)
