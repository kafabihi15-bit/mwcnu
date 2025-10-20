from django import forms
from website.models import *
from berita.models import *
from django.contrib.auth.forms import UserCreationForm,UserChangeForm, PasswordChangeForm
from django.contrib.auth.hashers import check_password
from PIL import Image, UnidentifiedImageError
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile
import os
import  uuid
from django.contrib.auth.models import User
import hashlib
from PIL import Image, UnidentifiedImageError
from django.core.files.base import ContentFile
import mimetypes

# imports yang dibutuhkan
import os, mimetypes
from io import BytesIO
from PIL import Image, UnidentifiedImageError

from django import forms
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from django.core.files.storage import default_storage

class FormKonsultasi(forms.ModelForm):
    class Meta:
        model = Konsultasi
        fields = ['nama','nomor_wa','pesan']
        
    def __init__(self,*args, **kwargs):
        super(FormKonsultasi, self).__init__(*args, **kwargs)
        
        self.fields['nama'].required = True
        self.fields['nama'].label = 'Nama'
        self.fields['nama'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Masukan Nama Anda'
        })
        
        self.fields['nomor_wa'].required = True
        self.fields['nomor_wa'].label = 'Nomor WA'
        self.fields['nomor_wa'].widget.attrs.update({
            'class':'form-control',
            'placeholder': '81234567890 (tanpa 0 di depan)'
        })
        self.fields['pesan'].required = True
        self.fields['pesan'].label = 'Pesan'
        self.fields['pesan'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Masukan pesan/pertanyaan Anda'
        })

    def clean_nomor_wa(self):
            nomor = self.cleaned_data['nomor_wa']
            nomor = nomor.replace(" ", "").replace("-", "")  # hilangkan spasi dan strip

            # Jika diawali dengan 0 → ubah jadi 62
            if nomor.startswith("0"):
                nomor = "62" + nomor[1:]
            elif not nomor.startswith("62"):
                raise forms.ValidationError("Nomor WhatsApp harus diawali dengan 0 atau 62.")

            # Pastikan hanya angka
            if not nomor.isdigit():
                raise forms.ValidationError("Nomor WhatsApp hanya boleh berisi angka.")

            return nomor

class FormRanting(forms.ModelForm):
    class Meta:
        model = Ranting
        fields = ['nama_lembaga','deskripsi']
        
    def __init__(self,*args, **kwargs):
        super(FormRanting, self).__init__(*args, **kwargs)
        
        self.fields['nama_lembaga'].required = True
        self.fields['nama_lembaga'].label = 'Nama Ranting'
        self.fields['nama_lembaga'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Nama Ranting'
        })
        
        self.fields['deskripsi'].required = True
        self.fields['deskripsi'].label = 'Deskripsi'
        self.fields['deskripsi'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Deskripsi singkat Ranting'
        })
        
