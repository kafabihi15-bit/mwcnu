from django.contrib import admin
from berita.models import *

# Register your models here.

@admin.register(Kajian)
class KajianAdmin(admin.ModelAdmin):
    readonly_fields = ('tanggal', 'update',  )
    list_display = ('judul', 'user', 'tanggal')
@admin.register(Galery)
class GaleryAdmin(admin.ModelAdmin):
    list_display = ('judul', 'user', 'tanggal')
    readonly_fields = ('tanggal','update',  )
# Daftarkan model Berita dengan form custom
class BeritaAdmin(admin.ModelAdmin):
    list_display = ('judul', 'kategori', 'tanggal', 'status')
    list_filter = ('kategori', 'status')
    search_fields = ('judul', 'isi')
    readonly_fields = ('tanggal', 'update', 'user')

# Daftarkan model Kategori (bisa tanpa custom form)
class KategoriAdmin(admin.ModelAdmin):
    list_display = ('kategori',)
    search_fields = ('kategori',)

# Registrasi ke admin site
admin.site.register(Kategori, KategoriAdmin)
admin.site.register(Berita, BeritaAdmin)

