from django import forms
from .models import AudioUpload

class SongUploadForm(forms.ModelForm):
    title = forms.CharField(max_length=255, widget=forms.TextInput)
    year_released = forms.IntegerField(widget=forms.NumberInput)
    

    GENRE_CHOICES = [
        ('Pop', 'Pop'), ('Rock', 'Rock'), ('RNB', 'RNB'), ('Hip-hop', 'Hip-hop'), ('Country', 'Country'), ('Jazz', 'Jazz'), ('Classical', 'Classical'), ('Electronic', 'Electronic')
    ]
    genre = forms.MultipleChoiceField(
        choices=GENRE_CHOICES,
        widget=forms.CheckboxSelectMultiple
    )


    class Meta:
        model = AudioUpload
        fields = ['file']