class FormBeritaRanting(forms.ModelForm):
    class Meta:
        model = BeritaRanting
        exclude = ('user',)
    def __init__(self,*args, **kwargs):
        super(FormBeritaRanting, self).__init__(*args, **kwargs)
        self.fields['judul'].required = True
        self.fields['judul'].label = 'Judul'
        self.fields['judul'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Judul Berita'
        })
        
        self.fields['isi'].required = True
        self.fields['isi'].label = 'Isi'
        self.fields['isi'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'isi Berita',
            'id':'id_isi'
        })
        self.fields['kategori'].required = True
        self.fields['kategori'].queryset = Ranting.objects.all()
        self.fields['kategori'].label = 'Ranting'
        self.fields['kategori'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'kategori Berita'
        })
        
        self.fields['gambar'].required = True

    def compress_image(self, image_field):
        """Kompres gambar hanya jika upload baru."""
        img = Image.open(image_field)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        buffer = BytesIO()
        img.save(buffer, format='JPEG', quality=70, optimize=True)
        buffer.seek(0)
        img.close()
        
        base_name = os.path.basename(image_field.name)
        new_name = os.path.splitext(base_name)[0] + ".jpg"
        return ContentFile(buffer.read(), name=new_name)

    def validasi_img(self, field_img):
        """Validasi dan kompres hanya jika upload baru."""
        img = self.cleaned_data.get(field_img)

        # Jika user tidak upload baru, kembalikan file lama dari instance
        if not img or not isinstance(img, UploadedFile):
            return getattr(self.instance, field_img)

        # Validasi MIME
        mime_type = getattr(img, 'content_type', None)
        if not mime_type:
            mime_type, _ = mimetypes.guess_type(img.name)
        allowed_mime = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        if mime_type not in allowed_mime:
            raise forms.ValidationError("File harus berupa gambar (JPEG, PNG, GIF, atau WEBP)")

        # Validasi nama
        if hasattr(img, 'name') and len(img.name) > 60:
            raise forms.ValidationError("Nama file tidak boleh lebih dari 60 karakter")

        # Cek integritas gambar
        try:
            check = Image.open(img)
            check.verify()
            img.seek(0)
        except UnidentifiedImageError:
            raise forms.ValidationError("File bukan gambar valid atau rusak")

        # Kompres
        return self.compress_image(img)

    def clean_img1(self):
        return self.validasi_img('gambar')

    def save(self, commit=True):
        """Hapus file lama hanya jika ada upload baru."""
        instance = super().save(commit=False)
        for field in ('img1', 'img2', 'img3'):
            new = self.cleaned_data.get(field)
            if isinstance(new, (UploadedFile, ContentFile)):
                try:
                    old_obj = HeaderAtas.objects.get(pk=getattr(self.instance, 'pk', None))
                    old_file = getattr(old_obj, field)
                except HeaderAtas.DoesNotExist:
                    old_file = None

                if old_file and old_file.name and default_storage.exists(old_file.name):
                    try:
                        default_storage.delete(old_file.name)
                    except Exception as e:
                        print(f"Gagal hapus file lama {old_file.name}: {e}")

        if commit:
            instance.save()
            self.save_m2m()
        return instance

class FormBanom(forms.ModelForm):
    class Meta:
        model = Banom
        fields = ['nama_lembaga','deskripsi']
        
    def __init__(self,*args, **kwargs):
        super(FormBanom, self).__init__(*args, **kwargs)
        
        self.fields['nama_lembaga'].required = True
        self.fields['nama_lembaga'].label = 'Nama Lembaga'
        self.fields['nama_lembaga'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Nama Banom'
        })
        
        self.fields['deskripsi'].required = True
        self.fields['deskripsi'].label = 'Deskripsi'
        self.fields['deskripsi'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Deskripsi singkat Banom'
        })
class FormBeritaBanom(forms.ModelForm):
    class Meta:
        model = BeritaBanom
        exclude = ('user',)
    def __init__(self,*args, **kwargs):
        super(FormBeritaBanom, self).__init__(*args, **kwargs)
        self.fields['judul'].required = True
        self.fields['judul'].label = 'Judul'
        self.fields['judul'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Judul Berita'
        })
        
        self.fields['isi'].required = True
        self.fields['isi'].label = 'Isi'
        self.fields['isi'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'isi Berita',
            'id':'id_isi'
        })
        self.fields['kategori'].required = True
        self.fields['kategori'].queryset = Banom.objects.all()
        self.fields['kategori'].label = 'Banom'
        self.fields['kategori'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'kategori Berita'
        })
        
        self.fields['gambar'].required = True

    def compress_image(self, image_field):
        """Kompres gambar hanya jika upload baru."""
        img = Image.open(image_field)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        buffer = BytesIO()
        img.save(buffer, format='JPEG', quality=70, optimize=True)
        buffer.seek(0)
        img.close()
        
        base_name = os.path.basename(image_field.name)
        new_name = os.path.splitext(base_name)[0] + ".jpg"
        return ContentFile(buffer.read(), name=new_name)

    def validasi_img(self, field_img):
        """Validasi dan kompres hanya jika upload baru."""
        img = self.cleaned_data.get(field_img)

        # Jika user tidak upload baru, kembalikan file lama dari instance
        if not img or not isinstance(img, UploadedFile):
            return getattr(self.instance, field_img)

        # Validasi MIME
        mime_type = getattr(img, 'content_type', None)
        if not mime_type:
            mime_type, _ = mimetypes.guess_type(img.name)
        allowed_mime = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        if mime_type not in allowed_mime:
            raise forms.ValidationError("File harus berupa gambar (JPEG, PNG, GIF, atau WEBP)")

        # Validasi nama
        if hasattr(img, 'name') and len(img.name) > 60:
            raise forms.ValidationError("Nama file tidak boleh lebih dari 60 karakter")

        # Cek integritas gambar
        try:
            check = Image.open(img)
            check.verify()
            img.seek(0)
        except UnidentifiedImageError:
            raise forms.ValidationError("File bukan gambar valid atau rusak")

        # Kompres
        return self.compress_image(img)

    def clean_img1(self):
        return self.validasi_img('gambar')
        

