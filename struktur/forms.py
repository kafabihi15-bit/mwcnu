from django import forms
from .models import*
class FormVisiMisi(forms.ModelForm):
    class Meta:
        model = VisiMisi
        fields = ["judul", "visi", "misi"]
        widgets = {
            "judul": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Masukkan judul (contoh: Visi & Misi OSIS)"
            }),
            "visi": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Tuliskan visi organisasi di sini..."
            }),
            "misi": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 6,
                "placeholder": "Tuliskan misi organisasi di sini (bisa dalam bentuk poin)..."
            }),
        }
        labels = {
            "judul": "Judul",
            "visi": "Visi",
            "misi": "Misi",
        }
        
class FormProgramKerja(forms.ModelForm):
    class Meta:
        model = ProgramKerja
        fields = ["nama", "deskripsi", "penanggung_jawab", "tanggal_mulai", "tanggal_selesai", "status"]
        widgets = {
            "nama": forms.TextInput(attrs={"class": "form-control", "placeholder": "Masukkan nama program"}),
            "deskripsi": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Deskripsi singkat"}),
            "penanggung_jawab": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nama penanggung jawab"}),
            "tanggal_mulai": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "tanggal_selesai": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }