from django.contrib import admin
from .models import *
# Register your models here.
@admin.register(Jabatan)
class JabatanAdmin(admin.ModelAdmin):
    list_display = ['nama','parent']
    
@admin.register(Anggota)
class JabatanAdmin(admin.ModelAdmin):
    list_display = ['nama','jabatan']
    
@admin.register(VisiMisi)
class VisiMisiAdmin(admin.ModelAdmin):
    list_display = ("judul", "tanggal_dibuat", "tanggal_diperbarui")
    search_fields = ("judul", "visi", "misi")
    
@admin.register(ProgramKerja)
class VisiMisiAdmin(admin.ModelAdmin):
    list_display = ("nama", "penanggung_jawab","status")