# Nama Lembaga
class FormLembaga(forms.ModelForm):
    class Meta:
        model = Lembaga
        fields = ['nama_lembaga','deskripsi']
        
    def __init__(self,*args, **kwargs):
        super(FormLembaga, self).__init__(*args, **kwargs)
        
        self.fields['nama_lembaga'].required = True
        self.fields['nama_lembaga'].label = 'Nama Lembaga'
        self.fields['nama_lembaga'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Nama Lembaga'
        })
        
        self.fields['deskripsi'].required = True
        self.fields['deskripsi'].label = 'Deskripsi'
        self.fields['deskripsi'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Deskripsi singkat Lembaga'
        })
# form berita lembaga
class FormBeritaLembaga(forms.ModelForm):
    class Meta:
        model = BeritaLembaga
        exclude = ('user',)
    def __init__(self,*args, **kwargs):
        super(FormBeritaLembaga, self).__init__(*args, **kwargs)
        self.fields['judul'].required = True
        self.fields['judul'].label = 'Judul'
        self.fields['judul'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Judul Berita'
        })
        
        self.fields['isi'].required = True
        self.fields['isi'].label = 'Isi'
        self.fields['isi'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'isi Berita',
            'id':'id_isi'
        })
        self.fields['kategori'].required = True
        self.fields['kategori'].queryset = Lembaga.objects.all()
        self.fields['kategori'].label = 'Lembaga'
        self.fields['kategori'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'kategori Berita'
        })
        
        self.fields['gambar'].required = True

    def compress_image(self, image_field):
        """Kompres gambar hanya jika upload baru."""
        img = Image.open(image_field)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        buffer = BytesIO()
        img.save(buffer, format='JPEG', quality=70, optimize=True)
        buffer.seek(0)
        img.close()
        
        base_name = os.path.basename(image_field.name)
        new_name = os.path.splitext(base_name)[0] + ".jpg"
        return ContentFile(buffer.read(), name=new_name)

    def validasi_img(self, field_img):
        """Validasi dan kompres hanya jika upload baru."""
        img = self.cleaned_data.get(field_img)

        # Jika user tidak upload baru, kembalikan file lama dari instance
        if not img or not isinstance(img, UploadedFile):
            return getattr(self.instance, field_img)

        # Validasi MIME
        mime_type = getattr(img, 'content_type', None)
        if not mime_type:
            mime_type, _ = mimetypes.guess_type(img.name)
        allowed_mime = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        if mime_type not in allowed_mime:
            raise forms.ValidationError("File harus berupa gambar (JPEG, PNG, GIF, atau WEBP)")

        # Validasi nama
        if hasattr(img, 'name') and len(img.name) > 60:
            raise forms.ValidationError("Nama file tidak boleh lebih dari 60 karakter")

        # Cek integritas gambar
        try:
            check = Image.open(img)
            check.verify()
            img.seek(0)
        except UnidentifiedImageError:
            raise forms.ValidationError("File bukan gambar valid atau rusak")

        # Kompres
        return self.compress_image(img)

    def clean_img1(self):
        return self.validasi_img('gambar')

    def save(self, commit=True):
        """Hapus file lama hanya jika ada upload baru."""
        instance = super().save(commit=False)
        for field in ('img1', 'img2', 'img3'):
            new = self.cleaned_data.get(field)
            if isinstance(new, (UploadedFile, ContentFile)):
                try:
                    old_obj = HeaderAtas.objects.get(pk=getattr(self.instance, 'pk', None))
                    old_file = getattr(old_obj, field)
                except HeaderAtas.DoesNotExist:
                    old_file = None

                if old_file and old_file.name and default_storage.exists(old_file.name):
                    try:
                        default_storage.delete(old_file.name)
                    except Exception as e:
                        print(f"Gagal hapus file lama {old_file.name}: {e}")

        if commit:
            instance.save()
            self.save_m2m()
        return instance
        
