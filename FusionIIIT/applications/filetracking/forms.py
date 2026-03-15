from django import forms


class FileCreateForm(forms.Form):
    title = forms.CharField(max_length=100)
    desc = forms.CharField(max_length=400, required=False)
    design = forms.IntegerField()
    receiver = forms.CharField(max_length=150, required=False)
    recieve = forms.CharField(max_length=100, required=False)
    remarks = forms.CharField(max_length=250, required=False)
    myfile = forms.FileField(required=False)


class FileForwardForm(forms.Form):
    sender = forms.IntegerField()
    receiver = forms.CharField(max_length=150)
    recieve = forms.CharField(max_length=100)
    remarks = forms.CharField(max_length=250, required=False)
    myfile = forms.FileField(required=False)
