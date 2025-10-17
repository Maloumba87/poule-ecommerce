from django import forms

class CheckoutForm(forms.Form):
    name = forms.CharField(max_length=200, label="Nom complet")
    email = forms.EmailField(label="Email")
    phone = forms.CharField(max_length=20, required=False, label="Téléphone")
    address = forms.CharField(widget=forms.Textarea, label="Adresse de livraison")