# Header atas
class HeaderAtasForm(forms.ModelForm):
    class Meta:
        model = HeaderAtas
        fields = ('img1', 'img2', 'img3')
        
    def __init__(self,*args, **kwargs):
        super(HeaderAtasForm, self).__init__(*args, **kwargs)
        self.fields['img1'].label=""
        self.fields['img1'].widget.attrs.update({
            'class':'form-control',
        })
        
        self.fields['img2'].label=""
        self.fields['img2'].widget.attrs.update({
            'class':'form-control',
        })

        self.fields['img3'].label=""
        self.fields['img3'].widget.attrs.update({
            'class':'form-control',
        })

    def compress_image(self, image_field):
        """Kompres gambar hanya jika upload baru."""
        img = Image.open(image_field)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        buffer = BytesIO()
        img.save(buffer, format='JPEG', quality=70, optimize=True)
        buffer.seek(0)
        img.close()

        base_name = os.path.basename(image_field.name)
        new_name = os.path.splitext(base_name)[0] + ".jpg"
        return ContentFile(buffer.read(), name=new_name)

    def validasi_img(self, field_img):
        """Validasi dan kompres hanya jika upload baru."""
        img = self.cleaned_data.get(field_img)

        # Jika user tidak upload baru, kembalikan file lama dari instance
        if not img or not isinstance(img, UploadedFile):
            return getattr(self.instance, field_img)

        # Validasi MIME
        mime_type = getattr(img, 'content_type', None)
        if not mime_type:
            mime_type, _ = mimetypes.guess_type(img.name)
        allowed_mime = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        if mime_type not in allowed_mime:
            raise forms.ValidationError("File harus berupa gambar (JPEG, PNG, GIF, atau WEBP)")

        # Validasi nama
        if hasattr(img, 'name') and len(img.name) > 60:
            raise forms.ValidationError("Nama file tidak boleh lebih dari 60 karakter")

        # Cek integritas gambar
        try:
            check = Image.open(img)
            check.verify()
            img.seek(0)
        except UnidentifiedImageError:
            raise forms.ValidationError("File bukan gambar valid atau rusak")

        # Kompres
        return self.compress_image(img)

    def clean_img1(self):
        return self.validasi_img('img1')

    def clean_img2(self):
        return self.validasi_img('img2')

    def clean_img3(self):
        return self.validasi_img('img3')

    def save(self, commit=True):
        """Hapus file lama hanya jika ada upload baru."""
        instance = super().save(commit=False)
        for field in ('img1', 'img2', 'img3'):
            new = self.cleaned_data.get(field)
            if isinstance(new, (UploadedFile, ContentFile)):
                try:
                    old_obj = HeaderAtas.objects.get(pk=getattr(self.instance, 'pk', None))
                    old_file = getattr(old_obj, field)
                except HeaderAtas.DoesNotExist:
                    old_file = None

                if old_file and old_file.name and default_storage.exists(old_file.name):
                    try:
                        default_storage.delete(old_file.name)
                    except Exception as e:
                        print(f"Gagal hapus file lama {old_file.name}: {e}")

        if commit:
            instance.save()
            self.save_m2m()
        return instance
