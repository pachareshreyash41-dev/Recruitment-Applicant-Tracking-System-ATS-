from datetime import datetime, timedelta

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from django.utils import timezone

from apps.core.validators import (
    MaxFileSizeValidator,
    validate_future_datetime,
    validate_not_past_date,
    validate_phone_number,
)


class PhoneNumberTests(SimpleTestCase):
    def test_valid_numbers(self):
        for number in (
            "+91 98765 43210",
            "9876543210",
            "(022) 1234-5678",
            "+1-202-555-0143",
            "+44 20 7946 0958",
        ):
            validate_phone_number(number)  # must not raise

    def test_invalid_numbers(self):
        for number in ("", "abc", "12345", "+", "98765-4321x", "1" * 16, "++919876543210"):
            with self.assertRaises(ValidationError, msg=number) as caught:
                validate_phone_number(number)
            self.assertEqual(caught.exception.code, "invalid_phone")


class FutureDatetimeTests(SimpleTestCase):
    def test_future_is_valid(self):
        validate_future_datetime(timezone.now() + timedelta(minutes=5))

    def test_past_and_now_are_rejected(self):
        for moment in (timezone.now() - timedelta(minutes=5), timezone.now() - timedelta(days=30)):
            with self.assertRaises(ValidationError) as caught:
                validate_future_datetime(moment)
            self.assertEqual(caught.exception.code, "past")

    def test_naive_datetimes_are_treated_as_local_time(self):
        validate_future_datetime(datetime.now() + timedelta(days=2))
        with self.assertRaises(ValidationError):
            validate_future_datetime(datetime.now() - timedelta(days=2))


class NotPastDateTests(SimpleTestCase):
    def test_today_and_later_are_valid(self):
        today = timezone.localdate()
        validate_not_past_date(today)
        validate_not_past_date(today + timedelta(days=1))

    def test_yesterday_is_rejected(self):
        with self.assertRaises(ValidationError) as caught:
            validate_not_past_date(timezone.localdate() - timedelta(days=1))
        self.assertEqual(caught.exception.code, "past")


class MaxFileSizeValidatorTests(SimpleTestCase):
    limit = 2 * 1024 * 1024

    def upload(self, size):
        return SimpleUploadedFile("cv.pdf", b"x" * size)

    def test_file_within_the_limit_is_valid(self):
        MaxFileSizeValidator(2)(self.upload(10))
        MaxFileSizeValidator(2)(self.upload(self.limit))  # exactly at the limit

    def test_file_over_the_limit_is_rejected(self):
        with self.assertRaises(ValidationError) as caught:
            MaxFileSizeValidator(2)(self.upload(self.limit + 1))
        self.assertEqual(caught.exception.code, "file_too_large")
        self.assertIn("2 MB", caught.exception.messages[0])

    def test_custom_message(self):
        validator = MaxFileSizeValidator(1, message="Max %(max_mb)s MB please.")
        with self.assertRaises(ValidationError) as caught:
            validator(self.upload(1024 * 1024 + 1))
        self.assertEqual(caught.exception.messages, ["Max 1 MB please."])

    def test_objects_without_a_size_are_ignored(self):
        MaxFileSizeValidator(1)("not a file")

    def test_can_be_stored_in_migrations(self):
        path, args, kwargs = MaxFileSizeValidator(5).deconstruct()
        self.assertEqual(path, "apps.core.validators.MaxFileSizeValidator")
        self.assertEqual((args, kwargs), ((5,), {}))
        self.assertEqual(MaxFileSizeValidator(5), MaxFileSizeValidator(5))
        self.assertNotEqual(MaxFileSizeValidator(5), MaxFileSizeValidator(6))
        self.assertEqual(len({MaxFileSizeValidator(5), MaxFileSizeValidator(5)}), 1)