"""
Task for the simulation process
"""

import time

from processes.base.task_base import TaskBase


class TaskSimulateTest(TaskBase):

    name = "Simulate test"

    def run(self, serial_number, logger):
        logger.info(f"Run: {self.name} for {serial_number}")
        logger.debug("Connect to device")
        time.sleep(1)
        logger.debug("Test digital inputs")
        time.sleep(2)
        logger.debug("Test digital outputs")
        time.sleep(2)
        logger.debug("Test analog inputs")
        time.sleep(2)
        logger.debug("Test analog outputs")
        time.sleep(2)
        logger.info("Test device: pass")


if __name__ == "__main__":

    from processes.simulation.run_simulation_process import run_process
    from processes.simulation.process.simulate_sequential import ProcessSimulateSequential

    run_process(ProcessSimulateSequential)