# pesan
class PesanForm(forms.ModelForm):
    class Meta:
        model=Pesan
        exclude  = ('tanggal',)
        
    def __init__(self,*args,**kwargs):
        super(PesanForm, self).__init__(*args,**kwargs)
        self.fields['nama'].required = True
        self.fields['nama'].label = ''
        self.fields['nama'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Nama'
        })
        self.fields['nomor_wa'].required = True
        self.fields['nomor_wa'].label = ''
        self.fields['nomor_wa'].widget.attrs.update({
            'class':'form-control',
            'placeholder': 'Nomor WahatsApp'
        })

        self.fields['pesan'].required = True
        self.fields['pesan'].label = ''
        self.fields['pesan'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Pesan untuk kami'
        })
        
    def clean_nomor_wa(self):
        nomor = self.cleaned_data['nomor_wa']
        nomor = nomor.replace(" ", "").replace("-", "")  # hilangkan spasi dan strip
        # Jika diawali dengan 0 → ubah jadi 62
        if nomor.startswith("0"):
            nomor = "62" + nomor[1:]
        elif not nomor.startswith("62"):
            raise forms.ValidationError("Nomor WhatsApp harus diawali dengan 0 atau 62.")
        # Pastikan hanya angka
        if not nomor.isdigit():
            raise forms.ValidationError("Nomor WhatsApp hanya boleh berisi angka.")
        return nomor


# form kontak
class KontakForm(forms.ModelForm):
    class Meta:
        model=Kontak
        exclude  = ('user',)
        
    def __init__(self,*args,**kwargs):
        super(KontakForm, self).__init__(*args,**kwargs)
        self.fields['email'].required = True
        self.fields['email'].label = ''
        self.fields['email'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Email'
        })

        self.fields['alamat'].required = True
        self.fields['alamat'].label = ''
        self.fields['alamat'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'alamat'
        })

        self.fields['no_hp'].required = True
        self.fields['no_hp'].label = ''
        self.fields['no_hp'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Nomer telepon'
        })

        self.fields['urlInstagram'].required = False
        self.fields['urlInstagram'].label = ''
        self.fields['urlInstagram'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Url Instagram'
        })

        self.fields['urlFacebook'].required = False
        self.fields['urlFacebook'].label = ''
        self.fields['urlFacebook'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Url Facebook'
        })
        self.fields['urlTiktok'].required = False
        self.fields['urlTiktok'].label = ''
        self.fields['urlTiktok'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Url Tiktok'
        })

# Tentang kami (website)
class TentangKamiForm(forms.ModelForm):
    class Meta:
        model = TentangWebsite
        fields = ('foto','deskripsi',)
        
    def __init__(self,*args,**kwargs):
        super(TentangKamiForm, self).__init__(*args,**kwargs)
        
        self.fields['foto'].label = ""
        self.fields['foto'].widget.attrs.update({
            'class':'form-control'
        })
        self.fields['foto'].required = True
        
        self.fields['foto'].error_messages ={
            'required': '',
            'invalid_image': 'File bukan gambar valid atau file rusak.',
            'max_length': 'Nama file tidak boleh lebih dari 100 karakter.'
        }
        
        self.fields['deskripsi'].label = ""
        self.fields['deskripsi'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Deskripsi tentang website'
        })
        self.fields['deskripsi'].required = True
    
    def file_hash(file):
        hasher = hashlib.md5()
        file.open()  # pastikan file bisa dibaca
        try:
            for chunk in file.chunks():
                hasher.update(chunk)
        finally:
            file.close()
        return hasher.hexdigest()
        
    def clean_foto(self):
        gambar = self.cleaned_data.get('foto')
        
        if hasattr(gambar,'name') and len(gambar.name) > 70:
            raise forms.ValidationError('Nama file tidak boleh dari 70 karakter.')
        
        batasan_ukuran_file = 10 * 1024 * 1024  # 10MB
        if hasattr(gambar, 'content_type'):
            if gambar.size > batasan_ukuran_file:
                raise forms.ValidationError("File tidak boleh lebih dari 10MB")
            
            type_img = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
            if gambar.content_type not in type_img:
                raise forms.ValidationError("File harus berupa gambar (JPEG, PNG, GIF, WEBP)")
        try:
            # Verifikasi isi file benar-benar gambar
            img_check = Image.open(gambar)
            img_check.verify()
            gambar.seek(0)
        except UnidentifiedImageError:
            raise forms.ValidationError("File bukan gambar valid atau file rusak.")
            
        try:
            gambar.seek(0)
            old_foto = file_hash(self.instance.foto)
            new_foto = file_hash(gambar)
            if old_foto == new_foto:
                return self.instance.foto
        except Exception as e:
            print(f"Gagal membandingkan hash: {e}")
            
        image_temp = Image.open(gambar)
        if image_temp.mode in ("RGBA", "P"):
            image_temp = image_temp.convert("RGB")
        output_io_stream = BytesIO()
        image_temp.save(output_io_stream, format='JPEG', quality=95, optimize=True)
        output_io_stream.seek(0)
        # Generate new filename
        return InMemoryUploadedFile(
            file=output_io_stream,
            field_name='foto',
            name=gambar.name,
            content_type='image/jpeg',
            size=output_io_stream.getbuffer().nbytes,
            charset=None
        )

