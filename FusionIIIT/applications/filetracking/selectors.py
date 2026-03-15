import logging
from .models import File, Tracking
from applications.globals.models import ExtraInfo, HoldsDesignation, Designation
from django.contrib.auth.models import User

logger = logging.getLogger(__name__)


# ── File selectors ────────────────────────────────────────────────────────────

def get_files_base_queryset():
    """Base queryset for File with consistent eager loading. (R4)"""
    return File.objects.select_related(
        'uploader__user', 'uploader__department', 'designation'
    )


def get_all_files():
    return get_files_base_queryset().all()


def get_file_by_id(pk):
    return get_files_base_queryset().get(pk=pk)


def get_draft_files(user):
    """
    Return files uploaded by user that have no tracking records (i.e., drafts).
    Replaces N+1 loop in fileview(). (V9)
    """
    all_ids = File.objects.filter(
        uploader=user.extrainfo
    ).order_by('-upload_date').values_list('id', flat=True)

    forwarded_ids = set(
        Tracking.objects.filter(file_id__in=all_ids).values_list('file_id', flat=True)
    )
    draft_ids = [i for i in all_ids if i not in forwarded_ids]
    return list(File.objects.filter(pk__in=draft_ids))


def get_archived_files():
    return get_files_base_queryset().filter(is_read=True).order_by('-upload_date')


# ── Tracking selectors ────────────────────────────────────────────────────────

_TRACKING_SELECT = (
    'file_id__uploader__user', 'file_id__uploader__department',
    'file_id__designation', 'current_id__user', 'current_id__department',
    'current_design__user', 'current_design__working', 'current_design__designation',
    'receiver_id', 'receive_design',
)


def get_tracking_by_file(file):
    return Tracking.objects.select_related(*_TRACKING_SELECT).filter(file_id=file)


def get_outward_files(user):
    return Tracking.objects.select_related(*_TRACKING_SELECT).filter(
        current_id=user.extrainfo
    ).order_by('-forward_date')


def get_inward_files(user):
    return Tracking.objects.select_related(*_TRACKING_SELECT).filter(
        receiver_id=user
    ).order_by('-receive_date')


def get_pending_finish_files(user):
    return Tracking.objects.select_related(*_TRACKING_SELECT).filter(
        file_id__uploader=user.extrainfo, is_read=False
    ).order_by('-forward_date')


# ── Globals selectors (V6: isolate cross-module imports here only) ────────────

def get_all_extrainfo():
    return ExtraInfo.objects.select_related('user', 'department').all()


def get_holds_designation_by_id(pk):
    """(R5)"""
    return HoldsDesignation.objects.select_related(
        'user', 'working', 'designation'
    ).get(pk=pk)


def get_user_designations(user):
    """(R5)"""
    return HoldsDesignation.objects.select_related(
        'user', 'working', 'designation'
    ).filter(user=user)


def get_designation_by_name(name):
    return Designation.objects.get(name=name)


def get_designation_by_id(pk):
    return Designation.objects.get(pk=pk)


def get_designations_startswith(prefix):
    return Designation.objects.filter(name__startswith=prefix)


def get_users_startswith(prefix):
    return User.objects.filter(username__startswith=prefix)


def get_user_by_username(username):
    return User.objects.get(username=username)
