from django import forms

from .models import Research


class ResearchForm(forms.ModelForm):
    class Meta:
        model = Research
        fields = ['title', 'domain', 'keywords', 'problem_statement', 'objectives', 'expected_outcome']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Deep Learning for Agriculture'}),
            'domain': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Agriculture, AI'}),
            'keywords': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'comma, separated, keywords'}),
            'problem_statement': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'objectives': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'One objective per line'}),
            'expected_outcome': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class LiteratureSearchForm(forms.Form):
    query = forms.CharField(
        max_length=400, required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Deep Learning for Agriculture'})
    )
