import logging
from django.contrib.auth.models import User
from .models import File, Tracking
from .selectors import (
    get_designation_by_id, get_holds_designation_by_id,
    get_user_by_username, get_designation_by_name,
)

logger = logging.getLogger(__name__)

MAX_FILE_SIZE_KB = 10240  # 10 MB


class FileSizeTooLargeError(Exception):
    pass


class InvalidReceiverError(Exception):
    pass


class InvalidDesignationError(Exception):
    pass


def validate_file_size(upload_file):
    """Shared file-size guard used by save and send flows. (R1)"""
    if upload_file and upload_file.size / 1000 > MAX_FILE_SIZE_KB:
        raise FileSizeTooLargeError("File should not be greater than 10MB")


def resolve_receiver(username):
    """Return User or raise InvalidReceiverError. (R2)"""
    try:
        return get_user_by_username(username)
    except User.DoesNotExist:
        logger.exception("Receiver username not found: %s", username)
        raise InvalidReceiverError("Enter a valid Username")


def resolve_designation(name):
    """Return Designation or raise InvalidDesignationError. (R2)"""
    from applications.globals.models import Designation
    try:
        return get_designation_by_name(name)
    except Designation.DoesNotExist:
        logger.exception("Designation not found: %s", name)
        raise InvalidDesignationError("Enter a valid Designation")


def create_file_object(uploader, subject, description, designation_id, upload_file):
    """
    Validate file size and create a File record. Single source of truth for
    file creation used by both save-draft and send flows. (R1)
    """
    validate_file_size(upload_file)
    designation = get_designation_by_id(
        get_holds_designation_by_id(designation_id).designation_id
    )
    return File.objects.create(
        uploader=uploader,
        description=description,
        subject=subject,
        designation=designation,
        upload_file=upload_file,
    )


def create_tracking_record(file, current_id, current_design, receive_design,
                           receiver_id, remarks, upload_file):
    """
    Single source of truth for Tracking creation. (R3)
    Replaces duplicate Tracking.objects.create() calls in filetracking() and forward().
    """
    return Tracking.objects.create(
        file_id=file,
        current_id=current_id,
        current_design=current_design,
        receive_design=receive_design,
        receiver_id=receiver_id,
        remarks=remarks,
        upload_file=upload_file,
    )


def create_and_send_file(uploader, subject, description, design_id,
                         upload_file, receiver_username, receive_design_name,
                         remarks):
    """
    Create a File and immediately create a Tracking record to send it. (V1, S2)
    """
    file = create_file_object(uploader, subject, description, design_id, upload_file)
    current_design = get_holds_designation_by_id(design_id)
    receiver_id = resolve_receiver(receiver_username)
    receive_design = resolve_designation(receive_design_name)
    create_tracking_record(
        file=file,
        current_id=uploader,
        current_design=current_design,
        receive_design=receive_design,
        receiver_id=receiver_id,
        remarks=remarks,
        upload_file=upload_file,
    )
    return file, receiver_id


def forward_file(file, sender_design_id, receiver_username,
                 receive_design_name, current_id, remarks, upload_file, track_qs):
    """
    Forward an existing file to another user. (V2, S2)
    Marks existing tracking records as read, then creates a new Tracking entry.
    """
    track_qs.update(is_read=True)
    current_design = get_holds_designation_by_id(sender_design_id)
    receiver_id = resolve_receiver(receiver_username)
    receive_design = resolve_designation(receive_design_name)
    create_tracking_record(
        file=file,
        current_id=current_id,
        current_design=current_design,
        receive_design=receive_design,
        receiver_id=receiver_id,
        remarks=remarks,
        upload_file=upload_file,
    )
    return receiver_id


def mark_file_complete(file):
    """Mark a file as complete (sets complete_flag). (V12)"""
    file.complete_flag = True
    file.save()


def mark_file_archived(file_pk, track_qs):
    """Mark file and its tracking records as archived (is_read=True)."""
    File.objects.filter(pk=file_pk).update(is_read=True)
    track_qs.update(is_read=True)
