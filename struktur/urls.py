from django.urls import path
from struktur import views

app_name = 'struktur'
urlpatterns = [
    # === JABATAN ===
    path('jabatan/', views.jabatan_list, name='jabatan_list'),
    path('jabatan/tambah/', views.jabatan_create, name='jabatan_create'),
    path('jabatan/edit/<int:id>/', views.jabatan_edit, name='jabatan_edit'),
    path('jabatan/hapus/<int:id>/', views.jabatan_delete, name='jabatan_delete'),

    # === ANGGOTA ===
    path('anggota/tambah/', views.anggota_create, name='anggota_create'),
    path('anggota/edit/<int:id>/', views.anggota_edit, name='anggota_edit'),
    path('anggota/hapus/<int:id>/', views.anggota_delete, name='anggota_delete'),
    path('struktur/pengurus/', views.strukturPengurusViews, name='strukturPengurusViews'),
    
    # visi & misi
    path('visi-misi/form/', views.visiMisiFormView, name='visiMisiFormView'),
    path('visi-misi/', views.visiMisiViews, name='visiMisiViews'),
    
    # Program kerja
    path("profil/program-kerja/", views.programKerjaListView, name="programKerjaListView"),
    path("profil/program-kerja/form/", views.programKerjaFormView, name="programKerjaFormView"),
    path("profil/program-kerja/form/edit/<int:pk>/", views.programKerjaFormEdit, name="programKerjaFormEdit"),
    path("program-kerja/form/hapus/<int:pk>/", views.programKerjaFormHapus, name="programKerjaFormHapus"),
    
]
