from django.urls import path
from website.views import *

app_name = 'website'
urlpatterns = [
    path('',Beranda,name='beranda'),
    path('dasboard-admin/',dashboardAdmin,name='dasboard-admin'),
    path('edit-logo/',EditLogo,name='edit-logo'),
    path('edit-header/',EditBgHeader,name='edit-header'),
    path('profile/',ProfileViews,name='profile'),
    path('user/all/',DataUserAll,name='user-all'),
    path('user/hapus/<int:id>/',HapusUser,name='user-hapus'),
    path('user/admin/<int:id>/',AddUserAdmin,name='user-admin'),
    path('user/edit/',EditUser,name='edit-user'),
    path('user/password/',EditPassword,name='edit-password-user'),
    
    path('user/edit/<int:id>/',EditUserViews,name='edit-user'),
    path('register/',RegisterUser,name='register'),
    path('login/',LoginUser,name='login'),
    path('logout/',LogoutUser,name='logout'),
    path('serach/user/',SearhUser,name='search-user'),
    
    path('tentang-kami/',TentangWwebsite,name='tentangKami'),
    path('contact-me/',KontakKami,name='kontakKami'),
    path('form/contact/',formKontak,name='form-kontak'),
    path('form/sejarah/',Sejarah,name='form-sejarah'),
    path('form/pesan/',pesanView,name='pesanView'),
    
    path('form/header-atas/',headerAtas,name='HeaderAtas'),
    
    # lembaga
    path('form/berita-lembaga/',berita_lembaga,name='berita_lembaga'),
    path('form/kategori-lembaga/',namaKategoriLembaga,name='namaKategoriLembaga'),
    path('detail/lembaga/',detailLembaga,name='detailLembaga'),
    path('detail/berita/lembaga/',detailBeritaLembaga,name='detailBeritaLembaga'),
    path('berita/lembaga/all/',beritaLembagaAll,name='beritaLembagaAll'),
    path('data/berita/lembaga/',data_berita_lembaga,name='data_berita_lembaga'),
    path('hapus/data/berita/lembaga/',hapusBeritaLembaga,name='hapusBeritaLembaga'),
    path('edit/data/berita/lembaga/',editBeritaLembaga,name='editBeritaLembaga'),
    
    # Banom
    path('form/berita/banom/',beritaBanom,name='beritaBanom'),
    path('form/nama/banom/',namaKategoriBanom,name='namaKategoriBanom'),
    path('detail/banom/',detailBanom,name='detailBanom'),
    path('detail/berita/banom/',detailBeritaBanom,name='detailBeritaBanom'),
    path('berita/banom/all/',beritaBanomAll,name='beritaBanomAll'),
    path('data/berita/banom/',data_banom_lembaga,name='data_banom_lembaga'),
    path('edit/data/berita/banom/',editBeritaBanom,name='editBeritaBanom'), 
    path('hapus/data/berita/banom/',hapusBeritaBanom,name='hapusBeritaBanom'),
    
    # Ranting
    path('form/berita/ranting/',beritaRanting,name='beritaRanting'),
    path('form/nama/ranting/',namaKategoriRanting,name='namaKategoriRanting'),
    path('detail/ranting/',detailRanting,name='detailRanting'),
    path('detail/berita/ranting/',detailBeritaRanting,name='detailBeritaRanting'),
    path('berita/ranting/all/',beritaRantingAll,name='beritaRantingAll'),
    path('data/berita/ranting/',data_berita_ranting,name='data_berita_ranting'),
    path('edit/data/berita/ranting/',editBeritaRanting,name='editBeritaRanting'), 
    path('hapus/data/berita/ranting/',hapusBeritaRanting,name='hapusBeritaRanting'),
    
    # Konsultasi
    path('form/konsultasi/',formKonsultasi5,name='formKonsultasi'),
    path('data/konsultasi/',dataKonsultasi,name='dataKonsultasi'),
    path('edit/konsultasi/',editKonsultasi,name='editKonsultasi'),
    path('hapus/konsultasi/',hapusKonsultasi,name='hapusKonsultasi'),
    
    # Pesan
    path('data/pesan/user/',dataPesan,name='dataPesan'),
    path('form/pesan/user/',pesanForm,name='pesanForm'),
    path('hapus/pesan/user/',hapusPesan,name='hapusPesan'),
    
]
