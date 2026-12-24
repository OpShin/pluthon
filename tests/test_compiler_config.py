import unittest

from uplc import compiler_config as uplc_config

import pluthon


class CompilerConfigTest(unittest.TestCase):
    def test_optimization_levels_include_uplc_settings(self):
        # update() must accept the configs of uplc (the base class)
        for plt_config, uplc_level in zip(pluthon.OPT_CONFIGS, uplc_config.OPT_CONFIGS):
            for key, value in uplc_level.__dict__.items():
                if value is not None:
                    self.assertEqual(getattr(plt_config, key), value, key)
        self.assertTrue(pluthon.OPT_O1_CONFIG.remove_force_delay)
        self.assertTrue(pluthon.OPT_O2_CONFIG.constant_folding)
