from django.db import models
from django.contrib.auth.models import User
from ckeditor_uploader.fields import RichTextUploadingField
from django.core.files.storage import default_storage
from django.db.models.signals import post_delete, pre_save, post_save
from django.dispatch import receiver
import os


@property
def is_admin_group(self):
    return self.groups.filter(name='admin').exists()
User.add_to_class("is_admin_group", is_admin_group)

@property
def is_ranting_group(self):
    return self.groups.filter(name='ranting').exists()
User.add_to_class("is_ranting_group", is_ranting_group)

@property
def is_lembaga_group(self):
    return self.groups.filter(name='lembaga').exists()
User.add_to_class("is_lembaga_group", is_lembaga_group)

@property
def is_banom_group(self):
    return self.groups.filter(name='banom').exists()
User.add_to_class("is_banom_group", is_banom_group)

@property
def is_staff_group(self):
    return self.groups.filter(name='staff').exists()
User.add_to_class("is_staff_group", is_staff_group)

# Create your models here.
class Kategori(models.Model):
    kategori = models.CharField(max_length=100)
    tanggal = models.DateField(auto_now_add=True)
    update = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Kategori"
        verbose_name_plural = "Data Kategori"

    def __str__(self):

        return self.kategori
class Kajian(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    judul = models.CharField(max_length=100)
    lokasi = models.CharField(max_length=200)
    gambar = models.ImageField(upload_to="kajian/", null=True, blank=True)
    isi = RichTextUploadingField()
    view = models.IntegerField(default=0,null=True,blank=True)
    tanggal = models.DateField(auto_now_add=True)
    update = models.DateField(auto_now=True)

    class Meta:
        verbose_name = "Kajian"
        verbose_name_plural = "Data Kajian"

    def __str__(self):
        return "{}".format(self.judul)
    
# Fungsi untuk menghapus gambar saat berita dihapus
@receiver(post_delete, sender=Kajian)
def my_post_save_receiver(sender, instance, **kwargs):
    if instance.gambar and default_storage.exists(instance.gambar.name):
        try:
            default_storage.delete(instance.gambar.name)
            print(f"gambar berhasil dihapus: {instance.gambar.name}")
        except Exception as e:
            print(f"Gagal hapus gambar: {instance.gambar.name} — {e}")
                
@receiver(pre_save, sender=Kajian)
def update_img_headeratas(sender, instance, **kwargs):
    if not instance.pk:
        # kalau ini record baru, skip (tidak ada file lama)
        return

    try:
        old_instance = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return

    old_file = getattr(old_instance, 'gambar')
    new_file = getattr(instance, 'gambar')

    # Jika user tidak upload gambar baru, pertahankan yang lama
    if not new_file:
        setattr(instance, 'gambar', old_file)
        return

    # Jika user upload gambar baru, hapus gambar lama
    if old_file and old_file.name != new_file.name:
        try:
            if default_storage.exists(old_file.name):
                default_storage.delete(old_file.name)
                print(f"Hapus file lama: {old_file.name}")
        except PermissionError:
            print(f"File sedang dipakai, tidak bisa dihapus: {old_file.name}")
        except Exception as e:
            print(f"Gagal hapus file lama {old_file.name}: {e}")
class Galery(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="galery")
    judul = models.CharField(max_length=100)
    gambar = models.ImageField(upload_to="galery/", null=True, blank=True)
    gambar1 = models.ImageField(upload_to="galery/", null=True, blank=True)
    gambar2 = models.ImageField(upload_to="galery/", null=True, blank=True)
    gambar3 = models.ImageField(upload_to="galery/", null=True, blank=True)
    gambar4 = models.ImageField(upload_to="galery/", null=True, blank=True)
    gambar5 = models.ImageField(upload_to="galery/", null=True, blank=True)
    gambar6 = models.ImageField(upload_to="galery/", null=True, blank=True)
    gambar7 = models.ImageField(upload_to="galery/", null=True, blank=True)
    gambar8 = models.ImageField(upload_to="galery/", null=True, blank=True)
    gambar9 = models.ImageField(upload_to="galery/", null=True, blank=True)
    lokasi = models.CharField(max_length=100, null=True, blank=True)
    tanggal = models.DateField(auto_now_add=True)
    update = models.DateField(auto_now=True)

    class Meta:
        verbose_name = "Galery"
        verbose_name_plural = "Data Galery"

    def __str__(self):
        return self.judul
# Hapus file fisik saat data dihapus
@receiver(post_delete, sender=Galery)
def delete_file_on_delete(sender, instance, **kwargs):
    for img_field in ["gambar", "gambar1", "gambar2", "gambar3", "gambar4", "gambar5", "gambar6", "gambar7", "gambar8", "gambar9"]:
        img = getattr(instance, img_field)
        if img and default_storage.exists(img.name):
            default_storage.delete(img.name)

# Hapus file lama hanya jika diganti
@receiver(pre_save, sender=Galery)
def update_img_headeratas(sender, instance, **kwargs):
    
    if not instance.pk:
        return

    try:
        old_instance = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return

    for field in ["gambar", "gambar1", "gambar2", "gambar3", "gambar4", "gambar5", "gambar6", "gambar7", "gambar8", "gambar9"]:
        old_file = getattr(old_instance, field)
        new_file = getattr(instance, field)

        if not new_file:
            setattr(instance, field, old_file)
            continue

        if old_file and old_file.name != new_file.name:
            try:
                if default_storage.exists(old_file.name):
                    default_storage.delete(old_file.name)
            except PermissionError as e:
                #  Windows lock: file sedang dipakai, skip saja agar tidak error
                print(f"File sedang dikunci, tidak bisa dihapus sekarang: {old_file.name}")
            except Exception as e:
                print(f"Gagal hapus file lama {old_file.name}: {e}")

class Berita(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="berita")
    judul = models.CharField(max_length=100)
    kategori = models.ForeignKey(
        Kategori, on_delete=models.CASCADE, related_name="berita_kategori"
    )
    isi = RichTextUploadingField()
    gambar_1 = models.ImageField(upload_to="berita/")
    gambar_2 = models.ImageField(upload_to="berita/", null=True, blank=True)
    gambar_3 = models.ImageField(upload_to="berita/", null=True, blank=True)
    caption = models.CharField(max_length=100, null=True, blank=True)
    update = models.DateField(auto_now=True)
    tanggal = models.DateField(auto_now_add=True)
    status = models.BooleanField(default=False)
    view = models.IntegerField(default=0)

    class Meta:
        verbose_name = "Berita"
        verbose_name_plural = "Data Berita"

    def __str__(self):
        return self.judul
    
# Fungsi untuk menghapus gambar saat berita dihapus
@receiver(post_delete, sender=Berita)
def my_post_save_receiver(sender, instance, **kwargs):
    for field in ["gambar_1", "gambar_2", "gambar_3"]:
        gambar = getattr(instance, field)
        if gambar and default_storage.exists(gambar.name):
            try:
                default_storage.delete(gambar.name)
                print(f"{field} berhasil dihapus: {gambar.name}")
            except Exception as e:
                print(f"Gagal hapus {field}: {gambar.name} — {e}")
                
# Fungsi untuk menghapus gambar saat di update
def delete_file_if_exists(path):
    if path and default_storage.exists(path):
        try:
            default_storage.delete(path)
        except Exception as e:
            print(f"Gagal hapus file {path}: {e}")


@receiver(pre_save, sender=Berita)
def auto_delete_old_images_on_update(sender, instance, **kwargs):
    if not instance.pk:
        return  # data baru, tidak perlu cek

    try:
        old_instance = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return

    fields = ["gambar_1", "gambar_2", "gambar_3"]

    for field in fields:
        old_file = getattr(old_instance, field)
        new_file = getattr(instance, field)

        if old_file and new_file:
            if old_file.name != new_file.name:
                delete_file_if_exists(old_file.name)

        elif old_file and not new_file:
            delete_file_if_exists(old_file.name)
