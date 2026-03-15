import logging
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError

from notification.views import file_tracking_notif
from .services import (
    create_file_object, create_and_send_file, forward_file,
    mark_file_complete, mark_file_archived,
    FileSizeTooLargeError, InvalidReceiverError, InvalidDesignationError,
)
from .selectors import (
    get_all_files, get_all_extrainfo, get_user_designations,
    get_file_by_id, get_tracking_by_file, get_holds_designation_by_id,
    get_draft_files, get_outward_files, get_inward_files,
    get_archived_files, get_pending_finish_files,
    get_designations_startswith, get_users_startswith,
)
from .forms import FileCreateForm, FileForwardForm
from django.http import HttpResponse, JsonResponse
from django.core import serializers as dj_serializers

logger = logging.getLogger(__name__)


@login_required(login_url="/accounts/login/")
def filetracking(request):
    if request.method == "POST":
        try:
            if 'save' in request.POST:
                form = FileCreateForm(request.POST, request.FILES)
                if form.is_valid():
                    create_file_object(
                        uploader=request.user.extrainfo,
                        subject=form.cleaned_data['title'],
                        description=form.cleaned_data['desc'],
                        designation_id=form.cleaned_data['design'],
                        upload_file=form.cleaned_data.get('myfile'),
                    )
                    messages.success(request, 'File Draft Saved Successfully')
                else:
                    messages.error(request, 'Invalid form data')

            if 'send' in request.POST:
                form = FileCreateForm(request.POST, request.FILES)
                if form.is_valid():
                    try:
                        file, receiver_id = create_and_send_file(
                            uploader=request.user.extrainfo,
                            subject=form.cleaned_data['title'],
                            description=form.cleaned_data['desc'],
                            design_id=form.cleaned_data['design'],
                            upload_file=form.cleaned_data.get('myfile'),
                            receiver_username=form.cleaned_data['receiver'],
                            receive_design_name=form.cleaned_data['recieve'],
                            remarks=form.cleaned_data.get('remarks', ''),
                        )
                        file_tracking_notif(request.user, receiver_id, form.cleaned_data['title'])
                        messages.success(request, 'File sent successfully')
                    except FileSizeTooLargeError as e:
                        messages.error(request, str(e))
                        return redirect('/filetracking/')
                    except InvalidReceiverError as e:
                        messages.error(request, str(e))
                        return redirect('/filetracking/')
                    except InvalidDesignationError as e:
                        messages.error(request, str(e))
                        return redirect('/filetracking/')

        except IntegrityError:
            return HttpResponse("FileID Already Taken.!!")

    context = {
        'file': get_all_files(),
        'extrainfo': get_all_extrainfo(),
        'holdsdesignations': get_user_designations(request.user),
        'designations': get_user_designations(request.user),
    }
    return render(request, 'filetracking/composefile.html', context)


@login_required(login_url="/accounts/login")
def drafts(request):
    context = {'designation': get_user_designations(request.user)}
    return render(request, 'filetracking/drafts.html', context)


@login_required(login_url="/accounts/login")
def fileview(request, id):
    extrainfo = get_all_extrainfo()
    draft_file_list = get_draft_files(request.user)   # V9: single-query replacement
    user_designation = get_holds_designation_by_id(id)
    designations = str(user_designation).split(" - ")[1]
    context = {
        'draft': draft_file_list,
        'extrainfo': extrainfo,
        'designations': designations,
    }
    return render(request, 'filetracking/fileview.html', context)


@login_required(login_url="/accounts/login")
def fileview1(request, id):
    context = {
        'out': get_outward_files(request.user),
        'abcd': get_holds_designation_by_id(id),
    }
    return render(request, 'filetracking/fileview1.html', context)


@login_required(login_url="/accounts/login")
def fileview2(request, id):
    user_designation = get_holds_designation_by_id(id)
    designations = str(user_designation).split(" - ")[1]
    context = {
        'in_file': get_inward_files(request.user),
        'designations': designations,
    }
    return render(request, 'filetracking/fileview2.html', context)


@login_required(login_url="/accounts/login")
def outward(request):
    context = {'designation': get_user_designations(request.user)}
    return render(request, 'filetracking/outward.html', context)


@login_required(login_url="/accounts/login")
def inward(request):
    context = {'designation': get_user_designations(request.user)}
    return render(request, 'filetracking/inward.html', context)


