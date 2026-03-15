from django.urls import path, re_path
from . import views

app_name = 'filetracking'

urlpatterns = [
    path('', views.filetracking, name='filetracking'),
    path('drafts/', views.drafts, name='drafts'),
    re_path(r'^fileview/(?P<id>\d+)$', views.fileview, name='fileview'),
    re_path(r'^fileview1/(?P<id>\d+)$', views.fileview1, name='fileview1'),
    re_path(r'^fileview2/(?P<id>\d+)$', views.fileview2, name='fileview2'),
    path('outward/', views.outward, name='outward'),
    path('inward/', views.inward, name='inward'),
    re_path(r'^confirmdelete/(?P<id>\d+)$', views.confirmdelete, name='confirm_delete'),
    re_path(r'^archive/(?P<id>\d+)/$', views.archive, name='archive'),
    re_path(r'^finish/(?P<id>\d+)/$', views.finish, name='finish'),
    re_path(r'^forward/(?P<id>\d+)/$', views.forward, name='forward'),
    path('ajax/', views.ajax_dropdown_designation, name='ajax_dropdown_designation'),          # V11
    path('ajax_dropdown/', views.ajax_dropdown_user, name='ajax_dropdown_user'),               # V11
    re_path(r'^delete/(?P<id>\d+)$', views.delete, name='delete'),
    re_path(r'^forward_inward/(?P<id>\d+)/$', views.forward_inward, name='forward_inward'),
    path('finish_design/', views.finish_design, name='finish_design'),
    re_path(r'^finish_fileview/(?P<id>\d+)$', views.finish_fileview, name='finish_fileview'),
    path('archive_design/', views.archive_design, name='archive_design'),
    re_path(r'^archive_finish/(?P<id>\d+)/$', views.archive_finish, name='archive_finish'),
    # V10: test() view and URL removed entirely
]
