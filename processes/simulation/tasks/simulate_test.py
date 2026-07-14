"""
Task for the simulation process
"""

import processes.simulation.common.simulator as Simulator

from processes.base.task_base import TaskBase


class TaskSimulateTest(TaskBase):

    name = "Simulate test"

    def run(self, item_data, task_index):
        n_errors = 0
        logger = item_data["logger"]
        logger.debug("Connect to device")
        Simulator.random_delay(1, 1.5)
        logger.debug("Test digital inputs")
        n_errors += self._test_digital_channels(logger)
        logger.debug("Test digital outputs")
        n_errors += self._test_digital_channels(logger)
        logger.debug("Test analog inputs")
        n_errors += self._test_analog_channels(logger, item_data, task_index, "input")
        logger.debug("Test analog outputs")
        n_errors += self._test_analog_channels(logger, item_data, task_index, "output")
        self.fail_if(n_errors > 0, "Test device failed")
        logger.info("Test device passed")


    def _test_digital_channels(self, logger):
        n_errors = 0
        for i in range(4):
            logger.debug(f"Test channel {i + 1}")
            Simulator.random_delay(0.2, 0.3)
            if Simulator.random_bool():
                logger.debug(f"Channel {i + 1} passed")
            else:
                logger.error(f"Channel {i + 1} failed")
                n_errors += 1
        return n_errors

    def _test_analog_channels(self, logger, item_data, task_index, type_io):
        n_errors = 0
        for i in range(4):
            logger.debug(f"Test channel {i + 1}")
            Simulator.random_delay(0.2, 0.4)
            limit_min = 4.5
            limit_max = 5.5
            measurement = round(Simulator.random_float(limit_min, limit_max), 3)
            logger.debug(f"Voltage: {measurement} V")
            if limit_min < measurement < limit_max:
                result = "passed"
            else:
                result = "failed"
                n_errors += 1
            logger.debug(f"Channel {i + 1} {result}")
            param_name = f"Analog {type_io} {i + 1}"
            item_data["result"].add_task_measurement(
                task_index, param_name, limit_min, limit_max, measurement, result
            )
        return n_errors


if __name__ == "__main__":

    from processes.simulation.run_simulation_process import run_process
    from processes.simulation.process.simulate_sequential import ProcessSimulateSequential

    run_process(ProcessSimulateSequential)