# edit password
class EditPasswordForm(PasswordChangeForm):
    password = True
    class Meta:
        model = User
        fields = ('old_password','new_password1','new_password2')
    def __init__(self, user, *args, **kwargs):
        super(EditPasswordForm, self).__init__(user, *args, **kwargs)
        
        self.fields['old_password'].label = ''
        self.fields['old_password'].help_text = '<small class="text-muted">Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.</small>'
        self.fields['old_password'].widget.attrs.update({
            'class':'form-control mb-2',
            'placeholder':'Password Lama',
            'type':'password',
        })
        
        self.fields['new_password1'].label = ''
        self.fields['new_password1'].help_text = ''
        self.fields['new_password1'].widget.attrs.update({
            'class':'form-control mb-2',
            'placeholder':'Password Baru',
            'type':'password',
        })
        
        self.fields['new_password2'].label = ''
        self.fields['new_password2'].help_text = '<small class="text-muted">Enter the same password as before, for verification.</small>'
        self.fields['new_password2'].widget.attrs.update({
            'class':'form-control mb-2',
            'placeholder':'KonfirmasiPassword',
            'type':'password',
        })
        
    def clean_old_password(self):
        old_password = self.cleaned_data.get('old_password')
        if not self.user.check_password(old_password):
            raise forms.ValidationError("Password lama salah.")
        return old_password
    
    def clean_new_password1(self):
        new_password1 = self.cleaned_data.get('new_password1')

        if new_password1.isnumeric():
            raise forms.ValidationError("Password tidak boleh hanya angka.")
        elif new_password1.isalpha():
            raise forms.ValidationError("Password tidak boleh hanya huruf.")
        return new_password1
    
    def clean_new_password2(self):
        new_password1 = self.cleaned_data.get('new_password1')
        new_password2 = self.cleaned_data.get('new_password2')
        len_password = len(new_password2)
        if new_password1 == new_password2:
            return new_password2
        
        if len_password < 8:
            raise forms.ValidationError("Password minimal 8 karakter.")
        elif new_password1 != new_password2: 
            raise forms.ValidationError("Konifirmasi password tidak sesuai.")
        return new_password2

# form update user
class UpdateUserForm(UserChangeForm):
    password = None
    class Meta:
        model=User
        fields = ['username','first_name','last_name','email']
    def __init__(self, *args, **kwargs):
        super(UpdateUserForm, self).__init__(*args, **kwargs)
        
        self.fields['username'].label=''
        self.fields['username'].help_text = '<small class="text-muted">Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.</small>'
        self.fields['username'].widget.attrs.update({
            'class':'form-control input',
            'placeholder':'Username'
        })
        
        self.fields['first_name'].label=''
        self.fields['first_name'].widget.attrs.update({
            'class':'form-control input',
            'placeholder':'Nama depan'
        })
        
        self.fields['last_name'].label=''
        self.fields['last_name'].widget.attrs.update({
            'class':'form-control input',
            'placeholder':'Nama belakang'
        })
        
        self.fields['email'].label=''
        self.fields['email'].widget.attrs.update({
            'class':'form-control input',
            'placeholder':'Email'
        })

