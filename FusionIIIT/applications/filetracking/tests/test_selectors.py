from django.test import TestCase
from unittest.mock import patch, MagicMock
from applications.filetracking.selectors import (
    get_designations_startswith, get_users_startswith,
)


class SelectorsTest(TestCase):
    @patch('applications.filetracking.selectors.Designation')
    def test_get_designations_startswith(self, mock_model):
        mock_qs = MagicMock()
        mock_model.objects.filter.return_value = mock_qs
        result = get_designations_startswith('Prof')
        mock_model.objects.filter.assert_called_once_with(name__startswith='Prof')
        self.assertEqual(result, mock_qs)

    @patch('applications.filetracking.selectors.User')
    def test_get_users_startswith(self, mock_model):
        mock_qs = MagicMock()
        mock_model.objects.filter.return_value = mock_qs
        result = get_users_startswith('john')
        mock_model.objects.filter.assert_called_once_with(username__startswith='john')
        self.assertEqual(result, mock_qs)
