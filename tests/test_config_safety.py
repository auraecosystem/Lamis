import importlib
import os
import unittest
from unittest.mock import patch

import config


class ActuatorSafetyConfigTests(unittest.TestCase):
    def test_arm_actuation_is_disabled_by_default(self):
        with patch.dict(os.environ, {"LAMIS_ENABLE_ARM_ACTUATION": "false"}):
            reloaded = importlib.reload(config)
            self.assertFalse(reloaded.ENABLE_ARM_ACTUATION)

    def test_arm_actuation_requires_explicit_true_value(self):
        with patch.dict(os.environ, {"LAMIS_ENABLE_ARM_ACTUATION": "true"}):
            reloaded = importlib.reload(config)
            self.assertTrue(reloaded.ENABLE_ARM_ACTUATION)

    def test_unrecognized_value_fails_closed(self):
        with patch.dict(os.environ, {"LAMIS_ENABLE_ARM_ACTUATION": "enabled"}):
            reloaded = importlib.reload(config)
            self.assertFalse(reloaded.ENABLE_ARM_ACTUATION)


if __name__ == "__main__":
    unittest.main()