class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username','first_name','last_name','email','password1','password2')
    def __init__(self,*args,**kwargs):
        super(RegisterForm,self).__init__(*args,**kwargs)
        
        self.fields['username'].label=''
        self.fields['username'].widget.attrs.update({
            'class':'form-control bg-transparent custom-placeholder custom-border text-light',
            'placeholder':'Username'
        })
        self.fields['username'].help_text = '<small class ="text-muted"></small>'
        
        self.fields['first_name'].label=''
        self.fields['first_name'].widget.attrs.update({
            'class':'form-control bg-transparent custom-placeholder custom-border text-light',
            'placeholder':'Nama depan'
        })
        
        self.fields['last_name'].label=''
        self.fields['last_name'].widget.attrs.update({
            'class':'form-control bg-transparent custom-placeholder custom-border text-light',
            'placeholder':'Nama belakang'
        })

        self.fields['email'].label=''
        self.fields['email'].widget.attrs.update({
            'class':'form-control bg-transparent custom-placeholder custom-border text-light',
            'placeholder':'Email'
        })
        
        
        self.fields['password1'].label=''
        self.fields['password1'].widget.attrs.update({
            'class':'form-control bg-transparent custom-placeholder custom-border text-light',
            'placeholder':'Password'
        })
        self.fields['password1'].help_text = '<ul class="text-muted text-light bg-transparent custom-list"><li>Setidaknya 8 karakter</li><li>Setidaknya 1 huruf besar</li><li>Setidaknya 1 angka</li></ul>'

        self.fields['password2'].label=''
        self.fields['password2'].widget.attrs.update({
            'class':'form-control bg-transparent custom-placeholder custom-border text-light',
            'placeholder':'Konfirmasi password'
        })
        self.fields['password2'].help_text = '<span class="text-muted "></span>'

class ProfileForm(forms.ModelForm):
    class Meta:
        model = ProfileUser
        fields = ('foto','no_hp','alamat','deskripsi')
        
    def __init__(self,*args,**kwargs):
        super(ProfileForm,self).__init__(*args,**kwargs)
        
        self.fields['foto'].required = False
        self.fields['foto'].widget.attrs.update({
            'class': 'form-control bg-transparent custom-placeholder shadow',
            'style': 'color: white;',
        })
        self.fields['foto'].label = ''
        
        self.fields['no_hp'].required = False
        self.fields['no_hp'].widget.attrs.update({
            'class':'form-control bg-transparent custom-placeholder shadow',
            'placeholder':'No Hp',
            'type':'number' 
        })
        self.fields['no_hp'].label = ''
        
        self.fields['alamat'].required = False
        self.fields['alamat'].widget.attrs.update({
            'class':'form-control bg-transparent custom-placeholder shadow',
            'placeholder':'Alamat',
            'style':'height: 50px'
        })
        self.fields['alamat'].label = ''
        
        self.fields['deskripsi'].required = False
        self.fields['deskripsi'].widget.attrs.update({
            'class':'form-control bg-transparent custom-placeholder shadow',
            'placeholder':'Deskripsi dirimu',
            'style':'height: 50px;'
        })
        self.fields['deskripsi'].label = ''
    
