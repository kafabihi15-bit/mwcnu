from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from django.core.files.storage import default_storage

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


class Jabatan(models.Model):
    nama = models.CharField(max_length=100)
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bawahan'
    )

    def __str__(self):
        return self.nama

class Anggota(models.Model):
    nama = models.CharField(max_length=100)
    foto = models.ImageField(upload_to="anggota/")
    moto = models.CharField(max_length=300)
    jabatan = models.ForeignKey(Jabatan, on_delete=models.CASCADE, related_name='anggota')

    def __str__(self):
        return f"{self.nama} - {self.jabatan.nama}"

@receiver(post_delete, sender=Anggota)
def my_post_save_receiver(sender, instance, **kwargs):
    if instance.foto and default_storage.exists(instance.foto.name):
        try:
            default_storage.delete(instance.foto.name)
            print(f"foto berhasil dihapus: {instance.foto.name}")
        except Exception as e:
            print(f"Gagal hapus foto: {instance.foto.name} — {e}")
                
@receiver(pre_save, sender=Anggota)
def update_img_headeratas(sender, instance, **kwargs):
    if not instance.pk:
        # kalau ini record baru, skip (tidak ada file lama)
        return

    try:
        old_instance = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return

    old_file = getattr(old_instance, 'foto')
    new_file = getattr(instance, 'foto')

    # Jika user tidak upload foto baru, pertahankan yang lama
    if not new_file:
        setattr(instance, 'foto', old_file)
        return

    # Jika user upload foto baru, hapus foto lama
    if old_file and old_file.name != new_file.name:
        try:
            if default_storage.exists(old_file.name):
                default_storage.delete(old_file.name)
                print(f"Hapus file lama: {old_file.name}")
        except PermissionError:
            print(f"File sedang dipakai, tidak bisa dihapus: {old_file.name}")
        except Exception as e:
            print(f"Gagal hapus file lama {old_file.name}: {e}")
    
class VisiMisi(models.Model):
    """Model untuk menyimpan visi dan misi organisasi."""
    judul = models.CharField(max_length=100, default="Visi & Misi", help_text="Judul bagian (opsional)")
    visi = models.TextField(help_text="Tuliskan visi organisasi di sini.")
    misi = models.TextField(help_text="Tuliskan misi organisasi, bisa dalam bentuk poin atau paragraf.")
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)
    tanggal_diperbarui = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Visi dan Misi"
        verbose_name_plural = "Visi dan Misi"
        ordering = ["-tanggal_dibuat"]

    def __str__(self):
        return f"{self.judul}"
    
from django.db import models

class ProgramKerja(models.Model):
    nama = models.CharField(max_length=150, verbose_name="Nama Program")
    deskripsi = models.TextField(verbose_name="Deskripsi Program", blank=True)
    penanggung_jawab = models.CharField(max_length=100, verbose_name="Penanggung Jawab", blank=True)
    tanggal_mulai = models.DateField(verbose_name="Tanggal Mulai", null=True, blank=True)
    tanggal_selesai = models.DateField(verbose_name="Tanggal Selesai", null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('rencana', 'Rencana'),
            ('berjalan', 'Sedang Berjalan'),
            ('selesai', 'Selesai')
        ],
        default='rencana',
        verbose_name="Status Program"
    )
    dibuat_pada = models.DateTimeField(auto_now_add=True)
    diperbarui_pada = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-dibuat_pada']
        verbose_name_plural = "Program Kerja"

    def __str__(self):
        return self.nama
