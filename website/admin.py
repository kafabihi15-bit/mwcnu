from django.contrib import admin
from website.models import *
# Register your models here.
from .models import VisitorLog
@admin.register(Konsultasi)
class KonsultasiAdmin(admin.ModelAdmin):
    readonly_fields = ['tanggal']
    list_display = ['nama','nomor_wa']

@admin.register(Banom)
class LembagaAdmin(admin.ModelAdmin):
    list_display = ['nama_lembaga']
@admin.register(BeritaBanom)
class BeritaLembagaAdmin(admin.ModelAdmin):
    list_display = ['judul','kategori']
    readonly_fields = ['tanggal']
    
@admin.register(Ranting)
class LembagaAdmin(admin.ModelAdmin):
    list_display = ['nama_lembaga']
@admin.register(BeritaRanting)
class BeritaLembagaAdmin(admin.ModelAdmin):
    list_display = ['judul','kategori']
    readonly_fields = ['tanggal']
    
@admin.register(BeritaLembaga)
class BeritaLembagaAdmin(admin.ModelAdmin):
    list_display = ['judul','kategori']
    readonly_fields = ['tanggal']
@admin.register(Lembaga)
class LembagaAdmin(admin.ModelAdmin):
    list_display = ['nama_lembaga']
@admin.register(HeaderAtas)
class HedareAtasAdmin(admin.ModelAdmin):
    readonly_fields = ['tanggal']
@admin.register(Pesan)
class PesanAdmin(admin.ModelAdmin):
    list_display = ['nama','nomor_wa','tanggal']
    readonly_fields = ['tanggal']

@admin.register(Kontak)
class KontakAdmin(admin.ModelAdmin):
    list_display = ['user','no_hp','alamat','email']
    readonly_fields = ['tanggal','update']

@admin.register(TentangWebsite)
class TentangWebsiteAdmin(admin.ModelAdmin):
    list_display = ['deskripsi','update']
    readonly_fields = ['tanggal','update']
@admin.register(BiodataPengurus)
class BiodataPengurusAdmin(admin.ModelAdmin):
    list_display = ['Nama','Jabatan','Foto']
    search_fields = ['Nama','Jabatan']
    readonly_fields = ['slug','tanggal','update']
    
@admin.register(VisitorLog)
class VisitorLogAdmin(admin.ModelAdmin):
    list_display = ['ip_address', 'country', 'path', 'timestamp']
    list_filter = ['country', 'timestamp']
    search_fields = ['ip_address', 'path', 'user_agent']

class ProfileUserAdmin(admin.StackedInline):
    model = ProfileUser
    
class UserAdmin(admin.ModelAdmin):
    inlines = [ProfileUserAdmin]
    
class EdiHeaderAdmin(admin.ModelAdmin):
    readonly_fields=[
        'tanggal'
    ]

admin.site.register(EditHeader,EdiHeaderAdmin)    
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


