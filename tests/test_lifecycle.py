from unittest import TestCase
from unittest.mock import patch
from core import lifecycle as life


class IdleTimer(TestCase):
    def test_deadline(self):
        self.assertEqual(life.IDLE,900)
        with patch.object(life,"state","ok"), patch.object(life,"last_used",100), \
             patch.object(life,"unload") as stop, patch.object(life,"guard") as guard, \
             patch.object(life.time,"monotonic") as now:
            guard.locked.return_value = False
            now.return_value = 999.9
            life.check_idle()
            stop.assert_not_called()
            now.return_value = 1000
            guard.locked.return_value = True
            life.check_idle()
            stop.assert_not_called()
            guard.locked.return_value = False
            life.check_idle()
            stop.assert_called_once()
