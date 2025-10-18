from django.urls import path
from berita.views import *

app_name = "berita"
urlpatterns = [
    path("tambah-kategori/", TambahKategori, name="tambah-kategori"),
    path("edit-kategori/<int:id>/", EditKategoriId, name="edit-kategori-id"),
    path("hapus-kategori/", HapusKategori, name="hapus-kategori"),
    path("tambah-berita/", TambahBerita, name="tambah-berita"),
    path("form-berita/user/", FormAddEditBerita, name="form-berita"),
    path("hapus-berita/", HapusBerita, name="hapus-berita"),
    path("", beritaViews, name="beritaViews"),
    path("detail-berita/", DetailBerita, name="detail-berita"),
    path("upload-gambar/", upload_gambar, name="upload_gambar"),
    path("edit-berita/user/", EditBeritaUser, name="edit-berita-user"),
    path("hapus-berita/user/", HapusBeritaUser, name="hapus-berita-user"),
    path("publish-berita/", PublishBerita, name="publish-berita"),
    path("unpublish-berita/", Unpublish, name="unpublish-berita"),
    path("data-berita-all/", DataBerita, name="data-berita-all"),
    path("data-berita/user/", TulisanUser, name="data-berita-user"),
    path("cari-berita/", cariBerita, name="cari-berita"),
    path("cari-tulisan/user/", CariTulisanUser, name="cari-tulisan"),
    path("galery-form/", formGalery, name="galery"),
    path("galery-kegiatan/", TampilanGalery, name="galeryTampilan"),
    path("data/galery/all/", DataGalery, name="data-galery"),
    path("hapus/galery/", hapusGalery, name="hapus-galery"),
    path("search/galery/", cariGalery, name="cari-galery"),
    path("edit/galery/", editGalery, name="edit-galery"),
    path("semua/foto/galery/kegiatan/<int:id>/", semuaFotoGalery, name="semuaFotoGalery"),
    
    # kajian
    path("kajian/", kajianViews, name="kajianViews"),
    path("kajian-form/", formKajian, name="formKajian"),
    path("data/kajian/all/", dataKajian, name="dataKajian"),
    path("edit/kajian/user/", editKajian, name="editKajian"),
    path("hapus/kajian/user/", hapusKajian, name="hapusKajian"),
    path("detail/kajian/", DetailKajian, name="DetailKajian"),
]