class EditBgHeaderForm(forms.ModelForm):
    class Meta:
        model = EditHeader
        fields = ('gambar','judulHeader','namaFooter','deskripsiHeader',)
    def __init__(self,*args,**kwargs):
        super(EditBgHeaderForm, self).__init__(*args,**kwargs)
        
        self.fields['gambar'].label =''
        self.fields['gambar'].widget.attrs.update({
            'class':'form-control'
        })
        
        self.fields['namaFooter'].required = True
        self.fields['namaFooter'].widget.attrs['class'] ='form-control'
        self.fields['namaFooter'].widget.attrs['placeholder'] ='Nama Footer'
        self.fields['namaFooter'].label = ''

        self.fields['judulHeader'].required = True
        self.fields['judulHeader'].widget.attrs['class'] ='form-control'
        self.fields['judulHeader'].widget.attrs['placeholder'] ='Judul Header'
        self.fields['judulHeader'].label = ''

        self.fields['deskripsiHeader'].required = True
        self.fields['deskripsiHeader'].widget.attrs['class'] ='form-control'
        self.fields['deskripsiHeader'].widget.attrs['placeholder'] ='Deskripsi Header'
        self.fields['deskripsiHeader'].label = ''

    def validasi_gambar_umum(self, field_name):
        gambar = self.cleaned_data.get(field_name) or None
        if gambar is None:
            return None

        if hasattr(gambar, 'name'):
            if len(gambar.name) > 100:
                raise forms.ValidationError('Nama file tidak boleh lebih dari 100 karakter.')

        if hasattr(gambar, 'content_type'):
            if gambar.size > 1024 * 1024 * 2:
                raise forms.ValidationError("Ukuran gambar tidak boleh lebih dari 2 MB")
            if gambar.content_type not in ['image/jpeg', 'image/png', 'image/gif', 'image/webp']:
                raise forms.ValidationError("File harus berupa gambar (JPEG, PNG, GIF, WEBP)")

        # Cek apakah gambar yang diupload sama dengan yang lama (agar tidak dikompres ulang)
        lama = getattr(self.instance, field_name, None)
        if (
            self.instance.pk and
            lama and
            hasattr(gambar, 'name') and
            os.path.basename(gambar.name) == os.path.basename(lama.name)
        ):
            return self.instance.gambar
        # Jika lolos semua validasi → kompres dan return
        return self.compress_gambar(gambar, field_name)

        
    def compress_gambar(self, gambar, field_name):
        if gambar:
            gambar.seek(0)
        themp_image = Image.open(gambar)

        if themp_image.mode in ("RGBA", "P"):
            themp_image = themp_image.convert("RGB")

        # themp_image = themp_image.resize((1920, 1000))  # custom size
        output_io_stream = BytesIO()
        themp_image.save(output_io_stream, format='JPEG', quality=90, optimize=True)
        output_io_stream.seek(0)

        new_filename = f"kompres_{uuid.uuid4().hex}.jpg"

        return InMemoryUploadedFile(
            file=output_io_stream,
            field_name=field_name,
            name=new_filename,
            content_type='image/jpeg',
            size=output_io_stream.getbuffer().nbytes,
            charset=None
        )
    def clean_gambar(self):
        gambar = self.cleaned_data.get('gambar')
        print('status gambar',gambar)
        # gambar = hasattr(self.cleaned_data.get('gambar'), 'content_type')
        if not hasattr(self.cleaned_data.get('gambar'), 'content_type'):
            print('gambar 1', self.cleaned_data.get('gambar'))
            return None
        print('gambar 2', self.cleaned_data.get('gambar'))
        return self.validasi_gambar_umum('gambar')
    
    def clean_logo(self):
        return self.validasi_gambar_umum('logo')
    
class EditLogoForm(forms.ModelForm):
    class Meta:
        model = EditHeader
        fields = ('logo','namaFooter')
    def __init__(self,*args,**kwargs):
        super(EditLogoForm, self).__init__(*args,**kwargs)
        self.fields['logo'].required = True
        self.fields['logo'].widget.attrs['class'] = 'form-control'
        self.fields['logo'].label = ''
        
        self.fields['namaFooter'].required = False
        self.fields['namaFooter'].widget.attrs['class'] = 'form-control mt-2'
        self.fields['namaFooter'].widget.attrs['placeholder'] = 'Nama Footer'
        self.fields['namaFooter'].label = ''
        