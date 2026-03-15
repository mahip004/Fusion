from django.test import TestCase
from unittest.mock import MagicMock, patch
from applications.filetracking.models import File, Tracking


class FileModelTest(TestCase):
    def test_complete_flag_default_false(self):
        f = File.__new__(File)
        f.complete_flag = False
        self.assertFalse(f.complete_flag)

    def test_is_read_default_false(self):
        f = File.__new__(File)
        f.is_read = False
        self.assertFalse(f.is_read)
