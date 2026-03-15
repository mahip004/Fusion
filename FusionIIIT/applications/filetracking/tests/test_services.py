from django.test import TestCase
from unittest.mock import patch, MagicMock
from applications.filetracking.services import (
    validate_file_size, resolve_receiver, resolve_designation,
    FileSizeTooLargeError, InvalidReceiverError, InvalidDesignationError,
)
from django.contrib.auth.models import User


class ValidateFileSizeTest(TestCase):
    def test_raises_when_too_large(self):
        mock_file = MagicMock()
        mock_file.size = 11_000_000  # ~10.5 MB in bytes → /1000 = 11000 KB > 10240
        with self.assertRaises(FileSizeTooLargeError):
            validate_file_size(mock_file)

    def test_passes_when_acceptable(self):
        mock_file = MagicMock()
        mock_file.size = 1_000_000  # 1 MB
        validate_file_size(mock_file)  # should not raise


class ResolveReceiverTest(TestCase):
    @patch('applications.filetracking.services.get_user_by_username')
    def test_raises_on_invalid_username(self, mock_get):
        mock_get.side_effect = User.DoesNotExist
        with self.assertRaises(InvalidReceiverError):
            resolve_receiver('nonexistent_user')

    @patch('applications.filetracking.services.get_user_by_username')
    def test_returns_user_on_valid_username(self, mock_get):
        mock_user = MagicMock()
        mock_get.return_value = mock_user
        result = resolve_receiver('valid_user')
        self.assertEqual(result, mock_user)


class ResolveDesignationTest(TestCase):
    @patch('applications.filetracking.services.get_designation_by_name')
    def test_raises_on_invalid_designation(self, mock_get):
        from applications.globals.models import Designation
        mock_get.side_effect = Designation.DoesNotExist
        with self.assertRaises(InvalidDesignationError):
            resolve_designation('nonexistent')

    @patch('applications.filetracking.services.get_designation_by_name')
    def test_returns_designation_on_valid_name(self, mock_get):
        mock_designation = MagicMock()
        mock_get.return_value = mock_designation
        result = resolve_designation('Professor')
        self.assertEqual(result, mock_designation)
