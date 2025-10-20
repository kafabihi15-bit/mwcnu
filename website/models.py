from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from ckeditor_uploader.fields import RichTextUploadingField
from django.core.files.storage import default_storage
from django.utils.text import slugify
import hashlib
import os

from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from berita.models import Kategori
# Create your models here.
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

class Konsultasi(models.Model):
    nama = models.CharField(max_length=100)
    nomor_wa = models.CharField(max_length=20)
    pesan = models.TextField()
    tanggal = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Konsultasi'
        verbose_name_plural = 'Data Konsultasi'

    def __str__(self):
        return f"{self.nama} ({self.nomor_wa})"

class Ranting(models.Model):
    nama_lembaga = models.CharField(max_length=100)
    deskripsi = models.TextField()

    class Meta:
        verbose_name = "Ranting"
        verbose_name_plural = "Data Ranting"

    def __str__(self):
        return "{}".format(self.nama_lembaga)
class BeritaRanting(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    judul = models.CharField(max_length=100)
    kategori = models.ForeignKey(Ranting, on_delete=models.CASCADE, related_name='ranting')
    gambar = models.ImageField(upload_to="berita/", null=True, blank=True)
    isi = RichTextUploadingField()
    tanggal = models.DateField(auto_now_add=True)
    update = models.DateField(auto_now=True)

    class Meta:
        verbose_name = "Berita Ranting"
        verbose_name_plural = "Data Berita Ranting"

    def __str__(self):
        return "{}".format(self.judul)
    
# Fungsi untuk menghapus gambar saat berita dihapus
@receiver(post_delete, sender=BeritaRanting)
def my_post_save_receiver(sender, instance, **kwargs):
    if instance.gambar and default_storage.exists(instance.gambar.name):
        try:
            default_storage.delete(instance.gambar.name)
            print(f"gambar berhasil dihapus: {instance.gambar.name}")
        except Exception as e:
            print(f"Gagal hapus gambar: {instance.gambar.name} — {e}")
                
@receiver(pre_save, sender=BeritaRanting)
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

class Banom(models.Model):
    nama_lembaga = models.CharField(max_length=100)
    deskripsi = models.TextField()

    class Meta:
        verbose_name = "Banom"
        verbose_name_plural = "Data Banom"

    def __str__(self):
        return "{}".format(self.nama_lembaga)
class BeritaBanom(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    judul = models.CharField(max_length=100)
    kategori = models.ForeignKey(Banom, on_delete=models.CASCADE, related_name='banom')
    gambar = models.ImageField(upload_to="berita/", null=True, blank=True)
    isi = RichTextUploadingField()
    tanggal = models.DateField(auto_now_add=True)
    update = models.DateField(auto_now=True)

    class Meta:
        verbose_name = "Berita Banom"
        verbose_name_plural = "Data Berita Banom"

    def __str__(self):
        return "{}".format(self.judul)
    
# Fungsi untuk menghapus gambar saat berita dihapus
@receiver(post_delete, sender=BeritaBanom)
def my_post_save_receiver(sender, instance, **kwargs):
    if instance.gambar and default_storage.exists(instance.gambar.name):
        try:
            default_storage.delete(instance.gambar.name)
            print(f"gambar berhasil dihapus: {instance.gambar.name}")
        except Exception as e:
            print(f"Gagal hapus gambar: {instance.gambar.name} — {e}")
                
@receiver(pre_save, sender=BeritaBanom)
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

class Lembaga(models.Model):
    nama_lembaga = models.CharField(max_length=100)
    deskripsi = models.TextField()

    class Meta:
        verbose_name = "Lembaga"
        verbose_name_plural = "Data Lembaga"

    def __str__(self):
        return "{}".format(self.nama_lembaga)
    
class BeritaLembaga(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    judul = models.CharField(max_length=100)
    kategori = models.ForeignKey(Lembaga, on_delete=models.CASCADE, related_name='lembaga')
    gambar = models.ImageField(upload_to="berita/", null=True, blank=True)
    isi = RichTextUploadingField()
    tanggal = models.DateField(auto_now_add=True)
    update = models.DateField(auto_now=True)

    class Meta:
        verbose_name = "Berita Lembaga"
        verbose_name_plural = "Data Berita Lembaga"

    def __str__(self):
        return "{}".format(self.judul)
    
# Fungsi untuk menghapus gambar saat berita dihapus
@receiver(post_delete, sender=BeritaLembaga)
def my_post_save_receiver(sender, instance, **kwargs):
    if instance.gambar and default_storage.exists(instance.gambar.name):
        try:
            default_storage.delete(instance.gambar.name)
            print(f"gambar berhasil dihapus: {instance.gambar.name}")
        except Exception as e:
            print(f"Gagal hapus gambar: {instance.gambar.name} — {e}")
                
@receiver(pre_save, sender=BeritaLembaga)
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

# header atas
class HeaderAtas(models.Model):
    img1 = models.ImageField(upload_to="headerT/")
    img2 = models.ImageField(upload_to="headerT/", blank=True, null=True)
    img3 = models.ImageField(upload_to="headerT/", blank=True, null=True)
    tanggal = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = "Header Atas"
        verbose_name_plural = "Data Header Atas"

    def __str__(self):
        return f"{self.id}"

# Hapus file fisik saat data dihapus
@receiver(post_delete, sender=HeaderAtas)
def delete_file_on_delete(sender, instance, **kwargs):
    for img_field in ["img1", "img2", "img3"]:
        img = getattr(instance, img_field)
        if img and default_storage.exists(img.name):
            default_storage.delete(img.name)

# Hapus file lama hanya jika diganti
@receiver(pre_save, sender=HeaderAtas)
def update_img_headeratas(sender, instance, **kwargs):
    if not instance.pk:
        return

    try:
        old_instance = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return

    for field in ["img1", "img2", "img3"]:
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

# pesan dari user
class Pesan(models.Model):
    nama = models.CharField(max_length=100)
    nomor_wa = models.CharField(max_length=20)
    pesan = models.TextField()
    tanggal = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = "Pesan"
        verbose_name_plural = "Data Pesan"

    def __str__(self):
        return "{}".format(self.id)

class TentangWebsite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    deskripsi = models.TextField()
    foto = models.ImageField(upload_to="tentangwebsite/")
    update = models.DateField(auto_now=True)
    tanggal = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = "Tentang Website"
        verbose_name_plural = "Data Tentang Website"

    def __str__(self):
        return "{}".format(self.id)

# hapus foto ketika instace tentangwebsite dihapus
@receiver(post_delete, sender=TentangWebsite)
def delete_file_on_delete(sender, instance, **kwargs):
    if instance.foto and default_storage.exists(instance.foto.name):
        default_storage.delete(instance.foto.name)

# membandingkan isi foto lama dengan foto baru
def file_hash(file):
    if not file or not file.name:
        return None

    try:
        if not os.path.exists(file.path):
            return None
        hasher = hashlib.md5()
        file.open()
        try:
            for chunk in file.chunks():
                hasher.update(chunk)
        finally:
            file.close()
        return hasher.hexdigest()
    except (FileNotFoundError, ValueError):
        return None


# menvalidasi file instace foto sebelum disimpan
@receiver(pre_save, sender=TentangWebsite)
def delete_old_file_on_change(sender, instance, **kwargs):
    if not instance.pk:
        return  # Data baru
    try:
        old_instance = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return
    old_foto = old_instance.foto
    new_foto = instance.foto
    print(old_foto, new_foto, "file foto")
    if old_foto and new_foto:
        if old_foto.name != new_foto.name:
            if default_storage.exists(old_foto.name):
                default_storage.delete(old_foto.name)


# Biodata pengurus
class BiodataPengurus(models.Model):
    Nama = models.CharField(max_length=100)
    Jabatan = models.CharField(max_length=100)
    Foto = models.ImageField(upload_to="biodatapengurus/")
    moto = models.TextField()
    update = models.DateField(auto_now=True)
    tanggal = models.DateField(auto_now_add=True)
    slug = models.SlugField(null=True, blank=True, editable=False, unique=True)

    class Meta:
        verbose_name = "Biodata Pengurus"
        verbose_name_plural = "Data Biodata Pengurus"

    def __str__(self):
        return self.Nama


@receiver(post_delete, sender=BiodataPengurus)
def delete_file_on_delet(sender, instance, **kwargs):
    if instance.foto and default_storage.exists(instance.foto.name):
        default_storage.delete(instance.foto.name)


@receiver(pre_save, sender=BiodataPengurus)
def slug_biodata_pengurus_pre_save(sender, instance, **kwargs):
    if not instance.slug or instance.slug != slugify(instance.Nama):
        base_slug = slugify(instance.Nama)
        slug = base_slug
        num = 1

        # mengecek apakah slug sudah perna di pakek di instace lain
        while (
            BiodataPengurus.objects.filter(slug=slug).exclude(pk=instance.pk).exists()
        ):
            # jika pernah akhir slug di tambah angka (num)
            slug = f"{base_slug}-{num}"
            num += 1
        instance.slug = slug


# kontak
class Kontak(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    no_hp = models.CharField(max_length=15, null=True, blank=True)
    alamat = models.TextField(null=True, blank=True)
    update = models.DateField(auto_now=True)
    tanggal = models.DateTimeField(auto_now_add=True)
    email = models.EmailField(null=True, blank=True)
    urlInstagram = models.URLField(null=True, blank=True)
    urlFacebook = models.URLField(null=True, blank=True)
    urlTiktok = models.URLField(null=True, blank=True)

    class Meta:
        verbose_name = "Kontak"
        verbose_name_plural = "Data Kontak"

    def __str__(self):
        return self.user.username


# model untuk menyimpan histori yang mengunjungi website ini
class VisitorLog(models.Model):
    visitor_id = models.CharField(max_length=100, blank=True, null=True)  # Tambahan
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    path = models.CharField(max_length=255)
    referer = models.CharField(max_length=255, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.visitor_id or self.ip_address} - {self.path} - {self.timestamp}"


class ProfileUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    foto = models.ImageField(upload_to="profile/", null=True, blank=True)
    no_hp = models.CharField(max_length=15, null=True, blank=True)
    alamat = models.TextField(null=True, blank=True)
    update = models.DateField(auto_now=True)
    tanggal = models.DateTimeField(auto_now_add=True)
    deskripsi = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Data Profile"

    def __str__(self):
        return self.user.username


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        ProfileUser.objects.create(user=instance)


@receiver(pre_save, sender=ProfileUser)
def UpdateFotoProfile(sender, instance, **kwargs):
    if not instance.pk:
        return
    else:
        try:
            data_lama_profile = sender.objects.get(pk=instance.pk).foto
            foto_baru = instance.foto
            if data_lama_profile and data_lama_profile != foto_baru:
                if default_storage.exists(data_lama_profile.name):
                    default_storage.delete(data_lama_profile.name)
        except sender.DoesNotExist:
            return


class EditHeader(models.Model):
    logo = models.ImageField(upload_to="logo", null=True, blank=True)
    caption = models.CharField(max_length=100, blank=True, null=True)
    judulHeader = models.CharField(max_length=200, null=True, blank=True)
    namaFooter = models.CharField(max_length=100, null=True, blank=True)
    gambar = models.ImageField(upload_to="header", blank=True, null=True)
    deskripsiHeader = models.TextField(null=True, blank=True)
    status = models.BooleanField(default=False)
    tanggal = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Edit Header"
        verbose_name_plural = "Data Edit Header"

    def __str__(self):
        return "{}".format(self.id)


@receiver(post_delete, sender=EditHeader)
def Delete_otomatis_logo(sender, instance, **kwargs):
    if instance.logo and default_storage.exists(instance.logo.name):
        default_storage.delete(instance.logo.name)

    if instance.gambar and default_storage.exists(instance.gambar.name):
        default_storage.delete(instance.gambar.name)


# menvalidasi file instace foto sebelum disimpan
@receiver(pre_save, sender=EditHeader)
def delete_old_file_on_change(sender, instance, **kwargs):
    if not instance.pk:
        return  # Data baru
    try:
        old_instance = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return

    old_logo = old_instance.logo
    new_logo = instance.logo

    old_foto = old_instance.gambar
    new_foto = instance.gambar

    # menghitung hash / membandingan isi foto
    hash_old_foto = file_hash(old_foto)
    hash_new_foto = file_hash(new_foto)

    hash_old_logo = file_hash(old_logo)
    hash_new_logo = file_hash(new_logo)
    # jika foto isinya sama
    if hash_old_foto == hash_new_foto:
        if hash_old_logo == hash_new_logo:
            return
        else:
            if old_logo and old_logo.name != new_logo.name:
                if default_storage.exists(old_logo.name):
                    default_storage.delete(old_logo.name)
        return
    else:
        # update foto jika tidak sama
        if old_foto and old_foto.name != new_foto.name:
            if default_storage.exists(old_foto.name):
                default_storage.delete(old_foto.name)
