from django import forms
from ckeditor_uploader.widgets import CKEditorUploadingWidget
from .models import *
from PIL import Image, UnidentifiedImageError
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
import os
import  uuid
import mimetypes

class KajianForm(forms.ModelForm):
    class Meta:
        model = Kajian
        exclude = ('user','tanggal','update','view')
    def __init__(self,*args, **kwargs):
        super(KajianForm, self).__init__(*args, **kwargs)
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
        self.fields['lokasi'].required = True
        self.fields['lokasi'].label = 'Lokasi'
        self.fields['lokasi'].widget.attrs.update({
            'class':'form-control',
            'placeholder':'Lokasi Kajian'
        })

        self.fields['gambar'].required = True
        self.fields['gambar'].label = 'Gambar'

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


class GaleryForm(forms.ModelForm):
    class Meta:
        model=Galery
        fields=('judul', 'lokasi',"gambar", "gambar1", "gambar2", "gambar3", "gambar4", "gambar5", "gambar6", "gambar7", "gambar8", "gambar9")
    def __init__(self, *args, **kwargs):
        super(GaleryForm, self).__init__(*args, **kwargs)

        # Styling & placeholder
        self.fields['judul'].required = True
        self.fields['judul'].label = ''
        self.fields['judul'].widget.attrs.update({
            'placeholder': 'Judul Galery',
            'class': 'form-control',
            'placeholder': 'Judul Kegiatan',
            'id':'judul'
        })
        self.fields['gambar'].required = False
        self.fields['gambar'].label = 'Gambar'
        self.fields['gambar'].widget.attrs.update({
            'class': 'form-control',
            'type':'file',
        })
        self.fields['gambar1'].required = False
        self.fields['gambar1'].label = 'Gambar (Opsional)'
        self.fields['gambar1'].widget.attrs.update({
            'class': 'form-control',
            'type':'file',
        })
        
        self.fields['gambar2'].required = False
        self.fields['gambar2'].label = 'Gambar (Opsional)'
        self.fields['gambar2'].widget.attrs.update({
            'class': 'form-control',
            'type':'file',
        })
        self.fields['gambar3'].required = False
        self.fields['gambar3'].label = 'Gambar (Opsional)'
        self.fields['gambar3'].widget.attrs.update({
            'class': 'form-control',
            'type':'file',
        })
        self.fields['gambar4'].required = False
        self.fields['gambar4'].label = 'Gambar (Opsional)'
        self.fields['gambar4'].widget.attrs.update({
            'class': 'form-control',
            'type':'file',
        })
        self.fields['gambar5'].required = False
        self.fields['gambar5'].label = 'Gambar (Opsional)'
        self.fields['gambar5'].widget.attrs.update({
            'class': 'form-control',
            'type':'file',
        })
        self.fields['gambar6'].required = False
        self.fields['gambar6'].label = 'Gambar (Opsional)'
        self.fields['gambar6'].widget.attrs.update({
            'class': 'form-control',
            'type':'file',
        })
        self.fields['gambar7'].required = False
        self.fields['gambar7'].label = 'Gambar (Opsional)'
        self.fields['gambar7'].widget.attrs.update({
            'class': 'form-control',
            'type':'file',
        })
        self.fields['gambar8'].required = False
        self.fields['gambar8'].label = 'Gambar (Opsional)'
        self.fields['gambar8'].widget.attrs.update({
            'class': 'form-control',
            'type':'file',
        })
        self.fields['gambar9'].required = False
        self.fields['gambar9'].label = 'Gambar (Opsional)'
        self.fields['gambar9'].widget.attrs.update({
            'class': 'form-control',
            'type':'file',
        })
        self.fields['lokasi'].required = True
        self.fields['lokasi'].label = ''
        self.fields['lokasi'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Lokasi kegiatan',
            'id':'lokasi'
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

    def clean_gambar(self):
        return self.validasi_img('gambar')  
    def clean_gambar1(self):
        return self.validasi_img('gambar1')  
    def clean_gambar2(self):
        return self.validasi_img('gambar2')  
    def clean_gambar3(self):
        return self.validasi_img('gambar3')  
    def clean_gambar4(self):
        return self.validasi_img('gambar4')  
    def clean_gambar5(self):
        return self.validasi_img('gambar5')  
    def clean_gambar6(self):
        return self.validasi_img('gambar6')  
    def clean_gambar7(self):
        return self.validasi_img('gambar7')  
    def clean_gambar8(self):
        return self.validasi_img('gambar8')  
    def clean_gambar9(self):
        return self.validasi_img('gambar9')  

    def save(self, commit=True):
        """Hapus file lama hanya jika ada upload baru."""
        instance = super().save(commit=False)
        for field in ("gambar", "gambar1", "gambar2", "gambar3", "gambar4", "gambar5", "gambar6", "gambar7", "gambar8", "gambar9"):
            new = self.cleaned_data.get(field)
            if isinstance(new, (UploadedFile, ContentFile)):
                try:
                    old_obj = Galery.objects.get(pk=getattr(self.instance, 'pk', None))
                    old_file = getattr(old_obj, field)
                except Galery.DoesNotExist:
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


class BeritaForm(forms.ModelForm):
    isi = forms.CharField(widget=CKEditorUploadingWidget())
    class Meta:
        model = Berita
        fields = ('judul', 'kategori', 'gambar_1', 'gambar_2', 'gambar_3', 'caption', 'isi')
    def __init__(self, *args, **kwargs):
        super(BeritaForm, self).__init__(*args, **kwargs)

        # Styling & placeholder
        self.fields['judul'].required = True
        self.fields['judul'].label = ''
        self.fields['judul'].widget.attrs.update({
            'placeholder': 'Judul Berita',
            'class': 'form-control'
        })
        self.fields['kategori'].required = True
        self.fields['kategori'].label = ''
        self.fields['kategori'].queryset = Kategori.objects.all()
        self.fields['kategori'].widget.attrs.update({
            'class': 'form-control'
        })
        for gambar in ['gambar_1', 'gambar_2', 'gambar_3']:
            self.fields[gambar].required = (gambar == 'gambar_1')
            self.fields[gambar].label = ''
            self.fields[gambar].widget.attrs.update({
                'class': 'form-control'
            })
            if gambar != 'gambar_1':
                self.fields[gambar].help_text = '<small class="text-muted">(Opsional)</small>'

        self.fields['caption'].required = False
        self.fields['caption'].label = ''
        self.fields['caption'].widget.attrs.update({
            'placeholder': 'Caption gambar',
            'class': 'form-control'
        })
        self.fields['isi'].required = True
        self.fields['isi'].label = ''
        self.fields['isi'].widget.attrs.update({
            'placeholder': 'Isi Berita',
            'class': 'form-control',
            'id': 'id_isi',
            'style':'height: 300px;'
        })
        
        for gambar in ['gambar_1', 'gambar_2', 'gambar_3']:
            self.fields[gambar].error_messages ={
                'required': '',
                'invalid_image': 'File bukan gambar valid atau file rusak.',
                'max_length': 'Nama file tidak boleh lebih dari 100 karakter.'
            }
        
    def clean_gambar_umum(self, field_name):
            gambar = self.cleaned_data.get(field_name)
            if not gambar:
                return None

            # Validasi panjang nama file
            if hasattr(gambar, 'name') and len(gambar.name) > 100:
                raise forms.ValidationError("Nama file tidak boleh lebih dari 100 karakter")

            # Validasi ukuran file
            max_file_size = 10 * 1024 * 1024  # 10MB
            if hasattr(gambar, 'size') and gambar.size > max_file_size:
                raise forms.ValidationError("Ukuran file tidak boleh lebih dari 10MB")

            
            
            # Validasi MIME berdasarkan nama file (lebih aman dari content_type saja)
            allowed_mime_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
            guessed_mime_type, _ = mimetypes.guess_type(gambar.name)
                
            if guessed_mime_type not in allowed_mime_types:
                raise forms.ValidationError("File harus berupa gambar (JPEG, PNG, GIF, WEBP)")

            try:
                # Verifikasi isi file benar-benar gambar
                img_check = Image.open(gambar)
                img_check.verify()
                gambar.seek(0)
            except UnidentifiedImageError:
                raise forms.ValidationError("File bukan gambar valid atau file rusak.")

            # Cek jika gambar tidak diganti (masih sama dengan yang lama)
            if (
                self.instance.pk and
                hasattr(self.instance, field_name) and
                getattr(self.instance, field_name) and
                hasattr(gambar, 'name') and
                os.path.basename(gambar.name) == os.path.basename(getattr(self.instance, field_name).name)
            ):
                return getattr(self.instance, field_name)

            # Kompres jika bukan GIF atau WebP
            if guessed_mime_type in ['image/jpeg', 'image/png']:
                return self.kompres_gambar(gambar, field_name)
            else:
                return gambar  # Untuk GIF dan WebP, tidak dikompres agar tidak rusak

    def kompres_gambar(self, uploaded_image, field_name):
        uploaded_image.seek(0)
        try:
            image_temp = Image.open(uploaded_image)
        except UnidentifiedImageError:
            raise forms.ValidationError("Gambar tidak valid dan tidak bisa diproses.")

        if image_temp.mode in ("RGBA", "P"):
            image_temp = image_temp.convert("RGB")

        output_io_stream = BytesIO()
        image_temp.save(output_io_stream, format='JPEG', quality=85, optimize=True)
        output_io_stream.seek(0)

        new_filename = f"{uuid.uuid4().hex[:3]}.jpg"
        return InMemoryUploadedFile(
            file=output_io_stream,
            field_name=field_name,
            name=new_filename,
            content_type='image/jpeg',
            size=output_io_stream.getbuffer().nbytes,
            charset=None
        )

    # Method pemanggil
    def clean_gambar_1(self):
        return self.clean_gambar_umum('gambar_1')

    def clean_gambar_2(self):
        return self.clean_gambar_umum('gambar_2')

    def clean_gambar_3(self):
        return self.clean_gambar_umum('gambar_3')
    
    def save(self, commit=True):
        instance = super().save(commit=False)
    
        # Tempelkan hasil compress ke field image jika ada
        for field in ['gambar_1', 'gambar_2', 'gambar_3']:
            cleaned = self.cleaned_data.get(field)
            if cleaned:  # kalau tidak None
                setattr(instance, field, cleaned)
            elif cleaned is None:  # kalau dicentang clear
                setattr(instance, field, None)
                
        if commit:
            instance.save()
        return instance

class KategoriForm(forms.ModelForm):
    class Meta:
        model = Kategori
        fields = ('kategori',)
        
    def __init__(self,*args,**kwargs):
        super(KategoriForm,self).__init__(*args,**kwargs)
        self.fields['kategori'].required = True
        self.fields['kategori'].label = ''
        self.fields['kategori'].widget.attrs['placeholder'] = 'Kategori'
        self.fields['kategori'].widget.attrs['class'] = 'form-control'
        self.fields['kategori'].widget.attrs['id'] = 'inputkategori'