@login_required(login_url="/accounts/login")
def confirmdelete(request, id):
    context = {'j': get_file_by_id(id)}
    return render(request, 'filetracking/confirmdelete.html', context)


@login_required(login_url="/accounts/login")
def forward(request, id):
    file = get_object_or_404(get_all_files().model, id=id)
    track = get_tracking_by_file(file)

    if request.method == "POST":
        if 'finish' in request.POST:
            mark_file_complete(file)

        if 'send' in request.POST:
            form = FileForwardForm(request.POST, request.FILES)
            if form.is_valid():
                try:
                    forward_file(
                        file=file,
                        sender_design_id=form.cleaned_data['sender'],
                        receiver_username=form.cleaned_data['receiver'],
                        receive_design_name=form.cleaned_data['recieve'],
                        current_id=request.user.extrainfo,
                        remarks=form.cleaned_data.get('remarks', ''),
                        upload_file=form.cleaned_data.get('myfile'),
                        track_qs=track,
                    )
                    messages.success(request, 'File sent successfully')
                except InvalidReceiverError as e:       # V5: specific exception
                    messages.error(request, str(e))
                except InvalidDesignationError as e:    # V5: specific exception
                    messages.error(request, str(e))
            else:
                messages.error(request, 'Invalid form data')

    context = {
        'designations': get_user_designations(request.user),
        'file': file,
        'track': track,
    }
    return render(request, 'filetracking/forward.html', context)


@login_required(login_url="/accounts/login")
def archive_design(request):
    context = {'designation': get_user_designations(request.user)}
    return render(request, 'filetracking/archive_design.html', context)


@login_required(login_url="/accounts/login")
def archive(request, id):
    abcd = get_holds_designation_by_id(id)
    designations = str(abcd).split(" - ")[1]
    context = {
        'draft': get_archived_files(),
        'extrainfo': get_all_extrainfo(),
        'designations': designations,
    }
    return render(request, 'filetracking/archive.html', context)


@login_required(login_url="/accounts/login")
def archive_finish(request, id):
    file1 = get_object_or_404(get_all_files().model, id=id)
    track = get_tracking_by_file(file1)
    return render(request, 'filetracking/archive_finish.html', {'file': file1, 'track': track})


@login_required(login_url="/accounts/login")
def finish_design(request):
    context = {'designation': get_user_designations(request.user)}
    return render(request, 'filetracking/finish_design.html', context)


@login_required(login_url="/accounts/login")
def finish_fileview(request, id):
    abcd = get_holds_designation_by_id(id)
    context = {
        'out': get_pending_finish_files(request.user),
        'abcd': abcd,
    }
    return render(request, 'filetracking/finish_fileview.html', context)


@login_required(login_url="/accounts/login")
def finish(request, id):
    file1 = get_object_or_404(get_all_files().model, id=id)
    track = get_tracking_by_file(file1)

    if request.method == "POST":
        if 'Finished' in request.POST:
            mark_file_archived(id, track)
            messages.success(request, 'File Archived')

    return render(request, 'filetracking/finish.html', {'file': file1, 'track': track, 'fileid': id})


# V7: @login_required added to both AJAX views
# V11: renamed to snake_case
@login_required(login_url="/accounts/login/")
def ajax_dropdown_designation(request):
    """Autocomplete for designation names."""
    if request.method == 'POST':
        value = request.POST.get('value', '')
        hold = get_designations_startswith(value)
        holds = dj_serializers.serialize('json', list(hold))
        return JsonResponse({'holds': holds})
    return JsonResponse({}, status=405)


@login_required(login_url="/accounts/login/")
def ajax_dropdown_user(request):
    """Autocomplete for usernames."""
    if request.method == 'POST':
        value = request.POST.get('value', '')
        users = get_users_startswith(value)
        users_data = dj_serializers.serialize('json', list(users))
        return JsonResponse({'users': users_data})
    return JsonResponse({}, status=405)


@login_required(login_url="/accounts/login")
def delete(request, id):
    file = get_object_or_404(get_all_files().model, pk=id)
    file.delete()
    return redirect('/filetracking/drafts/')


def forward_inward(request, id):
    file = get_object_or_404(get_all_files().model, id=id)
    file.is_read = True
    track = get_tracking_by_file(file)
    context = {
        'designations': get_user_designations(request.user),
        'file': file,
        'track': track,
    }
    return render(request, 'filetracking/forward.html', context)
